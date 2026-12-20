"""Qualify the safe diagnostic projection without authorizing execution."""

from uuid import UUID

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.diagnostic_evidence import (
    MAX_DIAGNOSTIC_EXECUTIONS,
    DiagnosticExecution,
    DiagnosticSnapshot,
    FailedPhaseObservation,
    project_diagnostic_evidence,
)
from exercises.agentic_qa.process_runner import ProcessStatus
from exercises.agentic_qa.pytest_adapter import PytestExecutionResult
from exercises.agentic_qa.report_evidence import EvidenceStatus, ReportEvidence, assess_publication
from exercises.diagnostics.context import DiagnosticContext, new_identity
from exercises.diagnostics.events import MAX_DURATION_MS, Phase
from exercises.diagnostics.failures import MAX_FAILURE_MEMBERS, ErrorCategory, FailureSummary
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome
from exercises.diagnostics.reporting import (
    ExecutionEvidence, ReportIssue, ReportOutcome, SafeRunReport, SessionStatus,
)
from exercises.diagnostics.report_storage import RunReportStorage, _json_bytes


def _id(number):
    return UUID(int=(4 << 76) | (2 << 62) | number)


def _execution(run_id, number=1, *, failed=(Phase.CALL,), missing=(), truncated=False):
    context = DiagnosticContext(run_id, _id(1), _id(number + 1))
    phases = tuple(
        PhaseEvent(
            phase,
            PhaseOutcome.FAILED if phase in failed else PhaseOutcome.PASSED,
            12,
            FailureSummary((ErrorCategory.ASSERTION,), truncated, True) if phase in failed else None,
            context,
        )
        for phase in Phase
        if phase not in missing and not (phase is Phase.CALL and Phase.SETUP in failed)
    )
    return ExecutionEvidence(context, phases)


def _report(*executions, run_id=None, coverage=True, issues=()):
    return SafeRunReport(run_id or _id(10000), tuple(executions), SessionStatus.FINISHED, coverage, issues)


def _publish(root, report):
    with RunReportStorage.allocate(root, report.run_id) as storage:
        storage.publish(report, failure_evidence=True)
    return root / ".qa-reports" / report.run_id.hex


def test_reads_failure_observations_from_same_validated_publication(tmp_path, monkeypatch):
    run_id = _id(10000)
    original = _report(_execution(run_id, failed=(Phase.CALL, Phase.TEARDOWN), truncated=True))
    directory = _publish(tmp_path, original)
    import exercises.agentic_qa.report_evidence as module

    read = module.read_publication
    calls = []

    def read_once(root, requested):
        calls.append(requested)
        return read(root, requested)

    monkeypatch.setattr(module, "read_publication", read_once)
    result = assess_publication(tmp_path, run_id, 1)

    assert calls == [run_id]
    assert result.status is EvidenceStatus.COMPLETE
    assert result.outcome is ReportOutcome.FAILED
    assert result.diagnostics.run_id == run_id
    (observation,) = result.diagnostics.executions
    assert observation.complete
    assert observation.test_id == original.executions[0].context.test_id
    assert tuple(item.phase for item in observation.failed_phases) == (Phase.CALL, Phase.TEARDOWN)
    assert all(item.truncated and item.duration_ms == 12 for item in observation.failed_phases)
    assert all(item.categories == (ErrorCategory.ASSERTION,) for item in observation.failed_phases)
    assert directory.exists()
    for private_key in ("has_notes", "native_output", "exception", "root_cause", "confidence"):
        assert private_key not in result.diagnostics.model_dump_json()


@pytest.mark.parametrize(("code", "no_tests", "expected"), [
    (0, False, ReportOutcome.PASSED), (5, True, ReportOutcome.NO_TESTS),
])
def test_complete_nonfailure_reports_have_empty_observation_sets(tmp_path, code, no_tests, expected):
    run_id = _id(10000)
    executions = () if no_tests else (_execution(run_id, failed=()),)
    _publish(tmp_path, _report(*executions))
    result = assess_publication(tmp_path, run_id, code)
    assert result.status is EvidenceStatus.COMPLETE
    assert result.outcome is expected
    assert result.diagnostics.executions == ()
    assert result.diagnostics.omitted_execution_count == 0


def test_known_failure_and_unresolved_execution_survive_incomplete_report(tmp_path):
    run_id = _id(10000)
    unresolved = _execution(run_id, 1, failed=(), missing=(Phase.CALL,))
    failed = _execution(run_id, 2, missing=(Phase.TEARDOWN,))
    _publish(tmp_path, _report(unresolved, failed, issues=(ReportIssue.WORKER_LOST,)))
    result = assess_publication(tmp_path, run_id, 2)
    assert result.status is EvidenceStatus.INCOMPLETE
    assert result.outcome is ReportOutcome.FAILED
    assert result.issues == (ReportIssue.WORKER_LOST,)
    known, unknown = result.diagnostics.executions
    assert known.outcome is ReportOutcome.FAILED
    assert known.missing_phases == (Phase.TEARDOWN,)
    assert unknown.outcome is ReportOutcome.UNKNOWN
    assert unknown.missing_phases == (Phase.CALL,)
    assert unknown.failed_phases == ()


def test_run_level_failure_retains_gap_without_inventing_execution(tmp_path):
    run_id = _id(10000)
    _publish(tmp_path, _report(issues=(ReportIssue.TEST_FAILURE_WITHOUT_EVIDENCE,)))
    result = assess_publication(tmp_path, run_id, 1)
    assert result.status is EvidenceStatus.INCOMPLETE
    assert result.outcome is ReportOutcome.FAILED
    assert result.diagnostics.executions == ()
    assert result.issues == (ReportIssue.TEST_FAILURE_WITHOUT_EVIDENCE,)


def test_failed_setup_without_call_is_complete(tmp_path):
    run_id = _id(10000)
    _publish(tmp_path, _report(_execution(run_id, failed=(Phase.SETUP,))))
    evidence = assess_publication(tmp_path, run_id, 1)
    assert evidence.status is EvidenceStatus.COMPLETE
    (observation,) = evidence.diagnostics.executions
    assert observation.complete
    assert observation.failed_phases[0].phase is Phase.SETUP


def test_native_exit_conflict_preserves_observations_but_not_complete_status(tmp_path):
    run_id = _id(10000)
    _publish(tmp_path, _report(_execution(run_id)))
    evidence = assess_publication(tmp_path, run_id, 0)
    assert evidence.status is EvidenceStatus.INCONSISTENT
    assert evidence.outcome is ReportOutcome.FAILED
    result = PytestExecutionResult(
        attempt=1, status=ProcessStatus.COMPLETED, native_exit_code=0,
        reconciliation_required=True, run_id=run_id, report_evidence=evidence,
    )
    assert result.native_exit_code == 0
    assert result.report_evidence.diagnostics.executions[0].outcome is ReportOutcome.FAILED
    assert result.reconciliation_required


@pytest.mark.parametrize("kind", ["missing", "stale", "corrupted", "coherent-invalid"])
def test_unaccepted_publication_has_no_diagnostics(tmp_path, kind):
    import hashlib
    import json

    run_id = _id(10000)
    if kind == "stale":
        other = _id(10001)
        _publish(tmp_path, _report(_execution(other), run_id=other))
    if kind in ("corrupted", "coherent-invalid"):
        directory = _publish(tmp_path, _report(_execution(run_id)))
        path = directory / "failure-evidence.json"
        document = json.loads(path.read_bytes())
        document["native_output"] = "private-source-marker"
        payload = _json_bytes(document)
        path.write_bytes(payload)
        if kind == "coherent-invalid":
            manifest = directory / "publication.json"
            record = json.loads(manifest.read_bytes())
            record["artifacts"][path.name] = hashlib.sha256(payload).hexdigest()
            manifest.write_bytes(_json_bytes(record))
    evidence = assess_publication(tmp_path, run_id, 1)
    assert evidence.status is (EvidenceStatus.INVALID if kind in ("corrupted", "coherent-invalid")
                               else EvidenceStatus.UNAVAILABLE)
    assert evidence.diagnostics is None
    assert "private-source-marker" not in evidence.model_dump_json()


def test_bounded_projection_prioritizes_known_failures_then_canonical_ids():
    run_id = _id(10000)
    unresolved = _execution(run_id, 1, failed=(), missing=(Phase.CALL,))
    failures = tuple(_execution(run_id, i) for i in range(2, MAX_DIAGNOSTIC_EXECUTIONS + 3))
    report = _report(unresolved, *reversed(failures))
    snapshot = project_diagnostic_evidence(report)
    assert len(snapshot.executions) == MAX_DIAGNOSTIC_EXECUTIONS
    assert snapshot.omitted_execution_count == 2
    assert all(observation.outcome is ReportOutcome.FAILED for observation in snapshot.executions)
    assert snapshot.executions[0].test_id == failures[0].context.test_id
    assert snapshot.executions[-1].test_id == failures[MAX_DIAGNOSTIC_EXECUTIONS - 1].context.test_id
    assert snapshot == project_diagnostic_evidence(_report(*failures, unresolved))


def _snapshot():
    run_id = _id(10000)
    return project_diagnostic_evidence(_report(_execution(run_id)))


def test_wrong_result_run_identity_rejected(tmp_path):
    run_id = _id(10000)
    _publish(tmp_path, _report(_execution(run_id)))
    evidence = assess_publication(tmp_path, run_id, 1)
    with pytest.raises(ValidationError, match="run identity"):
        PytestExecutionResult(
            attempt=1, status=ProcessStatus.COMPLETED, native_exit_code=1,
            reconciliation_required=False, run_id=new_identity(), report_evidence=evidence,
        )


@pytest.mark.parametrize("status", [EvidenceStatus.UNAVAILABLE, EvidenceStatus.INVALID])
def test_unaccepted_evidence_rejects_fabricated_observations(status):
    with pytest.raises(ValidationError):
        ReportEvidence(status=status, diagnostics=_snapshot())


@pytest.mark.parametrize("kind", ["count", "passed", "unknown", "missing-complete"])
def test_report_and_observations_must_agree(kind):
    snapshot = _snapshot()
    facts = dict(status=EvidenceStatus.COMPLETE, outcome=ReportOutcome.FAILED,
                 session_status=SessionStatus.FINISHED, coverage_verified=True,
                 execution_count=1, diagnostics=snapshot)
    if kind == "count":
        facts["execution_count"] = 0
    elif kind == "passed":
        facts["outcome"] = ReportOutcome.PASSED
    elif kind == "unknown":
        facts.update(status=EvidenceStatus.INCOMPLETE, outcome=ReportOutcome.UNKNOWN)
    else:
        run_id = _id(10000)
        facts["diagnostics"] = project_diagnostic_evidence(
            _report(_execution(run_id, missing=(Phase.TEARDOWN,)))
        )
    with pytest.raises(ValidationError):
        ReportEvidence(**facts)


@pytest.mark.parametrize("change", [
    {"phase": "call"},
    {"duration_ms": True},
    {"duration_ms": MAX_DURATION_MS + 1},
    {"categories": ()},
    {"categories": (ErrorCategory.ASSERTION,) * (MAX_FAILURE_MEMBERS + 1)},
    {"categories": ("assertion",)},
    {"truncated": 1},
    {"raw_exception": "private"},
])
def test_failed_phase_contract_is_strict_and_bounded(change):
    phase = _snapshot().executions[0].failed_phases[0]
    with pytest.raises(ValidationError):
        FailedPhaseObservation.model_validate(phase.model_dump() | change)


@pytest.mark.parametrize("kind", ["duplicate", "overlap", "order", "unknown", "passed", "same-id"])
def test_execution_rejects_contradictory_observations(kind):
    item = _snapshot().executions[0]
    data = item.model_dump()
    if kind == "duplicate":
        data["failed_phases"] = item.failed_phases * 2
    elif kind == "overlap":
        data["missing_phases"] = (Phase.CALL,)
    elif kind == "order":
        data["missing_phases"] = (Phase.TEARDOWN, Phase.SETUP)
    elif kind == "unknown":
        data["outcome"] = ReportOutcome.UNKNOWN
    elif kind == "passed":
        data["outcome"] = ReportOutcome.PASSED
    else:
        data["test_id"] = item.worker_id
    with pytest.raises(ValidationError):
        DiagnosticExecution.model_validate(data)


@pytest.mark.parametrize("kind", ["duplicate", "collision", "omissions", "extra", "untyped-id"])
def test_snapshot_rejects_invalid_identity_and_omission_claims(kind):
    snapshot = _snapshot()
    data = snapshot.model_dump()
    if kind == "duplicate":
        data["executions"] = snapshot.executions * 2
    elif kind == "collision":
        data["run_id"] = snapshot.executions[0].worker_id
    elif kind == "omissions":
        data["omitted_execution_count"] = 1
    elif kind == "extra":
        data["triage_approved"] = True
    else:
        data["run_id"] = str(snapshot.run_id)
    with pytest.raises(ValidationError):
        DiagnosticSnapshot.model_validate(data)


def test_snapshot_and_nested_records_are_immutable():
    snapshot = _snapshot()
    with pytest.raises(ValidationError):
        snapshot.omitted_execution_count = 7
    with pytest.raises(ValidationError):
        snapshot.executions[0].outcome = ReportOutcome.PASSED
    with pytest.raises(ValidationError):
        snapshot.executions[0].failed_phases[0].truncated = True


def test_projection_requires_safe_report_instance():
    with pytest.raises(TypeError):
        project_diagnostic_evidence({"run_id": _id(10000)})
