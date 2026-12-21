"""Independent stdio consumer of the real session using scripted proposals."""

import sys
from pathlib import Path

import anyio
import pytest
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters

from exercises.agentic_qa.mcp_contracts import ExecutionRequest
from exercises.agentic_qa.mcp_workflow import profile_proposal
from exercises.agentic_qa.tool_contracts import pytest_tool_args

ROOT = Path(__file__).resolve().parents[2]
TOOLS = {
    "qa_get_status", "qa_analyze_requirement", "qa_assess_risks",
    "qa_propose_scenarios", "qa_request_execution", "qa_get_execution_evidence",
}


def assert_rejected(result, reason):
    assert result.is_error
    assert result.structured_content is None
    assert len(result.content) == 1
    assert result.content[0].type == "text"
    assert result.content[0].text == reason


@pytest.mark.parametrize(
    ("stage", "revision", "tool", "kind", "item_count", "gaps", "wrong_phase"),
    [
        ("requirements", 0, "qa_analyze_requirement", "requirement_analysis", 0, None, "qa_assess_risks"),
        ("risk_planning", 1, "qa_assess_risks", "risk_assessment", 1, None, "qa_analyze_requirement"),
        ("test_design", 2, "qa_propose_scenarios", "scenario_plan", 1, 0, "qa_analyze_requirement"),
    ],
)
def test_real_session_planning(stage, revision, tool, kind, item_count, gaps, wrong_phase):
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-E", "-s", "-m", "integration_tests.mcp.workflow_host", stage],
        cwd=ROOT,
        encoding_error_handler="strict",
    )

    async def exercise():
        with anyio.fail_after(30):
            async with Client(parameters, mode="auto", read_timeout_seconds=10) as client:
                assert client.protocol_version == "2026-07-28"
                assert {entry.name for entry in (await client.list_tools()).tools} == TOOLS
                before = await client.call_tool("qa_get_status", {})
                assert not before.is_error
                snapshot = before.structured_content
                assert snapshot["source"] == "workflow"
                assert snapshot["phase"] == stage
                assert snapshot["revision"] == revision
                assert snapshot["status"] == "active"
                request = {
                    "workflow_id": snapshot["workflow_id"],
                    "expected_revision": revision,
                }

                result = await client.call_tool(tool, {"request": request})
                assert not result.is_error
                proposed = result.structured_content
                assert proposed["source"] == "workflow"
                assert proposed["kind"] == kind
                assert proposed["workflow_id"] == snapshot["workflow_id"]
                assert proposed["revision"] == revision
                assert proposed["requirement_revision"] == 1
                assert proposed["proposal_only"] is True
                assert proposed["item_count"] == item_count
                assert proposed.get("gap_count") == gaps
                if stage == "test_design":
                    assert len(proposed["plan_digest"]) == 64
                assert "Private-MCP-marker" not in result.model_dump_json()

                assert_rejected(
                    await client.call_tool(tool, {"request": request}),
                    "ARTIFACT_ALREADY_PREPARED",
                )
                assert_rejected(
                    await client.call_tool(wrong_phase, {"request": request}),
                    "WRONG_PHASE",
                )
                assert_rejected(
                    await client.call_tool(
                        "qa_request_execution", {"request": {**request, "profile": "sequential"}}
                    ),
                    "EXECUTION_DISABLED",
                )
                after = await client.call_tool("qa_get_status", {})
                assert not after.is_error
                assert after.structured_content == snapshot

    anyio.run(exercise)


def test_profile_translation_uses_existing_registry():
    proposal = profile_proposal(ExecutionRequest(
        workflow_id="00000000-0000-4000-8000-000000000001",
        expected_revision=0, profile="sequential",
    ))
    assert proposal.operation == "pytest_regression"
    assert pytest_tool_args(proposal) == ("-m", "pytest", "-q", "-n", "0")
