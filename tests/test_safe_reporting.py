import json
import secrets
from dataclasses import FrozenInstanceError, replace
from uuid import UUID

import pytest

from exercises.diagnostics.context import DiagnosticContext, new_identity
from exercises.diagnostics.events import Phase
from exercises.diagnostics.failures import ErrorCategory, summarize_failure
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome
from exercises.diagnostics.reporting import (
    ExecutionEvidence,
    ReportIssue,
    ReportOutcome,
    SafeRunReport,
    SessionStatus,
)


@pytest.fixture
def execution_context():
    return DiagnosticContext(new_identity(), new_identity(), new_identity())


def phase_event(context, phase, outcome=PhaseOutcome.PASSED):
    failure = summarize_failure(AssertionError()) if outcome is PhaseOutcome.FAILED else None
    return PhaseEvent(phase, outcome, 15, failure, context)


@pytest.mark.parametrize(
    "setup,call,teardown,outcome,missing",
    [
        ("passed", "passed", "passed", "passed", ()),
        ("passed", "failed", "passed", "failed", ()),
        ("failed", None, "passed", "failed", ()),
        ("passed", "passed", "failed", "failed", ()),
        ("passed", "failed", "failed", "failed", ()),
        ("skipped", None, "passed", "skipped", ()),
        ("passed", "skipped", "passed", "skipped", ()),
        ("skipped", None, "failed", "failed", ()),
        ("passed", "passed", None, "unknown", (Phase.TEARDOWN,)),
        ("passed", None, "passed", "unknown", (Phase.CALL,)),
        (None, "passed", "passed", "unknown", (Phase.SETUP,)),
        ("failed", None, None, "failed", (Phase.TEARDOWN,)),
        ("skipped", None, None, "unknown", (Phase.TEARDOWN,)),
        (None, None, None, "unknown", (Phase.SETUP, Phase.TEARDOWN)),
    ],
)
def test_execution_outcome_and_completeness(execution_context, setup, call, teardown, outcome, missing):
    events = tuple(
        phase_event(execution_context, phase, PhaseOutcome(status))
        for phase, status in zip((Phase.SETUP, Phase.CALL, Phase.TEARDOWN), (setup, call, teardown))
        if status is not None
    )
    evidence = ExecutionEvidence(execution_context, events)
    assert evidence.outcome is ReportOutcome(outcome)
    assert evidence.missing_phases == missing
    assert evidence.complete is (not missing)


def test_projection_round_trip_and_immutable_report(execution_context):
    events = tuple(phase_event(execution_context, phase) for phase in Phase)
    evidence = ExecutionEvidence.from_projections(
        execution_context, tuple(event.to_dict() for event in events)
    )
    report = SafeRunReport(execution_context.run_id, (evidence,), SessionStatus.FINISHED, True)
    payload = report.to_dict()
    assert json.loads(json.dumps(payload)) == payload
    assert payload["schema_version"] == 1
    assert payload["executions"][0]["context"] == execution_context.to_dict()
    assert payload["executions"][0]["phases"] == [event.to_dict() for event in events]
    payload["executions"][0]["phases"].clear()
    assert len(report.to_dict()["executions"][0]["phases"]) == 3
    with pytest.raises(FrozenInstanceError):
        report.coverage_verified = False
    with pytest.raises(FrozenInstanceError):
        evidence.phases = ()


def test_evidence_order_and_duplicates(execution_context):
    events = tuple(phase_event(execution_context, phase) for phase in Phase)
    first = ExecutionEvidence(execution_context, events)
    second = ExecutionEvidence(execution_context, tuple(reversed(events)) + (events[0],))
    assert first == second
    assert first.to_dict() == second.to_dict()


def test_conflicting_evidence_is_rejected(execution_context):
    setup = phase_event(execution_context, Phase.SETUP)
    call = phase_event(execution_context, Phase.CALL)
    with pytest.raises(ValueError, match="Conflicting phase evidence"):
        ExecutionEvidence(execution_context, (setup, replace(setup, duration_ms=17)))
    with pytest.raises(ValueError, match="Call evidence conflicts with setup"):
        ExecutionEvidence(
            execution_context,
            (phase_event(execution_context, Phase.SETUP, PhaseOutcome.FAILED), call),
        )
    with pytest.raises(ValueError, match="context"):
        ExecutionEvidence(execution_context, (replace(setup, context=None),))


def test_run_order_and_identity_conflicts(execution_context):
    start = ExecutionEvidence(execution_context)
    other_context = DiagnosticContext(execution_context.run_id, new_identity(), new_identity())
    other = ExecutionEvidence(other_context)
    run_id = execution_context.run_id
    assert SafeRunReport(run_id, (start, other)).to_dict() == SafeRunReport(run_id, (other, start)).to_dict()
    with pytest.raises(ValueError, match="Duplicate execution identity"):
        SafeRunReport(run_id, (start, other, start))
    with pytest.raises(ValueError, match="run identity"):
        SafeRunReport(new_identity(), (start,))
    with pytest.raises(ValueError):
        SafeRunReport(UUID(int=0))


def test_observed_passes_do_not_establish_complete_run(execution_context):
    execution = ExecutionEvidence(execution_context, tuple(phase_event(execution_context, phase) for phase in Phase))
    report = SafeRunReport(execution_context.run_id, (execution,), SessionStatus.FINISHED)
    assert report.outcome is ReportOutcome.UNKNOWN
    assert report.complete is False
    verified = replace(report, coverage_verified=True)
    assert verified.outcome is ReportOutcome.PASSED
    assert verified.complete is True
    assert replace(verified, executions=()).outcome is ReportOutcome.NO_TESTS


@pytest.mark.parametrize(
    "status,issues,outcome",
    [
        (SessionStatus.INTERRUPTED, (), ReportOutcome.UNKNOWN),
        (SessionStatus.FINISHED, (ReportIssue.WORKER_LOST,), ReportOutcome.UNKNOWN),
        (SessionStatus.FINISHED, (ReportIssue.COLLECTION_FAILED,), ReportOutcome.FAILED),
        (SessionStatus.FINISHED, (ReportIssue.SESSION_ERROR,), ReportOutcome.FAILED),
        (SessionStatus.FINISHED, (ReportIssue.MISSING_PROJECTION,), ReportOutcome.UNKNOWN),
        (SessionStatus.FINISHED, (ReportIssue.INVALID_PROJECTION,), ReportOutcome.UNKNOWN),
        (SessionStatus.FINISHED, (ReportIssue.CONFLICTING_PROJECTION,), ReportOutcome.UNKNOWN),
    ],
)
def test_session_status_and_issues(execution_context, status, issues, outcome):
    report = SafeRunReport(execution_context.run_id, session_status=status, issues=issues)
    assert report.complete is False
    assert report.outcome is outcome
    assert report.to_dict()["issues"] == [issue.value for issue in issues]


def test_known_execution_failure_survives_incomplete_session(execution_context):
    evidence = ExecutionEvidence(execution_context, (phase_event(execution_context, Phase.CALL, PhaseOutcome.FAILED),))
    report = SafeRunReport(execution_context.run_id, (evidence,), SessionStatus.INTERRUPTED)
    assert report.outcome is ReportOutcome.FAILED
    assert report.complete is False


def test_verified_roster_does_not_hide_evidence_gaps(execution_context):
    report = SafeRunReport(
        execution_context.run_id,
        (ExecutionEvidence(execution_context),),
        SessionStatus.FINISHED,
        True,
        (ReportIssue.MISSING_PROJECTION, ReportIssue.COLLECTOR_ERROR, ReportIssue.MISSING_PROJECTION),
    )
    assert report.to_dict()["issues"] == ["collector_error", "missing_projection"]
    assert report.outcome is ReportOutcome.UNKNOWN
    assert report.complete is False
    assert replace(report, issues=()).complete is False


def test_strict_schema_rejects_unsafe_fields_and_values_without_echo(execution_context):
    sentinel = secrets.token_hex(24)
    error = AssertionError(sentinel)
    error.add_note(sentinel)
    projection = PhaseEvent(
        Phase.CALL, PhaseOutcome.FAILED, 15, summarize_failure(error), execution_context
    ).to_dict()
    unknown = {
        **projection,
        "context": {**projection["context"], "test_id": sentinel},
    }
    for invalid in (
        {**projection, sentinel: sentinel},
        {**projection, "outcome": sentinel},
        {**projection, "failure": {**projection["failure"], "message": sentinel}},
        {**projection, "failure": {**projection["failure"], "categories": [sentinel]}},
        {**projection, "severity": "INFO"},
        {**projection, "duration_ms": True},
        {key: value for key, value in projection.items() if key != "context"},
        unknown,
    ):
        with pytest.raises(ValueError) as caught:
            ExecutionEvidence.from_projections(execution_context, (invalid,))
        assert caught.value.__context__ is None
        if sentinel in str(caught.value):
            pytest.fail("Sensitive input echoed by report validation", pytrace=False)
    with pytest.raises(TypeError):
        SafeRunReport(execution_context.run_id, issues=(sentinel,))
    evidence = ExecutionEvidence.from_projections(execution_context, (projection,))
    if sentinel in json.dumps(SafeRunReport(execution_context.run_id, (evidence,)).to_dict()):
        pytest.fail("Sensitive input reached the safe report", pytrace=False)
    assert evidence.phases[0].failure.categories == (ErrorCategory.ASSERTION,)
