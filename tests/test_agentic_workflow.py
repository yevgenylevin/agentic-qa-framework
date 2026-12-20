"""Exercise the structural STLC transition table without external services."""

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.workflow import (
    InvalidTransitionError,
    TransitionCandidate,
    TransitionErrorKind,
    TransitionRequest,
    WorkflowEvent,
    WorkflowPhase,
    WorkflowState,
    WorkflowStatus,
    resolve_candidate_transition,
)

FORWARD_TRANSITIONS = {
    (WorkflowPhase.REQUIREMENTS, WorkflowEvent.REQUEST_RISK_PLANNING): WorkflowPhase.RISK_PLANNING,
    (WorkflowPhase.RISK_PLANNING, WorkflowEvent.REQUEST_TEST_DESIGN): WorkflowPhase.TEST_DESIGN,
    (WorkflowPhase.TEST_DESIGN, WorkflowEvent.REQUEST_EXECUTION): WorkflowPhase.EXECUTION,
    (WorkflowPhase.EXECUTION, WorkflowEvent.REQUEST_TRIAGE): WorkflowPhase.TRIAGE,
    (WorkflowPhase.TRIAGE, WorkflowEvent.REQUEST_CLOSURE): WorkflowPhase.CLOSURE,
}
FEEDBACK_TRANSITIONS = {
    (WorkflowPhase.RISK_PLANNING, WorkflowEvent.SPECIFICATION_GAP_FOUND): WorkflowPhase.REQUIREMENTS,
    (WorkflowPhase.TEST_DESIGN, WorkflowEvent.SPECIFICATION_GAP_FOUND): WorkflowPhase.REQUIREMENTS,
    (WorkflowPhase.TEST_DESIGN, WorkflowEvent.RISK_GAP_FOUND): WorkflowPhase.RISK_PLANNING,
    (WorkflowPhase.TRIAGE, WorkflowEvent.SPECIFICATION_GAP_FOUND): WorkflowPhase.REQUIREMENTS,
    (WorkflowPhase.TRIAGE, WorkflowEvent.RISK_GAP_FOUND): WorkflowPhase.RISK_PLANNING,
    (WorkflowPhase.TRIAGE, WorkflowEvent.TEST_DESIGN_ISSUE_FOUND): WorkflowPhase.TEST_DESIGN,
    (WorkflowPhase.TRIAGE, WorkflowEvent.REQUEST_REEXECUTION): WorkflowPhase.EXECUTION,
}
FINALIZATION = (WorkflowPhase.CLOSURE, WorkflowEvent.FINALIZE_CLOSURE)
ACTIVE_PHASE_TRANSITIONS = FORWARD_TRANSITIONS | FEEDBACK_TRANSITIONS


def test_workflow_has_exactly_the_six_approved_phases():
    assert {phase.value for phase in WorkflowPhase} == {
        "requirements",
        "risk_planning",
        "test_design",
        "execution",
        "triage",
        "closure",
    }


@pytest.mark.parametrize(
    ("source", "event", "target"),
    [
        pytest.param(source, event, target, id=f"{source.value}-{event.value}")
        for (source, event), target in ACTIVE_PHASE_TRANSITIONS.items()
    ],
)
def test_allowed_forward_and_feedback_events_resolve_candidates(source, event, target):
    state = WorkflowState(phase=source)
    request = TransitionRequest(state=state, event=event)

    candidate = resolve_candidate_transition(request)

    assert candidate == TransitionCandidate(request=request, target=WorkflowState(phase=target))
    assert state == WorkflowState(phase=source)


def test_closure_preparation_and_finalization_use_the_same_phase():
    closure = resolve_candidate_transition(
        TransitionRequest(
            state=WorkflowState(phase=WorkflowPhase.TRIAGE),
            event=WorkflowEvent.REQUEST_CLOSURE,
        )
    ).target
    assert closure == WorkflowState(phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.ACTIVE)

    candidate = resolve_candidate_transition(
        TransitionRequest(state=closure, event=WorkflowEvent.FINALIZE_CLOSURE)
    )

    assert candidate.target == WorkflowState(
        phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.FINALIZED
    )
    assert closure.status is WorkflowStatus.ACTIVE


@pytest.mark.parametrize(
    ("phase", "event"),
    [
        pytest.param(phase, event, id=f"{phase.value}-{event.value}")
        for phase in WorkflowPhase
        for event in WorkflowEvent
        if (phase, event) not in ACTIVE_PHASE_TRANSITIONS and (phase, event) != FINALIZATION
    ],
)
def test_disallowed_event_is_rejected_without_changing_active_state(phase, event):
    state = WorkflowState(phase=phase)
    request = TransitionRequest(state=state, event=event)

    with pytest.raises(InvalidTransitionError) as error:
        resolve_candidate_transition(request)

    assert error.value.kind is TransitionErrorKind.EVENT_NOT_ALLOWED
    assert str(error.value) == "Workflow transition rejected (event_not_allowed)."
    assert state == WorkflowState(phase=phase)


@pytest.mark.parametrize("event", list(WorkflowEvent), ids=lambda event: event.value)
def test_finalized_workflow_rejects_every_event(event):
    state = WorkflowState(phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.FINALIZED)
    request = TransitionRequest(state=state, event=event)

    with pytest.raises(InvalidTransitionError) as error:
        resolve_candidate_transition(request)

    assert error.value.kind is TransitionErrorKind.WORKFLOW_FINALIZED
    assert str(error.value) == "Workflow transition rejected (workflow_finalized)."
    assert state == WorkflowState(phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.FINALIZED)


INITIAL_STATE = WorkflowState(phase=WorkflowPhase.REQUIREMENTS)
INITIAL_REQUEST = TransitionRequest(
    state=INITIAL_STATE, event=WorkflowEvent.REQUEST_RISK_PLANNING
)


@pytest.mark.parametrize(
    ("contract", "data", "location", "error_type"),
    [
        (WorkflowState, {}, ("phase",), "missing"),
        (WorkflowState, {"phase": "requirements"}, ("phase",), "is_instance_of"),
        (
            WorkflowState,
            {"phase": WorkflowPhase.CLOSURE, "status": "finalized"},
            ("status",),
            "is_instance_of",
        ),
        (
            WorkflowState,
            {"phase": WorkflowPhase.REQUIREMENTS, "status": WorkflowStatus.FINALIZED},
            (),
            "value_error",
        ),
        (
            WorkflowState,
            {"phase": WorkflowPhase.CLOSURE, "test_outcome": "passed"},
            ("test_outcome",),
            "extra_forbidden",
        ),
        (
            WorkflowState,
            {"phase": WorkflowPhase.CLOSURE, "qa_recommendation": "GO"},
            ("qa_recommendation",),
            "extra_forbidden",
        ),
        (TransitionRequest, {"state": INITIAL_STATE}, ("event",), "missing"),
        (
            TransitionRequest,
            {"state": INITIAL_STATE, "event": "request_risk_planning"},
            ("event",),
            "is_instance_of",
        ),
        (
            TransitionRequest,
            {"state": {"phase": "requirements"}, "event": WorkflowEvent.REQUEST_RISK_PLANNING},
            ("state", "phase"),
            "is_instance_of",
        ),
        (TransitionCandidate, {"request": INITIAL_REQUEST}, ("target",), "missing"),
        (
            TransitionCandidate,
            {"request": INITIAL_REQUEST, "target": INITIAL_STATE, "authorized": True},
            ("authorized",),
            "extra_forbidden",
        ),
    ],
)
def test_workflow_contracts_reject_invalid_fields(contract, data, location, error_type):
    with pytest.raises(ValidationError) as error:
        contract.model_validate(data)

    assert [(item["loc"], item["type"]) for item in error.value.errors()] == [(location, error_type)]


@pytest.mark.parametrize(
    ("source", "event", "target", "kind"),
    [
        pytest.param(
            INITIAL_STATE,
            WorkflowEvent.REQUEST_RISK_PLANNING,
            WorkflowState(phase=WorkflowPhase.TEST_DESIGN),
            TransitionErrorKind.TARGET_MISMATCH,
            id="inconsistent-target-phase",
        ),
        pytest.param(
            WorkflowState(phase=WorkflowPhase.TRIAGE),
            WorkflowEvent.REQUEST_CLOSURE,
            WorkflowState(phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.FINALIZED),
            TransitionErrorKind.TARGET_MISMATCH,
            id="premature-finalization",
        ),
        pytest.param(
            INITIAL_STATE,
            WorkflowEvent.REQUEST_EXECUTION,
            WorkflowState(phase=WorkflowPhase.EXECUTION),
            TransitionErrorKind.EVENT_NOT_ALLOWED,
            id="illegal-phase-event",
        ),
        pytest.param(
            WorkflowState(phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.FINALIZED),
            WorkflowEvent.FINALIZE_CLOSURE,
            WorkflowState(phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.FINALIZED),
            TransitionErrorKind.WORKFLOW_FINALIZED,
            id="finalized-source",
        ),
    ],
)
def test_direct_candidate_construction_rejects_semantic_mismatches(source, event, target, kind):
    request = TransitionRequest(state=source, event=event)

    with pytest.raises(ValidationError) as error:
        TransitionCandidate(request=request, target=target)

    (detail,) = error.value.errors()
    underlying_error = detail["ctx"]["error"]
    assert isinstance(underlying_error, InvalidTransitionError)
    assert underlying_error.kind is kind
    assert str(underlying_error) == f"Workflow transition rejected ({kind.value})."


def test_direct_candidate_construction_accepts_a_matching_target():
    candidate = TransitionCandidate(
        request=INITIAL_REQUEST,
        target=WorkflowState(phase=WorkflowPhase.RISK_PLANNING),
    )

    assert candidate == resolve_candidate_transition(INITIAL_REQUEST)


def test_workflow_contracts_are_immutable_including_nested_state():
    candidate = resolve_candidate_transition(INITIAL_REQUEST)

    for instance, field, value in (
        (candidate.request.state, "phase", WorkflowPhase.EXECUTION),
        (candidate.request, "event", WorkflowEvent.REQUEST_EXECUTION),
        (candidate.target, "status", WorkflowStatus.FINALIZED),
        (candidate, "target", INITIAL_STATE),
    ):
        with pytest.raises(ValidationError) as error:
            setattr(instance, field, value)

        assert error.value.errors()[0]["type"] == "frozen_instance"

    assert candidate.request.state.phase is WorkflowPhase.REQUIREMENTS
    assert candidate.target == WorkflowState(phase=WorkflowPhase.RISK_PLANNING)
