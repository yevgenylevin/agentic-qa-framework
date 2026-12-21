"""Offline MCP SDK qualification probe for Lesson 10.1.3."""

from __future__ import annotations

import sys
from importlib.metadata import version
from pathlib import Path

import anyio
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters
from mcp.server import MCPServer
from pydantic import BaseModel

SDK_VERSION = "2.4.0"
PROTOCOL_VERSION = "2026-07-28"


class SumResult(BaseModel):
    result: int


def run_server() -> None:
    """Expose exactly one inert tool over stdio."""
    server = MCPServer("qa-sdk-probe")

    @server.tool()
    def probe_sum(a: int, b: int) -> SumResult:
        """Return the sum of two integers without side effects."""
        return SumResult(result=a + b)

    server.run(transport="stdio")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


async def run_client() -> None:
    """Launch a separate process and verify a real protocol round trip."""
    require(version("mcp") == SDK_VERSION, "Unexpected MCP SDK version")
    require(version("mcp-types") == SDK_VERSION, "Unexpected MCP types version")
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-I", str(Path(__file__).resolve()), "--server"],
        encoding_error_handler="strict",
    )

    with anyio.fail_after(30):
        async with Client(parameters, mode="auto", read_timeout_seconds=10) as client:
            require(
                client.protocol_version == PROTOCOL_VERSION,
                f"Unexpected protocol: {client.protocol_version}",
            )
            require(
                client.server_capabilities.tools is not None,
                "Server did not declare the tools capability",
            )
            listing = await client.list_tools()
            require(
                [tool.name for tool in listing.tools] == ["probe_sum"]
                and listing.next_cursor is None,
                "Unexpected tool inventory",
            )
            schema = listing.tools[0].input_schema
            require(
                set(schema.get("required", [])) == {"a", "b"},
                "Unexpected input schema",
            )
            result = await client.call_tool("probe_sum", {"a": 1, "b": 2})
            require(not result.is_error, "Tool invocation failed")
            require(result.structured_content == {"result": 3}, "Unexpected result")
            print(f"SDK: {SDK_VERSION}; protocol: {client.protocol_version}")
            print("Discovery, typed tool listing and tool invocation: PASS")

    print("Stdio client context shutdown: PASS")


if __name__ == "__main__":
    if sys.argv[1:] == ["--server"]:
        run_server()
    elif not sys.argv[1:]:
        anyio.run(run_client)
    else:
        raise SystemExit("Usage: python tools/mcp_stdio_probe.py")
