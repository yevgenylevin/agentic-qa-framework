"""Independent local MCP consumer for the explicitly synthetic fixture."""

from __future__ import annotations

import argparse
import json
import sys
from importlib.metadata import version
from pathlib import Path

import anyio
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters

from .mcp_contracts import (
    MAX_RESULT_BYTES,
    FixtureAnalysis,
    FixtureStatus,
    WorkflowScope,
    bounded_json,
)

EXPECTED_TOOLS = {"qa_get_status", "qa_analyze_requirement", "qa_request_execution"}
EXPECTED_RESOURCES = {"qa://capabilities", "qa://workflow/status"}
COMMANDS = ("discover", "status", "analyze", "resources", "execution-denial")


class ClientRejected(RuntimeError):
    """A fixed client-side rejection reason, never a raw server error."""


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ClientRejected(reason)


async def show_discovery(client: Client) -> None:
    listing = await client.list_tools()
    names = [item.name for item in listing.tools]
    require(
        listing.next_cursor is None and len(names) == len(EXPECTED_TOOLS)
        and set(names) == EXPECTED_TOOLS,
        "UNEXPECTED_TOOL_INVENTORY",
    )
    resources = await client.list_resources()
    uris = [str(item.uri) for item in resources.resources]
    require(
        resources.next_cursor is None and len(uris) == len(EXPECTED_RESOURCES)
        and set(uris) == EXPECTED_RESOURCES,
        "UNEXPECTED_RESOURCE_INVENTORY",
    )
    templates = await client.list_resource_templates()
    require(
        not templates.resource_templates and templates.next_cursor is None,
        "UNEXPECTED_RESOURCE_TEMPLATE",
    )
    print("Tools:", ", ".join(sorted(names)))
    print("Resources:", ", ".join(sorted(uris)))


def structured_json(result) -> str:
    require(not result.is_error and result.structured_content is not None, "TOOL_REJECTED")
    require(
        len(result.model_dump_json(by_alias=True, exclude_none=True).encode("utf-8"))
        <= MAX_RESULT_BYTES,
        "PROJECTION_LIMIT",
    )
    return bounded_json(result.structured_content)


async def status(client: Client) -> FixtureStatus:
    result = await client.call_tool("qa_get_status", {})
    return FixtureStatus.model_validate_json(structured_json(result))


def scope_for(snapshot: FixtureStatus) -> dict[str, object]:
    return WorkflowScope(
        workflow_id=str(snapshot.workflow_id),
        expected_revision=snapshot.revision,
    ).model_dump(mode="json")


async def show_status(client: Client) -> None:
    print("Fixture status:", bounded_json((await status(client)).model_dump(mode="json")))


async def show_analysis(client: Client) -> None:
    snapshot = await status(client)
    result = await client.call_tool(
        "qa_analyze_requirement", {"request": scope_for(snapshot)}
    )
    analysis = FixtureAnalysis.model_validate_json(structured_json(result))
    require(
        analysis.workflow_id == snapshot.workflow_id and analysis.revision == snapshot.revision,
        "ANALYSIS_SCOPE_MISMATCH",
    )
    print("Fixture analysis:", bounded_json(analysis.model_dump(mode="json")))


async def resource_json(client: Client, uri: str) -> dict[str, object]:
    require(uri in EXPECTED_RESOURCES, "UNSUPPORTED_RESOURCE")
    result = await client.read_resource(uri)
    require(len(result.contents) == 1, "UNEXPECTED_RESOURCE_CONTENT")
    content = result.contents[0]
    text = getattr(content, "text", None)
    require(
        str(content.uri) == uri and isinstance(text, str)
        and len(text.encode("utf-8")) <= MAX_RESULT_BYTES,
        "UNEXPECTED_RESOURCE_CONTENT",
    )
    data = json.loads(text)
    require(isinstance(data, dict), "UNEXPECTED_RESOURCE_CONTENT")
    bounded_json(data)
    return data


async def show_resources(client: Client) -> None:
    policy = await resource_json(client, "qa://capabilities")
    tools = policy.get("tools")
    require(
        set(policy) == {"source", "tools", "execution_allowed"}
        and policy["source"] == "fixture" and policy["execution_allowed"] is False
        and isinstance(tools, list) and all(isinstance(name, str) for name in tools)
        and len(tools) == len(EXPECTED_TOOLS) and set(tools) == EXPECTED_TOOLS,
        "UNEXPECTED_CAPABILITY_POLICY",
    )
    data = await resource_json(client, "qa://workflow/status")
    resource_status = FixtureStatus.model_validate_json(bounded_json(data))
    require(resource_status == await status(client), "RESOURCE_SCOPE_MISMATCH")
    print("Fixture capability policy:", bounded_json(policy))
    print("Fixture status resource:", bounded_json(resource_status.model_dump(mode="json")))


async def show_execution_denial(client: Client) -> None:
    snapshot = await status(client)
    result = await client.call_tool(
        "qa_request_execution",
        {"request": {**scope_for(snapshot), "profile": "sequential"}},
    )
    require(
        result.is_error and result.structured_content is None and len(result.content) == 1
        and result.content[0].type == "text"
        and result.content[0].text == "EXECUTION_DISABLED",
        "UNEXPECTED_EXECUTION_RESPONSE",
    )
    require(await status(client) == snapshot, "FIXTURE_STATUS_CHANGED")
    print("Execution request: EXECUTION_DISABLED (expected fixture rejection)")


async def run_command(client: Client, command: str) -> None:
    if command == "discover":
        await show_discovery(client)
    elif command == "status":
        await show_status(client)
    elif command == "analyze":
        await show_analysis(client)
    elif command == "resources":
        await show_resources(client)
    elif command == "execution-denial":
        await show_execution_denial(client)
    else:
        print("Unsupported command; use help.")


async def interactive_menu(client: Client) -> None:
    print("Commands:", ", ".join((*COMMANDS, "help", "quit")))
    while True:
        try:
            command = (await anyio.to_thread.run_sync(input, "mcp> ")).strip().lower()
        except EOFError:
            return
        if command == "quit":
            return
        if command == "help":
            print("Commands:", ", ".join((*COMMANDS, "help", "quit")))
            continue
        with anyio.fail_after(30):
            await run_command(client, command)


async def run(interactive: bool) -> None:
    require(version("mcp") == version("mcp-types") == "2.4.0", "SDK_VERSION_MISMATCH")
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-E", "-s", "-m", "exercises.agentic_qa.mcp_server"],
        cwd=Path(__file__).resolve().parents[2],
        encoding_error_handler="strict",
    )
    async with Client(parameters, mode="auto", read_timeout_seconds=10) as client:
        require(client.protocol_version == "2026-07-28", "PROTOCOL_VERSION_MISMATCH")
        print("MCP fixture connected: protocol 2026-07-28")
        with anyio.fail_after(30):
            await show_discovery(client)
        if interactive:
            await interactive_menu(client)
        else:
            with anyio.fail_after(30):
                for command in COMMANDS[1:]:
                    await run_command(client, command)
    print("MCP fixture client closed.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Local read-only MCP fixture client.")
    parser.add_argument("--interactive", action="store_true", help="Open a fixed command menu.")
    arguments = parser.parse_args()
    try:
        anyio.run(run, arguments.interactive)
    except ClientRejected as exc:
        print(f"MCP client rejected: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("MCP client interrupted.", file=sys.stderr)
        return 130
    except Exception:
        print("MCP client failed; no QA success inferred.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
