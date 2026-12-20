"""Trusted storage for STLC checkpoints. Approval references require separate verification."""

from collections import Counter
from collections.abc import Iterable
from enum import StrEnum
from itertools import chain
from pathlib import Path
from stat import S_ISREG
from typing import Annotated, Self
from uuid import UUID, uuid4

from pydantic import UUID4, Field, ValidationError, model_validator
from pydantic_core import PydanticSerializationError

from exercises.structured_data.json_atomic_write import write_json_atomic
from exercises.structured_data.json_strict_parsing import parse_json_strict

from .contracts import _Contract
from .quality_gates import GateEvidence, GateStatus, evaluate_gate
from .workflow import (
    InvalidTransitionError,
    TransitionRequest,
    WorkflowEvent,
    WorkflowPhase,
    WorkflowState,
)

_SCHEMA_VERSION = 2
_INITIAL_STATE = WorkflowState(phase=WorkflowPhase.REQUIREMENTS)
_ROLLBACK_EVENTS = frozenset(
    {
        WorkflowEvent.SPECIFICATION_GAP_FOUND,
        WorkflowEvent.RISK_GAP_FOUND,
        WorkflowEvent.TEST_DESIGN_ISSUE_FOUND,
    }
)
_APPROVAL_EVENTS = _ROLLBACK_EVENTS | {
    WorkflowEvent.REQUEST_EXECUTION,
    WorkflowEvent.REQUEST_REEXECUTION,
    WorkflowEvent.FINALIZE_CLOSURE,
}


class CheckpointErrorKind(StrEnum):
    NOT_FOUND = "not_found"
    READ_FAILED = "read_failed"
    WRITE_FAILED = "write_failed"
    INVALID_JSON = "invalid_json"
    UNSUPPORTED_VERSION = "unsupported_version"
    INVALID_CHECKPOINT = "invalid_checkpoint"
    INVALID_HISTORY = "invalid_history"
    GATE_BLOCKED = "gate_blocked"
    INVALID_EXPECTED_REVISION = "invalid_expected_revision"
    STALE_REVISION = "stale_revision"
    WORKFLOW_MISMATCH = "workflow_mismatch"
    HISTORY_MISMATCH = "history_mismatch"
    POLICY_MISMATCH = "policy_mismatch"
    INVALID_APPROVAL_REFERENCE = "invalid_approval_reference"
    ROLLBACK_LIMIT = "rollback_limit"
    REEXECUTION_LIMIT = "reexecution_limit"


class CheckpointError(ValueError):
    """A persistence or recovery failure with a fixed diagnostic."""

    def __init__(self, kind: CheckpointErrorKind) -> None:
        self.kind = kind
        super().__init__(f"Workflow checkpoint rejected ({kind.value}).")


class WorkflowLimits(_Contract):
    """Application-owned limits for an entire workflow."""

    max_rollbacks: Annotated[int, Field(ge=0)]
    max_reexecutions: Annotated[int, Field(ge=0)]


def requires_approval(event: WorkflowEvent) -> bool:
    return event in _APPROVAL_EVENTS


class TransitionRecord(_Contract):
    """Historical facts and an approval reference for independent verification."""

    revision: Annotated[int, Field(gt=0)]
    request: TransitionRequest
    target: WorkflowState
    evidence: GateEvidence | None = None
    approval_id: UUID4 | None = None


class WorkflowCheckpoint(_Contract):
    """A versioned workflow snapshot verified against its ordered history."""

    schema_version: Annotated[int, Field(ge=_SCHEMA_VERSION, le=_SCHEMA_VERSION)] = _SCHEMA_VERSION
    workflow_id: UUID4
    revision: Annotated[int, Field(ge=0)]
    state: WorkflowState
    limits: WorkflowLimits
    history: tuple[TransitionRecord, ...]

    @model_validator(mode="after")
    def _validate_history(self) -> Self:
        if self.revision != len(self.history):
            raise CheckpointError(CheckpointErrorKind.INVALID_HISTORY)

        state = _INITIAL_STATE
        approval_ids: set[UUID] = set()
        for revision, record in enumerate(self.history, start=1):
            if record.revision != revision or record.request.state != state:
                raise CheckpointError(CheckpointErrorKind.INVALID_HISTORY)
            try:
                evaluation = evaluate_gate(record.request, record.evidence)
            except InvalidTransitionError:
                raise CheckpointError(CheckpointErrorKind.INVALID_HISTORY) from None
            if record.target != evaluation.candidate.target:
                raise CheckpointError(CheckpointErrorKind.INVALID_HISTORY)
            if evaluation.status is GateStatus.BLOCKED:
                raise CheckpointError(CheckpointErrorKind.GATE_BLOCKED)
            approval_id = record.approval_id
            if requires_approval(record.request.event) != (approval_id is not None):
                raise CheckpointError(CheckpointErrorKind.INVALID_APPROVAL_REFERENCE)
            if approval_id is not None:
                if approval_id in approval_ids:
                    raise CheckpointError(CheckpointErrorKind.INVALID_APPROVAL_REFERENCE)
                approval_ids.add(approval_id)
            state = evaluation.candidate.target

        if self.state != state:
            raise CheckpointError(CheckpointErrorKind.INVALID_HISTORY)
        _check_allowances(self.limits, (record.request.event for record in self.history))
        return self

    def check_allowance(self, event: WorkflowEvent) -> None:
        """Check a proposed event against committed history without consuming allowance."""
        committed_events = (record.request.event for record in self.history)
        _check_allowances(self.limits, chain(committed_events, (event,)))

    def append_transition(self, record: TransitionRecord) -> Self:
        """Return a new validated snapshot containing the supplied historical record."""
        return type(self)(
            schema_version=self.schema_version,
            workflow_id=self.workflow_id,
            revision=self.revision + 1,
            state=record.target,
            limits=self.limits,
            history=(*self.history, record),
        )


def new_workflow_checkpoint(limits: WorkflowLimits) -> WorkflowCheckpoint:
    """Start an active requirements workflow with a fresh identity."""
    return WorkflowCheckpoint(
        workflow_id=uuid4(), revision=0, state=_INITIAL_STATE, limits=limits, history=()
    )


def _check_allowances(limits: WorkflowLimits, events: Iterable[WorkflowEvent]) -> None:
    counts = Counter(events)
    if sum(counts[event] for event in _ROLLBACK_EVENTS) > limits.max_rollbacks:
        raise CheckpointError(CheckpointErrorKind.ROLLBACK_LIMIT)

    # Returning through test design also spends a retry after the first execution entry.
    execution_entries = (
        counts[WorkflowEvent.REQUEST_EXECUTION] + counts[WorkflowEvent.REQUEST_REEXECUTION]
    )
    if max(0, execution_entries - 1) > limits.max_reexecutions:
        raise CheckpointError(CheckpointErrorKind.REEXECUTION_LIMIT)


def load_checkpoint(path: Path) -> WorkflowCheckpoint:
    """Read and replay a checkpoint from a trusted application path."""
    try:
        if not S_ISREG(path.lstat().st_mode):
            raise CheckpointError(CheckpointErrorKind.READ_FAILED)
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        failure = CheckpointErrorKind.NOT_FOUND
    except UnicodeError:
        failure = CheckpointErrorKind.INVALID_JSON
    except OSError:
        failure = CheckpointErrorKind.READ_FAILED
    else:
        return _decode_checkpoint(raw)

    raise CheckpointError(failure)


def save_checkpoint(
    path: Path, checkpoint: WorkflowCheckpoint, *, expected_revision: int | None
) -> None:
    """Create revision zero or atomically extend an existing single-writer checkpoint."""
    if expected_revision is not None and (
        type(expected_revision) is not int or expected_revision < 0
    ):
        raise CheckpointError(CheckpointErrorKind.INVALID_EXPECTED_REVISION)

    checkpoint = _validate_for_save(checkpoint)

    try:
        previous = load_checkpoint(path)
    except CheckpointError as error:
        if error.kind is not CheckpointErrorKind.NOT_FOUND:
            raise
        previous = None

    if previous is None:
        if expected_revision is not None or checkpoint.revision != 0:
            raise CheckpointError(CheckpointErrorKind.STALE_REVISION)
    else:
        if previous.workflow_id != checkpoint.workflow_id:
            raise CheckpointError(CheckpointErrorKind.WORKFLOW_MISMATCH)
        if previous.limits != checkpoint.limits:
            raise CheckpointError(CheckpointErrorKind.POLICY_MISMATCH)
        if expected_revision != previous.revision or checkpoint.revision <= previous.revision:
            raise CheckpointError(CheckpointErrorKind.STALE_REVISION)
        if checkpoint.history[: previous.revision] != previous.history:
            raise CheckpointError(CheckpointErrorKind.HISTORY_MISMATCH)

    try:
        write_json_atomic(path, checkpoint.model_dump(mode="json"))
    except OSError:
        pass
    else:
        return
    raise CheckpointError(CheckpointErrorKind.WRITE_FAILED)


def _validate_for_save(checkpoint: WorkflowCheckpoint) -> WorkflowCheckpoint:
    # Validate the persisted representation, including snapshots copied without validation.
    try:
        raw = checkpoint.model_dump_json(warnings="error")
    except PydanticSerializationError:
        pass
    else:
        return _decode_checkpoint(raw)
    raise CheckpointError(CheckpointErrorKind.INVALID_CHECKPOINT)


def _decode_checkpoint(raw: str) -> WorkflowCheckpoint:
    try:
        document = parse_json_strict(raw)
    except (ValueError, RecursionError):
        pass
    else:
        if not isinstance(document, dict) or type(document.get("schema_version")) is not int:
            raise CheckpointError(CheckpointErrorKind.INVALID_CHECKPOINT)
        if document["schema_version"] != _SCHEMA_VERSION:
            raise CheckpointError(CheckpointErrorKind.UNSUPPORTED_VERSION)
        return _validate_document(raw)
    raise CheckpointError(CheckpointErrorKind.INVALID_JSON)


def _validate_document(raw: str) -> WorkflowCheckpoint:
    # JSON-mode strict validation preserves JSON encodings for UUIDs, enums and tuples.
    kind = CheckpointErrorKind.INVALID_CHECKPOINT
    try:
        return WorkflowCheckpoint.model_validate_json(raw)
    except ValidationError as error:
        for detail in error.errors(include_input=False):
            cause = detail.get("ctx", {}).get("error")
            if isinstance(cause, CheckpointError):
                kind = cause.kind
                break
    raise CheckpointError(kind)
