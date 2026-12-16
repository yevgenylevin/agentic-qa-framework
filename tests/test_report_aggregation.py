import secrets
from dataclasses import replace

import pytest

from exercises.diagnostics.context import DiagnosticContext, new_identity
from exercises.diagnostics.events import Phase
from exercises.diagnostics.failures import ErrorCategory, FailureSummary
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome
from exercises.diagnostics.report_aggregation import ReportCollector
from exercises.diagnostics.reporting import ReportIssue, SessionStatus


def test_collector_discards_both_versions_of_disputed_phase():
    context = DiagnosticContext(new_identity(), new_identity(), new_identity())
    collector = ReportCollector(context.run_id)
    for phase in Phase:
        event = PhaseEvent(phase, PhaseOutcome.PASSED, 10, context=context)
        collector.observe(0, context.worker_id, phase, event.outcome, event.to_dict())
        collector.observe(0, context.worker_id, phase, event.outcome, event.to_dict())
    conflict = replace(event, duration_ms=20)
    collector.observe(0, context.worker_id, event.phase, event.outcome, conflict.to_dict())
    collector.observe(0, context.worker_id, event.phase, event.outcome, event.to_dict())

    report = collector.finish(SessionStatus.FINISHED, True)
    assert report.issues == (ReportIssue.CONFLICTING_PROJECTION,)
    assert [phase.phase for phase in report.executions[0].phases] == [Phase.SETUP, Phase.CALL]
    assert not report.complete


def test_collector_rejects_untrusted_attribution_and_missing_phase():
    context = DiagnosticContext(new_identity(), new_identity(), new_identity())
    other_run = DiagnosticContext(new_identity(), context.worker_id, context.test_id)
    other_worker = DiagnosticContext(context.run_id, new_identity(), context.test_id)
    collector = ReportCollector(context.run_id)
    for phase, identity in ((Phase.SETUP, other_run), (Phase.CALL, other_worker)):
        event = PhaseEvent(phase, PhaseOutcome.PASSED, 10, context=identity)
        collector.observe(0, context.worker_id, phase, event.outcome, event.to_dict())
    collector.observe(0, context.worker_id, Phase.TEARDOWN, PhaseOutcome.PASSED, None)

    report = collector.finish(SessionStatus.FINISHED, True)
    assert set(report.issues) == {ReportIssue.INVALID_PROJECTION, ReportIssue.MISSING_PROJECTION}
    assert report.executions == ()
    assert not report.complete


def test_collector_holds_no_raw_invalid_projection():
    context = DiagnosticContext(new_identity(), new_identity(), new_identity())
    collector = ReportCollector(context.run_id)
    bad = secrets.token_hex(24)
    collector.observe(0, context.worker_id, Phase.SETUP, PhaseOutcome.FAILED, {"message": bad})
    report = collector.finish(SessionStatus.FINISHED, False)
    assert report.executions == ()
    assert ReportIssue.INVALID_PROJECTION in report.issues
    assert report.outcome.value == "failed"


def test_conflicting_execution_identities_are_excluded_in_either_order():
    first = DiagnosticContext(new_identity(), new_identity(), new_identity())
    second = replace(first, test_id=new_identity())
    reports = []
    for order in ((first, second), (second, first)):
        collector = ReportCollector(first.run_id)
        for index, context in ((0, order[0]), (0, order[1]), (1, second)):
            event = PhaseEvent(Phase.SETUP, PhaseOutcome.PASSED, 10, context=context)
            collector.observe(index, context.worker_id, event.phase, event.outcome, event.to_dict())
        reports.append(collector.finish(SessionStatus.FINISHED, False))
    assert reports[0] == reports[1]
    assert reports[0].executions == ()
    assert reports[0].issues == (ReportIssue.CONFLICTING_PROJECTION,)


@pytest.mark.parametrize("missing_phase", [Phase.CALL, Phase.TEARDOWN])
def test_known_failed_phase_does_not_hide_other_unrepresented_native_failure(missing_phase):
    context = DiagnosticContext(new_identity(), new_identity(), new_identity())
    collector = ReportCollector(context.run_id)
    failure = FailureSummary((ErrorCategory.ASSERTION,), False, False)
    call = PhaseEvent(Phase.CALL, PhaseOutcome.FAILED, 1, failure, context)
    collector.observe(0, context.worker_id, Phase.CALL, PhaseOutcome.FAILED, call.to_dict())
    if missing_phase is Phase.CALL:
        collector.observe(1, context.worker_id, missing_phase, PhaseOutcome.FAILED, None)
    else:
        collector.observe(0, context.worker_id, missing_phase, PhaseOutcome.FAILED, None)

    report = collector.finish(SessionStatus.FINISHED, False)
    assert set(report.issues) == {ReportIssue.MISSING_PROJECTION, ReportIssue.TEST_FAILURE_WITHOUT_EVIDENCE}
    assert report.outcome.value == "failed"
    assert [item.phases for item in report.executions] == [(call,)]


def test_unattributed_native_failure_is_reported_alongside_a_known_failure():
    context = DiagnosticContext(new_identity(), new_identity(), new_identity())
    collector = ReportCollector(context.run_id)
    failure = FailureSummary((ErrorCategory.ASSERTION,), False, False)
    call = PhaseEvent(Phase.CALL, PhaseOutcome.FAILED, 1, failure, context)
    collector.observe(0, context.worker_id, Phase.CALL, PhaseOutcome.FAILED, call.to_dict())
    collector.record_unattributed_native_failure()

    report = collector.finish(SessionStatus.FINISHED, False)
    assert report.issues == (ReportIssue.TEST_FAILURE_WITHOUT_EVIDENCE,)
    assert [item.phases for item in report.executions] == [(call,)]
