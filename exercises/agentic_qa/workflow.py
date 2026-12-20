"""Structural STLC transitions for later gate and authorization checks."""

from enum import StrEnum
from types import MappingProxyType
from typing import Self

from pydantic import model_validator

from .contracts import _Contract


class WorkflowPhase(StrEnum):
    REQUIREMENTS = "requirements"
    RISK_PLANNING = "risk_planning"
    TEST_DESIGN = "test_design"
    EXECUTION = "execution"
    TRIAGE = "triage"
    CLOSURE = "closure"


class WorkflowStatus(StrEnum):
    ACTIVE = "active"
    FINALIZED = "finalized"


class WorkflowEvent(StrEnum):
    REQUEST_RISK_PLANNING = "request_risk_planning"
    REQUEST_TEST_DESIGN = "request_test_design"
    REQUEST_EXECUTION = "request_execution"
    REQUEST_TRIAGE = "request_triage"
    REQUEST_CLOSURE = "request_closure"
    FINALIZE_CLOSURE = "finalize_closure"
    SPECIFICATION_GAP_FOUND = "specification_gap_found"
    RISK_GAP_FOUND = "risk_gap_found"
    TEST_DESIGN_ISSUE_FOUND = "test_design_issue_found"
    REQUEST_REEXECUTION = "request_reexecution"


class WorkflowState(_Contract):
    """The workflow phase and its lifecycle status."""

    phase: WorkflowPhase
    status: WorkflowStatus = WorkflowStatus.ACTIVE

    @model_validator(mode="after")
    def _validate_finalized_phase(self) -> Self:
        if self.status is WorkflowStatus.FINALIZED and self.phase is not WorkflowPhase.CLOSURE:
            raise ValueError("Only the closure phase can be finalized.")
        return self


class TransitionRequest(_Contract):
    """An event proposed for the given workflow state."""

    state: WorkflowState
    event: WorkflowEvent


class TransitionCandidate(_Contract):
    """A proposed transition for separate gate and authorization checks."""

    request: TransitionRequest
    target: WorkflowState

    @model_validator(mode="after")
    def _validate_target(self) -> Self:
        if self.target != _resolve_target(self.request):
            raise InvalidTransitionError(TransitionErrorKind.TARGET_MISMATCH)
        return self


class TransitionErrorKind(StrEnum):
    EVENT_NOT_ALLOWED = "event_not_allowed"
    WORKFLOW_FINALIZED = "workflow_finalized"
    TARGET_MISMATCH = "target_mismatch"


class InvalidTransitionError(ValueError):
    """A transition rejection with a fixed, typed reason."""

    def __init__(self, kind: TransitionErrorKind) -> None:
        self.kind = kind
        super().__init__(f"Workflow transition rejected ({kind.value}).")


_ALLOWED_TRANSITIONS = MappingProxyType(
    {
        (WorkflowPhase.REQUIREMENTS, WorkflowEvent.REQUEST_RISK_PLANNING): WorkflowPhase.RISK_PLANNING,
        (WorkflowPhase.RISK_PLANNING, WorkflowEvent.REQUEST_TEST_DESIGN): WorkflowPhase.TEST_DESIGN,
        (WorkflowPhase.TEST_DESIGN, WorkflowEvent.REQUEST_EXECUTION): WorkflowPhase.EXECUTION,
        (WorkflowPhase.EXECUTION, WorkflowEvent.REQUEST_TRIAGE): WorkflowPhase.TRIAGE,
        (WorkflowPhase.TRIAGE, WorkflowEvent.REQUEST_CLOSURE): WorkflowPhase.CLOSURE,
        (WorkflowPhase.CLOSURE, WorkflowEvent.FINALIZE_CLOSURE): WorkflowPhase.CLOSURE,
        (WorkflowPhase.RISK_PLANNING, WorkflowEvent.SPECIFICATION_GAP_FOUND): WorkflowPhase.REQUIREMENTS,
        (WorkflowPhase.TEST_DESIGN, WorkflowEvent.SPECIFICATION_GAP_FOUND): WorkflowPhase.REQUIREMENTS,
        (WorkflowPhase.TEST_DESIGN, WorkflowEvent.RISK_GAP_FOUND): WorkflowPhase.RISK_PLANNING,
        (WorkflowPhase.TRIAGE, WorkflowEvent.SPECIFICATION_GAP_FOUND): WorkflowPhase.REQUIREMENTS,
        (WorkflowPhase.TRIAGE, WorkflowEvent.RISK_GAP_FOUND): WorkflowPhase.RISK_PLANNING,
        (WorkflowPhase.TRIAGE, WorkflowEvent.TEST_DESIGN_ISSUE_FOUND): WorkflowPhase.TEST_DESIGN,
        (WorkflowPhase.TRIAGE, WorkflowEvent.REQUEST_REEXECUTION): WorkflowPhase.EXECUTION,
    }
)


def resolve_candidate_transition(request: TransitionRequest) -> TransitionCandidate:
    """Resolve the allowed edge without applying the transition or authorizing action."""
    return TransitionCandidate(request=request, target=_resolve_target(request))


def _resolve_target(request: TransitionRequest) -> WorkflowState:
    if request.state.status is WorkflowStatus.FINALIZED:
        raise InvalidTransitionError(TransitionErrorKind.WORKFLOW_FINALIZED)

    phase = _ALLOWED_TRANSITIONS.get((request.state.phase, request.event))
    if phase is None:
        raise InvalidTransitionError(TransitionErrorKind.EVENT_NOT_ALLOWED)

    status = (
        WorkflowStatus.FINALIZED
        if request.event is WorkflowEvent.FINALIZE_CLOSURE
        else WorkflowStatus.ACTIVE
    )
    return WorkflowState(phase=phase, status=status)
