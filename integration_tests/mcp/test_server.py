"""Explicit SDK integration tests; no paid provider or QA workload."""

import sys
from importlib.metadata import version
from pathlib import Path

import anyio
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters


def test_fixture_status_over_real_stdio() -> None:
    """Use an independent SDK client and a separate server process."""
    assert version("mcp") == version("mcp-types") == "2.4.0"
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-E", "-s", "-m", "exercises.agentic_qa.mcp_server"],
        cwd=Path(__file__).resolve().parents[2],
        encoding_error_handler="strict",
    )

    async def exercise() -> None:
        with anyio.fail_after(30):
            async with Client(
                parameters, mode="auto", read_timeout_seconds=10
            ) as client:
                assert client.protocol_version == "2026-07-28"
                assert client.server_capabilities.tools is not None

                listing = await client.list_tools()
                assert listing.next_cursor is None
                assert [tool.name for tool in listing.tools] == ["qa_get_status"]
                tool = listing.tools[0]
                assert tool.input_schema.get("properties", {}) == {}
                assert tool.output_schema is not None

                result = await client.call_tool("qa_get_status", {})
                assert not result.is_error
                assert result.structured_content == {
                    "source": "fixture",
                    "workflow_id": "00000000-0000-4000-8000-000000000001",
                    "revision": 0,
                    "phase": "requirements",
                    "status": "active",
                }

    anyio.run(exercise)
