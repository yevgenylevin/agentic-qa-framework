"""Manually approved rerun transitions, separate execution grants and draft-only reports."""

import sys
from pathlib import Path
from uuid import uuid4

import pytest
from pydantic import ValidationError

from exercises.agentic_qa import pytest_adapter
from exercises.agentic_qa.controller import (
    ApprovalBinding, ControlErrorKind, ScopedReadiness, TransitionProposal, TrustedApproval,
    WorkflowControlError, WorkflowTransitionController,
)
from exercises.agentic_qa.failure_classification import TriageSubject, prepare_triage_case
from exercises.agentic_qa.persistence import CheckpointError, CheckpointErrorKind, WorkflowLimits
from exercises.agentic_qa.process_runner import ProcessOutcome, ProcessStatus
from exercises.agentic_qa.pytest_adapter import (
    ExecutionReceipt, ExecutionScope, PytestExecutionAdapter, PytestExecutionAuthorization,
    PytestExecutionLimits, PytestExecutionRejected, PytestRejectionKind,
)
from exercises.agentic_qa.quality_gates import ExecutionEvidence
from exercises.agentic_qa.triage_actions import (
    ControlledRerun, DefectDraft, RerunOutcome, RerunReason, TriageActionRejected, draft_suspected_defect,
)
from exercises.agentic_qa.triage_assessment import QualitativeConfidence
from exercises.agentic_qa.workflow import WorkflowEvent, WorkflowPhase, WorkflowState
from exercises.diagnostics.context import restore_identity
from exercises.diagnostics.events import Phase
from exercises.diagnostics.reporting import ReportOutcome
from test_agentic_diagnostic_evidence import _execution, _publish, _report
from test_agentic_failure_classification import _fact, _parse
from test_agentic_gad_adapter import CLEAN, GAD, RecordingInspector
from test_agentic_pytest_adapter import (
    PARALLEL, SEQUENTIAL, ApprovalLookup, RecordingRunner, _enter_execution, _grant,
)


class PublishingRunner(RecordingRunner):
    def __init__(self, *, cleanup=True, original_code=1, rerun_code=0, publish=True):
        super().__init__()
        self.cleanup = cleanup
        self.original_code = original_code
        self.rerun_code = rerun_code
        self.publish = publish

    def run(self, invocation):
        self.invocations.append(invocation)
        run_id = restore_identity(invocation.argv[-1])
        first = len(self.invocations) == 1
        if self.publish:
            execution = _execution(run_id, 1 if first else 2, failed=(Phase.CALL,) if first else ())
            _publish(invocation.cwd, _report(execution, run_id=run_id))
        return ProcessOutcome(
            status=ProcessStatus.COMPLETED,
            native_exit_code=self.original_code if first else self.rerun_code,
            cleanup_confirmed=self.cleanup,
        )


@pytest.fixture
def session(tmp_path):
    def build(*, profile=SEQUENTIAL, max_attempts=2, max_reexecutions=1, cleanup=True,
              original_code=1, rerun_code=0, publish=True, enter_triage=True):
        approvals = ApprovalLookup[TrustedApproval]()
        authorizations = ApprovalLookup[PytestExecutionAuthorization]()
        workflow = WorkflowTransitionController(
            tmp_path / "workflow.json", limits=WorkflowLimits(max_rollbacks=1, max_reexecutions=max_reexecutions),
            approvals=approvals,
        )
        executing = _enter_execution(workflow, approvals, workflow.initialize())
        runner = PublishingRunner(cleanup=cleanup, original_code=original_code,
                                  rerun_code=rerun_code, publish=publish)
        inspector = RecordingInspector()
        inspector.snapshots = [CLEAN] * 4
        adapter = PytestExecutionAdapter(
            workflow, authorizations=authorizations, runner=runner,
            limits=PytestExecutionLimits(max_attempts=max_attempts, timeout_seconds=30),
            python_executable=Path(sys.executable), repository_root=tmp_path, gad_inspector=inspector,
        )
        reference = _grant(authorizations, executing, proposal=profile)
        original = adapter.execute(profile, authorization_id=reference)
        assert adapter.last_execution.result == original
        checkpoint = executing
        if enter_triage:
            checkpoint = _enter_triage(workflow, executing)
        if original.report_evidence.diagnostics is not None:
            test_id = original.report_evidence.diagnostics.executions[0].test_id
        else:
            test_id = uuid4()
        subject = TriageSubject(run_id=original.run_id, test_id=test_id)
        coordinator = ControlledRerun(workflow, adapter)
        return coordinator, workflow, approvals, authorizations, adapter, runner, checkpoint, subject, inspector

    return build


def _enter_triage(workflow, checkpoint):
    evidence = ExecutionEvidence(execution_evidence_validated=True, actual_outcomes_preserved=True)
    return workflow.advance(
        TransitionProposal(
            workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
            event=WorkflowEvent.REQUEST_TRIAGE,
        ),
        readiness=ScopedReadiness(
            workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision, evidence=evidence,
        ),
    )


def _transition_approval(approvals, checkpoint, *, approved=True):
    reference = uuid4()
    approvals.records[reference] = TrustedApproval(
        approval_id=reference, approved=approved, binding=ApprovalBinding(
            workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
            event=WorkflowEvent.REQUEST_REEXECUTION, target=WorkflowState(phase=WorkflowPhase.EXECUTION),
            evidence=None,
        ),
    )
    return reference


def _classification(adapter, subject, kind="product_behavior_mismatch_observed", category="suspected_product_defect"):
    result = adapter.last_execution.result
    fact = _fact(kind, subject=subject)
    case = prepare_triage_case(result, subject, (fact,))
    return (fact,), _parse(case, category, (fact.fact_id.hex,))


def test_receipt_binds_original_execution_scope_profile_and_result(session):
    _, workflow, _, _, adapter, runner, checkpoint, _, _ = session(profile=PARALLEL)
    receipt = adapter.last_execution
    assert receipt.scope.workflow_id == checkpoint.workflow_id
    assert receipt.scope.source_revision == checkpoint.revision - 1
    assert receipt.proposal == PARALLEL
    assert receipt.result.attempt == 1
    assert receipt.result.native_exit_code == 1
    assert receipt.result.report_evidence.status.value == "complete"
    assert adapter.attempts_remaining == 1
    assert not adapter.reconciliation_required
    assert len(runner.invocations) == 1
    assert workflow.recover() == checkpoint


@pytest.mark.parametrize("profile", [SEQUENTIAL, PARALLEL, GAD], ids=["sequential", "parallel", "gad-sequential"])
def test_rerun_reuses_exact_profile_existing_gates_and_fresh_identity(session, profile):
    control, workflow, approvals, grants, adapter, runner, triage, subject, inspector = session(profile=profile)
    facts, proposal = _classification(adapter, subject)
    plan = control.prepare(subject, facts, proposal)
    assert plan.reason is RerunReason.CHECK_REPRODUCIBILITY
    assert plan.assessment.confidence is QualitativeConfidence.MODERATE
    assert workflow.recover() == triage
    assert len(runner.invocations) == 1
    execution = control.authorize_transition(plan, transition_approval_id=_transition_approval(approvals, triage))
    assert execution.revision == triage.revision + 1
    assert len(runner.invocations) == 1
    rerun = control.execute(plan, execution_authorization_id=_grant(grants, execution, proposal=profile))
    assert rerun.plan.original.result.native_exit_code == 1
    assert rerun.plan.original.result.report_evidence.outcome is ReportOutcome.FAILED
    assert rerun.rerun.result.native_exit_code == 0
    assert rerun.rerun.result.report_evidence.outcome is ReportOutcome.PASSED
    assert rerun.rerun.result.run_id != plan.original.result.run_id
    assert rerun.rerun.proposal == profile
    assert adapter.attempts_used == len(runner.invocations) == 2
    assert workflow.recover() == execution
    assert runner.invocations[0].argv[:-1] == runner.invocations[1].argv[:-1]
    assert len(inspector.calls) == (4 if profile == GAD else 0)
    with pytest.raises(TriageActionRejected):
        control.execute(plan)


def test_separate_approvals_and_partial_progression_are_explicit(session):
    control, workflow, approvals, grants, adapter, runner, triage, subject, _ = session()
    plan = control.prepare(subject)
    assert plan.reason is RerunReason.INVESTIGATE_EVIDENCE_GAP
    with pytest.raises(TriageActionRejected):
        control.execute(plan)
    with pytest.raises(WorkflowControlError) as error:
        control.authorize_transition(plan)
    assert error.value.kind is ControlErrorKind.APPROVAL_REQUIRED
    assert workflow.recover() == triage
    denied = _transition_approval(approvals, triage, approved=False)
    with pytest.raises(WorkflowControlError) as error:
        control.authorize_transition(plan, transition_approval_id=denied)
    assert error.value.kind is ControlErrorKind.APPROVAL_DENIED
    grant = _transition_approval(approvals, triage)
    execution = control.authorize_transition(plan, transition_approval_id=grant)
    with pytest.raises(PytestExecutionRejected) as error:
        control.execute(plan)
    assert error.value.kind is PytestRejectionKind.AUTHORIZATION_REQUIRED
    with pytest.raises(PytestExecutionRejected) as error:
        control.execute(plan, execution_authorization_id=grant)
    assert error.value.kind is PytestRejectionKind.AUTHORIZATION_NOT_FOUND
    assert workflow.recover() == execution
    assert len(runner.invocations) == adapter.attempts_used == 1
    assert control.execute(plan, execution_authorization_id=_grant(grants, execution)).rerun.result.attempt == 2


@pytest.mark.parametrize("kind", ["wrong-profile", "stale-revision", "denied", "other-workflow"])
def test_rerun_rejects_mismatched_execution_grant_without_launch(kind, session):
    control, workflow, approvals, grants, adapter, runner, triage, subject, _ = session()
    plan = control.prepare(subject)
    checkpoint = control.authorize_transition(plan, transition_approval_id=_transition_approval(approvals, triage))
    changes, expected = {
        "wrong-profile": ({"proposal": PARALLEL}, PytestRejectionKind.AUTHORIZATION_MISMATCH),
        "stale-revision": ({"source_revision": triage.revision}, PytestRejectionKind.AUTHORIZATION_STALE),
        "denied": ({"approved": False}, PytestRejectionKind.AUTHORIZATION_DENIED),
        "other-workflow": ({"workflow_id": uuid4()}, PytestRejectionKind.AUTHORIZATION_MISMATCH),
    }[kind]
    with pytest.raises(PytestExecutionRejected) as error:
        control.execute(plan, execution_authorization_id=_grant(grants, checkpoint, **changes))
    assert error.value.kind is expected
    assert workflow.recover() == checkpoint
    assert adapter.attempts_used == len(runner.invocations) == 1


def test_plan_cannot_be_substituted_or_executed_in_another_coordinator(session):
    control, workflow, approvals, grants, adapter, runner, triage, subject, _ = session()
    plan = control.prepare(subject)
    modified = plan.model_copy(update={"reason": RerunReason.CHECK_REPRODUCIBILITY})
    approval_id = _transition_approval(approvals, triage)
    with pytest.raises(TriageActionRejected):
        control.authorize_transition(modified, transition_approval_id=approval_id)
    checkpoint = control.authorize_transition(plan, transition_approval_id=approval_id)
    other = ControlledRerun(workflow, adapter)
    with pytest.raises(TriageActionRejected):
        other.execute(plan, execution_authorization_id=_grant(grants, checkpoint))
    with pytest.raises(TriageActionRejected):
        control.execute(modified, execution_authorization_id=_grant(grants, checkpoint))
    assert len(runner.invocations) == 1
    assert workflow.recover() == checkpoint


def test_stale_plan_rejected_after_independent_transition(session):
    control, workflow, approvals, grants, adapter, runner, triage, subject, _ = session()
    plan = control.prepare(subject)
    reference = _transition_approval(approvals, triage)
    execution = workflow.advance(
        TransitionProposal(workflow_id=triage.workflow_id, source_revision=triage.revision,
                           event=WorkflowEvent.REQUEST_REEXECUTION),
        approval_id=reference,
    )
    with pytest.raises(TriageActionRejected, match="stale"):
        control.authorize_transition(plan, transition_approval_id=reference)
    with pytest.raises(TriageActionRejected):
        control.execute(plan, execution_authorization_id=_grant(grants, execution))
    assert len(runner.invocations) == 1


@pytest.mark.parametrize(("category", "kind"), [
    ("specification_gap", "requirement_ambiguity_observed"),
    ("test_defect", "test_oracle_mismatch_observed"),
])
def test_specification_or_test_issue_requires_review_not_direct_rerun(session, category, kind):
    control, workflow, _, _, adapter, runner, triage, subject, _ = session()
    facts, proposal = _classification(adapter, subject, kind, category)
    with pytest.raises(TriageActionRejected):
        control.prepare(subject, facts, proposal)
    assert workflow.recover() == triage
    assert len(runner.invocations) == 1


def test_environment_hypothesis_has_bounded_rerun_reason(session):
    control, _, _, _, adapter, _, _, subject, _ = session()
    facts, proposal = _classification(adapter, subject, "environment_fault_observed", "environment_or_infrastructure_issue")
    assert control.prepare(subject, facts, proposal).reason is RerunReason.CHECK_ENVIRONMENT


@pytest.mark.parametrize("kind", ["cleanup", "attempt-limit", "workflow-limit", "not-triage", "inconsistent", "unavailable"])
def test_preconditions_reject_before_transition(kind, session):
    settings = {
        "cleanup": {"cleanup": False},
        "attempt-limit": {"max_attempts": 1},
        "workflow-limit": {"max_reexecutions": 0},
        "not-triage": {"enter_triage": False},
        "inconsistent": {"original_code": 0},
        "unavailable": {"publish": False},
    }[kind]
    control, workflow, _, _, adapter, runner, checkpoint, subject, _ = session(**settings)
    with pytest.raises((TriageActionRejected, CheckpointError)) as error:
        control.prepare(subject)
    if kind == "workflow-limit":
        assert error.value.kind is CheckpointErrorKind.REEXECUTION_LIMIT
    assert workflow.recover() == checkpoint
    assert len(runner.invocations) == adapter.attempts_used == 1


def test_fresh_adapter_cannot_reset_previous_attempt_or_reconciliation(session, tmp_path):
    _, workflow, _, grants, _, runner, triage, subject, _ = session(cleanup=False)
    new_adapter = PytestExecutionAdapter(
        workflow, authorizations=grants, runner=runner, limits=PytestExecutionLimits(max_attempts=4, timeout_seconds=30),
        python_executable=Path(sys.executable), repository_root=tmp_path,
    )
    with pytest.raises(TriageActionRejected, match="latest execution"):
        ControlledRerun(workflow, new_adapter).prepare(subject)
    assert workflow.recover() == triage
    assert len(runner.invocations) == 1


def test_coordinator_must_share_actual_controller(session, tmp_path):
    _, _, approvals, _, adapter, _, _, _, _ = session()
    other = WorkflowTransitionController(tmp_path / "other.json", limits=WorkflowLimits(max_rollbacks=1, max_reexecutions=1),
                                         approvals=approvals)
    with pytest.raises(TriageActionRejected, match="share"):
        ControlledRerun(other, adapter)


def test_adapter_checks_expected_revision_before_any_second_process(session):
    control, workflow, approvals, grants, adapter, runner, triage, subject, _ = session()
    plan = control.prepare(subject)
    checkpoint = control.authorize_transition(plan, transition_approval_id=_transition_approval(approvals, triage))
    approval_id = _grant(grants, checkpoint)
    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(SEQUENTIAL, authorization_id=approval_id,
                        expected_scope=ExecutionScope(workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision + 1))
    assert error.value.kind is PytestRejectionKind.EXECUTION_SCOPE_MISMATCH
    assert len(runner.invocations) == adapter.attempts_used == 1
    assert workflow.recover() == checkpoint


def test_previous_run_identity_collision_blocks_without_spending_attempt(session, monkeypatch):
    control, _, approvals, grants, adapter, runner, triage, subject, _ = session()
    plan = control.prepare(subject)
    checkpoint = control.authorize_transition(plan, transition_approval_id=_transition_approval(approvals, triage))
    monkeypatch.setattr(pytest_adapter, "new_identity", lambda: plan.original.result.run_id)
    with pytest.raises(PytestExecutionRejected) as error:
        control.execute(plan, execution_authorization_id=_grant(grants, checkpoint))
    assert error.value.kind is PytestRejectionKind.REPORT_RUN_COLLISION
    assert adapter.last_execution == plan.original
    assert len(runner.invocations) == adapter.attempts_used == 1


def test_defect_draft_contains_only_observed_evidence_and_explicit_missing_details(session):
    _, workflow, _, _, adapter, runner, triage, subject, _ = session()
    receipt = adapter.last_execution
    facts, proposal = _classification(adapter, subject)
    draft = draft_suspected_defect(receipt, subject, facts, proposal)
    assert draft.status == "suspected_unpublished"
    assert draft.assessment.proposal == proposal
    assert draft.observation.test_id == subject.test_id
    assert draft.case.digest == draft.assessment.case_digest
    assert draft.case.execution == draft.observation
    assert draft.observation.outcome is ReportOutcome.FAILED
    assert draft.observation.failed_phases[0].phase is Phase.CALL
    assert draft.assessment.native_exit_code == 1
    assert draft.scope == receipt.scope
    assert draft.profile == receipt.proposal
    assert set(draft.missing_details) == {"reproduction_steps", "expected_product_behavior",
                                          "actual_product_behavior_detail", "build_and_environment", "severity"}
    assert "issue_url" not in draft.model_dump()
    assert "confirmed" not in draft.model_dump()
    assert workflow.recover() == triage
    assert len(runner.invocations) == 1


@pytest.mark.parametrize(("category", "kind"), [
    ("specification_gap", "requirement_ambiguity_observed"),
    ("test_defect", "test_oracle_mismatch_observed"),
    ("environment_or_infrastructure_issue", "environment_fault_observed"),
])
def test_other_hypotheses_cannot_be_drafted_as_product_defect(session, category, kind):
    _, _, _, _, adapter, _, _, subject, _ = session()
    facts, proposal = _classification(adapter, subject, kind, category)
    with pytest.raises(TriageActionRejected):
        draft_suspected_defect(adapter.last_execution, subject, facts, proposal)


def test_insufficient_evidence_cannot_be_drafted_as_product_defect(session):
    _, _, _, _, adapter, _, _, subject, _ = session()
    receipt = adapter.last_execution
    case = prepare_triage_case(receipt.result, subject)
    with pytest.raises(TriageActionRejected):
        draft_suspected_defect(receipt, subject, (), _parse(case))


def test_draft_on_original_failure_remains_unchanged_even_after_passing_rerun(session):
    control, _, approvals, grants, adapter, _, triage, subject, _ = session()
    facts, proposal = _classification(adapter, subject)
    plan = control.prepare(subject, facts, proposal)
    before = draft_suspected_defect(plan.original, subject, facts, proposal)
    checkpoint = control.authorize_transition(plan, transition_approval_id=_transition_approval(approvals, triage))
    outcome = control.execute(plan, execution_authorization_id=_grant(grants, checkpoint))
    assert outcome.rerun.result.report_evidence.outcome is ReportOutcome.PASSED
    assert draft_suspected_defect(outcome.plan.original, subject, facts, proposal) == before
    with pytest.raises(ValueError):
        draft_suspected_defect(outcome.rerun, subject, facts, proposal)


def test_draft_does_not_claim_confirmation_severity_or_publication(session):
    _, _, _, _, adapter, _, _, subject, _ = session()
    facts, proposal = _classification(adapter, subject)
    draft = draft_suspected_defect(adapter.last_execution, subject, facts, proposal)
    for extra in ({"status": "confirmed"}, {"severity": "critical"}, {"issue_url": "https://example.com/issue"}):
        with pytest.raises(ValidationError):
            DefectDraft.model_validate(dict(draft) | extra)


def test_rerun_outcome_contract_rejects_original_receipt_reuse(session):
    control, _, _, _, _, _, _, subject, _ = session()
    plan = control.prepare(subject)
    with pytest.raises(ValidationError):
        RerunOutcome(plan=plan, rerun=plan.original)


def test_scope_and_receipt_strict_contracts_reject_privileged_fields(session):
    _, _, _, _, adapter, _, _, _, _ = session()
    receipt = adapter.last_execution
    with pytest.raises(ValidationError):
        ExecutionReceipt.model_validate(dict(receipt) | {"approved": True})
    with pytest.raises(ValidationError):
        ExecutionScope.model_validate(dict(receipt.scope) | {"source_revision": True})


def test_draft_rejects_changed_observations_even_with_same_test_identity(session):
    _, _, _, _, adapter, _, _, subject, _ = session()
    facts, proposal = _classification(adapter, subject)
    draft = draft_suspected_defect(adapter.last_execution, subject, facts, proposal)
    altered_execution = draft.observation.model_copy(update={"worker_id": uuid4()})
    altered_case = draft.case.model_copy(update={"execution": altered_execution})
    assert altered_case.digest != draft.assessment.case_digest
    with pytest.raises(ValidationError):
        DefectDraft.model_validate(dict(draft) | {"case": altered_case})


def test_previous_execution_grant_cannot_authorize_rerun(session):
    control, workflow, approvals, grants, adapter, runner, triage, subject, _ = session()
    original_grant = next(iter(grants.records))
    plan = control.prepare(subject)
    execution = control.authorize_transition(plan, transition_approval_id=_transition_approval(approvals, triage))
    with pytest.raises(PytestExecutionRejected) as error:
        control.execute(plan, execution_authorization_id=original_grant)
    assert error.value.kind is PytestRejectionKind.AUTHORIZATION_REUSED
    assert len(runner.invocations) == adapter.attempts_used == 1
    assert workflow.recover() == execution


def test_gad_unsafe_reinspection_blocks_rerun_before_process(session):
    control, workflow, approvals, grants, adapter, runner, triage, subject, inspector = session(profile=GAD)
    plan = control.prepare(subject)
    execution = control.authorize_transition(plan, transition_approval_id=_transition_approval(approvals, triage))
    inspector.snapshots = [CLEAN.model_copy(update={"has_recovery_records": True})]
    with pytest.raises(PytestExecutionRejected) as error:
        control.execute(plan, execution_authorization_id=_grant(grants, execution, proposal=GAD))
    assert error.value.kind is PytestRejectionKind.GAD_RESOURCES_UNRESOLVED
    assert adapter.reconciliation_required
    assert len(runner.invocations) == adapter.attempts_used == 1
    assert workflow.recover() == execution
    with pytest.raises(TriageActionRejected, match="reconciliation"):
        control.execute(plan, execution_authorization_id=_grant(grants, execution, proposal=GAD))


def test_inconsistent_rerun_preserves_both_actual_outcomes_and_does_not_close_finding(session):
    control, workflow, approvals, grants, _, _, triage, subject, _ = session(rerun_code=1)
    plan = control.prepare(subject)
    checkpoint = control.authorize_transition(plan, transition_approval_id=_transition_approval(approvals, triage))
    outcome = control.execute(plan, execution_authorization_id=_grant(grants, checkpoint))
    assert outcome.plan.original.result.report_evidence.outcome is ReportOutcome.FAILED
    assert outcome.rerun.result.native_exit_code == 1
    assert outcome.rerun.result.report_evidence.outcome is ReportOutcome.PASSED
    assert outcome.rerun.result.report_evidence.status.value == "inconsistent"
    assert workflow.recover().state.phase is WorkflowPhase.EXECUTION
