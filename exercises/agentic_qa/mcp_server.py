"""Local, read-only MCP protocol fixture; not an execution adapter."""

from __future__ import annotations

import sys
from importlib.metadata import version
from typing import Literal
from uuid import UUID

from mcp.server import MCPServer
from pydantic import UUID4, BaseModel, ConfigDict, Field

SDK_VERSION = "2.4.0"


class FixtureStatus(BaseModel):
    """Explicit safe projection of synthetic workflow status."""

    model_config = ConfigDict(strict=True, frozen=True, extra="forbid")

    source: Literal["fixture"]
    workflow_id: UUID4
    revision: int = Field(ge=0)
    phase: Literal["requirements"]
    status: Literal["active"]


def build_server() -> MCPServer:
    """Register only the supported deterministic fixture capability."""
    server = MCPServer(
        "agentic-qa-fixture",
        instructions="Read-only synthetic workflow fixture; no QA execution.",
    )

    @server.tool()
    def qa_get_status() -> FixtureStatus:
        """Return synthetic workflow status, not an actual QA result."""
        return FixtureStatus(
            source="fixture",
            workflow_id=UUID("00000000-0000-4000-8000-000000000001"),
            revision=0,
            phase="requirements",
            status="active",
        )

    return server


def main() -> None:
    """Run the fixed local stdio entry point without a network listener."""
    if sys.argv[1:]:
        raise SystemExit("Usage: python -m exercises.agentic_qa.mcp_server")
    if version("mcp") != SDK_VERSION or version("mcp-types") != SDK_VERSION:
        raise SystemExit(f"Install the pinned MCP {SDK_VERSION} environment")
    build_server().run(transport="stdio")


if __name__ == "__main__":
    main()
