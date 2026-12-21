"""Real local wire, failure and lifecycle acceptance for the MCP fixture."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import anyio
import pytest
from anyio.streams.buffered import BufferedByteReceiveStream
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters, get_default_environment
from mcp.shared.exceptions import MCPError, RequestTimeoutError
from mcp_types import (
    CLIENT_CAPABILITIES_META_KEY,
    CLIENT_INFO_META_KEY,
    PROTOCOL_VERSION_META_KEY,
)

ROOT = Path(__file__).resolve().parents[2]
SERVER = [sys.executable, "-E", "-s", "-m", "exercises.agentic_qa.mcp_server"]
PROTOCOL = "2026-07-28"


def request_meta(version: str = PROTOCOL) -> dict:
    return {
        PROTOCOL_VERSION_META_KEY: version,
        CLIENT_CAPABILITIES_META_KEY: {},
        CLIENT_INFO_META_KEY: {"name": "qa-raw-wire-test", "version": "1"},
    }


def test_raw_wire_recovers_and_direct_child_exits_on_eof() -> None:
    """Malformed frames, unknown methods and versions cannot become successes."""

    async def exercise() -> None:
        with anyio.fail_after(30):
            async with await anyio.open_process(
                SERVER,
                cwd=ROOT,
                env=get_default_environment(),
                stderr=subprocess.DEVNULL,
            ) as process:
                assert process.stdin is not None and process.stdout is not None
                reader = BufferedByteReceiveStream(process.stdout)

                async def exchange(request_id: int, method: str, params: dict) -> dict:
                    frame = {
                        "jsonrpc": "2.0", "id": request_id,
                        "method": method, "params": params,
                    }
                    await process.stdin.send(json.dumps(frame).encode("utf-8") + b"\n")
                    for _ in range(8):
                        response = json.loads(await reader.receive_until(b"\n", 65536))
                        assert response["jsonrpc"] == "2.0"
                        if response.get("id") == request_id:
                            return response
                        assert response.get("id") is None
                    raise AssertionError("No matching JSON-RPC response")

                try:
                    # No recoverable request ID; SDK may discard this malformed frame.
                    await process.stdin.send(b"{invalid-json\n")
                    discovery = await exchange(1, "server/discover", {"_meta": request_meta()})
                    assert PROTOCOL in discovery["result"]["supportedVersions"]

                    unsupported = await exchange(
                        2, "tools/list", {"_meta": request_meta("2099-01-01")}
                    )
                    assert unsupported["error"]["code"] == -32022

                    unknown = await exchange(3, "qa/unsupported", {"_meta": request_meta()})
                    assert unknown["error"]["code"] == -32601

                    malformed = await exchange(
                        4, "tools/call",
                        {"_meta": request_meta(), "name": "qa_get_status", "arguments": []},
                    )
                    assert malformed["error"]["code"] in {-32600, -32602}

                    status = await exchange(
                        5, "tools/call",
                        {"_meta": request_meta(), "name": "qa_get_status", "arguments": {}},
                    )
                    assert status["result"]["structuredContent"] == {
                        "source": "fixture",
                        "workflow_id": "00000000-0000-4000-8000-000000000001",
                        "revision": 0,
                        "phase": "requirements",
                        "status": "active",
                    }
                    await process.stdin.aclose()
                    assert await process.wait() == 0
                finally:
                    # A failure must not leave this directly owned test child alive.
                    if process.returncode is None:
                        with anyio.CancelScope(shield=True):
                            process.kill()
                            with anyio.fail_after(5):
                                await process.wait()

    anyio.run(exercise)


def test_alternative_transport_cli_rejected() -> None:
    completed = subprocess.run(
        [*SERVER, "--transport", "http"],
        cwd=ROOT,
        env=get_default_environment(),
        capture_output=True,
        encoding="utf-8",
        timeout=15,
        check=False,
    )
    assert completed.returncode != 0
    assert completed.stdout == ""
    assert "Usage: python -m exercises.agentic_qa.mcp_server" in completed.stderr


def test_client_rejects_child_exit_before_discovery() -> None:
    parameters = StdioServerParameters(
        command=sys.executable, args=["-I", "-c", "raise SystemExit(7)"]
    )

    async def exercise() -> None:
        with anyio.fail_after(15):
            with pytest.raises((MCPError, ExceptionGroup, anyio.EndOfStream,
                                anyio.BrokenResourceError, anyio.ClosedResourceError)) as error:
                async with Client(parameters, mode="auto", read_timeout_seconds=2):
                    pytest.fail("Exited server must not establish a working connection")

            def leaves(exc):
                if isinstance(exc, ExceptionGroup):
                    for child in exc.exceptions:
                        yield from leaves(child)
                else:
                    yield exc

            assert all(
                isinstance(item, (MCPError, anyio.EndOfStream,
                                  anyio.BrokenResourceError, anyio.ClosedResourceError))
                for item in leaves(error.value)
            )

    anyio.run(exercise)


def test_real_tool_read_timeout_is_not_success() -> None:
    # Only this test-specific inert server has a slow tool; production fixture
    # inventory and its execution boundary are unchanged.
    script = """
import anyio
from mcp.server import MCPServer

server = MCPServer("qa-timeout-fixture")

@server.tool()
async def slow() -> str:
    await anyio.sleep(5)
    return "unexpected-success"

server.run(transport="stdio")
"""
    parameters = StdioServerParameters(
        command=sys.executable, args=["-I", "-c", script]
    )

    async def exercise() -> None:
        with anyio.fail_after(20):
            async with Client(parameters, mode="auto", read_timeout_seconds=5) as client:
                assert client.protocol_version == PROTOCOL
                assert [tool.name for tool in (await client.list_tools()).tools] == ["slow"]
                with pytest.raises(RequestTimeoutError):
                    await client.call_tool("slow", {}, read_timeout_seconds=0.2)

    anyio.run(exercise)
