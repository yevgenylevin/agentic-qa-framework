"""Qualify safe, deterministic QA closure without granting release authority."""

import json
from uuid import uuid4

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.closure import (
    ClosureRequest, DispositionInput, DispositionStatus, GapKind, OpenFinding,
    ReleaseReason, ReleaseRecommendation, SecurityStatus, StrictSecurityEvidence,
    TrustedClosureReview, build_closure_report,
)
from exercises.agentic_qa.controller import (
    ApprovalBinding, ControlErrorKind, TrustedApproval, WorkflowControlError,
)
from exercises.agentic_qa.failure_classification import (
    CorroboratingFact, FailureClassificationProposal, TriageSubject, prepare_triage_case,
)
from exercises.agentic_qa.orchestration import OrchestrationError, OrchestrationErrorKind
from exercises.agentic_qa.triage_assessment import EvidenceSufficiency
from exercises.agentic_qa.workflow import WorkflowEvent, WorkflowPhase, WorkflowState, WorkflowStatus
from exercises.diagnostics.reporting import ReportOutcome
from test_agentic_feedback import (
    DESIGN, SPEC, REVISED, REVISED_ANALYSIS, REVISED_RISKS, REVISED_SELECTION,
    _approve, _clarify, _request, _select_revised, _triage,
)
from test_agentic_orchestration import ANALYSIS, REQ, RISKS, SELECTION, Boundary
from test_agentic_pytest_adapter import SEQUENTIAL, _grant


def _security_ok():
    # Hypothetical independently supplied acceptance facts, not project clearance.
    return StrictSecurityEvidence(evidence_id=uuid4(), exit_code=0, high_findings=0, critical_findings=0)


def _security_blocked():
    return StrictSecurityEvidence(evidence_id=uuid4(), exit_code=42, high_findings=14)


def _pass_to_triage(boundary):
    _, _, checkpoint = boundary.to_execution()
    boundary.runner.case = "passed"
    trace = boundary.session.execute(SEQUENTIAL, authorization_id=_grant(boundary.authorizations, checkpoint))
    boundary.session.enter_triage()
    return trace


def _input(boundary, **changes):
    return ClosureRequest.model_validate({
        "binding": boundary.session.closure_binding(),
        "dispositions": (),
        "open_findings": (),
        "security": _security_ok(),
        "findings_reviewed": True,
        "evidence_gaps_reviewed": True,
    } | changes)


def _disposition(trace, status=DispositionStatus.OPEN_BLOCKING, *, supported=True):
    result = trace.execution.result
    (observation,) = result.report_evidence.diagnostics.executions
    subject = TriageSubject(run_id=result.run_id, test_id=observation.test_id)
    facts, proposal = (), None
    if supported:
        fact = CorroboratingFact(fact_id=uuid4(), subject=subject, kind="test_oracle_mismatch_observed")
        facts = (fact,)
        case = prepare_triage_case(result, subject, facts)
        proposal = FailureClassificationProposal(
            case_digest=case.digest, category="test_defect", supporting_fact_ids=(fact.fact_id.hex,),
        )
    return DispositionInput(
        disposition_id=uuid4(), review_id=uuid4(), subject=subject, status=status,
        resolution_reference=uuid4() if status is DispositionStatus.REVIEWED_RESOLVED else None,
        corroboration=facts, proposal=proposal,
    )


def _review(boundary, **changes):
    binding = boundary.session.closure_review_binding()
    reference = uuid4()
    boundary.closure_reviews.records[reference] = TrustedClosureReview(
        review_id=reference, binding=binding, approved=True,
    ).model_copy(update=changes)
    return reference


def _finalize_approval(boundary, **changes):
    checkpoint = boundary.workflow.recover()
    reference = uuid4()
    boundary.approvals.records[reference] = TrustedApproval(
        approval_id=reference, approved=True,
        binding=ApprovalBinding(
            workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
            event=WorkflowEvent.FINALIZE_CLOSURE,
            target=WorkflowState(phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.FINALIZED),
            evidence=None,
        ),
    ).model_copy(update=changes)
    return reference


@pytest.fixture
def passing(tmp_path):
    b = Boundary(tmp_path)
    _pass_to_triage(b)
    return b


def test_known_strict_security_blocker_yields_no_go_even_with_passing_tests(passing):
    b = passing
    report = b.session.prepare_closure(_input(
        b, security=_security_blocked(), open_findings=(
            OpenFinding(finding_id="SEC-IMG-001", release_blocking=True),
            OpenFinding(finding_id="ARCH-008", release_blocking=False),
        ),
    ))
    assert report.recommendation is ReleaseRecommendation.NO_GO
    assert ReleaseReason.SECURITY_BLOCKED in report.reasons
    assert ReleaseReason.OPEN_BLOCKING_FINDING in report.reasons
    assert report.source.runs[-1].execution.result.report_evidence.outcome is ReportOutcome.PASSED
    assert report.request.security.exit_code == 42
    assert report.request.security.high_findings == 14
    assert b.workflow.recover().state.phase is WorkflowPhase.TRIAGE
    checkpoint = b.session.enter_closure(report)
    assert checkpoint.state.phase is WorkflowPhase.CLOSURE
    finalized = b.session.finalize_closure(review_id=_review(b), approval_id=_finalize_approval(b))
    assert finalized.state.status is WorkflowStatus.FINALIZED
    assert b.session.closure_report == report
    assert report.recommendation is ReleaseRecommendation.NO_GO
    assert b.session.closure_review.binding.report_digest == report.digest
    assert len(b.runner.calls) == 1


def test_passing_profile_with_synthetic_security_acceptance_is_at_most_conditional(passing):
    report = passing.session.prepare_closure(_input(passing))
    assert report.recommendation is ReleaseRecommendation.CONDITIONAL_GO
    assert report.reasons == (ReleaseReason.SCENARIO_EXECUTION_UNQUALIFIED,)
    assert report.evidence_gaps[0].kind is GapKind.SCENARIO_EXECUTION_UNQUALIFIED
    assert report.request.security.status is SecurityStatus.ACCEPTED
    assert not report.missing_subjects
    assert report.readiness.required_dispositions_documented


@pytest.mark.parametrize(("security", "status", "reason"), [
    (StrictSecurityEvidence(), SecurityStatus.UNKNOWN, ReleaseReason.SECURITY_UNKNOWN),
    (StrictSecurityEvidence(evidence_id=uuid4(), exit_code=0, high_findings=0),
     SecurityStatus.UNKNOWN, ReleaseReason.SECURITY_UNKNOWN),
    (StrictSecurityEvidence(evidence_id=uuid4(), exit_code=1, high_findings=0, critical_findings=0),
     SecurityStatus.BLOCKED, ReleaseReason.SECURITY_BLOCKED),
    (StrictSecurityEvidence(evidence_id=uuid4(), exit_code=0, high_findings=1, critical_findings=0),
     SecurityStatus.BLOCKED, ReleaseReason.SECURITY_BLOCKED),
    (StrictSecurityEvidence(evidence_id=uuid4(), exit_code=0, high_findings=0, critical_findings=1),
     SecurityStatus.BLOCKED, ReleaseReason.SECURITY_BLOCKED),
])
def test_security_gate_fails_closed(passing, security, status, reason):
    report = passing.session.prepare_closure(_input(passing, security=security))
    assert security.status is status
    assert report.recommendation is ReleaseRecommendation.NO_GO
    assert reason in report.reasons


def test_security_claim_without_evidence_reference_rejected():
    with pytest.raises(ValidationError):
        StrictSecurityEvidence(exit_code=0, high_findings=0, critical_findings=0)


@pytest.mark.parametrize(("blocking", "expected"), [
    (True, ReleaseRecommendation.NO_GO), (False, ReleaseRecommendation.CONDITIONAL_GO),
])
def test_open_external_finding_stays_visible(passing, blocking, expected):
    finding = OpenFinding(finding_id="ISSUE-80", release_blocking=blocking)
    report = passing.session.prepare_closure(_input(passing, open_findings=(finding,)))
    assert report.request.open_findings == (finding,)
    assert report.recommendation is expected


@pytest.mark.parametrize("flag", ["findings_reviewed", "evidence_gaps_reviewed"])
def test_g5_requires_explicit_review_of_findings_and_gaps(passing, flag):
    b = passing
    report = b.session.prepare_closure(_input(b, **{flag: False}))
    assert report.recommendation is ReleaseRecommendation.NO_GO
    with pytest.raises(WorkflowControlError) as error:
        b.session.enter_closure(report)
    assert error.value.kind is ControlErrorKind.GATE_BLOCKED
    assert b.workflow.recover().state.phase is WorkflowPhase.TRIAGE


def test_missing_failure_disposition_blocks_g5_but_preserves_failed_run(tmp_path):
    b = Boundary(tmp_path)
    _, _, trace = _triage(b)
    report = b.session.prepare_closure(_input(b))
    assert report.recommendation is ReleaseRecommendation.NO_GO
    assert ReleaseReason.DISPOSITIONS_MISSING in report.reasons
    assert report.missing_subjects[0].run_id == trace.execution.result.run_id
    assert report.source.runs[-1].execution.result.native_exit_code == 1
    with pytest.raises(WorkflowControlError) as error:
        b.session.enter_closure(report)
    assert error.value.kind is ControlErrorKind.GATE_BLOCKED


@pytest.mark.parametrize("status", list(DispositionStatus))
def test_latest_failure_remains_no_go_even_with_documented_disposition(tmp_path, status):
    b = Boundary(tmp_path)
    _, _, trace = _triage(b)
    record = _disposition(trace, status)
    report = b.session.prepare_closure(_input(b, dispositions=(record,)))
    assert report.dispositions[0].assessment.proposal.category == "test_defect"
    assert report.dispositions[0].record.status is status
    assert report.recommendation is ReleaseRecommendation.NO_GO
    assert ReleaseReason.CURRENT_EXECUTION_NOT_PASSING in report.reasons
    assert report.source.runs[-1].execution.result.native_exit_code == 1
    assert b.session.enter_closure(report).state.phase is WorkflowPhase.CLOSURE


def test_insufficient_evidence_not_converted_to_resolution_or_success(tmp_path):
    b = Boundary(tmp_path)
    _, _, trace = _triage(b)
    record = _disposition(trace, DispositionStatus.REVIEWED_RESOLVED, supported=False)
    report = b.session.prepare_closure(_input(b, dispositions=(record,)))
    assert report.dispositions[0].assessment.sufficiency is EvidenceSufficiency.INSUFFICIENT
    assert ReleaseReason.INSUFFICIENT_TRIAGE_EVIDENCE in report.reasons
    assert report.recommendation is ReleaseRecommendation.NO_GO


@pytest.mark.parametrize("mode", ["unknown_run", "unknown_test", "stale_case"])
def test_unbound_disposition_rejected_before_closure_transition(tmp_path, mode):
    b = Boundary(tmp_path)
    _, _, trace = _triage(b)
    record = _disposition(trace)
    if mode == "stale_case":
        record = record.model_copy(update={
            "proposal": record.proposal.model_copy(update={"case_digest": "0" * 64}),
        })
    else:
        subject = record.subject.model_copy(update={
            "run_id" if mode == "unknown_run" else "test_id": uuid4(),
        })
        record = record.model_copy(update={"subject": subject, "corroboration": (), "proposal": None})
    before = b.workflow.recover()
    with pytest.raises(ValueError):
        b.session.prepare_closure(_input(b, dispositions=(record,)))
    assert b.workflow.recover() == before


def test_duplicate_subject_rejected(tmp_path):
    b = Boundary(tmp_path)
    _, _, trace = _triage(b)
    record = _disposition(trace)
    with pytest.raises(ValidationError):
        _input(b, dispositions=(record, record.model_copy(update={"disposition_id": uuid4()})))


def test_resolution_reference_required_and_cannot_be_used_on_an_open_disposition(tmp_path):
    b = Boundary(tmp_path)
    _, _, trace = _triage(b)
    record = _disposition(trace)
    with pytest.raises(ValidationError):
        DispositionInput.model_validate(record.model_dump() | {"status": DispositionStatus.REVIEWED_RESOLVED})
    with pytest.raises(ValidationError):
        DispositionInput.model_validate(record.model_dump() | {"resolution_reference": uuid4()})


def test_stale_closure_binding_rejected(passing):
    request = _input(passing)
    for binding in (
        request.binding.model_copy(update={"source_digest": "0" * 64}),
        request.binding.model_copy(update={"triage_revision": 0}),
        request.binding.model_copy(update={"workflow_id": uuid4()}),
    ):
        with pytest.raises(ValueError):
            passing.session.prepare_closure(request.model_copy(update={"binding": binding}))
    assert passing.workflow.recover().state.phase is WorkflowPhase.TRIAGE


def test_superseded_or_copied_report_cannot_enter_closure(passing):
    b = passing
    old = b.session.prepare_closure(_input(b))
    new = b.session.prepare_closure(_input(b, security=_security_blocked()))
    with pytest.raises(OrchestrationError) as error:
        b.session.enter_closure(old)
    assert error.value.kind is OrchestrationErrorKind.CLOSURE_REPORT_MISMATCH
    tampered = new.model_copy(update={"request": _input(b)})
    with pytest.raises(OrchestrationError):
        b.session.enter_closure(tampered)
    assert b.session.enter_closure(new).state.phase is WorkflowPhase.CLOSURE


def test_report_projection_is_safe_and_deterministic(passing):
    b = passing
    request = _input(b)
    first = b.session.prepare_closure(request)
    second = b.session.prepare_closure(request)
    assert first == second and first.digest == second.digest
    projection = first.safe_projection()
    serialized = json.dumps(projection)
    assert projection["report_digest"] == first.digest
    assert REQ.text not in serialized
    assert "Reviewed boundary test" not in serialized
    assert "Proposed boundary coverage" not in serialized
    assert first.source.runs[0].links[0].requirement_id == REQ.requirement_id
    assert first.source.runs[0].links[0].revision == REQ.revision
    assert b.provider.invocation_count == 3


def _replan_and_pass(b):
    old_plan, _, trace = _triage(b)
    feedback = _request(b, DESIGN, run_id=trace.execution.result.run_id)
    b.session.apply_feedback(feedback, approval_id=_approve(b, feedback))
    new_plan = b.select()
    checkpoint = b.session.enter_execution(
        review_id=b.grant_review(new_plan), approval_id=b.grant_transition(),
    )
    b.runner.case = "passed"
    latest = b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    b.session.enter_triage()
    return trace, latest, feedback


def test_historical_failed_run_requires_disposition_even_after_pass(tmp_path):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION, SELECTION),
                 max_attempts=4, max_rollbacks=1, max_reexecutions=1)
    old, latest, feedback = _replan_and_pass(b)
    report = b.session.prepare_closure(_input(b))
    assert report.missing_subjects[0].run_id == old.execution.result.run_id
    assert report.recommendation is ReleaseRecommendation.NO_GO
    assert report.source.runs[-1].execution == latest.execution
    assert report.source.runs[0].execution == old.execution
    assert report.source.feedback[0].feedback_id == feedback.feedback_id
    assert feedback.reason not in json.dumps(report.safe_projection())
    with pytest.raises(WorkflowControlError):
        b.session.enter_closure(report)
    disposition = _disposition(old, DispositionStatus.REVIEWED_RESOLVED)
    report = b.session.prepare_closure(_input(b, dispositions=(disposition,)))
    assert report.recommendation is ReleaseRecommendation.CONDITIONAL_GO
    assert ReleaseReason.HISTORICAL_NONPASSING_EXECUTION in report.reasons
    assert report.source.runs[0].execution.result.report_evidence.outcome is ReportOutcome.FAILED


@pytest.mark.parametrize(("status", "expected"), [
    (DispositionStatus.OPEN_BLOCKING, ReleaseRecommendation.NO_GO),
    (DispositionStatus.OPEN_CONDITION, ReleaseRecommendation.CONDITIONAL_GO),
])
def test_historical_open_disposition_keeps_explicit_risk(tmp_path, status, expected):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION, SELECTION),
                 max_attempts=4, max_rollbacks=1, max_reexecutions=1)
    old, _, _ = _replan_and_pass(b)
    record = _disposition(old, status)
    report = b.session.prepare_closure(_input(b, dispositions=(record,)))
    assert report.recommendation is expected
    assert report.dispositions[0].record.status is status


@pytest.mark.parametrize("strict_blocked", [False, True])
def test_revised_requirement_to_reviewed_final_closure(tmp_path, strict_blocked):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION, REVISED_ANALYSIS,
                                   REVISED_RISKS, REVISED_SELECTION),
                 max_attempts=6, max_rollbacks=1, max_reexecutions=1, max_clarifications=1)
    old_plan, _, old = _triage(b)
    feedback = _request(b, SPEC, run_id=old.execution.result.run_id)
    b.session.apply_feedback(feedback, approval_id=_approve(b, feedback))
    clarification = _clarify(b, feedback_id=feedback.feedback_id)
    b.session.apply_clarification(clarification)
    b.session.analyze()
    b.session.confirm_requirements(requirements_reviewed=True)
    b.session.assess_risks()
    plan = _select_revised(b)
    checkpoint = b.session.enter_execution(review_id=b.grant_review(plan), approval_id=b.grant_transition())
    b.runner.case = "passed"
    latest = b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    b.session.enter_triage()
    disposition = _disposition(old, DispositionStatus.REVIEWED_RESOLVED)
    report = b.session.prepare_closure(_input(
        b, dispositions=(disposition,),
        security=_security_blocked() if strict_blocked else _security_ok(),
    ))
    assert tuple(run.links[0].revision for run in report.source.runs) == (REQ.revision, REVISED.revision)
    assert tuple(run.review.plan_digest for run in report.source.runs) == (old_plan.digest, plan.digest)
    assert tuple(run.execution for run in report.source.runs) == (old.execution, latest.execution)
    assert old_plan.digest != plan.digest
    assert report.dispositions[0].record == disposition
    assert ReleaseReason.HISTORICAL_NONPASSING_EXECUTION in report.reasons
    assert ReleaseReason.SCENARIO_EXECUTION_UNQUALIFIED in report.reasons
    assert report.recommendation is (
        ReleaseRecommendation.NO_GO if strict_blocked else ReleaseRecommendation.CONDITIONAL_GO
    )
    assert (ReleaseReason.SECURITY_BLOCKED in report.reasons) == strict_blocked
    (summary,) = report.source.clarifications
    assert summary.clarification_id == clarification.clarification_id
    assert summary.feedback_id == feedback.feedback_id
    assert summary.previous_revision == REQ.revision and summary.revised_revision == REVISED.revision
    serialized = json.dumps(report.safe_projection())
    assert clarification.answer not in serialized and REVISED.text not in serialized
    b.session.enter_closure(report)
    review_id = _review(b)
    final = b.session.finalize_closure(review_id=review_id, approval_id=_finalize_approval(b))
    assert final.state == WorkflowState(phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.FINALIZED)
    assert b.session.closure_review.review_id == review_id
    assert b.session.closure_review.binding.report_digest == report.digest
    assert b.session.closure_report == report
    assert b.provider.invocation_count == b.budget.attempts_used == 6
    assert len(b.runner.calls) == b.adapter.attempts_used == 2


def test_snapshot_gap_blocks_release_even_with_native_pass(passing):
    source = passing.session._closure_source()
    (run,) = source.runs
    result = run.execution.result
    evidence = result.report_evidence.model_copy(update={"diagnostics": None})
    receipt = run.execution.model_copy(update={"result": result.model_copy(update={"report_evidence": evidence})})
    source = source.model_copy(update={"runs": (run.model_copy(update={"execution": receipt}),)})
    request = _input(passing).model_copy(update={"binding": source.binding})
    report = build_closure_report(source, request)
    assert report.source.runs[-1].execution.result.native_exit_code == 0
    assert GapKind.DIAGNOSTICS_UNAVAILABLE in {gap.kind for gap in report.evidence_gaps}
    assert report.recommendation is ReleaseRecommendation.NO_GO


@pytest.mark.parametrize("mode", ["missing", "denied", "wrong_digest", "wrong_revision", "wrong_workflow"])
def test_finalization_requires_exact_trusted_report_review(passing, mode):
    b = passing
    report = b.session.prepare_closure(_input(b))
    checkpoint = b.session.enter_closure(report)
    reference = _review(b)
    review = b.closure_reviews.records[reference]
    if mode == "missing":
        del b.closure_reviews.records[reference]
    elif mode == "denied":
        b.closure_reviews.records[reference] = review.model_copy(update={"approved": False})
    else:
        change = {
            "wrong_digest": {"report_digest": "0" * 64},
            "wrong_revision": {"source_revision": 0},
            "wrong_workflow": {"workflow_id": uuid4()},
        }[mode]
        b.closure_reviews.records[reference] = review.model_copy(update={
            "binding": review.binding.model_copy(update=change),
        })
    with pytest.raises(OrchestrationError) as error:
        b.session.finalize_closure(review_id=reference, approval_id=_finalize_approval(b))
    assert error.value.kind is OrchestrationErrorKind.CLOSURE_REVIEW_INVALID
    assert b.workflow.recover() == checkpoint
    assert b.session.closure_review is None


def test_report_review_is_not_finalization_approval(passing):
    b = passing
    report = b.session.prepare_closure(_input(b))
    checkpoint = b.session.enter_closure(report)
    reference = _review(b)
    with pytest.raises(WorkflowControlError) as error:
        b.session.finalize_closure(review_id=reference, approval_id=reference)
    assert error.value.kind is ControlErrorKind.APPROVAL_NOT_FOUND
    assert b.workflow.recover() == checkpoint


def test_finalized_session_cannot_regenerate_report_or_invoke_execution(passing):
    b = passing
    request = _input(b)
    report = b.session.prepare_closure(request)
    b.session.enter_closure(report)
    b.session.finalize_closure(review_id=_review(b), approval_id=_finalize_approval(b))
    with pytest.raises(OrchestrationError):
        b.session.prepare_closure(request)
    with pytest.raises(OrchestrationError):
        b.session.execute(SEQUENTIAL, authorization_id=uuid4())
    assert b.session.closure_report == report
    assert b.provider.invocation_count == 3 and len(b.runner.calls) == 1


def test_review_digest_binds_exact_safe_report_including_recommendation(passing):
    import hashlib

    report = passing.session.prepare_closure(_input(passing))
    projection = report.safe_projection()
    digest = projection.pop("report_digest")
    expected = hashlib.sha256(json.dumps(
        projection, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("utf-8")).hexdigest()
    assert digest == expected == report.digest
    assert "recommendation" in projection and "readiness" in projection


@pytest.mark.parametrize(("many", "expected_gap"), [
    (False, GapKind.TRUNCATED_SUMMARY), (True, GapKind.OBSERVATIONS_OMITTED),
])
def test_bounded_diagnostic_projection_gaps_remain_explicit(tmp_path, monkeypatch, many, expected_gap):
    from uuid import UUID
    from exercises.agentic_qa.diagnostic_evidence import MAX_DIAGNOSTIC_EXECUTIONS
    from exercises.agentic_qa.process_runner import ProcessOutcome, ProcessStatus
    from test_agentic_diagnostic_evidence import _execution, _publish, _report

    b = Boundary(tmp_path)
    _, _, checkpoint = b.to_execution()

    def run(invocation):
        b.runner.calls.append(invocation)
        run_id = UUID(hex=invocation.argv[-1])
        executions = tuple(
            _execution(run_id, number=index + 1, truncated=not many)
            for index in range(MAX_DIAGNOSTIC_EXECUTIONS + 1 if many else 1)
        )
        _publish(b.runner.root, _report(*executions, run_id=run_id))
        return ProcessOutcome(status=ProcessStatus.COMPLETED, native_exit_code=1, cleanup_confirmed=True)

    monkeypatch.setattr(b.runner, "run", run)
    b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    b.session.enter_triage()
    report = b.session.prepare_closure(_input(b))
    found = [gap for gap in report.evidence_gaps if gap.kind is expected_gap]
    assert len(found) == 1
    assert found[0].omitted_count == (1 if many else None)
    assert len(report.missing_subjects) == (MAX_DIAGNOSTIC_EXECUTIONS if many else 1)
    assert report.recommendation is ReleaseRecommendation.NO_GO


def test_report_from_prior_triage_cannot_be_reused_after_feedback(tmp_path):
    b = Boundary(tmp_path, script=(ANALYSIS, RISKS, SELECTION, SELECTION),
                 max_attempts=4, max_rollbacks=1, max_reexecutions=1)
    _, _, old = _triage(b)
    report = b.session.prepare_closure(_input(b, dispositions=(_disposition(old),)))
    feedback = _request(b, DESIGN, run_id=old.execution.result.run_id)
    b.session.apply_feedback(feedback, approval_id=_approve(b, feedback))
    plan = b.select()
    checkpoint = b.session.enter_execution(review_id=b.grant_review(plan), approval_id=b.grant_transition())
    b.session.execute(SEQUENTIAL, authorization_id=_grant(b.authorizations, checkpoint))
    b.session.enter_triage()
    with pytest.raises(OrchestrationError):
        b.session.enter_closure(report)
    with pytest.raises(ValueError):
        b.session.prepare_closure(report.request)


def test_review_source_failure_is_sanitized(passing, monkeypatch):
    b = passing
    report = b.session.prepare_closure(_input(b))
    checkpoint = b.session.enter_closure(report)

    def fails(_reference):
        raise RuntimeError("private review source credentials")

    monkeypatch.setattr(b.closure_reviews, "lookup", fails)
    with pytest.raises(OrchestrationError) as error:
        b.session.finalize_closure(review_id=uuid4(), approval_id=_finalize_approval(b))
    assert "private" not in str(error.value)
    assert b.workflow.recover() == checkpoint


def test_duplicate_open_finding_rejected(passing):
    finding = OpenFinding(finding_id="SEC-IMG-001", release_blocking=True)
    with pytest.raises(ValidationError):
        _input(passing, open_findings=(finding, finding))


def test_denied_finalization_approval_preserves_active_closure(passing):
    b = passing
    report = b.session.prepare_closure(_input(b))
    checkpoint = b.session.enter_closure(report)
    with pytest.raises(WorkflowControlError) as error:
        b.session.finalize_closure(
            review_id=_review(b), approval_id=_finalize_approval(b, approved=False),
        )
    assert error.value.kind is ControlErrorKind.APPROVAL_DENIED
    assert b.workflow.recover() == checkpoint
    assert b.session.closure_review is None
