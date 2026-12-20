"""Offline validation of run-owned publications and adapter evidence summaries."""

import hashlib
import json

import pytest
from pydantic import ValidationError

from exercises.agentic_qa import pytest_adapter
from exercises.agentic_qa.process_runner import ProcessOutcome, ProcessStatus
from exercises.agentic_qa.pytest_adapter import PytestExecutionRejected, PytestExecutionResult, PytestRejectionKind
from exercises.agentic_qa.report_evidence import EvidenceStatus, ReportEvidence, assess_publication
from exercises.diagnostics.context import (
    RUN_ID_COLLISION_EXIT_CODE,
    DiagnosticContext,
    new_identity,
    restore_identity,
)
from exercises.diagnostics.events import Phase
from exercises.diagnostics.failures import summarize_failure
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome
from exercises.diagnostics.publication_validation import PublicationValidationError, read_publication
from exercises.diagnostics.reporting import ExecutionEvidence, ReportIssue, ReportOutcome, SafeRunReport, SessionStatus
from exercises.diagnostics.report_storage import RunReportStorage, _json_bytes
from test_agentic_pytest_adapter import (
    SEQUENTIAL,
    _grant,
    boundary,
    executing,
    workflow_fixture,
)


def _report(run_id, *, failed=False, coverage=True, missing=False):
    context = DiagnosticContext(run_id, new_identity(), new_identity())
    phases = [PhaseEvent(Phase.SETUP, PhaseOutcome.PASSED, 2, context=context)]
    if not missing:
        phases.append(
            PhaseEvent(
                Phase.CALL,
                PhaseOutcome.FAILED if failed else PhaseOutcome.PASSED,
                3,
                failure=summarize_failure(AssertionError("private assertion")) if failed else None,
                context=context,
            )
        )
    phases.append(PhaseEvent(Phase.TEARDOWN, PhaseOutcome.PASSED, 1, context=context))
    return SafeRunReport(
        run_id, (ExecutionEvidence(context, tuple(phases)),), SessionStatus.FINISHED, coverage
    )


def _publish(root, report, *, failure_evidence=True):
    with RunReportStorage.allocate(root, report.run_id) as storage:
        storage.publish(report, failure_evidence=failure_evidence)
    return root / ".qa-reports" / report.run_id.hex


def _replace_payload(directory, name, payload, *, refresh_digest=True):
    (directory / name).write_bytes(payload)
    if refresh_digest:
        manifest_path = directory / "publication.json"
        manifest = json.loads(manifest_path.read_bytes())
        manifest["artifacts"][name] = hashlib.sha256(payload).hexdigest()
        manifest_path.write_bytes(_json_bytes(manifest))


@pytest.mark.parametrize(("failed", "code", "outcome"), [(False, 0, ReportOutcome.PASSED), (True, 1, ReportOutcome.FAILED)])
def test_valid_passing_and_failing_publications(tmp_path, failed, code, outcome):
    run_id = new_identity()
    _publish(tmp_path, _report(run_id, failed=failed))

    evidence = assess_publication(tmp_path, run_id, code)

    assert evidence.status is EvidenceStatus.COMPLETE
    assert evidence.outcome is outcome
    assert evidence.execution_count == 1
    assert evidence.coverage_verified
    assert "private assertion" not in evidence.model_dump_json()


def test_missing_or_unfinalized_identity_does_not_adopt_a_different_run(tmp_path):
    stale_id = new_identity()
    expected_id = new_identity()
    _publish(tmp_path, _report(stale_id))

    assert assess_publication(tmp_path, expected_id, 0).status is EvidenceStatus.UNAVAILABLE

    with RunReportStorage.allocate(tmp_path, expected_id):
        assert assess_publication(tmp_path, expected_id, 0).status is EvidenceStatus.UNAVAILABLE
    evidence = assess_publication(tmp_path, expected_id, 0)
    assert evidence.status is EvidenceStatus.UNAVAILABLE
    assert evidence.outcome is None


@pytest.mark.parametrize("kind", ["digest-mismatch", "bad-json", "duplicate-key", "report-version", "derived-field", "wrong-type", "extra-field", "wrong-run"])
def test_invalid_reports_are_rejected_even_with_a_recomputed_digest(tmp_path, kind):
    run_id = new_identity()
    directory = _publish(tmp_path, _report(run_id))
    report_path = directory / "report.json"
    original = report_path.read_bytes()
    if kind == "digest-mismatch":
        _replace_payload(directory, report_path.name, original + b" ", refresh_digest=False)
    elif kind == "bad-json":
        _replace_payload(directory, report_path.name, b'{"private-marker":')
    elif kind == "duplicate-key":
        duplicate = b'{"schema_version":1,' + original[1:]
        _replace_payload(directory, report_path.name, duplicate)
    else:
        altered = json.loads(original)
        if kind == "report-version":
            altered["schema_version"] = 2
        elif kind == "derived-field":
            altered["executions"][0]["outcome"] = "failed"
        elif kind == "wrong-type":
            altered["executions"][0]["complete"] = 1
        elif kind == "extra-field":
            altered["private-marker"] = "unexpected data"
        elif kind == "wrong-run":
            altered["run_id"] = new_identity().hex
        _replace_payload(directory, report_path.name, _json_bytes(altered))

    evidence = assess_publication(tmp_path, run_id, 0)
    assert evidence.status is EvidenceStatus.INVALID
    assert evidence.outcome is None
    assert "private-marker" not in evidence.model_dump_json()


@pytest.mark.parametrize("kind", ["different-outcome", "unsupported-version", "extra-field"])
def test_failure_attachment_must_match_the_report_projection(tmp_path, kind):
    run_id = new_identity()
    directory = _publish(tmp_path, _report(run_id, failed=True))
    attachment = json.loads((directory / "failure-evidence.json").read_bytes())
    if kind == "different-outcome":
        attachment["outcome"] = "passed"
    elif kind == "unsupported-version":
        attachment["schema_version"] = 2
    else:
        attachment["native_output"] = "private"
    _replace_payload(directory, "failure-evidence.json", _json_bytes(attachment))

    assert assess_publication(tmp_path, run_id, 1).status is EvidenceStatus.INVALID


@pytest.mark.parametrize(
    ("coverage", "missing"), [(False, False), (True, True)]
)
def test_valid_but_incomplete_evidence_cannot_pass(tmp_path, coverage, missing):
    run_id = new_identity()
    _publish(tmp_path, _report(run_id, coverage=coverage, missing=missing))

    evidence = assess_publication(tmp_path, run_id, 0)

    assert evidence.status is EvidenceStatus.INCOMPLETE
    assert evidence.outcome is ReportOutcome.UNKNOWN


@pytest.mark.parametrize(("failed", "code"), [(False, 1), (True, 0), (False, -9)])
def test_complete_evidence_inconsistent_with_native_exit_is_not_accepted(tmp_path, failed, code):
    run_id = new_identity()
    _publish(tmp_path, _report(run_id, failed=failed))

    evidence = assess_publication(tmp_path, run_id, code)

    assert evidence.status is EvidenceStatus.INCONSISTENT


@pytest.mark.parametrize("change", ["version-one", "extra-file", "missing-artifact", "bad-owner", "hard-link"])
def test_publication_requires_exact_inventory_and_owned_file_identity(tmp_path, change):
    run_id = new_identity()
    directory = _publish(tmp_path, _report(run_id), failure_evidence=change != "version-one")
    if change == "extra-file":
        (directory / "native.log").write_bytes(b"private raw bytes")
    elif change == "missing-artifact":
        (directory / "failure-evidence.json").unlink()
    elif change == "bad-owner":
        owner = {"run_id": new_identity().hex, "storage_version": 1}
        (directory / "owner.json").write_bytes(_json_bytes(owner))
    elif change == "hard-link":
        (tmp_path / "outside-hardlink").hardlink_to(directory / "report.json")

    assert assess_publication(tmp_path, run_id, 0).status is EvidenceStatus.INVALID


def test_snapshot_reader_honors_payload_bounds_and_active_storage_lock(tmp_path):
    run_id = new_identity()
    report = _report(run_id)
    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        storage.publish(report, failure_evidence=True)
        assert assess_publication(tmp_path, run_id, 0).status is EvidenceStatus.UNAVAILABLE

    with pytest.raises(PublicationValidationError, match="size exceeded"):
        read_publication(tmp_path, run_id, report_limit=32)


def test_adapter_binds_identity_and_preserves_native_code_when_evidence_is_invalid(
    boundary, executing, monkeypatch
):
    build, authorizations, runner = boundary
    workflow, checkpoint, checkpoint_path = executing

    def run(invocation):
        assert invocation.argv[-2] == "--qa-run-id"
        run_id = restore_identity(invocation.argv[-1])
        directory = _publish(invocation.cwd, _report(run_id, failed=True))
        (directory / "failure-evidence.json").write_bytes(b'{"private-marker": true}')
        return ProcessOutcome(status=ProcessStatus.COMPLETED, native_exit_code=1, cleanup_confirmed=False)

    monkeypatch.setattr(runner, "run", run)
    result = build().execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))

    assert result.native_exit_code == 1
    assert result.status is ProcessStatus.COMPLETED
    assert result.attempt == 1
    assert result.reconciliation_required
    assert result.report_evidence.status is EvidenceStatus.INVALID
    assert "private-marker" not in result.model_dump_json()
    assert workflow.recover() == checkpoint


def test_adapter_rejects_preexisting_run_identity_without_spending_attempt(
    boundary, executing, monkeypatch
):
    build, authorizations, runner = boundary
    _, checkpoint, checkpoint_path = executing
    run_id = new_identity()
    directory = _publish(checkpoint_path.parent, _report(run_id))
    original = (directory / "report.json").read_bytes()
    monkeypatch.setattr(pytest_adapter, "new_identity", lambda: run_id)
    adapter = build()

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))

    assert error.value.kind is PytestRejectionKind.REPORT_RUN_COLLISION
    assert adapter.attempts_used == 0
    assert runner.invocations == []
    assert (directory / "report.json").read_bytes() == original


def test_adapter_never_adopts_identity_created_during_a_launch_collision(boundary, executing, monkeypatch):
    build, authorizations, runner = boundary
    _, checkpoint, _ = executing

    def run(invocation):
        run_id = restore_identity(invocation.argv[-1])
        _publish(invocation.cwd, _report(run_id))
        return ProcessOutcome(
            status=ProcessStatus.COMPLETED, native_exit_code=RUN_ID_COLLISION_EXIT_CODE, cleanup_confirmed=True
        )

    monkeypatch.setattr(runner, "run", run)
    result = build().execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))

    assert result.report_evidence.status is EvidenceStatus.INVALID
    assert result.report_evidence.outcome is None
    assert result.native_exit_code == RUN_ID_COLLISION_EXIT_CODE


def test_untrusted_proposal_cannot_supply_report_identity(boundary, executing):
    build, authorizations, runner = boundary
    _, checkpoint, _ = executing
    adapter = build()

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(
            SEQUENTIAL.model_dump() | {"run_id": new_identity().hex},
            authorization_id=_grant(authorizations, checkpoint),
        )

    assert error.value.kind is PytestRejectionKind.INVALID_PROPOSAL
    assert adapter.attempts_used == 0
    assert runner.invocations == []


_COMPLETE_FACTS = {
    "outcome": ReportOutcome.PASSED,
    "session_status": SessionStatus.FINISHED,
    "coverage_verified": True,
    "execution_count": 1,
}


@pytest.mark.parametrize("status", [EvidenceStatus.UNAVAILABLE, EvidenceStatus.INVALID])
@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("outcome", ReportOutcome.FAILED),
        ("session_status", SessionStatus.UNKNOWN),
        ("coverage_verified", True),
        ("execution_count", 1),
        ("issues", (ReportIssue.WORKER_LOST,)),
    ],
)
def test_unaccepted_report_evidence_rejects_every_report_fact(status, field, value):
    with pytest.raises(ValidationError, match="cannot contain report facts"):
        ReportEvidence.model_validate({"status": status, field: value})


@pytest.mark.parametrize(
    "status", [EvidenceStatus.INCOMPLETE, EvidenceStatus.COMPLETE, EvidenceStatus.INCONSISTENT]
)
@pytest.mark.parametrize("field", ["outcome", "session_status"])
def test_available_report_evidence_requires_outcome_and_session(status, field):
    with pytest.raises(ValidationError, match="requires a report outcome and session status"):
        ReportEvidence.model_validate(_COMPLETE_FACTS | {"status": status, field: None})


@pytest.mark.parametrize("status", [EvidenceStatus.COMPLETE, EvidenceStatus.INCONSISTENT])
@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("session_status", SessionStatus.INTERRUPTED),
        ("coverage_verified", False),
        ("issues", (ReportIssue.MISSING_PROJECTION,)),
        ("outcome", ReportOutcome.UNKNOWN),
    ],
)
def test_complete_report_facts_require_finished_covered_issue_free_evidence(status, field, value):
    with pytest.raises(ValidationError, match="Complete report facts require"):
        ReportEvidence.model_validate(_COMPLETE_FACTS | {"status": status, field: value})


@pytest.mark.parametrize("outcome", [ReportOutcome.PASSED, ReportOutcome.NO_TESTS, ReportOutcome.SKIPPED])
def test_incomplete_evidence_rejects_unsupported_outcomes(outcome):
    with pytest.raises(ValidationError, match="requires an unknown or failed outcome"):
        ReportEvidence(
            status=EvidenceStatus.INCOMPLETE, outcome=outcome, session_status=SessionStatus.FINISHED
        )


@pytest.mark.parametrize("status", [EvidenceStatus.COMPLETE, EvidenceStatus.INCONSISTENT])
@pytest.mark.parametrize(
    ("outcome", "count"),
    [(ReportOutcome.PASSED, 0), (ReportOutcome.FAILED, 0), (ReportOutcome.NO_TESTS, 1)],
)
def test_complete_report_facts_require_consistent_execution_count(status, outcome, count):
    with pytest.raises(ValidationError, match="Execution count does not match"):
        ReportEvidence.model_validate(
            _COMPLETE_FACTS | {"status": status, "outcome": outcome, "execution_count": count}
        )


@pytest.mark.parametrize(
    "status", [EvidenceStatus.INCOMPLETE, EvidenceStatus.COMPLETE, EvidenceStatus.INCONSISTENT]
)
def test_available_evidence_requires_a_run_identity(status):
    facts = ReportEvidence.model_validate(
        _COMPLETE_FACTS | {
            "status": status,
            "outcome": ReportOutcome.UNKNOWN if status is EvidenceStatus.INCOMPLETE else ReportOutcome.PASSED,
        }
    )
    with pytest.raises(ValidationError, match="requires a run ID"):
        PytestExecutionResult(
            attempt=1, status=ProcessStatus.COMPLETED, native_exit_code=0,
            reconciliation_required=False, report_evidence=facts,
        )


@pytest.mark.parametrize(
    "status", [ProcessStatus.TIMED_OUT, ProcessStatus.LAUNCH_FAILED, ProcessStatus.SUPERVISION_FAILED]
)
def test_available_evidence_requires_a_completed_process(status):
    facts = ReportEvidence(
        status=EvidenceStatus.INCOMPLETE,
        outcome=ReportOutcome.UNKNOWN,
        session_status=SessionStatus.INTERRUPTED,
    )
    with pytest.raises(ValidationError, match="requires a run ID and completed process"):
        PytestExecutionResult(
            attempt=1, status=status, native_exit_code=None,
            reconciliation_required=True, run_id=new_identity(), report_evidence=facts,
        )


@pytest.mark.parametrize(
    ("status", "outcome", "code", "count"),
    [
        (EvidenceStatus.COMPLETE, ReportOutcome.PASSED, 1, 1),
        (EvidenceStatus.COMPLETE, ReportOutcome.FAILED, 0, 1),
        (EvidenceStatus.COMPLETE, ReportOutcome.NO_TESTS, 0, 0),
        (EvidenceStatus.INCONSISTENT, ReportOutcome.PASSED, 0, 1),
        (EvidenceStatus.INCONSISTENT, ReportOutcome.FAILED, 1, 1),
        (EvidenceStatus.INCONSISTENT, ReportOutcome.NO_TESTS, 5, 0),
    ],
)
def test_execution_result_rejects_status_that_conflicts_with_native_exit(status, outcome, code, count):
    facts = ReportEvidence.model_validate(
        _COMPLETE_FACTS | {"status": status, "outcome": outcome, "execution_count": count}
    )
    with pytest.raises(ValidationError, match="disagrees with the native exit-code comparison"):
        PytestExecutionResult(
            attempt=1, status=ProcessStatus.COMPLETED, native_exit_code=code,
            reconciliation_required=False, run_id=new_identity(), report_evidence=facts,
        )


@pytest.mark.parametrize(
    ("facts", "code"),
    [
        (ReportEvidence(status=EvidenceStatus.COMPLETE, **_COMPLETE_FACTS), 0),
        (
            ReportEvidence.model_validate(
                _COMPLETE_FACTS | {"status": EvidenceStatus.COMPLETE, "outcome": ReportOutcome.FAILED}
            ),
            1,
        ),
        (
            ReportEvidence.model_validate(
                _COMPLETE_FACTS | {
                    "status": EvidenceStatus.COMPLETE, "outcome": ReportOutcome.NO_TESTS, "execution_count": 0,
                }
            ),
            5,
        ),
        (ReportEvidence(status=EvidenceStatus.INCONSISTENT, **_COMPLETE_FACTS), 1),
        (
            ReportEvidence(
                status=EvidenceStatus.INCOMPLETE,
                outcome=ReportOutcome.FAILED,
                session_status=SessionStatus.INTERRUPTED,
            ),
            2,
        ),
    ],
)
def test_valid_evidence_preserves_native_outcome_and_reconciliation(facts, code):
    run_id = new_identity()
    result = PytestExecutionResult(
        attempt=2, status=ProcessStatus.COMPLETED, native_exit_code=code,
        reconciliation_required=True, run_id=run_id, report_evidence=facts,
    )

    assert result.report_evidence == facts
    assert result.native_exit_code == code
    assert result.reconciliation_required
    assert result.run_id == run_id
