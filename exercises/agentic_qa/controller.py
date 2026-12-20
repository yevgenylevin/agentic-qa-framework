"""Control workflow transitions using application-owned policy and approvals."""

from enum import StrEnum
from pathlib import Path
from typing import Annotated, Protocol
from uuid import UUID

from pydantic import UUID4, Field, ValidationError
from pydantic_core import PydanticSerializationError

from .contracts import _Contract
from .persistence import (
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
from .quality_gates import GateEvidence, GateStatus, evaluate_gate
from .workflow import TransitionRequest, WorkflowEvent, WorkflowState

_Revision = Annotated[int, Field(ge=0)]


class TransitionProposal(_Contract):
    """The untrusted proposal contains no readiness facts, policy or approval claims."""

    workflow_id: UUID4
    source_revision: _Revision
    event: WorkflowEvent


class ScopedReadiness(_Contract):
    """Synthetic readiness facts supplied by the application for one revision."""

    workflow_id: UUID4
    source_revision: _Revision
    evidence: GateEvidence


class ApprovalBinding(_Contract):
    workflow_id: UUID4
    source_revision: _Revision
    event: WorkflowEvent
    target: WorkflowState
    evidence: GateEvidence | None


class TrustedApproval(_Contract):
    approval_id: UUID4
    binding: ApprovalBinding
    approved: bool


class ApprovalSource(Protocol):
    """Application-side lookup of a recorded decision, without creating or consuming it."""

    def lookup(self, approval_id: UUID) -> TrustedApproval | None:
        ...


class ControlErrorKind(StrEnum):
    PROPOSAL_MISMATCH = "proposal_mismatch"
    PROPOSAL_STALE = "proposal_stale"
    EVIDENCE_MISMATCH = "evidence_mismatch"
    EVIDENCE_STALE = "evidence_stale"
    GATE_BLOCKED = "gate_blocked"
    APPROVAL_REQUIRED = "approval_required"
    APPROVAL_NOT_FOUND = "approval_not_found"
    APPROVAL_DENIED = "approval_denied"
    APPROVAL_MISMATCH = "approval_mismatch"
    APPROVAL_STALE = "approval_stale"
    APPROVAL_REUSED = "approval_reused"
    APPROVAL_UNEXPECTED = "approval_unexpected"
    APPROVAL_LOOKUP_FAILED = "approval_lookup_failed"


class WorkflowControlError(ValueError):
    """A control rejection with a fixed diagnostic."""

    def __init__(self, kind: ControlErrorKind) -> None:
        self.kind = kind
        super().__init__(f"Workflow control rejected ({kind.value}).")


class WorkflowTransitionController:
    """Application entry point for one trusted, single-writer checkpoint path."""

    def __init__(self, path: Path, *, limits: WorkflowLimits, approvals: ApprovalSource) -> None:
        self._path = path
        self._limits = limits
        self._approvals = approvals

    def initialize(self) -> WorkflowCheckpoint:
        checkpoint = new_workflow_checkpoint(self._limits)
        save_checkpoint(self._path, checkpoint, expected_revision=None)
        return checkpoint

    def recover(self) -> WorkflowCheckpoint:
        """Verify checkpoint structure, policy and historical approvals without replaying actions."""
        checkpoint = load_checkpoint(self._path)
        if checkpoint.limits != self._limits:
            raise CheckpointError(CheckpointErrorKind.POLICY_MISMATCH)
        for record in checkpoint.history:
            if record.approval_id is not None:
                self._verify_approval(record.approval_id, _approval_binding(checkpoint, record))
        return checkpoint

    def advance(
        self,
        proposal: TransitionProposal,
        *,
        readiness: ScopedReadiness | None = None,
        approval_id: UUID | None = None,
    ) -> WorkflowCheckpoint:
        """Append an authorized transition. The application supplies any approval reference."""
        checkpoint = self.recover()
        if proposal.workflow_id != checkpoint.workflow_id:
            raise WorkflowControlError(ControlErrorKind.PROPOSAL_MISMATCH)
        if proposal.source_revision != checkpoint.revision:
            raise WorkflowControlError(ControlErrorKind.PROPOSAL_STALE)

        if readiness is not None:
            if readiness.workflow_id != checkpoint.workflow_id:
                raise WorkflowControlError(ControlErrorKind.EVIDENCE_MISMATCH)
            if readiness.source_revision != checkpoint.revision:
                raise WorkflowControlError(ControlErrorKind.EVIDENCE_STALE)
        evidence = readiness.evidence if readiness is not None else None

        request = TransitionRequest(state=checkpoint.state, event=proposal.event)
        evaluation = evaluate_gate(request, evidence)
        if evaluation.status is GateStatus.BLOCKED:
            raise WorkflowControlError(ControlErrorKind.GATE_BLOCKED)
        checkpoint.check_allowance(proposal.event)

        record = TransitionRecord(
            revision=checkpoint.revision + 1,
            request=request,
            target=evaluation.candidate.target,
            evidence=evidence,
            approval_id=approval_id,
        )
        if requires_approval(proposal.event):
            if approval_id is None:
                raise WorkflowControlError(ControlErrorKind.APPROVAL_REQUIRED)
            if any(previous.approval_id == approval_id for previous in checkpoint.history):
                raise WorkflowControlError(ControlErrorKind.APPROVAL_REUSED)
            self._verify_approval(approval_id, _approval_binding(checkpoint, record))
        elif approval_id is not None:
            raise WorkflowControlError(ControlErrorKind.APPROVAL_UNEXPECTED)

        updated = checkpoint.append_transition(record)
        save_checkpoint(self._path, updated, expected_revision=checkpoint.revision)
        return updated

    def _verify_approval(self, approval_id: UUID, expected: ApprovalBinding) -> None:
        try:
            approval = self._approvals.lookup(approval_id)
        except Exception:
            pass
        else:
            if approval is None:
                raise WorkflowControlError(ControlErrorKind.APPROVAL_NOT_FOUND)
            if type(approval) is not TrustedApproval:
                raise WorkflowControlError(ControlErrorKind.APPROVAL_MISMATCH)
            approval = _validate_approval_reply(approval)
            if (
                approval.approval_id != approval_id
                or approval.binding.workflow_id != expected.workflow_id
            ):
                raise WorkflowControlError(ControlErrorKind.APPROVAL_MISMATCH)
            if approval.binding.source_revision != expected.source_revision:
                raise WorkflowControlError(ControlErrorKind.APPROVAL_STALE)
            if approval.binding != expected:
                raise WorkflowControlError(ControlErrorKind.APPROVAL_MISMATCH)
            if approval.approved is not True:
                raise WorkflowControlError(ControlErrorKind.APPROVAL_DENIED)
            return
        raise WorkflowControlError(ControlErrorKind.APPROVAL_LOOKUP_FAILED)


def _validate_approval_reply(approval: TrustedApproval) -> TrustedApproval:
    # Revalidate nested fields even when the source returns an existing model instance.
    try:
        return TrustedApproval.model_validate(approval.model_dump(warnings="error"))
    except (PydanticSerializationError, ValidationError):
        pass
    raise WorkflowControlError(ControlErrorKind.APPROVAL_MISMATCH)


def _approval_binding(checkpoint: WorkflowCheckpoint, record: TransitionRecord) -> ApprovalBinding:
    return ApprovalBinding(
        workflow_id=checkpoint.workflow_id,
        source_revision=record.revision - 1,
        event=record.request.event,
        target=record.target,
        evidence=record.evidence,
    )
