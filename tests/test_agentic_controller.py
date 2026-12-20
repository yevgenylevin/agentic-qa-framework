"""Verify transition controls using synthetic facts and an offline approval source."""

import json
from pathlib import Path
from traceback import format_exception
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.controller import (
    ApprovalBinding,
    ControlErrorKind,
    ScopedReadiness,
    TransitionProposal,
    TrustedApproval,
    WorkflowControlError,
    WorkflowTransitionController,
)
from exercises.agentic_qa.persistence import (
    CheckpointError,
    CheckpointErrorKind,
    WorkflowCheckpoint,
    WorkflowLimits,
    load_checkpoint,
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
    InvalidTransitionError,
    TransitionErrorKind,
    TransitionRequest,
    WorkflowEvent,
    WorkflowPhase,
    WorkflowState,
    WorkflowStatus,
    resolve_candidate_transition,
)

LIMITS = WorkflowLimits(max_rollbacks=1, max_reexecutions=1)
REQUIREMENTS_READY = RequirementsEvidence(
    requirements_analyzed=True, required_ambiguities_resolved=True
)
RISK_READY = RiskPlanningEvidence(risk_assessment_complete=True, required_test_data_ready=True)
COVERAGE_READY = CoverageEvidence(required_coverage_mapped=True, required_coverage_approved=True)
EXECUTION_READY = ExecutionEvidence(execution_evidence_validated=True, actual_outcomes_preserved=True)
TRIAGE_READY = TriageEvidence(
    required_dispositions_documented=True,
    unresolved_findings_documented=True,
    evidence_gaps_documented=True,
)


class OfflineApprovals:
    def __init__(self) -> None:
        self.records: dict[UUID, TrustedApproval] = {}

    def lookup(self, approval_id: UUID) -> TrustedApproval | None:
        return self.records.get(approval_id)

    def record(self, binding: ApprovalBinding, *, approved: bool = True) -> UUID:
        approval_id = uuid4()
        self.records[approval_id] = TrustedApproval(
            approval_id=approval_id, binding=binding, approved=approved
        )
        return approval_id


@pytest.fixture
def setup(tmp_path):
    path = tmp_path / "workflow.json"
    approvals = OfflineApprovals()
    controller = WorkflowTransitionController(path, limits=LIMITS, approvals=approvals)
    return path, approvals, controller


def _proposal(checkpoint: WorkflowCheckpoint, event: WorkflowEvent) -> TransitionProposal:
    return TransitionProposal(
        workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision, event=event
    )


def _ready(checkpoint: WorkflowCheckpoint, evidence: GateEvidence) -> ScopedReadiness:
    return ScopedReadiness(
        workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision, evidence=evidence
    )


def _binding(
    checkpoint: WorkflowCheckpoint, event: WorkflowEvent, evidence: GateEvidence | None = None
) -> ApprovalBinding:
    candidate = resolve_candidate_transition(TransitionRequest(state=checkpoint.state, event=event))
    return ApprovalBinding(
        workflow_id=checkpoint.workflow_id,
        source_revision=checkpoint.revision,
        event=event,
        target=candidate.target,
        evidence=evidence,
    )


def _reach(
    controller: WorkflowTransitionController,
    approvals: OfflineApprovals,
    checkpoint: WorkflowCheckpoint,
    phase: WorkflowPhase,
) -> WorkflowCheckpoint:
    progression = {
        WorkflowPhase.REQUIREMENTS: (WorkflowEvent.REQUEST_RISK_PLANNING, REQUIREMENTS_READY),
        WorkflowPhase.RISK_PLANNING: (WorkflowEvent.REQUEST_TEST_DESIGN, RISK_READY),
        WorkflowPhase.TEST_DESIGN: (WorkflowEvent.REQUEST_EXECUTION, COVERAGE_READY),
        WorkflowPhase.EXECUTION: (WorkflowEvent.REQUEST_TRIAGE, EXECUTION_READY),
        WorkflowPhase.TRIAGE: (WorkflowEvent.REQUEST_CLOSURE, TRIAGE_READY),
    }
    while checkpoint.state.phase is not phase:
        event, evidence = progression[checkpoint.state.phase]
        approval_id = (
            approvals.record(_binding(checkpoint, event, evidence))
            if event is WorkflowEvent.REQUEST_EXECUTION
            else None
        )
        checkpoint = controller.advance(
            _proposal(checkpoint, event), readiness=_ready(checkpoint, evidence), approval_id=approval_id
        )
    return checkpoint


def test_ordinary_progression_uses_gate_evidence_without_approval(setup):
    path, approvals, controller = setup
    initial = controller.initialize()
    design = _reach(controller, approvals, initial, WorkflowPhase.TEST_DESIGN)

    assert design.revision == 2
    assert design.limits == LIMITS
    assert controller.recover() == load_checkpoint(path) == design
    assert approvals.records == {}
    assert all(record.approval_id is None for record in design.history)


def test_failed_forward_gate_does_not_persist_or_consume_approval(setup):
    path, approvals, controller = setup
    design = _reach(controller, approvals, controller.initialize(), WorkflowPhase.TEST_DESIGN)
    event = WorkflowEvent.REQUEST_EXECUTION
    approval_id = approvals.record(_binding(design, event, COVERAGE_READY))
    before = path.read_bytes()
    insufficient = CoverageEvidence(required_coverage_mapped=True, required_coverage_approved=False)

    with pytest.raises(WorkflowControlError) as error:
        controller.advance(
            _proposal(design, event), readiness=_ready(design, insufficient), approval_id=approval_id
        )

    assert error.value.kind is ControlErrorKind.GATE_BLOCKED
    assert path.read_bytes() == before
    committed = controller.advance(
        _proposal(design, event), readiness=_ready(design, COVERAGE_READY), approval_id=approval_id
    )
    assert committed.history[-1].approval_id == approval_id


@pytest.mark.parametrize(
    ("phase", "event", "evidence"),
    [
        (WorkflowPhase.TEST_DESIGN, WorkflowEvent.REQUEST_EXECUTION, COVERAGE_READY),
        (WorkflowPhase.RISK_PLANNING, WorkflowEvent.SPECIFICATION_GAP_FOUND, None),
        (WorkflowPhase.TEST_DESIGN, WorkflowEvent.SPECIFICATION_GAP_FOUND, None),
        (WorkflowPhase.TEST_DESIGN, WorkflowEvent.RISK_GAP_FOUND, None),
        (WorkflowPhase.TRIAGE, WorkflowEvent.SPECIFICATION_GAP_FOUND, None),
        (WorkflowPhase.TRIAGE, WorkflowEvent.RISK_GAP_FOUND, None),
        (WorkflowPhase.TRIAGE, WorkflowEvent.TEST_DESIGN_ISSUE_FOUND, None),
        (WorkflowPhase.TRIAGE, WorkflowEvent.REQUEST_REEXECUTION, None),
        (WorkflowPhase.CLOSURE, WorkflowEvent.FINALIZE_CLOSURE, None),
    ],
)
def test_each_protected_transition_requires_an_explicit_approval(setup, phase, event, evidence):
    path, approvals, controller = setup
    checkpoint = _reach(controller, approvals, controller.initialize(), phase)
    before = path.read_bytes()

    with pytest.raises(WorkflowControlError) as error:
        controller.advance(
            _proposal(checkpoint, event),
            readiness=_ready(checkpoint, evidence) if evidence is not None else None,
        )

    assert error.value.kind is ControlErrorKind.APPROVAL_REQUIRED
    assert path.read_bytes() == before


@pytest.mark.parametrize("claim", ["approved", "approval_id", "limits", "evidence"])
def test_model_proposal_rejects_application_owned_fields(claim):
    with pytest.raises(ValidationError) as error:
        TransitionProposal.model_validate(
            {
                "workflow_id": uuid4(),
                "source_revision": 0,
                "event": WorkflowEvent.REQUEST_RISK_PLANNING,
                claim: True,
            }
        )

    assert error.value.errors()[0]["loc"] == (claim,)
    assert error.value.errors()[0]["type"] == "extra_forbidden"


@pytest.mark.parametrize(
    ("changes", "reason"),
    [
        pytest.param({"workflow_id": uuid4()}, ControlErrorKind.APPROVAL_MISMATCH, id="workflow"),
        pytest.param({"source_revision": 1}, ControlErrorKind.APPROVAL_STALE, id="revision"),
        pytest.param(
            {"event": WorkflowEvent.REQUEST_REEXECUTION}, ControlErrorKind.APPROVAL_MISMATCH, id="event"
        ),
        pytest.param(
            {"target": WorkflowState(phase=WorkflowPhase.TRIAGE)},
            ControlErrorKind.APPROVAL_MISMATCH,
            id="target",
        ),
        pytest.param(
            {"evidence": CoverageEvidence(required_coverage_mapped=True, required_coverage_approved=False)},
            ControlErrorKind.APPROVAL_MISMATCH,
            id="readiness",
        ),
    ],
)
def test_approval_binding_must_match_the_exact_transition(setup, changes, reason):
    path, approvals, controller = setup
    design = _reach(controller, approvals, controller.initialize(), WorkflowPhase.TEST_DESIGN)
    event = WorkflowEvent.REQUEST_EXECUTION
    expected = _binding(design, event, COVERAGE_READY)
    wrong = ApprovalBinding.model_validate({**expected.model_dump(), **changes})
    approval_id = approvals.record(wrong)
    before = path.read_bytes()

    with pytest.raises(WorkflowControlError) as error:
        controller.advance(
            _proposal(design, event), readiness=_ready(design, COVERAGE_READY), approval_id=approval_id
        )

    assert error.value.kind is reason
    assert path.read_bytes() == before


def test_denied_feedback_does_not_consume_rollback_and_approved_feedback_appends(setup):
    path, approvals, controller = setup
    risk = _reach(controller, approvals, controller.initialize(), WorkflowPhase.RISK_PLANNING)
    event = WorkflowEvent.SPECIFICATION_GAP_FOUND
    before = path.read_bytes()
    denied = approvals.record(_binding(risk, event), approved=False)

    with pytest.raises(WorkflowControlError) as error:
        controller.advance(_proposal(risk, event), approval_id=denied)

    assert error.value.kind is ControlErrorKind.APPROVAL_DENIED
    assert path.read_bytes() == before
    approved = approvals.record(_binding(risk, event))
    rolled_back = controller.advance(_proposal(risk, event), approval_id=approved)

    assert rolled_back.state.phase is WorkflowPhase.REQUIREMENTS
    assert rolled_back.revision == risk.revision + 1
    assert rolled_back.history[:-1] == risk.history
    assert rolled_back.history[-1].approval_id == approved
    assert controller.recover() == rolled_back


def test_previous_revision_evidence_cannot_authorize_renewed_progression(setup):
    path, approvals, controller = setup
    initial = controller.initialize()
    original_evidence = _ready(initial, REQUIREMENTS_READY)
    risk = controller.advance(
        _proposal(initial, WorkflowEvent.REQUEST_RISK_PLANNING), readiness=original_evidence
    )
    event = WorkflowEvent.SPECIFICATION_GAP_FOUND
    rolled_back = controller.advance(_proposal(risk, event), approval_id=approvals.record(_binding(risk, event)))
    before = path.read_bytes()

    with pytest.raises(WorkflowControlError) as error:
        controller.advance(
            _proposal(rolled_back, WorkflowEvent.REQUEST_RISK_PLANNING), readiness=original_evidence
        )

    assert error.value.kind is ControlErrorKind.EVIDENCE_STALE
    assert path.read_bytes() == before
    renewed = controller.advance(
        _proposal(rolled_back, WorkflowEvent.REQUEST_RISK_PLANNING),
        readiness=_ready(rolled_back, REQUIREMENTS_READY),
    )
    assert renewed.revision == rolled_back.revision + 1


def test_readiness_from_a_different_workflow_cannot_pass_the_gate(setup):
    path, _, controller = setup
    initial = controller.initialize()
    other = ScopedReadiness(workflow_id=uuid4(), source_revision=0, evidence=REQUIREMENTS_READY)
    before = path.read_bytes()

    with pytest.raises(WorkflowControlError) as error:
        controller.advance(_proposal(initial, WorkflowEvent.REQUEST_RISK_PLANNING), readiness=other)

    assert error.value.kind is ControlErrorKind.EVIDENCE_MISMATCH
    assert path.read_bytes() == before


def test_reused_approval_is_rejected_after_recovery(setup):
    path, approvals, controller = setup
    triage = _reach(controller, approvals, controller.initialize(), WorkflowPhase.TRIAGE)
    event = WorkflowEvent.REQUEST_REEXECUTION
    approval_id = approvals.record(_binding(triage, event))
    execution = controller.advance(_proposal(triage, event), approval_id=approval_id)
    assert execution.history[-1].approval_id == approval_id

    # Reusing a committed reference is forbidden even when the proposed event differs.
    restarted = WorkflowTransitionController(path, limits=LIMITS, approvals=approvals)
    new_triage = _reach(restarted, approvals, restarted.recover(), WorkflowPhase.TRIAGE)
    feedback = WorkflowEvent.TEST_DESIGN_ISSUE_FOUND
    before = path.read_bytes()
    with pytest.raises(WorkflowControlError) as error:
        restarted.advance(_proposal(new_triage, feedback), approval_id=approval_id)

    assert error.value.kind is ControlErrorKind.APPROVAL_REUSED
    assert path.read_bytes() == before


def test_rollback_limit_is_derived_from_history_after_restart(setup):
    path, approvals, controller = setup
    risk = _reach(controller, approvals, controller.initialize(), WorkflowPhase.RISK_PLANNING)
    event = WorkflowEvent.SPECIFICATION_GAP_FOUND
    controller.advance(_proposal(risk, event), approval_id=approvals.record(_binding(risk, event)))
    restarted = WorkflowTransitionController(path, limits=LIMITS, approvals=approvals)
    renewed_risk = _reach(restarted, approvals, restarted.recover(), WorkflowPhase.RISK_PLANNING)
    approval_id = approvals.record(_binding(renewed_risk, event))
    before = path.read_bytes()

    with pytest.raises(CheckpointError) as error:
        restarted.advance(_proposal(renewed_risk, event), approval_id=approval_id)

    assert error.value.kind is CheckpointErrorKind.ROLLBACK_LIMIT
    assert path.read_bytes() == before


def test_retry_limit_survives_restart_and_also_blocks_renewed_execution(setup):
    path, approvals, controller = setup
    triage = _reach(controller, approvals, controller.initialize(), WorkflowPhase.TRIAGE)
    event = WorkflowEvent.REQUEST_REEXECUTION
    controller.advance(_proposal(triage, event), approval_id=approvals.record(_binding(triage, event)))
    restarted = WorkflowTransitionController(path, limits=LIMITS, approvals=approvals)
    second_triage = _reach(restarted, approvals, restarted.recover(), WorkflowPhase.TRIAGE)
    before = path.read_bytes()

    with pytest.raises(CheckpointError) as error:
        restarted.advance(
            _proposal(second_triage, event), approval_id=approvals.record(_binding(second_triage, event))
        )
    assert error.value.kind is CheckpointErrorKind.REEXECUTION_LIMIT
    assert path.read_bytes() == before

    feedback = WorkflowEvent.TEST_DESIGN_ISSUE_FOUND
    design = restarted.advance(
        _proposal(second_triage, feedback), approval_id=approvals.record(_binding(second_triage, feedback))
    )
    forward = WorkflowEvent.REQUEST_EXECUTION
    before = path.read_bytes()
    with pytest.raises(CheckpointError) as error:
        restarted.advance(
            _proposal(design, forward),
            readiness=_ready(design, COVERAGE_READY),
            approval_id=approvals.record(_binding(design, forward, COVERAGE_READY)),
        )
    assert error.value.kind is CheckpointErrorKind.REEXECUTION_LIMIT
    assert path.read_bytes() == before


def test_finalization_is_approved_and_recovered_as_terminal(setup):
    path, approvals, controller = setup
    closure = _reach(controller, approvals, controller.initialize(), WorkflowPhase.CLOSURE)
    event = WorkflowEvent.FINALIZE_CLOSURE
    finalized = controller.advance(_proposal(closure, event), approval_id=approvals.record(_binding(closure, event)))
    restarted = WorkflowTransitionController(path, limits=LIMITS, approvals=approvals)
    before = path.read_bytes()

    assert restarted.recover() == finalized
    assert finalized.state.status is WorkflowStatus.FINALIZED
    with pytest.raises(InvalidTransitionError) as error:
        restarted.advance(_proposal(finalized, event))

    assert error.value.kind is TransitionErrorKind.WORKFLOW_FINALIZED
    assert path.read_bytes() == before


def test_unverified_serialized_approval_reference_does_not_authorize_recovery(setup):
    path, approvals, controller = setup
    running = _reach(controller, approvals, controller.initialize(), WorkflowPhase.EXECUTION)
    document = running.model_dump(mode="json")
    document["history"][-1]["approval_id"] = str(uuid4())
    path.write_text(json.dumps(document), encoding="utf-8")
    before = path.read_bytes()

    # The trusted storage layer accepts the reference's shape. The controller verifies its authority.
    assert load_checkpoint(path).state == running.state
    with pytest.raises(WorkflowControlError) as error:
        controller.recover()

    assert error.value.kind is ControlErrorKind.APPROVAL_NOT_FOUND
    assert path.read_bytes() == before


@pytest.mark.parametrize("change", ["missing", "duplicate", "unexpected"])
def test_checkpoint_recovery_rejects_inconsistent_approval_references(setup, change):
    path, approvals, controller = setup
    closure = _reach(controller, approvals, controller.initialize(), WorkflowPhase.CLOSURE)
    event = WorkflowEvent.FINALIZE_CLOSURE
    approval_id = approvals.record(_binding(closure, event))
    finalized = controller.advance(_proposal(closure, event), approval_id=approval_id)
    document = finalized.model_dump(mode="json")
    if change == "missing":
        document["history"][-1]["approval_id"] = None
    elif change == "duplicate":
        document["history"][-1]["approval_id"] = document["history"][2]["approval_id"]
    else:
        document["history"][0]["approval_id"] = str(uuid4())
    path.write_text(json.dumps(document), encoding="utf-8")

    with pytest.raises(CheckpointError) as error:
        controller.recover()

    assert error.value.kind is CheckpointErrorKind.INVALID_APPROVAL_REFERENCE


def test_checkpoint_recovery_rechecks_budget_against_committed_history(setup):
    path, approvals, controller = setup
    risk = _reach(controller, approvals, controller.initialize(), WorkflowPhase.RISK_PLANNING)
    event = WorkflowEvent.SPECIFICATION_GAP_FOUND
    rolled_back = controller.advance(
        _proposal(risk, event), approval_id=approvals.record(_binding(risk, event))
    )
    document = rolled_back.model_dump(mode="json")
    document["limits"]["max_rollbacks"] = 0
    path.write_text(json.dumps(document), encoding="utf-8")

    with pytest.raises(CheckpointError) as error:
        controller.recover()

    assert error.value.kind is CheckpointErrorKind.ROLLBACK_LIMIT


def test_an_older_proposal_is_rejected_even_if_the_workflow_returns_to_its_source_phase(setup):
    path, approvals, controller = setup
    initial = controller.initialize()
    proposal = _proposal(initial, WorkflowEvent.REQUEST_RISK_PLANNING)
    risk = controller.advance(proposal, readiness=_ready(initial, REQUIREMENTS_READY))
    event = WorkflowEvent.SPECIFICATION_GAP_FOUND
    rolled_back = controller.advance(
        _proposal(risk, event), approval_id=approvals.record(_binding(risk, event))
    )
    before = path.read_bytes()

    with pytest.raises(WorkflowControlError) as error:
        controller.advance(proposal, readiness=_ready(rolled_back, REQUIREMENTS_READY))

    assert error.value.kind is ControlErrorKind.PROPOSAL_STALE
    assert path.read_bytes() == before


def test_recovery_and_save_reject_changed_trusted_limits(setup):
    path, approvals, controller = setup
    initial = controller.initialize()
    changed_limits = WorkflowLimits(max_rollbacks=2, max_reexecutions=2)
    restarted = WorkflowTransitionController(path, limits=changed_limits, approvals=approvals)
    with pytest.raises(CheckpointError) as recovery_error:
        restarted.recover()
    assert recovery_error.value.kind is CheckpointErrorKind.POLICY_MISMATCH

    risk = _reach(controller, approvals, initial, WorkflowPhase.RISK_PLANNING)
    forged = risk.model_copy(update={"limits": changed_limits})
    before = path.read_bytes()
    with pytest.raises(CheckpointError) as save_error:
        save_checkpoint(path, forged, expected_revision=risk.revision)
    assert save_error.value.kind is CheckpointErrorKind.POLICY_MISMATCH
    assert path.read_bytes() == before


def test_failed_persistence_does_not_consume_approval_or_retry_allowance(setup, monkeypatch):
    path, approvals, controller = setup
    triage = _reach(controller, approvals, controller.initialize(), WorkflowPhase.TRIAGE)
    event = WorkflowEvent.REQUEST_REEXECUTION
    approval_id = approvals.record(_binding(triage, event))
    before = path.read_bytes()

    def fail_replace(source, target):
        raise OSError("synthetic replacement failure")

    with monkeypatch.context() as patch:
        patch.setattr(Path, "replace", fail_replace)
        with pytest.raises(CheckpointError) as error:
            controller.advance(_proposal(triage, event), approval_id=approval_id)
    assert error.value.kind is CheckpointErrorKind.WRITE_FAILED
    assert path.read_bytes() == before
    assert controller.recover() == triage
    assert list(path.parent.iterdir()) == [path]

    committed = controller.advance(_proposal(triage, event), approval_id=approval_id)
    assert committed.history[-1].approval_id == approval_id
    assert committed.revision == triage.revision + 1


@pytest.mark.parametrize(("rollbacks", "reexecutions"), [(-1, 0), (0, -1), (True, 0), (0, "1")])
def test_workflow_limits_require_strict_nonnegative_integers(rollbacks, reexecutions):
    with pytest.raises(ValidationError):
        WorkflowLimits(max_rollbacks=rollbacks, max_reexecutions=reexecutions)


def _unavailable_approval_source(approval_id):
    raise RuntimeError("private approval service diagnostic")


def test_approval_lookup_failure_during_advancement_preserves_rollback_allowance(setup, monkeypatch):
    path, approvals, controller = setup
    risk = _reach(controller, approvals, controller.initialize(), WorkflowPhase.RISK_PLANNING)
    event = WorkflowEvent.SPECIFICATION_GAP_FOUND
    approval_id = approvals.record(_binding(risk, event))
    before = path.read_bytes()

    with monkeypatch.context() as patch:
        patch.setattr(approvals, "lookup", _unavailable_approval_source)
        with pytest.raises(WorkflowControlError) as error:
            controller.advance(_proposal(risk, event), approval_id=approval_id)

    assert error.value.kind is ControlErrorKind.APPROVAL_LOOKUP_FAILED
    assert error.value.__cause__ is error.value.__context__ is None
    assert "private approval service diagnostic" not in "".join(format_exception(error.value))
    assert path.read_bytes() == before
    committed = controller.advance(_proposal(risk, event), approval_id=approval_id)
    assert committed.history[:-1] == risk.history
    assert committed.history[-1].approval_id == approval_id


def test_approval_lookup_failure_during_recovery_preserves_consumed_allowance(setup, monkeypatch):
    path, approvals, controller = setup
    risk = _reach(controller, approvals, controller.initialize(), WorkflowPhase.RISK_PLANNING)
    event = WorkflowEvent.SPECIFICATION_GAP_FOUND
    rolled_back = controller.advance(
        _proposal(risk, event), approval_id=approvals.record(_binding(risk, event))
    )
    restarted = WorkflowTransitionController(path, limits=LIMITS, approvals=approvals)
    before = path.read_bytes()

    with monkeypatch.context() as patch:
        patch.setattr(approvals, "lookup", _unavailable_approval_source)
        with pytest.raises(WorkflowControlError) as error:
            restarted.recover()

    assert error.value.kind is ControlErrorKind.APPROVAL_LOOKUP_FAILED
    assert error.value.__cause__ is error.value.__context__ is None
    assert "private approval service diagnostic" not in "".join(format_exception(error.value))
    assert path.read_bytes() == before
    assert restarted.recover() == rolled_back
    renewed_risk = _reach(restarted, approvals, rolled_back, WorkflowPhase.RISK_PLANNING)
    before = path.read_bytes()
    with pytest.raises(CheckpointError) as budget_error:
        restarted.advance(
            _proposal(renewed_risk, event),
            approval_id=approvals.record(_binding(renewed_risk, event)),
        )
    assert budget_error.value.kind is CheckpointErrorKind.ROLLBACK_LIMIT
    assert path.read_bytes() == before


@pytest.mark.parametrize(
    ("reply", "reason"),
    [
        ("unknown", ControlErrorKind.APPROVAL_NOT_FOUND),
        ("untyped", ControlErrorKind.APPROVAL_MISMATCH),
        ("wrong_reference", ControlErrorKind.APPROVAL_MISMATCH),
        ("malformed_binding", ControlErrorKind.APPROVAL_MISMATCH),
        ("boolean_revision", ControlErrorKind.APPROVAL_MISMATCH),
    ],
)
def test_invalid_lookup_reply_cannot_commit_or_consume_rollback(setup, monkeypatch, reply, reason):
    path, approvals, controller = setup
    risk = _reach(controller, approvals, controller.initialize(), WorkflowPhase.RISK_PLANNING)
    event = WorkflowEvent.SPECIFICATION_GAP_FOUND
    approval_id = approvals.record(_binding(risk, event))
    recorded = approvals.records[approval_id]
    replies = {
        "unknown": None,
        "untyped": recorded.model_dump(),
        "wrong_reference": recorded.model_copy(update={"approval_id": uuid4()}),
        "malformed_binding": recorded.model_copy(update={"binding": None}),
        "boolean_revision": recorded.model_copy(
            update={"binding": recorded.binding.model_copy(update={"source_revision": True})}
        ),
    }
    before = path.read_bytes()

    with monkeypatch.context() as patch:
        patch.setattr(approvals, "lookup", lambda reference: replies[reply])
        with pytest.raises(WorkflowControlError) as error:
            controller.advance(_proposal(risk, event), approval_id=approval_id)

    assert error.value.kind is reason
    assert error.value.__cause__ is error.value.__context__ is None
    assert path.read_bytes() == before
    committed = controller.advance(_proposal(risk, event), approval_id=approval_id)
    assert committed.history[-1].approval_id == approval_id


def test_unprotected_transition_rejects_an_unexpected_approval(setup):
    path, approvals, controller = setup
    initial = controller.initialize()
    event = WorkflowEvent.REQUEST_RISK_PLANNING
    before = path.read_bytes()
    approval_id = approvals.record(_binding(initial, event, REQUIREMENTS_READY))

    with pytest.raises(WorkflowControlError) as error:
        controller.advance(
            _proposal(initial, event),
            readiness=_ready(initial, REQUIREMENTS_READY),
            approval_id=approval_id,
        )

    assert error.value.kind is ControlErrorKind.APPROVAL_UNEXPECTED
    assert path.read_bytes() == before
    advanced = controller.advance(
        _proposal(initial, event), readiness=_ready(initial, REQUIREMENTS_READY)
    )
    assert advanced.history[-1].approval_id is None
    assert advanced.revision == 1


def test_zero_rollback_allowance_blocks_the_first_approved_feedback(tmp_path):
    path = tmp_path / "workflow.json"
    approvals = OfflineApprovals()
    limits = WorkflowLimits(max_rollbacks=0, max_reexecutions=1)
    controller = WorkflowTransitionController(path, limits=limits, approvals=approvals)
    risk = _reach(controller, approvals, controller.initialize(), WorkflowPhase.RISK_PLANNING)
    event = WorkflowEvent.SPECIFICATION_GAP_FOUND
    approval_id = approvals.record(_binding(risk, event))
    before = path.read_bytes()

    with pytest.raises(CheckpointError) as error:
        controller.advance(_proposal(risk, event), approval_id=approval_id)

    assert error.value.kind is CheckpointErrorKind.ROLLBACK_LIMIT
    assert path.read_bytes() == before
    assert controller.recover() == risk
    assert risk.limits == limits


def test_zero_reexecution_allowance_permits_first_execution_and_blocks_reentry(tmp_path):
    path = tmp_path / "workflow.json"
    approvals = OfflineApprovals()
    limits = WorkflowLimits(max_rollbacks=1, max_reexecutions=0)
    controller = WorkflowTransitionController(path, limits=limits, approvals=approvals)
    initial_execution = _reach(controller, approvals, controller.initialize(), WorkflowPhase.EXECUTION)
    assert initial_execution.history[-1].request.event is WorkflowEvent.REQUEST_EXECUTION
    assert initial_execution.history[-1].approval_id in approvals.records

    triage = _reach(controller, approvals, initial_execution, WorkflowPhase.TRIAGE)
    event = WorkflowEvent.REQUEST_REEXECUTION
    approval_id = approvals.record(_binding(triage, event))
    before = path.read_bytes()
    with pytest.raises(CheckpointError) as error:
        controller.advance(_proposal(triage, event), approval_id=approval_id)

    assert error.value.kind is CheckpointErrorKind.REEXECUTION_LIMIT
    assert path.read_bytes() == before
    assert controller.recover() == triage
    assert triage.history[: initial_execution.revision] == initial_execution.history


def test_workflow_reaches_authorized_finalization_after_rollback_and_recovery(setup):
    path, approvals, controller = setup
    initial = controller.initialize()
    first_design = _reach(controller, approvals, initial, WorkflowPhase.TEST_DESIGN)
    old_coverage = _ready(first_design, COVERAGE_READY)
    triage = _reach(controller, approvals, first_design, WorkflowPhase.TRIAGE)
    feedback = WorkflowEvent.TEST_DESIGN_ISSUE_FOUND
    rollback_approval = approvals.record(_binding(triage, feedback))
    revised_design = controller.advance(_proposal(triage, feedback), approval_id=rollback_approval)

    restarted = WorkflowTransitionController(path, limits=LIMITS, approvals=approvals)
    assert restarted.recover() == revised_design
    assert revised_design.history[:-1] == triage.history
    assert revised_design.state.phase is WorkflowPhase.TEST_DESIGN

    execution = WorkflowEvent.REQUEST_EXECUTION
    renewed_approval = approvals.record(_binding(revised_design, execution, COVERAGE_READY))
    before = path.read_bytes()
    with pytest.raises(WorkflowControlError) as error:
        restarted.advance(
            _proposal(revised_design, execution), readiness=old_coverage, approval_id=renewed_approval
        )
    assert error.value.kind is ControlErrorKind.EVIDENCE_STALE
    assert path.read_bytes() == before

    rerun = restarted.advance(
        _proposal(revised_design, execution),
        readiness=_ready(revised_design, COVERAGE_READY),
        approval_id=renewed_approval,
    )
    closure = _reach(restarted, approvals, rerun, WorkflowPhase.CLOSURE)
    assert closure.state.status is WorkflowStatus.ACTIVE
    final_event = WorkflowEvent.FINALIZE_CLOSURE
    final_approval = approvals.record(_binding(closure, final_event))
    finalized = restarted.advance(_proposal(closure, final_event), approval_id=final_approval)

    assert restarted.recover() == finalized
    assert finalized.workflow_id == initial.workflow_id
    assert finalized.state == WorkflowState(phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.FINALIZED)
    assert [record.revision for record in finalized.history] == list(range(1, 10))
    assert [record.request.event for record in finalized.history] == [
        WorkflowEvent.REQUEST_RISK_PLANNING,
        WorkflowEvent.REQUEST_TEST_DESIGN,
        WorkflowEvent.REQUEST_EXECUTION,
        WorkflowEvent.REQUEST_TRIAGE,
        feedback,
        execution,
        WorkflowEvent.REQUEST_TRIAGE,
        WorkflowEvent.REQUEST_CLOSURE,
        final_event,
    ]
    assert [record.approval_id for record in finalized.history if record.approval_id is not None] == [
        triage.history[2].approval_id,
        rollback_approval,
        renewed_approval,
        final_approval,
    ]
