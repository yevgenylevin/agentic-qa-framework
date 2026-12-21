"""Trusted, revision-bound feedback and clarification records for one STLC session."""

from hashlib import sha256
from typing import Annotated, Self

from pydantic import Field, UUID4, model_validator

from .contracts import _Contract
from .requirements import (
    AmbiguityFinding, RequirementInput, _FindingText, _RequirementId, _Revision,
)
from .workflow import (
    TransitionRequest, WorkflowEvent, WorkflowPhase, WorkflowState, resolve_candidate_transition,
)

_ROLLBACK_EVENTS = frozenset({
    WorkflowEvent.SPECIFICATION_GAP_FOUND,
    WorkflowEvent.RISK_GAP_FOUND,
    WorkflowEvent.TEST_DESIGN_ISSUE_FOUND,
})


def requirement_digest(requirement: RequirementInput) -> str:
    """Bind the reviewed source text as well as its identity and revision."""
    return sha256(requirement.model_dump_json().encode("utf-8")).hexdigest()


class FeedbackBinding(_Contract):
    workflow_id: UUID4
    source_revision: Annotated[int, Field(ge=0)]
    source_phase: WorkflowPhase
    requirement_id: _RequirementId
    requirement_revision: _Revision
    requirement_digest: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class FeedbackRequest(_Contract):
    """Application-owned rollback proposal; not a transition approval."""

    feedback_id: UUID4
    binding: FeedbackBinding
    event: WorkflowEvent
    reason: _FindingText
    run_id: UUID4 | None = None

    @model_validator(mode="after")
    def _validate_request(self) -> Self:
        if self.event not in _ROLLBACK_EVENTS:
            raise ValueError("Feedback requires an allowed rollback event.")
        resolve_candidate_transition(TransitionRequest(
            state=WorkflowState(phase=self.binding.source_phase), event=self.event,
        ))
        if (self.binding.source_phase is WorkflowPhase.TRIAGE) != (self.run_id is not None):
            raise ValueError("Triage feedback requires the current execution run identity.")
        return self


class FeedbackRecord(_Contract):
    request: FeedbackRequest
    approval_id: UUID4
    target_revision: Annotated[int, Field(ge=1)]
    target_phase: WorkflowPhase

    @model_validator(mode="after")
    def _validate_record(self) -> Self:
        candidate = resolve_candidate_transition(TransitionRequest(
            state=WorkflowState(phase=self.request.binding.source_phase), event=self.request.event,
        ))
        if (
            self.target_revision != self.request.binding.source_revision + 1
            or self.target_phase is not candidate.target.phase
        ):
            raise ValueError("Feedback record does not match its rollback transition.")
        return self


class ClarificationRecord(_Contract):
    """Internal record of a human answer and revised specification, not model approval."""

    clarification_id: UUID4
    binding: FeedbackBinding
    questions: Annotated[tuple[AmbiguityFinding, ...], Field(max_length=32)]
    answer: _FindingText
    revised_requirement: RequirementInput
    feedback_id: UUID4 | None = None

    @model_validator(mode="after")
    def _validate_revision(self) -> Self:
        if (
            self.binding.source_phase is not WorkflowPhase.REQUIREMENTS
            or self.revised_requirement.requirement_id != self.binding.requirement_id
            or self.revised_requirement.revision != self.binding.requirement_revision + 1
            or requirement_digest(self.revised_requirement) == self.binding.requirement_digest
        ):
            raise ValueError("Clarification requires the next revision of the bound requirement.")
        if not self.questions and self.feedback_id is None:
            raise ValueError("Clarification must address analysis findings or specification feedback.")
        return self
