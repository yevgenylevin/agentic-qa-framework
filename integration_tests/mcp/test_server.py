"""Explicit SDK integration tests; no paid provider or QA workload."""

import json
import sys
from importlib.metadata import version
from pathlib import Path

import anyio
import pytest
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters
from mcp.shared.exceptions import MCPError

WORKFLOW_ID = "00000000-0000-4000-8000-000000000001"
SCOPE = {"workflow_id": WORKFLOW_ID, "expected_revision": 0}
TOOL_NAMES = {"qa_get_status", "qa_analyze_requirement", "qa_request_execution"}
STATUS = {
    "source": "fixture",
    "workflow_id": WORKFLOW_ID,
    "revision": 0,
    "phase": "requirements",
    "status": "active",
}


def run_with_client(exercise) -> None:
    """Use an independent SDK client and a separate server process."""
    assert version("mcp") == version("mcp-types") == "2.4.0"
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-E", "-s", "-m", "exercises.agentic_qa.mcp_server"],
        cwd=Path(__file__).resolve().parents[2],
        encoding_error_handler="strict",
    )

    async def run() -> None:
        with anyio.fail_after(30):
            async with Client(
                parameters, mode="auto", read_timeout_seconds=10
            ) as client:
                assert client.protocol_version == "2026-07-28"
                assert client.server_capabilities.tools is not None
                await exercise(client)

    anyio.run(run)


def test_fixture_status_over_real_stdio() -> None:
    async def exercise(client):
        listing = await client.list_tools()
        assert listing.next_cursor is None
        assert {tool.name for tool in listing.tools} == TOOL_NAMES
        assert len(listing.tools) == len(TOOL_NAMES)
        tools = {tool.name: tool for tool in listing.tools}
        assert tools["qa_get_status"].input_schema.get("properties", {}) == {}
        assert tools["qa_get_status"].output_schema is not None
        assert tools["qa_analyze_requirement"].input_schema["required"] == ["request"]
        assert tools["qa_analyze_requirement"].output_schema is not None
        assert tools["qa_request_execution"].input_schema["required"] == ["request"]

        result = await client.call_tool("qa_get_status", {})
        assert not result.is_error
        assert result.structured_content == STATUS

    run_with_client(exercise)


def test_scoped_analysis_and_execution_denials() -> None:
    async def exercise(client):
        await client.list_tools()
        result = await client.call_tool("qa_analyze_requirement", {"request": SCOPE})
        assert not result.is_error
        assert result.structured_content == {
            "source": "fixture",
            "workflow_id": WORKFLOW_ID,
            "revision": 0,
            "requirement_id": "fixture-requirement",
            "summary": "Synthetic proposal only; no real requirement reviewed.",
            "findings": ["Fixture does not establish requirements readiness."],
        }

        cases = (
            ("qa_get_status", {"unexpected": "secret-marker"}, "INVALID_ARGUMENTS"),
            ("qa_analyze_requirement", {"request": {**SCOPE, "expected_revision": True}}, "INVALID_ARGUMENTS"),
            ("qa_analyze_requirement", {"request": {**SCOPE, "approval": "secret-marker"}}, "INVALID_ARGUMENTS"),
            ("qa_analyze_requirement", {"request": SCOPE, "extra": "secret-marker"}, "INVALID_ARGUMENTS"),
            ("qa_analyze_requirement", {"request": {**SCOPE, "expected_revision": 1}}, "STALE_REVISION"),
            ("qa_analyze_requirement", {"request": {**SCOPE, "workflow_id": "00000000-0000-4000-8000-000000000002"}}, "FOREIGN_WORKFLOW"),
            ("qa_request_execution", {"request": {**SCOPE, "profile": "parallel_2"}}, "INVALID_ARGUMENTS"),
            ("qa_request_execution", {"request": {**SCOPE, "profile": "sequential"}}, "EXECUTION_DISABLED"),
        )
        for name, arguments, code in cases:
            rejected = await client.call_tool(name, arguments)
            assert rejected.is_error, name
            assert rejected.structured_content is None
            assert len(rejected.content) == 1
            assert rejected.content[0].type == "text"
            assert rejected.content[0].text == code

        result = await client.call_tool("qa_get_status", {})
        assert not result.is_error
        assert result.structured_content == STATUS

    run_with_client(exercise)


def test_exact_safe_resources() -> None:
    async def exercise(client):
        resources = await client.list_resources()
        assert {str(item.uri) for item in resources.resources} == {
            "qa://capabilities", "qa://workflow/status",
        }
        assert len(resources.resources) == 2
        templates = await client.list_resource_templates()
        assert not templates.resource_templates

        status = await client.read_resource("qa://workflow/status")
        assert len(status.contents) == 1
        assert json.loads(status.contents[0].text) == STATUS

        policy = await client.read_resource("qa://capabilities")
        assert len(policy.contents) == 1
        data = json.loads(policy.contents[0].text)
        assert data["source"] == "fixture"
        assert set(data["tools"]) == TOOL_NAMES
        assert data["execution_allowed"] is False

        with pytest.raises(MCPError) as error:
            await client.read_resource("file:///not-authorized")
        assert error.value.message == "RESOURCE_NOT_FOUND"

    run_with_client(exercise)
