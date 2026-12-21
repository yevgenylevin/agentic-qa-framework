"""Qualify staged orchestration with real workflow gates and offline doubles."""

import sys
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.budget import BudgetUnavailableError, TokenBudget
from exercises.agentic_qa.closure import TrustedClosureReview
from exercises.agentic_qa.contracts import ModelResponse, TokenUsage
from exercises.agentic_qa.controller import (
    ApprovalBinding, ControlErrorKind, ScopedReadiness, TransitionProposal,
    TrustedApproval, WorkflowControlError, WorkflowTransitionController,
)
from exercises.agentic_qa.execution import ExecutionPolicy
from exercises.agentic_qa.mock_provider import MockProvider
from exercises.agentic_qa.orchestration import (
    OrchestrationError, OrchestrationErrorKind, PlannedExecution,
    PlanningCallLimits, RequirementsExecutionSession,
)
from exercises.agentic_qa.persistence import WorkflowLimits
from exercises.agentic_qa.process_runner import ProcessOutcome, ProcessStatus
from exercises.agentic_qa.pytest_adapter import (
    ExecutionScope, PytestExecutionAdapter, PytestExecutionAuthorization,
    PytestExecutionLimits, PytestExecutionRejected, PytestRejectionKind,
)
from exercises.agentic_qa.quality_gates import CoverageEvidence, RequirementsEvidence
from exercises.agentic_qa.report_evidence import EvidenceStatus
from exercises.agentic_qa.requirements import (
    AmbiguityFinding, AnalysisBindingError, RequirementAnalysisProposal,
)
from exercises.agentic_qa.traceability import CoverageReviewBinding, TrustedCoverageReview
from exercises.agentic_qa.workflow import WorkflowEvent, WorkflowPhase, WorkflowState
from exercises.diagnostics.reporting import ReportOutcome
from test_agentic_diagnostic_evidence import _execution, _publish, _report
from test_agentic_pytest_adapter import ApprovalLookup, PARALLEL, SEQUENTIAL, _grant
from test_agentic_traceability import SCOPE, _proposal


REQ = SCOPE.context.requirement
CONSTRAINT = SCOPE.context.data_candidates[0].constraint
ANALYSIS = RequirementAnalysisProposal(
    requirement_id=REQ.requirement_id, revision=REQ.revision, findings=(),
)
RISKS = SCOPE.context.risks
SELECTION = _proposal()


def _response(payload):
    return ModelResponse(
        provider="mock", model="script", content=payload.model_dump_json(),
        usage=TokenUsage(input_tokens=10, output_tokens=5),
    )


class Runner:
    def __init__(self, root):
        self.root = root
        self.calls = []
        self.case = "passed"

    def run(self, invocation):
        self.calls.append(invocation)
        run_id = UUID(hex=invocation.argv[-1])
        if self.case == "timeout":
            return ProcessOutcome(status=ProcessStatus.TIMED_OUT, cleanup_confirmed=True)
        failed = self.case in ("failed", "inconsistent")
        code = 1 if self.case == "failed" else 5 if self.case == "no_tests" else 0
        if self.case != "missing":
            observations = () if self.case == "no_tests" else (
                _execution(run_id, **({} if failed else {"failed": ()})),
            )
            _publish(self.root, _report(*observations, run_id=run_id, coverage=self.case != "incomplete"))
        return ProcessOutcome(
            status=ProcessStatus.COMPLETED, native_exit_code=code,
            cleanup_confirmed=self.case != "cleanup",
        )


class Boundary:
    def __init__(
        self, root, *, script=(ANALYSIS, RISKS, SELECTION), max_attempts=3,
        max_rollbacks=0, max_reexecutions=0, max_clarifications=0, execution_attempts=2,
        requirement=REQ, gad_inspector=None,
    ):
        self.approvals = ApprovalLookup[TrustedApproval]()
        self.reviews = ApprovalLookup[TrustedCoverageReview]()
        self.closure_reviews = ApprovalLookup[TrustedClosureReview]()
        self.authorizations = ApprovalLookup[PytestExecutionAuthorization]()
        self.workflow = WorkflowTransitionController(
            root / "workflow.json",
            limits=WorkflowLimits(max_rollbacks=max_rollbacks, max_reexecutions=max_reexecutions),
            approvals=self.approvals,
        )
        self.workflow.initialize()
        self.runner = Runner(root)
        self.adapter = PytestExecutionAdapter(
            self.workflow, authorizations=self.authorizations, runner=self.runner,
            limits=PytestExecutionLimits(max_attempts=execution_attempts, timeout_seconds=30),
            python_executable=Path(sys.executable), repository_root=root,
            environment={"PATH": "trusted", "QA_SECRET": "private"}, gad_inspector=gad_inspector,
        )
        self.provider = MockProvider([_response(p) for p in script])
        self.budget = TokenBudget(max_tokens=1000, max_attempts=max_attempts)
        self.session = RequirementsExecutionSession(
            self.workflow, self.adapter, requirement, provider=self.provider,
            policy=ExecutionPolicy(max_attempts=1, attempt_timeout_seconds=2.0, total_timeout_seconds=5.0),
            budget=self.budget,
            call_limits=PlanningCallLimits(input_token_upper_bound=100, max_output_tokens=100),
            reviews=self.reviews, max_clarifications=max_clarifications,
            closure_reviews=self.closure_reviews,
        )

    def to_risks(self):
        assert self.session.analyze() == ANALYSIS
        self.session.confirm_requirements(requirements_reviewed=True)
        return self.session.assess_risks()

    def prepare(self, **changes):
        params = {
            "constraints": (CONSTRAINT,), "catalog": SCOPE.context.catalog,
            "risk_assessment_complete": True, "required_test_data_ready": True,
        }
        return self.session.prepare_design(**(params | changes))

    def select(self, **changes):
        return self.session.select_scenarios(**({
            "required_scenario_ids": SCOPE.required_scenario_ids,
            "required_risk_ids": SCOPE.required_risk_ids,
            "required_data_candidate_ids": SCOPE.required_data_candidate_ids,
        } | changes))

    def to_plan(self):
        self.to_risks()
        self.prepare()
        return self.select()

    def grant_review(self, plan, **changes):
        current = self.workflow.recover()
        binding = CoverageReviewBinding.model_validate({
            "workflow_id": current.workflow_id, "source_revision": current.revision,
            "plan_digest": plan.digest,
        } | changes)
        reference = uuid4()
        self.reviews.records[reference] = TrustedCoverageReview(
            review_id=reference, binding=binding, approved=True,
        )
        return reference

    def grant_transition(self):
        current = self.workflow.recover()
        reference = uuid4()
        self.approvals.records[reference] = TrustedApproval(
            approval_id=reference, approved=True,
            binding=ApprovalBinding(
                workflow_id=current.workflow_id, source_revision=current.revision,
                event=WorkflowEvent.REQUEST_EXECUTION,
                target=WorkflowState(phase=WorkflowPhase.EXECUTION),
                evidence=CoverageEvidence(required_coverage_mapped=True, required_coverage_approved=True),
            ),
        )
        return reference

    def to_execution(self):
        plan = self.to_plan()
        review = self.grant_review(plan)
        checkpoint = self.session.enter_execution(review_id=review, approval_id=self.grant_transition())
        return plan, review, checkpoint


@pytest.fixture
def boundary(tmp_path):
    return Boundary(tmp_path)


@pytest.mark.parametrize(("case", "native", "reported"), [
    ("passed", 0, ReportOutcome.PASSED), ("failed", 1, ReportOutcome.FAILED),
])
def test_story_reaches_triage_with_original_outcome(boundary, case, native, reported):
    b = boundary
    plan, review, checkpoint = b.to_execution()
    assert not plan.gaps
    assert b.provider.invocation_count == b.budget.attempts_used == 3
    assert b.budget.reported_tokens == 45
    assert checkpoint.revision == 3
    assert len(b.runner.calls) == 0
    b.runner.case = case
    trace = b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    assert trace.review.plan_digest == plan.digest
    assert trace.review_id == review
    assert trace.execution.scope == ExecutionScope(workflow_id=checkpoint.workflow_id, source_revision=3)
    assert trace.execution.result.native_exit_code == native
    assert trace.execution.result.report_evidence.status is EvidenceStatus.COMPLETE
    assert trace.execution.result.report_evidence.outcome is reported
    assert b.adapter.last_execution == trace.execution
    assert b.runner.calls[0].environment == {"PATH": "trusted"}
    assert REQ.text not in trace.model_dump_json()
    assert b.workflow.recover() == checkpoint
    triage = b.session.enter_triage()
    assert triage.state.phase is WorkflowPhase.TRIAGE
    assert triage.revision == 4
    assert b.adapter.last_execution.result.native_exit_code == native
    assert len(b.runner.calls) == 1


def test_no_automatic_review_or_readiness_from_empty_findings(boundary):
    b = boundary
    b.session.analyze()
    with pytest.raises(WorkflowControlError) as error:
        b.session.confirm_requirements(requirements_reviewed=False)
    assert error.value.kind is ControlErrorKind.GATE_BLOCKED
    assert b.workflow.recover().revision == 0
    assert b.provider.invocation_count == 1


def test_unresolved_findings_block_even_if_reviewed(tmp_path):
    analysis = ANALYSIS.model_copy(update={"findings": (
        AmbiguityFinding(category="missing_constraints", excerpt=REQ.text, question="Which clients?"),
    )})
    b = Boundary(tmp_path, script=(analysis,))
    assert b.session.analyze().findings
    with pytest.raises(WorkflowControlError):
        b.session.confirm_requirements(requirements_reviewed=True)
    assert b.workflow.recover().revision == 0
    assert not b.runner.calls


@pytest.mark.parametrize("method", ["assess_risks", "enter_triage"])
def test_wrong_phase_cannot_call_provider_or_runner(boundary, method):
    with pytest.raises(OrchestrationError) as error:
        getattr(boundary.session, method)()
    assert error.value.kind is OrchestrationErrorKind.WRONG_PHASE
    assert boundary.provider.invocation_count == 0
    assert not boundary.runner.calls


def test_requirements_analysis_must_exist(boundary):
    with pytest.raises(OrchestrationError) as error:
        boundary.session.confirm_requirements(requirements_reviewed=True)
    assert error.value.kind is OrchestrationErrorKind.MISSING_ARTIFACT


def test_duplicate_analysis_does_not_consume_more_budget(boundary):
    boundary.session.analyze()
    with pytest.raises(OrchestrationError) as error:
        boundary.session.analyze()
    assert error.value.kind is OrchestrationErrorKind.ARTIFACT_ALREADY_PREPARED
    assert boundary.budget.attempts_used == 1


def test_stale_model_requirement_never_becomes_readiness(tmp_path):
    b = Boundary(tmp_path, script=(ANALYSIS.model_copy(update={"revision": REQ.revision + 1}),))
    with pytest.raises(AnalysisBindingError):
        b.session.analyze()
    assert b.budget.attempts_used == 1
    assert b.workflow.recover().revision == 0


def test_budget_shared_across_all_three_planning_calls(tmp_path):
    b = Boundary(tmp_path, max_attempts=2)
    b.to_risks()
    b.prepare()
    with pytest.raises(BudgetUnavailableError):
        b.select()
    assert b.budget.attempts_used == b.provider.invocation_count == 2
    assert b.workflow.recover().state.phase is WorkflowPhase.TEST_DESIGN
    assert not b.runner.calls


@pytest.mark.parametrize("flag", ["risk_assessment_complete", "required_test_data_ready"])
def test_risk_gate_refuses_unconfirmed_readiness(boundary, flag):
    b = boundary
    b.to_risks()
    with pytest.raises(WorkflowControlError) as error:
        b.prepare(**{flag: False})
    assert error.value.kind is ControlErrorKind.GATE_BLOCKED
    assert b.workflow.recover().revision == 1


def test_wrong_requirement_constraint_is_rejected_before_transition(boundary):
    b = boundary
    b.to_risks()
    with pytest.raises(AnalysisBindingError):
        b.prepare(constraints=(CONSTRAINT.model_copy(update={"revision": REQ.revision + 1}),))
    assert b.workflow.recover().revision == 1


def test_unknown_required_scenario_does_not_call_model(boundary):
    b = boundary
    b.to_risks()
    b.prepare()
    with pytest.raises(ValidationError):
        b.select(required_scenario_ids=("UNKNOWN",))
    assert b.provider.invocation_count == 2
    assert b.workflow.recover().revision == 2


def test_incomplete_coverage_blocks_even_with_positive_review(tmp_path):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION.model_copy(update={"selected": ()})))
    plan = b.to_plan()
    assert plan.gaps
    with pytest.raises(WorkflowControlError) as error:
        b.session.enter_execution(review_id=b.grant_review(plan), approval_id=b.grant_transition())
    assert error.value.kind is ControlErrorKind.GATE_BLOCKED
    assert b.workflow.recover().revision == 2
    assert not b.runner.calls


@pytest.mark.parametrize("change", ["absent", "denied", "digest", "revision", "workflow"])
def test_invalid_coverage_review_blocks_before_execution(boundary, change):
    b = boundary
    plan = b.to_plan()
    changes = {
        "digest": {"plan_digest": "0" * 64}, "revision": {"source_revision": 1},
        "workflow": {"workflow_id": uuid4()},
    }.get(change, {})
    reference = uuid4() if change == "absent" else b.grant_review(plan, **changes)
    if change == "denied":
        b.reviews.records[reference] = b.reviews.records[reference].model_copy(update={"approved": False})
    with pytest.raises(WorkflowControlError) as error:
        b.session.enter_execution(review_id=reference, approval_id=b.grant_transition())
    assert error.value.kind is ControlErrorKind.GATE_BLOCKED
    assert b.workflow.recover().revision == 2
    assert not b.runner.calls


def test_coverage_review_is_not_transition_approval(boundary):
    b = boundary
    plan = b.to_plan()
    review = b.grant_review(plan)
    with pytest.raises(WorkflowControlError) as error:
        b.session.enter_execution(review_id=review, approval_id=review)
    assert error.value.kind is ControlErrorKind.APPROVAL_NOT_FOUND
    assert b.workflow.recover().revision == 2


def test_revoked_review_blocks_invocation_even_after_transition(boundary):
    b = boundary
    _, review, checkpoint = b.to_execution()
    b.reviews.records.clear()
    with pytest.raises(OrchestrationError) as error:
        b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    assert error.value.kind is OrchestrationErrorKind.COVERAGE_REVIEW_INVALID
    assert not b.runner.calls
    assert b.adapter.attempts_used == 0


@pytest.mark.parametrize(("change", "kind"), [
    ("missing", PytestRejectionKind.AUTHORIZATION_NOT_FOUND),
    ("denied", PytestRejectionKind.AUTHORIZATION_DENIED),
    ("profile", PytestRejectionKind.AUTHORIZATION_MISMATCH),
    ("stale", PytestRejectionKind.AUTHORIZATION_STALE),
])
def test_tool_authorization_remains_separate(boundary, change, kind):
    b = boundary
    _, _, checkpoint = b.to_execution()
    changes = {
        "denied": {"approved": False}, "profile": {"proposal": PARALLEL},
        "stale": {"source_revision": 2},
    }.get(change, {})
    reference = uuid4() if change == "missing" else _grant(b.authorizations, checkpoint, **changes)
    with pytest.raises(PytestExecutionRejected) as error:
        b.session.execute(SEQUENTIAL, authorization_id=reference)
    assert error.value.kind is kind
    assert b.adapter.attempts_used == 0
    assert not b.runner.calls


@pytest.mark.parametrize(("case", "expected"), [
    ("missing", EvidenceStatus.UNAVAILABLE), ("incomplete", EvidenceStatus.INCOMPLETE),
    ("inconsistent", EvidenceStatus.INCONSISTENT), ("timeout", EvidenceStatus.UNAVAILABLE),
    ("cleanup", EvidenceStatus.COMPLETE), ("no_tests", EvidenceStatus.COMPLETE),
])
def test_invalid_or_unusable_execution_evidence_blocks_g4_without_rewriting(boundary, case, expected):
    b = boundary
    _, _, checkpoint = b.to_execution()
    b.runner.case = case
    trace = b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    assert trace.execution.result.report_evidence.status is expected
    with pytest.raises(WorkflowControlError) as error:
        b.session.enter_triage()
    assert error.value.kind is ControlErrorKind.GATE_BLOCKED
    assert b.workflow.recover() == checkpoint
    assert b.adapter.last_execution == trace.execution
    assert len(b.runner.calls) == 1


def test_no_second_invocation_even_with_new_tool_authorization(boundary):
    b = boundary
    _, _, checkpoint = b.to_execution()
    b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    with pytest.raises(OrchestrationError) as error:
        b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    assert error.value.kind is OrchestrationErrorKind.EXECUTION_ALREADY_ATTEMPTED
    assert len(b.runner.calls) == 1


def test_out_of_band_transition_invalidates_session(boundary):
    b = boundary
    checkpoint = b.workflow.recover()
    b.workflow.advance(
        TransitionProposal(
            workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
            event=WorkflowEvent.REQUEST_RISK_PLANNING,
        ),
        readiness=ScopedReadiness(
            workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
            evidence=RequirementsEvidence(requirements_analyzed=True, required_ambiguities_resolved=True),
        ),
    )
    with pytest.raises(OrchestrationError) as error:
        b.session.analyze()
    assert error.value.kind is OrchestrationErrorKind.SESSION_SCOPE_CHANGED
    assert b.provider.invocation_count == 0


def test_handoff_rejects_mismatched_review_revision(boundary):
    b = boundary
    _, _, checkpoint = b.to_execution()
    trace = b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    with pytest.raises(ValidationError):
        PlannedExecution(
            review=trace.review.model_copy(update={"source_revision": 1}),
            review_id=trace.review_id, execution=trace.execution,
        )


def test_oversized_design_input_is_rejected_before_g2(boundary):
    b = boundary
    b.to_risks()
    with pytest.raises(ValidationError):
        b.prepare(constraints=(CONSTRAINT,) * 65)
    assert b.workflow.recover().revision == 1


def test_invalid_tool_arguments_fail_before_invocation(boundary):
    b = boundary
    _, _, checkpoint = b.to_execution()
    with pytest.raises(PytestExecutionRejected) as error:
        b.session.execute(
            {"operation": "pytest_regression", "profile": "sequential", "argv": ["--unsafe"]},
            authorization_id=_grant(b.authorizations, checkpoint),
        )
    assert error.value.kind is PytestRejectionKind.INVALID_PROPOSAL
    assert not b.runner.calls


def test_valid_mapping_is_normalized_before_receipt_comparison(boundary):
    b = boundary
    _, _, checkpoint = b.to_execution()
    trace = b.session.execute(
        SEQUENTIAL.model_dump(), authorization_id=_grant(b.authorizations, checkpoint),
    )
    assert trace.execution.proposal == SEQUENTIAL
    assert len(b.runner.calls) == 1


def test_no_triage_handoff_without_invocation(boundary):
    b = boundary
    b.to_execution()
    with pytest.raises(OrchestrationError) as error:
        b.session.enter_triage()
    assert error.value.kind is OrchestrationErrorKind.MISSING_ARTIFACT
    assert b.workflow.recover().state.phase is WorkflowPhase.EXECUTION


def test_cannot_resume_noninitial_workflow_as_new_planning_session(boundary):
    b = boundary
    b.to_risks()
    with pytest.raises(OrchestrationError) as error:
        RequirementsExecutionSession(
            b.workflow, b.adapter, REQ, provider=b.provider,
            policy=ExecutionPolicy(max_attempts=1, attempt_timeout_seconds=2.0, total_timeout_seconds=5.0),
            budget=b.budget,
            call_limits=PlanningCallLimits(input_token_upper_bound=100, max_output_tokens=100),
            reviews=b.reviews,
        )
    assert error.value.kind is OrchestrationErrorKind.WRONG_PHASE
