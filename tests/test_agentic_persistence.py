"""Verify local workflow recovery without external services or execution."""

import json
from pathlib import Path
from traceback import format_exception
from uuid import uuid4

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.persistence import (
    CheckpointError,
    CheckpointErrorKind,
    TransitionRecord,
    WorkflowCheckpoint,
    WorkflowLimits,
    load_checkpoint,
    new_workflow_checkpoint,
    requires_approval,
    save_checkpoint,
)
from exercises.agentic_qa.quality_gates import (
    CoverageEvidence,
    ExecutionEvidence,
    GateEvidence,
    RequirementsEvidence,
    RiskPlanningEvidence,
    TriageEvidence,
)
from exercises.agentic_qa.workflow import (
    TransitionRequest,
    WorkflowEvent,
    WorkflowPhase,
    WorkflowState,
    WorkflowStatus,
)

REQUIREMENTS_READY = RequirementsEvidence(
    requirements_analyzed=True, required_ambiguities_resolved=True
)
RISK_READY = RiskPlanningEvidence(risk_assessment_complete=True, required_test_data_ready=True)
LIMITS = WorkflowLimits(max_rollbacks=2, max_reexecutions=2)


def _record(
    checkpoint: WorkflowCheckpoint,
    event: WorkflowEvent,
    target: WorkflowPhase,
    evidence: GateEvidence | None = None,
    *,
    status: WorkflowStatus = WorkflowStatus.ACTIVE,
) -> TransitionRecord:
    return TransitionRecord(
        revision=checkpoint.revision + 1,
        request=TransitionRequest(state=checkpoint.state, event=event),
        target=WorkflowState(phase=target, status=status),
        evidence=evidence,
        approval_id=uuid4() if requires_approval(event) else None,
    )


def _risk_planning(initial: WorkflowCheckpoint) -> WorkflowCheckpoint:
    return initial.append_transition(
        _record(
            initial,
            WorkflowEvent.REQUEST_RISK_PLANNING,
            WorkflowPhase.RISK_PLANNING,
            REQUIREMENTS_READY,
        )
    )


def _test_design(risk: WorkflowCheckpoint) -> WorkflowCheckpoint:
    return risk.append_transition(
        _record(risk, WorkflowEvent.REQUEST_TEST_DESIGN, WorkflowPhase.TEST_DESIGN, RISK_READY)
    )


def _finalized(initial: WorkflowCheckpoint) -> WorkflowCheckpoint:
    checkpoint = _test_design(_risk_planning(initial))
    for event, phase, evidence in (
        (
            WorkflowEvent.REQUEST_EXECUTION,
            WorkflowPhase.EXECUTION,
            CoverageEvidence(required_coverage_mapped=True, required_coverage_approved=True),
        ),
        (
            WorkflowEvent.REQUEST_TRIAGE,
            WorkflowPhase.TRIAGE,
            ExecutionEvidence(execution_evidence_validated=True, actual_outcomes_preserved=True),
        ),
        (
            WorkflowEvent.REQUEST_CLOSURE,
            WorkflowPhase.CLOSURE,
            TriageEvidence(
                required_dispositions_documented=True,
                unresolved_findings_documented=True,
                evidence_gaps_documented=True,
            ),
        ),
    ):
        checkpoint = checkpoint.append_transition(_record(checkpoint, event, phase, evidence))
    return checkpoint.append_transition(
        _record(
            checkpoint,
            WorkflowEvent.FINALIZE_CLOSURE,
            WorkflowPhase.CLOSURE,
            status=WorkflowStatus.FINALIZED,
        )
    )


def _write_document(path: Path, document: dict) -> None:
    path.write_text(json.dumps(document), encoding="utf-8")


def test_new_checkpoints_start_active_at_requirements_with_unique_identities():
    initial = new_workflow_checkpoint(LIMITS)

    assert initial.schema_version == 2
    assert initial.limits == LIMITS
    assert initial.workflow_id.version == 4
    assert initial.workflow_id != new_workflow_checkpoint(LIMITS).workflow_id
    assert initial.state == WorkflowState(phase=WorkflowPhase.REQUIREMENTS)
    assert initial.revision == 0
    assert initial.history == ()


def test_initial_checkpoint_round_trips(tmp_path):
    path = tmp_path / "workflow.json"
    initial = new_workflow_checkpoint(LIMITS)

    save_checkpoint(path, initial, expected_revision=None)

    assert load_checkpoint(path) == initial
    assert list(tmp_path.iterdir()) == [path]


def test_multi_transition_recovery_replays_forward_gates_and_feedback(tmp_path):
    path = tmp_path / "workflow.json"
    initial = new_workflow_checkpoint(LIMITS)
    risk = _risk_planning(initial)
    feedback = risk.append_transition(
        _record(risk, WorkflowEvent.SPECIFICATION_GAP_FOUND, WorkflowPhase.REQUIREMENTS)
    )
    revised = _test_design(_risk_planning(feedback))

    save_checkpoint(path, initial, expected_revision=None)
    save_checkpoint(path, risk, expected_revision=0)
    save_checkpoint(path, revised, expected_revision=1)

    recovered = load_checkpoint(path)
    assert recovered == revised
    assert recovered.revision == 4
    assert [record.revision for record in recovered.history] == [1, 2, 3, 4]
    assert recovered.state.phase is WorkflowPhase.TEST_DESIGN
    assert recovered.history[1].evidence is None
    document = json.loads(path.read_text(encoding="utf-8"))
    assert set(document["history"][0]) == {"revision", "request", "target", "evidence", "approval_id"}
    assert document["history"][0]["evidence"] == REQUIREMENTS_READY.model_dump()


def test_finalized_workflow_recovers_with_all_five_forward_gates(tmp_path):
    path = tmp_path / "workflow.json"
    initial = new_workflow_checkpoint(LIMITS)
    finalized = _finalized(initial)

    save_checkpoint(path, initial, expected_revision=None)
    save_checkpoint(path, finalized, expected_revision=0)

    recovered = load_checkpoint(path)
    assert recovered == finalized
    assert recovered.revision == 6
    assert recovered.history[-2].target.status is WorkflowStatus.ACTIVE
    assert recovered.state == WorkflowState(
        phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.FINALIZED
    )


@pytest.mark.parametrize(
    ("location", "value", "kind"),
    [
        (("revision",), True, CheckpointErrorKind.INVALID_CHECKPOINT),
        (("revision",), "2", CheckpointErrorKind.INVALID_CHECKPOINT),
        (("revision",), 1, CheckpointErrorKind.INVALID_HISTORY),
        (("history", 1, "revision"), 1, CheckpointErrorKind.INVALID_HISTORY),
        (("history", 1, "revision"), 3, CheckpointErrorKind.INVALID_HISTORY),
        (("history", 1, "request", "state", "phase"), "requirements", CheckpointErrorKind.INVALID_HISTORY),
        (("history", 1, "target", "phase"), "execution", CheckpointErrorKind.INVALID_HISTORY),
        (("history", 1, "request", "event"), "request_execution", CheckpointErrorKind.INVALID_HISTORY),
        (("history", 1, "request", "event"), "unrecognized_event", CheckpointErrorKind.INVALID_CHECKPOINT),
        (("state", "phase"), "requirements", CheckpointErrorKind.INVALID_HISTORY),
        (("workflow_id",), "private-invalid-id", CheckpointErrorKind.INVALID_CHECKPOINT),
    ],
)
def test_recovery_rejects_malformed_and_inconsistent_history(tmp_path, location, value, kind):
    path = tmp_path / "workflow.json"
    checkpoint = _test_design(_risk_planning(new_workflow_checkpoint(LIMITS)))
    document = checkpoint.model_dump(mode="json")
    container = document
    for key in location[:-1]:
        container = container[key]
    container[location[-1]] = value
    _write_document(path, document)

    with pytest.raises(CheckpointError) as error:
        load_checkpoint(path)

    assert error.value.kind is kind
    assert str(error.value) == f"Workflow checkpoint rejected ({kind.value})."


def test_recovery_rejects_revision_zero_outside_active_requirements(tmp_path):
    path = tmp_path / "workflow.json"
    document = new_workflow_checkpoint(LIMITS).model_dump(mode="json")
    document["state"]["phase"] = "risk_planning"
    _write_document(path, document)

    with pytest.raises(CheckpointError) as error:
        load_checkpoint(path)

    assert error.value.kind is CheckpointErrorKind.INVALID_HISTORY


def test_recovery_rejects_a_transition_after_finalization(tmp_path):
    path = tmp_path / "workflow.json"
    finalized = _finalized(new_workflow_checkpoint(LIMITS))
    document = finalized.model_dump(mode="json")
    extra = _record(
        finalized,
        WorkflowEvent.FINALIZE_CLOSURE,
        WorkflowPhase.CLOSURE,
        status=WorkflowStatus.FINALIZED,
    )
    document["history"].append(extra.model_dump(mode="json"))
    document["revision"] += 1
    _write_document(path, document)

    with pytest.raises(CheckpointError) as error:
        load_checkpoint(path)

    assert error.value.kind is CheckpointErrorKind.INVALID_HISTORY


@pytest.mark.parametrize(
    ("evidence", "error_kind"),
    [
        (None, CheckpointErrorKind.GATE_BLOCKED),
        (RISK_READY.model_dump(), CheckpointErrorKind.GATE_BLOCKED),
        (
            {"requirements_analyzed": True, "required_ambiguities_resolved": False},
            CheckpointErrorKind.GATE_BLOCKED,
        ),
        ({"requirements_analyzed": True}, CheckpointErrorKind.INVALID_CHECKPOINT),
        (
            {"requirements_analyzed": True, "required_ambiguities_resolved": "true"},
            CheckpointErrorKind.INVALID_CHECKPOINT,
        ),
    ],
)
def test_recovery_validates_earlier_gate_evidence_even_when_latest_gate_is_ready(
    tmp_path, evidence, error_kind
):
    path = tmp_path / "workflow.json"
    checkpoint = _test_design(_risk_planning(new_workflow_checkpoint(LIMITS)))
    document = checkpoint.model_dump(mode="json")
    document["history"][0]["evidence"] = evidence
    _write_document(path, document)

    with pytest.raises(CheckpointError) as error:
        load_checkpoint(path)

    assert error.value.kind is error_kind


def test_serialized_gate_decisions_cannot_override_the_stored_facts(tmp_path):
    path = tmp_path / "workflow.json"
    document = _risk_planning(new_workflow_checkpoint(LIMITS)).model_dump(mode="json")
    document["history"][0]["evidence"] = None
    document["history"][0]["gate_decision"] = "satisfied"
    _write_document(path, document)

    with pytest.raises(CheckpointError) as error:
        load_checkpoint(path)

    assert error.value.kind is CheckpointErrorKind.INVALID_CHECKPOINT


@pytest.mark.parametrize(
    ("version", "kind"),
    [
        (1, CheckpointErrorKind.UNSUPPORTED_VERSION),
        (3, CheckpointErrorKind.UNSUPPORTED_VERSION),
        (True, CheckpointErrorKind.INVALID_CHECKPOINT),
        ("1", CheckpointErrorKind.INVALID_CHECKPOINT),
    ],
)
def test_load_rejects_unsupported_or_malformed_schema_versions(tmp_path, version, kind):
    path = tmp_path / "workflow.json"
    document = new_workflow_checkpoint(LIMITS).model_dump(mode="json")
    document["schema_version"] = version
    _write_document(path, document)

    with pytest.raises(CheckpointError) as error:
        load_checkpoint(path)

    assert error.value.kind is kind


@pytest.mark.parametrize(
    "raw",
    [
        pytest.param(b'{"private-marker":', id="malformed"),
        pytest.param(b"{} {}", id="trailing"),
        pytest.param(b'{"private-marker": 1, "private-marker": 2}', id="duplicate"),
        pytest.param(b'{"state": {"phase": "requirements", "phase": "triage"}}', id="nested-duplicate"),
        pytest.param(b'{"revision": NaN}', id="nan"),
        pytest.param(b'{"revision": Infinity}', id="infinity"),
        pytest.param(b'{"revision": 1e400}', id="overflow"),
        pytest.param(b"\xff", id="invalid-utf8"),
    ],
)
def test_strict_json_recovery_is_sanitized(tmp_path, raw):
    path = tmp_path / "private-marker.json"
    path.write_bytes(raw)

    with pytest.raises(CheckpointError) as error:
        load_checkpoint(path)

    assert error.value.kind is CheckpointErrorKind.INVALID_JSON
    assert error.value.__cause__ is error.value.__context__ is None
    assert "private-marker" not in "".join(format_exception(error.value))


@pytest.mark.parametrize("expected_revision", [None, 0, 2])
def test_save_rejects_stale_revision_without_touching_file(tmp_path, expected_revision):
    path = tmp_path / "workflow.json"
    initial = new_workflow_checkpoint(LIMITS)
    risk = _risk_planning(initial)
    save_checkpoint(path, initial, expected_revision=None)
    save_checkpoint(path, risk, expected_revision=0)
    original = path.read_bytes()

    with pytest.raises(CheckpointError) as error:
        save_checkpoint(path, _test_design(risk), expected_revision=expected_revision)

    assert error.value.kind is CheckpointErrorKind.STALE_REVISION
    assert path.read_bytes() == original


def test_save_refuses_equal_revision_even_when_expected_revision_matches(tmp_path):
    path = tmp_path / "workflow.json"
    initial = new_workflow_checkpoint(LIMITS)
    save_checkpoint(path, initial, expected_revision=None)

    with pytest.raises(CheckpointError) as error:
        save_checkpoint(path, initial, expected_revision=0)

    assert error.value.kind is CheckpointErrorKind.STALE_REVISION
    assert load_checkpoint(path) == initial


@pytest.mark.parametrize("expected_revision", [True, -1])
def test_invalid_expected_revision_is_not_accepted(tmp_path, expected_revision):
    path = tmp_path / "workflow.json"

    with pytest.raises(CheckpointError) as error:
        save_checkpoint(path, new_workflow_checkpoint(LIMITS), expected_revision=expected_revision)

    assert error.value.kind is CheckpointErrorKind.INVALID_EXPECTED_REVISION
    assert not path.exists()


def test_initial_save_cannot_start_with_nonzero_history(tmp_path):
    path = tmp_path / "workflow.json"

    with pytest.raises(CheckpointError) as error:
        save_checkpoint(path, _risk_planning(new_workflow_checkpoint(LIMITS)), expected_revision=None)

    assert error.value.kind is CheckpointErrorKind.STALE_REVISION
    assert not path.exists()


def test_save_rejects_a_different_workflow_identity(tmp_path):
    path = tmp_path / "workflow.json"
    initial = new_workflow_checkpoint(LIMITS)
    save_checkpoint(path, initial, expected_revision=None)
    unrelated = _risk_planning(new_workflow_checkpoint(LIMITS))

    with pytest.raises(CheckpointError) as error:
        save_checkpoint(path, unrelated, expected_revision=0)

    assert error.value.kind is CheckpointErrorKind.WORKFLOW_MISMATCH
    assert load_checkpoint(path) == initial


def test_save_rejects_rewritten_history_even_if_alternate_history_replays(tmp_path):
    path = tmp_path / "workflow.json"
    initial = new_workflow_checkpoint(LIMITS)
    risk = _risk_planning(initial)
    stored = _test_design(risk)
    feedback = risk.append_transition(
        _record(risk, WorkflowEvent.SPECIFICATION_GAP_FOUND, WorkflowPhase.REQUIREMENTS)
    )
    alternate = _risk_planning(feedback)
    save_checkpoint(path, initial, expected_revision=None)
    save_checkpoint(path, stored, expected_revision=0)

    with pytest.raises(CheckpointError) as error:
        save_checkpoint(path, alternate, expected_revision=2)

    assert error.value.kind is CheckpointErrorKind.HISTORY_MISMATCH
    assert load_checkpoint(path) == stored


def test_missing_checkpoint_is_reported_and_update_does_not_recreate_it(tmp_path):
    path = tmp_path / "workflow.json"

    with pytest.raises(CheckpointError) as load_error:
        load_checkpoint(path)
    with pytest.raises(CheckpointError) as save_error:
        save_checkpoint(path, _risk_planning(new_workflow_checkpoint(LIMITS)), expected_revision=0)

    assert load_error.value.kind is CheckpointErrorKind.NOT_FOUND
    assert save_error.value.kind is CheckpointErrorKind.STALE_REVISION
    assert not path.exists()


def test_an_existing_malformed_checkpoint_is_not_overwritten(tmp_path):
    path = tmp_path / "workflow.json"
    original = b'{"incomplete":'
    path.write_bytes(original)

    with pytest.raises(CheckpointError) as error:
        save_checkpoint(path, new_workflow_checkpoint(LIMITS), expected_revision=None)

    assert error.value.kind is CheckpointErrorKind.INVALID_JSON
    assert path.read_bytes() == original


@pytest.mark.parametrize("existing", [False, True])
def test_failed_atomic_replacement_cleans_up_and_preserves_destination(tmp_path, monkeypatch, existing):
    path = tmp_path / "workflow.json"
    initial = new_workflow_checkpoint(LIMITS)
    if existing:
        save_checkpoint(path, initial, expected_revision=None)
    previous = path.read_bytes() if existing else None

    def fail_replace(temporary, destination):
        assert temporary.parent == path.parent
        assert temporary != path
        assert destination == path
        assert json.loads(temporary.read_text(encoding="utf-8"))["workflow_id"] == str(
            initial.workflow_id
        )
        raise OSError("private-filesystem-marker")

    monkeypatch.setattr(Path, "replace", fail_replace)
    with pytest.raises(CheckpointError) as error:
        save_checkpoint(
            path,
            _risk_planning(initial) if existing else initial,
            expected_revision=0 if existing else None,
        )

    assert error.value.kind is CheckpointErrorKind.WRITE_FAILED
    assert error.value.__cause__ is error.value.__context__ is None
    assert "private-filesystem-marker" not in "".join(format_exception(error.value))
    assert list(tmp_path.iterdir()) == ([path] if existing else [])
    if existing:
        assert path.read_bytes() == previous


def test_save_revalidates_a_checkpoint_copied_with_inconsistent_fields(tmp_path):
    path = tmp_path / "workflow.json"
    initial = new_workflow_checkpoint(LIMITS)
    unvalidated = initial.model_copy(update={"revision": 3})

    with pytest.raises(CheckpointError) as error:
        save_checkpoint(path, unvalidated, expected_revision=None)

    assert error.value.kind is CheckpointErrorKind.INVALID_HISTORY
    assert not path.exists()


def test_appending_a_record_preserves_input_checkpoint_and_nested_data():
    initial = new_workflow_checkpoint(LIMITS)
    advanced = _risk_planning(initial)
    record = advanced.history[0]

    assert initial.revision == 0
    assert initial.history == ()
    assert initial.state.phase is WorkflowPhase.REQUIREMENTS
    for instance, field, value in (
        (advanced, "revision", 2),
        (record, "revision", 2),
        (record.request.state, "phase", WorkflowPhase.EXECUTION),
        (record.evidence, "requirements_analyzed", False),
    ):
        with pytest.raises(ValidationError, match="frozen_instance"):
            setattr(instance, field, value)
