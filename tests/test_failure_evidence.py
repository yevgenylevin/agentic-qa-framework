import json
import secrets
from dataclasses import FrozenInstanceError

import pytest

from exercises.diagnostics.context import DiagnosticContext, new_identity
from exercises.diagnostics.events import Phase
from exercises.diagnostics.failure_evidence import FailureEvidence
from exercises.diagnostics.failures import summarize_failure
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome
from exercises.diagnostics.reporting import ExecutionEvidence, ReportIssue, SafeRunReport, SessionStatus


def execution(run_id, outcomes):
    context = DiagnosticContext(run_id, new_identity(), new_identity())
    return ExecutionEvidence(context, tuple(
        PhaseEvent(phase, outcome, 17, summarize_failure(AssertionError()) if outcome is PhaseOutcome.FAILED else None, context)
        for phase, outcome in zip(Phase, outcomes) if outcome is not None
    ))


def test_failure_evidence_keeps_failed_phases_and_missing_evidence():
    run = new_identity()
    passed, failed, skipped = PhaseOutcome.PASSED, PhaseOutcome.FAILED, PhaseOutcome.SKIPPED
    items = (
        execution(run, (passed, failed, failed)),
        execution(run, (failed, None, passed)),
        execution(run, (passed, passed, failed)),
        execution(run, (passed, passed, passed)),
        execution(run, (skipped, None, passed)),
        execution(run, (passed, None, None)),
    )
    report = SafeRunReport(run, items, SessionStatus.FINISHED, True)
    evidence = FailureEvidence(report)
    projection = evidence.to_dict()
    assert json.loads(json.dumps(projection)) == projection
    assert projection["schema_version"] == 1
    assert projection["run_id"] == run.hex
    selected = projection["executions"]
    assert len(selected) == 4
    by_id = {entry["test_id"]: entry for entry in selected}
    assert [phase["phase"] for phase in by_id[items[0].context.test_id.hex]["failed_phases"]] == ["call", "teardown"]
    assert by_id[items[1].context.test_id.hex]["missing_phases"] == []
    assert by_id[items[-1].context.test_id.hex]["missing_phases"] == ["call", "teardown"]
    assert by_id[items[-1].context.test_id.hex]["outcome"] == "unknown"
    assert by_id[items[-1].context.test_id.hex]["failed_phases"] == []
    phase = by_id[items[2].context.test_id.hex]["failed_phases"][0]
    assert phase == {"phase": "teardown", "duration_ms": 17, "categories": ["assertion"], "truncated": False}
    assert evidence.to_dict() == FailureEvidence(SafeRunReport(run, items[::-1], SessionStatus.FINISHED, True)).to_dict()
    with pytest.raises(FrozenInstanceError):
        evidence.report = SafeRunReport(run)
    projection["executions"].clear()
    assert len(evidence.to_dict()["executions"]) == 4


@pytest.mark.parametrize("issue,outcome", [
    (ReportIssue.TEST_FAILURE_WITHOUT_EVIDENCE, "failed"),
    (ReportIssue.COLLECTION_FAILED, "failed"),
    (ReportIssue.SESSION_ERROR, "failed"),
    (ReportIssue.WORKER_LOST, "unknown"),
    (ReportIssue.COLLECTOR_ERROR, "unknown"),
    (ReportIssue.MISSING_PROJECTION, "unknown"),
    (ReportIssue.INVALID_PROJECTION, "unknown"),
    (ReportIssue.CONFLICTING_PROJECTION, "unknown"),
])
def test_run_only_evidence_uses_closed_codes(issue, outcome):
    evidence = FailureEvidence(SafeRunReport(new_identity(), issues=(issue,))).to_dict()
    assert evidence["issues"] == [issue.value]
    assert not evidence["complete"] and evidence["outcome"] == outcome
    assert evidence["executions"] == []


def test_sensitive_exception_excluded_and_untyped_input_rejected():
    token = secrets.token_hex(24)
    context = DiagnosticContext(new_identity(), new_identity(), new_identity())
    error = RuntimeError(token)
    error.add_note(token)
    event = PhaseEvent(Phase.SETUP, PhaseOutcome.FAILED, 2, summarize_failure(error), context)
    report = SafeRunReport(context.run_id, (ExecutionEvidence(context, (event,)),))
    evidence = FailureEvidence(report)
    if token in json.dumps(evidence.to_dict()) or token in repr(evidence):
        pytest.fail("Sensitive data entered the model", pytrace=False)
    with pytest.raises(TypeError, match="validated safe report"):
        FailureEvidence({"message": token})
