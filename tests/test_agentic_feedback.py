"""Exercise authorized feedback, clarification and revised execution lineage."""

from uuid import uuid4

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.budget import BudgetUnavailableError
from exercises.agentic_qa.controller import (
    ApprovalBinding, ControlErrorKind, TrustedApproval, WorkflowControlError,
)
from exercises.agentic_qa.feedback import ClarificationRecord, FeedbackRecord, FeedbackRequest
from exercises.agentic_qa.orchestration import (
    HistoricalExecution, OrchestrationError, OrchestrationErrorKind,
)
from exercises.agentic_qa.persistence import CheckpointError, CheckpointErrorKind
from exercises.agentic_qa.pytest_adapter import PytestExecutionRejected, PytestRejectionKind
from exercises.agentic_qa.requirements import AmbiguityFinding, AnalysisBindingError
from exercises.agentic_qa.workflow import WorkflowEvent, WorkflowPhase, WorkflowState
from exercises.diagnostics.reporting import ReportOutcome
from test_agentic_orchestration import ANALYSIS, CONSTRAINT, REQ, RISKS, SELECTION, Boundary
from test_agentic_pytest_adapter import SEQUENTIAL, _grant
from test_agentic_traceability import SCOPE, _proposal, _scope


SPEC = WorkflowEvent.SPECIFICATION_GAP_FOUND
RISK = WorkflowEvent.RISK_GAP_FOUND
DESIGN = WorkflowEvent.TEST_DESIGN_ISSUE_FOUND
FINDING = AmbiguityFinding(
    category="missing_constraints", excerpt=REQ.text, question="What is the client input type?",
)
AMBIGUOUS = ANALYSIS.model_copy(update={"findings": (FINDING,)})
REVISED = REQ.model_copy(update={"revision": REQ.revision + 1, "text": REQ.text + " Clients send JSON."})
REVISED_ANALYSIS = ANALYSIS.model_copy(update={"revision": REVISED.revision})
REVISED_SCOPE = _scope(REQ.requirement_id, REVISED.revision)
REVISED_RISKS = REVISED_SCOPE.context.risks
REVISED_SELECTION = _proposal(REVISED_SCOPE)
REVISED_CONSTRAINT = REVISED_SCOPE.context.data_candidates[0].constraint


def _request(boundary, event, *, run_id=None, binding=None, reason="Trusted review identified a gap."):
    return FeedbackRequest(
        feedback_id=uuid4(), binding=binding or boundary.session.feedback_binding(),
        event=event, reason=reason, run_id=run_id,
    )


def _approve(boundary, request, **changes):
    checkpoint = boundary.workflow.recover()
    target = {SPEC: WorkflowPhase.REQUIREMENTS, RISK: WorkflowPhase.RISK_PLANNING,
              DESIGN: WorkflowPhase.TEST_DESIGN}[request.event]
    reference = uuid4()
    binding = ApprovalBinding(
        workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
        event=request.event, target=WorkflowState(phase=target), evidence=None,
    )
    boundary.approvals.records[reference] = TrustedApproval(
        approval_id=reference, binding=binding, approved=True,
    ).model_copy(update=changes)
    return reference


def _clarify(boundary, *, questions=(), feedback_id=None, revised=REVISED, **changes):
    return ClarificationRecord.model_validate({
        "clarification_id": uuid4(), "binding": boundary.session.feedback_binding(),
        "questions": questions, "answer": "The reviewed clients send JSON input.",
        "revised_requirement": revised, "feedback_id": feedback_id,
    } | changes)


def _triage(boundary):
    plan, review, checkpoint = boundary.to_execution()
    boundary.runner.case = "failed"
    trace = boundary.session.execute(SEQUENTIAL, authorization_id=_grant(boundary.authorizations, checkpoint))
    boundary.session.enter_triage()
    return plan, review, trace


def _select_revised(boundary):
    boundary.session.prepare_design(
        constraints=(REVISED_CONSTRAINT,), catalog=REVISED_SCOPE.context.catalog,
        risk_assessment_complete=True, required_test_data_ready=True,
    )
    return boundary.session.select_scenarios(
        required_scenario_ids=REVISED_SCOPE.required_scenario_ids,
        required_risk_ids=REVISED_SCOPE.required_risk_ids,
        required_data_candidate_ids=REVISED_SCOPE.required_data_candidate_ids,
    )


def test_clarification_records_exact_source_and_requires_new_analysis(tmp_path):
    b = Boundary(tmp_path, script=(AMBIGUOUS, REVISED_ANALYSIS), max_clarifications=1)
    assert b.session.analyze() == AMBIGUOUS
    record = _clarify(b, questions=(FINDING,))
    assert b.session.apply_clarification(record) == REVISED
    assert b.session.clarification_records == (record,)
    assert b.workflow.recover().revision == 0
    with pytest.raises(OrchestrationError) as error:
        b.session.confirm_requirements(requirements_reviewed=True)
    assert error.value.kind is OrchestrationErrorKind.MISSING_ARTIFACT
    assert b.session.analyze() == REVISED_ANALYSIS
    assert b.session.confirm_requirements(requirements_reviewed=True).state.phase is WorkflowPhase.RISK_PLANNING
    assert b.budget.attempts_used == 2


@pytest.mark.parametrize("binding_change", [
    {"requirement_digest": "0" * 64}, {"requirement_revision": 1},
    {"source_revision": 1}, {"workflow_id": uuid4()},
])
def test_unbound_clarification_cannot_change_specification(tmp_path, binding_change):
    b = Boundary(tmp_path, script=(AMBIGUOUS,), max_clarifications=1)
    b.session.analyze()
    binding = b.session.feedback_binding().model_copy(update=binding_change)
    if "requirement_revision" in binding_change:
        revised = REVISED.model_copy(update={"revision": 2})
    else:
        revised = REVISED
    record = _clarify(b, questions=(FINDING,), binding=binding, revised=revised)
    with pytest.raises(OrchestrationError) as error:
        b.session.apply_clarification(record)
    assert error.value.kind is OrchestrationErrorKind.CLARIFICATION_MISMATCH
    assert b.session.requirement == REQ
    assert b.session.clarification_records == ()


@pytest.mark.parametrize("change", ["different_id", "skipped_revision", "unchanged_text"])
def test_clarification_requires_same_requirement_next_revision_and_changed_source(tmp_path, change):
    b = Boundary(tmp_path, script=(AMBIGUOUS,), max_clarifications=1)
    b.session.analyze()
    revised = REVISED.model_copy(update={
        "different_id": {"requirement_id": "OTHER"},
        "skipped_revision": {"revision": REVISED.revision + 1},
        "unchanged_text": {"text": REQ.text},
    }[change])
    with pytest.raises((ValidationError, OrchestrationError)):
        b.session.apply_clarification(_clarify(b, questions=(FINDING,), revised=revised))
    assert b.session.requirement == REQ


def test_fabricated_question_cannot_resolve_actual_finding(tmp_path):
    b = Boundary(tmp_path, script=(AMBIGUOUS,), max_clarifications=1)
    b.session.analyze()
    record = _clarify(b, questions=(FINDING.model_copy(update={"question": "Other question?"}),))
    with pytest.raises(OrchestrationError):
        b.session.apply_clarification(record)
    assert b.session.clarification_records == ()


def test_clarification_limit_not_bypassed_by_new_record(tmp_path):
    new_finding = FINDING.model_copy(update={"question": "What charset?"})
    still_ambiguous = REVISED_ANALYSIS.model_copy(update={"findings": (new_finding,)})
    b = Boundary(tmp_path, script=(AMBIGUOUS, still_ambiguous), max_clarifications=1)
    b.session.analyze()
    b.session.apply_clarification(_clarify(b, questions=(FINDING,)))
    b.session.analyze()
    next_revision = REVISED.model_copy(update={
        "revision": REVISED.revision + 1, "text": REVISED.text + " UTF-8.",
    })
    with pytest.raises(OrchestrationError) as error:
        b.session.apply_clarification(_clarify(b, questions=(new_finding,), revised=next_revision))
    assert error.value.kind is OrchestrationErrorKind.CLARIFICATION_LIMIT
    assert b.session.requirement == REVISED


def test_replaying_clarification_record_rejected_even_at_same_workflow_revision(tmp_path):
    b = Boundary(tmp_path, script=(AMBIGUOUS,), max_clarifications=2)
    b.session.analyze()
    record = _clarify(b, questions=(FINDING,))
    b.session.apply_clarification(record)
    with pytest.raises(OrchestrationError):
        b.session.apply_clarification(record)
    assert len(b.session.clarification_records) == 1


def test_revised_analysis_must_bind_new_requirement_revision(tmp_path):
    b = Boundary(tmp_path, script=(AMBIGUOUS, ANALYSIS), max_clarifications=1)
    b.session.analyze()
    b.session.apply_clarification(_clarify(b, questions=(FINDING,)))
    with pytest.raises(AnalysisBindingError):
        b.session.analyze()
    assert b.workflow.recover().revision == 0


@pytest.mark.parametrize("phase", [WorkflowPhase.RISK_PLANNING, WorkflowPhase.TEST_DESIGN])
def test_specification_feedback_requires_clarification_before_g1(tmp_path, phase):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, ANALYSIS, REVISED_ANALYSIS),
                 max_attempts=4, max_rollbacks=1, max_clarifications=1)
    b.to_risks()
    if phase is WorkflowPhase.TEST_DESIGN:
        b.prepare()
    request = _request(b, SPEC)
    approval = _approve(b, request)
    record = b.session.apply_feedback(request, approval_id=approval)
    assert record.target_phase is WorkflowPhase.REQUIREMENTS
    assert b.session.feedback_records == (record,)
    assert b.workflow.recover().history[-1].approval_id == approval
    b.session.analyze()
    with pytest.raises(WorkflowControlError) as error:
        b.session.confirm_requirements(requirements_reviewed=True)
    assert error.value.kind is ControlErrorKind.GATE_BLOCKED
    b.session.apply_clarification(_clarify(b, feedback_id=request.feedback_id))
    b.session.analyze()
    b.session.confirm_requirements(requirements_reviewed=True)
    assert b.session.requirement == REVISED
    assert b.budget.attempts_used == 4


@pytest.mark.parametrize("change", ["stale", "workflow", "digest"])
def test_feedback_scope_mismatch_rejected_before_approval_or_rollback(tmp_path, change):
    b = Boundary(tmp_path, max_rollbacks=1)
    b.to_risks()
    binding = b.session.feedback_binding().model_copy(update={
        "stale": {"source_revision": 0}, "workflow": {"workflow_id": uuid4()},
        "digest": {"requirement_digest": "0" * 64},
    }[change])
    request = _request(b, SPEC, binding=binding)
    before = b.workflow.recover()
    with pytest.raises(OrchestrationError) as error:
        b.session.apply_feedback(request, approval_id=_approve(b, request))
    assert error.value.kind is OrchestrationErrorKind.FEEDBACK_SCOPE_MISMATCH
    assert b.workflow.recover() == before
    assert b.session.feedback_records == ()


@pytest.mark.parametrize("mode", ["missing", "denied", "stale", "wrong_event"])
def test_feedback_preserves_controller_authorization(tmp_path, mode):
    b = Boundary(tmp_path, max_rollbacks=1)
    b.to_risks()
    request = _request(b, SPEC)
    reference = _approve(b, request)
    approval = b.approvals.records[reference]
    if mode == "missing":
        del b.approvals.records[reference]
    elif mode == "denied":
        b.approvals.records[reference] = approval.model_copy(update={"approved": False})
    else:
        changes = {"source_revision": 0} if mode == "stale" else {"event": RISK}
        b.approvals.records[reference] = approval.model_copy(update={
            "binding": approval.binding.model_copy(update=changes),
        })
    before = b.workflow.recover()
    with pytest.raises(WorkflowControlError):
        b.session.apply_feedback(request, approval_id=reference)
    assert b.workflow.recover() == before
    assert b.session.feedback_records == ()
    # Rejection did not invalidate the existing risk assessment.
    b.prepare()


def test_rollback_allowance_preserved(tmp_path):
    b = Boundary(tmp_path, max_rollbacks=0)
    b.to_risks()
    request = _request(b, SPEC)
    with pytest.raises(CheckpointError) as error:
        b.session.apply_feedback(request, approval_id=_approve(b, request))
    assert error.value.kind is CheckpointErrorKind.ROLLBACK_LIMIT
    assert b.session.feedback_records == ()
    assert b.workflow.recover().revision == 1


def test_risk_feedback_invalidates_risk_and_design_but_not_requirements(tmp_path):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION, RISKS, SELECTION),
                 max_attempts=5, max_rollbacks=1)
    old_plan = b.to_plan()
    old_review = b.grant_review(old_plan)
    request = _request(b, RISK)
    b.session.apply_feedback(request, approval_id=_approve(b, request))
    with pytest.raises(OrchestrationError) as error:
        b.prepare()
    assert error.value.kind is OrchestrationErrorKind.MISSING_ARTIFACT
    assert b.session.assess_risks() == RISKS
    b.prepare()
    new_plan = b.select()
    assert old_plan.digest == new_plan.digest  # Same plan bytes do not make an old review current.
    with pytest.raises(WorkflowControlError) as error:
        b.session.enter_execution(review_id=old_review, approval_id=b.grant_transition())
    assert error.value.kind is ControlErrorKind.GATE_BLOCKED
    checkpoint = b.session.enter_execution(
        review_id=b.grant_review(new_plan), approval_id=b.grant_transition(),
    )
    assert checkpoint.state.phase is WorkflowPhase.EXECUTION
    assert b.provider.invocation_count == 5


def test_feedback_does_not_reset_model_budget(tmp_path):
    b = Boundary(tmp_path, max_attempts=3, max_rollbacks=1)
    b.to_plan()
    request = _request(b, RISK)
    b.session.apply_feedback(request, approval_id=_approve(b, request))
    with pytest.raises(BudgetUnavailableError):
        b.session.assess_risks()
    assert b.provider.invocation_count == 3
    assert b.workflow.recover().state.phase is WorkflowPhase.RISK_PLANNING


def test_triage_design_feedback_preserves_old_failure_and_uses_new_approval(tmp_path):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION, SELECTION),
                 max_attempts=4, max_rollbacks=1, max_reexecutions=1)
    old_plan, old_review, first = _triage(b)
    old_auth = _grant(b.authorizations, b.workflow.recover(), source_revision=first.execution.scope.source_revision)
    request = _request(b, DESIGN, run_id=first.execution.result.run_id)
    record = b.session.apply_feedback(request, approval_id=_approve(b, request))
    assert record.target_phase is WorkflowPhase.TEST_DESIGN
    assert b.session.execution_history[0].receipt == first
    new_plan = b.select()
    assert new_plan.digest == old_plan.digest
    with pytest.raises(WorkflowControlError):
        b.session.enter_execution(review_id=old_review, approval_id=b.grant_transition())
    checkpoint = b.session.enter_execution(
        review_id=b.grant_review(new_plan), approval_id=b.grant_transition(),
    )
    with pytest.raises(PytestExecutionRejected) as error:
        b.session.execute(SEQUENTIAL, authorization_id=old_auth)
    assert error.value.kind is PytestRejectionKind.AUTHORIZATION_STALE
    b.runner.case = "passed"
    second = b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    assert second.execution.result.run_id != first.execution.result.run_id
    assert second.execution.result.attempt == 2
    assert b.session.enter_triage().state.phase is WorkflowPhase.TRIAGE
    first_history, second_history = b.session.execution_history
    assert first_history.receipt.execution.result.report_evidence.outcome is ReportOutcome.FAILED
    assert second_history.receipt.execution.result.report_evidence.outcome is ReportOutcome.PASSED
    assert first_history.plan == old_plan
    assert second_history.plan == new_plan
    assert REQ.text not in str(first_history.safe_projection())
    assert len(b.runner.calls) == 2


def test_triage_specification_feedback_creates_new_requirement_and_plan_lineage(tmp_path):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION, REVISED_ANALYSIS,
                                   REVISED_RISKS, REVISED_SELECTION),
                 max_attempts=6, max_rollbacks=1, max_reexecutions=1, max_clarifications=1)
    old_plan, _, first = _triage(b)
    request = _request(b, SPEC, run_id=first.execution.result.run_id)
    b.session.apply_feedback(request, approval_id=_approve(b, request))
    b.session.apply_clarification(_clarify(b, feedback_id=request.feedback_id))
    assert b.session.analyze() == REVISED_ANALYSIS
    b.session.confirm_requirements(requirements_reviewed=True)
    assert b.session.assess_risks() == REVISED_RISKS
    with pytest.raises(AnalysisBindingError):
        b.prepare()
    plan = _select_revised(b)
    assert plan.digest != old_plan.digest
    checkpoint = b.session.enter_execution(
        review_id=b.grant_review(plan), approval_id=b.grant_transition(),
    )
    b.runner.case = "passed"
    second = b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    old_entry, new_entry = b.session.execution_history
    assert old_entry.plan.links[0].revision == REQ.revision
    assert new_entry.plan.links[0].revision == REVISED.revision
    assert old_entry.receipt == first and new_entry.receipt == second
    assert old_entry.plan.scopes[0].context.requirement == REQ
    assert new_entry.plan.scopes[0].context.requirement == REVISED


def test_triage_feedback_requires_exact_current_execution_identity(tmp_path):
    b = Boundary(tmp_path, max_rollbacks=1)
    _, _, trace = _triage(b)
    request = _request(b, DESIGN, run_id=uuid4())
    assert request.run_id != trace.execution.result.run_id
    with pytest.raises(OrchestrationError) as error:
        b.session.apply_feedback(request, approval_id=_approve(b, request))
    assert error.value.kind is OrchestrationErrorKind.FEEDBACK_SCOPE_MISMATCH
    assert b.workflow.recover().state.phase is WorkflowPhase.TRIAGE


def test_rollback_does_not_reset_execution_attempt_budget(tmp_path):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION, SELECTION),
                 max_attempts=4, max_rollbacks=1, max_reexecutions=1, execution_attempts=1)
    _, _, trace = _triage(b)
    request = _request(b, DESIGN, run_id=trace.execution.result.run_id)
    b.session.apply_feedback(request, approval_id=_approve(b, request))
    plan = b.select()
    checkpoint = b.session.enter_execution(review_id=b.grant_review(plan), approval_id=b.grant_transition())
    with pytest.raises(PytestExecutionRejected) as error:
        b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    assert error.value.kind is PytestRejectionKind.ATTEMPT_LIMIT
    assert len(b.runner.calls) == len(b.session.execution_history) == 1


def test_feedback_record_rejects_unrelated_target(tmp_path):
    b = Boundary(tmp_path, max_rollbacks=1)
    b.to_risks()
    request = _request(b, SPEC)
    with pytest.raises(ValidationError):
        FeedbackRecord(
            request=request, approval_id=uuid4(), target_revision=2, target_phase=WorkflowPhase.TEST_DESIGN,
        )


def test_feedback_request_cannot_request_execution_or_rerun(tmp_path):
    b = Boundary(tmp_path)
    _triage(b)
    with pytest.raises(ValidationError):
        _request(b, WorkflowEvent.REQUEST_REEXECUTION, run_id=uuid4())


def test_historical_plan_digest_mismatch_is_not_valid_lineage(tmp_path):
    b = Boundary(tmp_path)
    plan, _, trace = _triage(b)
    with pytest.raises(ValidationError):
        HistoricalExecution(plan=plan.model_copy(update={"links": ()}), receipt=trace)


def test_replanned_execution_consumes_existing_workflow_retry_allowance(tmp_path):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION, SELECTION),
                 max_attempts=4, max_rollbacks=1, max_reexecutions=0)
    _, _, trace = _triage(b)
    request = _request(b, DESIGN, run_id=trace.execution.result.run_id)
    b.session.apply_feedback(request, approval_id=_approve(b, request))
    plan = b.select()
    with pytest.raises(CheckpointError) as error:
        b.session.enter_execution(review_id=b.grant_review(plan), approval_id=b.grant_transition())
    assert error.value.kind is CheckpointErrorKind.REEXECUTION_LIMIT
    assert b.workflow.recover().state.phase is WorkflowPhase.TEST_DESIGN
    assert len(b.runner.calls) == 1


def test_feedback_id_cannot_be_rebound_to_new_revision(tmp_path):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, RISKS),
                 max_rollbacks=2)
    b.to_risks()
    b.prepare()
    request = _request(b, RISK)
    b.session.apply_feedback(request, approval_id=_approve(b, request))
    b.session.assess_risks()
    b.prepare()
    rebound = request.model_copy(update={"binding": b.session.feedback_binding()})
    with pytest.raises(OrchestrationError) as error:
        b.session.apply_feedback(rebound, approval_id=_approve(b, rebound))
    assert error.value.kind is OrchestrationErrorKind.FEEDBACK_REUSED
    assert len(b.session.feedback_records) == 1


def test_specification_feedback_cannot_be_resolved_by_unrelated_clarification(tmp_path):
    b = Boundary(tmp_path, max_rollbacks=1, max_clarifications=1)
    b.to_risks()
    request = _request(b, SPEC)
    b.session.apply_feedback(request, approval_id=_approve(b, request))
    with pytest.raises(OrchestrationError):
        b.session.apply_clarification(_clarify(b, feedback_id=uuid4()))
    assert b.session.requirement == REQ
    assert not b.session.clarification_records


def test_triage_risk_feedback_rebuilds_downstream_plan(tmp_path):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION, RISKS, SELECTION),
                 max_attempts=5, max_rollbacks=1, max_reexecutions=1)
    _, _, trace = _triage(b)
    request = _request(b, RISK, run_id=trace.execution.result.run_id)
    b.session.apply_feedback(request, approval_id=_approve(b, request))
    b.session.assess_risks()
    b.prepare()
    plan = b.select()
    checkpoint = b.session.enter_execution(review_id=b.grant_review(plan), approval_id=b.grant_transition())
    second = b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    assert second.execution.result.attempt == 2
    assert len(b.session.execution_history) == 2


def test_private_feedback_record_not_forwarded_to_model(tmp_path, monkeypatch):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, REVISED_ANALYSIS),
                 max_rollbacks=1, max_clarifications=1)
    b.to_risks()
    request = _request(b, SPEC, reason="private internal review details")
    b.session.apply_feedback(request, approval_id=_approve(b, request))
    record = _clarify(b, feedback_id=request.feedback_id, answer="private human answer notes")
    b.session.apply_clarification(record)
    complete = b.provider.complete
    calls = []

    def capture(request, *, timeout_seconds):
        calls.append(request.input_text)
        return complete(request, timeout_seconds=timeout_seconds)

    monkeypatch.setattr(b.provider, "complete", capture)
    b.session.analyze()
    assert calls == [REVISED.model_dump_json()]
    assert record.answer not in calls[0]
    assert request.reason not in calls[0]


def test_reviewed_catalog_can_be_corrected_on_design_return(tmp_path):
    old_scenario = SCOPE.context.catalog[0]
    corrected = old_scenario.model_copy(update={
        "scenario_id": "CORRECTED-SCENARIO", "description": "Reviewed corrected boundary test.",
    })
    new_selection = SELECTION.model_copy(update={
        "selected": (SELECTION.selected[0].model_copy(update={"scenario_id": corrected.scenario_id}),),
    })
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION, new_selection),
                 max_attempts=4, max_rollbacks=1, max_reexecutions=1)
    old_plan, review, trace = _triage(b)
    request = _request(b, DESIGN, run_id=trace.execution.result.run_id)
    b.session.apply_feedback(request, approval_id=_approve(b, request))
    new_plan = b.select(catalog=(corrected,), required_scenario_ids=(corrected.scenario_id,))
    assert new_plan.digest != old_plan.digest
    assert new_plan.links[0].scenario_id == corrected.scenario_id
    assert b.session.execution_history[0].plan.links[0].scenario_id == old_scenario.scenario_id
    with pytest.raises(WorkflowControlError):
        b.session.enter_execution(review_id=review, approval_id=b.grant_transition())
    checkpoint = b.session.enter_execution(
        review_id=b.grant_review(new_plan), approval_id=b.grant_transition(),
    )
    assert checkpoint.state.phase is WorkflowPhase.EXECUTION


def test_clarification_approval_does_not_bypass_g1_human_review(tmp_path):
    b = Boundary(tmp_path, script=(AMBIGUOUS, REVISED_ANALYSIS), max_clarifications=1)
    b.session.analyze()
    b.session.apply_clarification(_clarify(b, questions=(FINDING,)))
    b.session.analyze()
    with pytest.raises(WorkflowControlError) as error:
        b.session.confirm_requirements(requirements_reviewed=False)
    assert error.value.kind is ControlErrorKind.GATE_BLOCKED
    assert b.workflow.recover().revision == 0
