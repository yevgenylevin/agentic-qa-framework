"""Local, read-only MCP protocol fixture; not an execution adapter."""

from __future__ import annotations

import sys
from importlib.metadata import version

from mcp.server import MCPServer
from mcp.shared.exceptions import MCPError
from mcp_types import CallToolResult, TextContent
from pydantic import ValidationError

from .mcp_contracts import (
    FIXTURE_WORKFLOW_ID,
    MAX_RESULT_BYTES,
    ExecutionRequest,
    FixtureAnalysis,
    FixtureStatus,
    ProjectionLimitError,
    WorkflowScope,
    bounded_json,
)

SDK_VERSION = "2.4.0"
TOOL_NAMES = ("qa_get_status", "qa_analyze_requirement", "qa_request_execution")
RESOURCE_URIS = ("qa://capabilities", "qa://workflow/status")


def rejected(code: str) -> CallToolResult:
    """Return a stable reason code without echoing caller or internal data."""
    return CallToolResult(content=[TextContent(type="text", text=code)], is_error=True)


def fixture_status() -> FixtureStatus:
    return FixtureStatus(
        source="fixture",
        workflow_id=FIXTURE_WORKFLOW_ID,
        revision=0,
        phase="requirements",
        status="active",
    )


class BoundaryRejected(MCPError):
    """Application-owned stable rejection, converted to a tool-level error."""

    def __init__(self, reason: str) -> None:
        allowed = {
            "EXECUTION_DISABLED", "SESSION_BUSY", "FOREIGN_WORKFLOW",
            "STALE_REVISION", "WRONG_PHASE", "SESSION_SCOPE_CHANGED",
            "ARTIFACT_ALREADY_PREPARED", "ORCHESTRATION_REJECTED",
            "AUTHORIZATION_REJECTED", "EXECUTION_ALREADY_ATTEMPTED",
            "EXECUTION_BUDGET_EXHAUSTED", "PLANNING_BUDGET_EXHAUSTED",
            "RECONCILIATION_REQUIRED", "EVIDENCE_UNAVAILABLE", "MODEL_PROPOSAL_REJECTED",
        }
        super().__init__(-32602, reason if reason in allowed else "TOOL_REJECTED")


class BoundedMCPServer(MCPServer):
    """Shared strict argument and safe response boundary, not a dispatcher."""

    request_contracts: dict = {}
    resource_uris: tuple[str, ...] = ()

    def scope_rejection(self, request: WorkflowScope) -> str | None:
        return None

    async def call_tool(self, name, arguments, context=None):
        if name not in self.request_contracts:
            return rejected("UNSUPPORTED_TOOL")
        if not isinstance(arguments, dict):
            return rejected("INVALID_ARGUMENTS")

        contract = self.request_contracts[name]
        if contract is None:
            if arguments:
                return rejected("INVALID_ARGUMENTS")
        else:
            if set(arguments) != {"request"}:
                return rejected("INVALID_ARGUMENTS")
            try:
                request = contract.model_validate(arguments["request"])
            except ValidationError:
                return rejected("INVALID_ARGUMENTS")
            reason = self.scope_rejection(request)
            if reason is not None:
                return rejected(reason)

        try:
            result = await super().call_tool(name, arguments, context)
            if not isinstance(result, CallToolResult):
                return rejected("UNSUPPORTED_RESULT")
            if result.is_error:
                return rejected("TOOL_REJECTED")
            if result.structured_content is None:
                return rejected("UNSUPPORTED_RESULT")
            bounded_json(result.structured_content)
            if len(result.model_dump_json(by_alias=True, exclude_none=True).encode("utf-8")) > MAX_RESULT_BYTES:
                return rejected("PROJECTION_LIMIT")
        except BoundaryRejected as exc:
            return rejected(exc.message)
        except ProjectionLimitError:
            return rejected("PROJECTION_LIMIT")
        except Exception:
            return rejected("TOOL_FAILED")
        return result

    async def read_resource(self, uri, context=None):
        if str(uri) not in self.resource_uris:
            raise MCPError(-32002, "RESOURCE_NOT_FOUND")
        try:
            return await super().read_resource(uri, context)
        except BoundaryRejected as exc:
            raise MCPError(-32602, exc.message) from None
        except Exception:
            raise MCPError(-32603, "RESOURCE_READ_FAILED") from None


class FixtureServer(BoundedMCPServer):
    """Retain the original fixture's fixed scope and inert operations."""

    request_contracts = {
        "qa_get_status": None,
        "qa_analyze_requirement": WorkflowScope,
        "qa_request_execution": ExecutionRequest,
    }
    resource_uris = RESOURCE_URIS

    def scope_rejection(self, request: WorkflowScope) -> str | None:
        if request.workflow_id != str(FIXTURE_WORKFLOW_ID):
            return "FOREIGN_WORKFLOW"
        if request.expected_revision != 0:
            return "STALE_REVISION"
        return None


def build_server() -> MCPServer:
    """Register a fixed read-only fixture and a forbidden execution proposal."""
    server = FixtureServer(
        "agentic-qa-fixture",
        instructions="Read-only synthetic workflow fixture; no QA execution.",
    )

    @server.tool()
    def qa_get_status() -> FixtureStatus:
        """Return synthetic workflow status, not an actual QA result."""
        return fixture_status()

    @server.tool()
    def qa_analyze_requirement(request: WorkflowScope) -> FixtureAnalysis:
        """Return a synthetic requirement-analysis proposal for the fixture scope."""
        return FixtureAnalysis(
            source="fixture",
            workflow_id=FIXTURE_WORKFLOW_ID,
            revision=request.expected_revision,
            requirement_id="fixture-requirement",
            summary="Synthetic proposal only; no real requirement reviewed.",
            findings=("Fixture does not establish requirements readiness.",),
        )

    @server.tool()
    def qa_request_execution(request: ExecutionRequest) -> CallToolResult:
        """Reject execution in the offline protocol fixture."""
        raise BoundaryRejected("EXECUTION_DISABLED")

    @server.resource(RESOURCE_URIS[0], mime_type="application/json")
    def capabilities() -> str:
        """Describe only registered fixture operations and their permissions."""
        return bounded_json({
            "source": "fixture",
            "tools": list(TOOL_NAMES),
            "execution_allowed": False,
        })

    @server.resource(RESOURCE_URIS[1], mime_type="application/json")
    def workflow_status() -> str:
        """Expose the same scoped synthetic projection as the status tool."""
        return bounded_json(fixture_status().model_dump(mode="json"))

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
