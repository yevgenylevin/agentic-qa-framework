"""Strict request contracts and bounded, explicitly projected MCP data."""

from __future__ import annotations

import json
from typing import Annotated, Literal
from uuid import UUID

from pydantic import UUID4, BaseModel, ConfigDict, Field

FIXTURE_WORKFLOW_ID = UUID("00000000-0000-4000-8000-000000000001")
MAX_RESULT_BYTES = 16 * 1024
MAX_COLLECTION_ITEMS = 50
MAX_SUMMARY_LENGTH = 256

CanonicalUUID4 = Annotated[
    str,
    Field(pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"),
]


class McpContract(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True, extra="forbid")


class WorkflowScope(McpContract):
    workflow_id: CanonicalUUID4
    expected_revision: int = Field(ge=0)


class ExecutionRequest(WorkflowScope):
    profile: Literal["sequential"]


class ExecutionEvidenceRequest(WorkflowScope):
    run_id: CanonicalUUID4


class FixtureStatus(McpContract):
    source: Literal["fixture"]
    workflow_id: UUID4
    revision: int = Field(ge=0)
    phase: Literal["requirements"]
    status: Literal["active"]


class FixtureAnalysis(McpContract):
    source: Literal["fixture"]
    workflow_id: UUID4
    revision: int = Field(ge=0)
    requirement_id: Literal["fixture-requirement"]
    summary: str = Field(max_length=MAX_SUMMARY_LENGTH)
    findings: tuple[str, ...] = Field(max_length=MAX_COLLECTION_ITEMS)


class ProjectionLimitError(ValueError):
    """A projection cannot be disclosed within the configured limits."""


def bounded_json(projection: dict[str, object]) -> str:
    """Serialize only an already-allowlisted JSON projection, never raw records."""

    def check(value: object) -> None:
        if isinstance(value, str):
            if len(value) > MAX_SUMMARY_LENGTH:
                raise ProjectionLimitError("PROJECTION_LIMIT")
        elif isinstance(value, dict):
            if len(value) > MAX_COLLECTION_ITEMS:
                raise ProjectionLimitError("PROJECTION_LIMIT")
            for key, item in value.items():
                if not isinstance(key, str):
                    raise ProjectionLimitError("PROJECTION_LIMIT")
                check(key)
                check(item)
        elif isinstance(value, (list, tuple)):
            if len(value) > MAX_COLLECTION_ITEMS:
                raise ProjectionLimitError("PROJECTION_LIMIT")
            for item in value:
                check(item)
        elif value is not None and type(value) not in (bool, int, float):
            raise ProjectionLimitError("PROJECTION_LIMIT")

    check(projection)
    try:
        serialized = json.dumps(
            projection, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        )
        if len(serialized.encode("utf-8")) > MAX_RESULT_BYTES:
            raise ProjectionLimitError("PROJECTION_LIMIT")
    except (TypeError, ValueError, UnicodeError):
        raise ProjectionLimitError("PROJECTION_LIMIT") from None
    return serialized
