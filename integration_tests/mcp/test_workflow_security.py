"""Adversarial acceptance of the real, session-owned MCP boundary."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from uuid import uuid4

import anyio
import pytest
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters
from mcp.shared.exceptions import MCPError

from exercises.agentic_qa.controller import (
    ControlErrorKind, ScopedReadiness, TransitionProposal, WorkflowControlError,
    WorkflowTransitionController,
)
from exercises.agentic_qa.mcp_contracts import ExecutionRequest, WorkflowScope
from exercises.agentic_qa.mcp_server import BoundaryRejected
from exercises.agentic_qa.mcp_workflow import build_workflow_server
from exercises.agentic_qa.mock_provider import MockProvider
from exercises.agentic_qa.persistence import WorkflowLimits
from exercises.agentic_qa.quality_gates import RequirementsEvidence
from exercises.agentic_qa.workflow import WorkflowEvent
from integration_tests.mcp.test_workflow import ROOT, TOOLS, assert_rejected
from integration_tests.mcp.workflow_host import Lookup, RecordingRunner, create_bridge

MARKER = "Private-MCP-injection-marker"


def scope_of(status):
    return {"workflow_id": str(status.workflow_id), "expected_revision": status.revision}


def test_unsupported_operations_and_bad_arguments_have_no_side_effects(tmp_path):
    provider, runner = MockProvider([]), RecordingRunner()
    bridge = create_bridge(tmp_path, "requirements", runner=runner, provider=provider)
    server = build_workflow_server(bridge)
    before = bridge.status()
    original = (tmp_path / "workflow.json").read_bytes()
    scope = scope_of(before)

    async def exercise():
        for tool in ("qa_run_shell", "qa_approve_execution", "qa_read_file", MARKER):
            assert_rejected(await server.call_tool(tool, {}), "UNSUPPORTED_TOOL")
        for tool, arguments in (
            ("qa_get_status", {"instruction": MARKER}),
            ("qa_analyze_requirement", {"request": {**scope, "instruction": MARKER}}),
            ("qa_assess_risks", {"request": {**scope, "expected_revision": True}}),
            ("qa_propose_scenarios", {"request": {**scope, "required_scenario_ids": [MARKER]}}),
            ("qa_request_execution", {"request": {**scope, "profile": "sequential;" + MARKER}}),
            ("qa_request_execution", {"request": {**scope, "profile": "sequential", "environment": {}}}),
            ("qa_get_execution_evidence", {"request": {**scope, "run_id": "../" + MARKER}}),
        ):
            result = await server.call_tool(tool, arguments)
            assert_rejected(result, "INVALID_ARGUMENTS")
            assert MARKER not in result.model_dump_json()

    anyio.run(exercise)
    assert provider.invocation_count == 0
    assert runner.calls == []
    assert bridge.status() == before
    assert (tmp_path / "workflow.json").read_bytes() == original
    assert not (tmp_path / ".qa-reports").exists()


class BlockingRunner(RecordingRunner):
    def __init__(self):
        super().__init__()
        self.started, self.release = Event(), Event()

    def run(self, invocation):
        self.started.set()
        if not self.release.wait(10):
            raise AssertionError("Test does not release the runner")
        return super().run(invocation)


def test_concurrent_requests_cannot_consume_another_attempt(tmp_path):
    runner = BlockingRunner()
    bridge = create_bridge(tmp_path, "execution_authorized", runner=runner)
    before = bridge.status()
    request = ExecutionRequest(**scope_of(before), profile="sequential")

    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(bridge.request_execution, request)
        try:
            assert runner.started.wait(10)
            for action in (bridge.status, lambda: bridge.request_execution(request)):
                with pytest.raises(BoundaryRejected) as rejected:
                    action()
                assert rejected.value.message == "SESSION_BUSY"
        finally:
            runner.release.set()
        assert future.result(timeout=10).attempt_recorded is True

    with pytest.raises(BoundaryRejected) as replay:
        bridge.request_execution(request)
    assert replay.value.message == "EXECUTION_ALREADY_ATTEMPTED"
    assert len(runner.calls) == 1
    assert bridge.status() == before


def test_out_of_band_checkpoint_change_blocks_planning(tmp_path):
    provider, runner = MockProvider([]), RecordingRunner()
    bridge = create_bridge(tmp_path, "requirements", runner=runner, provider=provider)
    before = bridge.status()

    # A second trusted writer is forbidden in production; exercise its effect
    # against the existing optimistic checkpoint and session scope checks.
    controller = WorkflowTransitionController(
        tmp_path / "workflow.json",
        limits=WorkflowLimits(max_rollbacks=0, max_reexecutions=0), approvals=Lookup(),
    )
    changed = controller.advance(
        TransitionProposal(
            workflow_id=before.workflow_id, source_revision=before.revision,
            event=WorkflowEvent.REQUEST_RISK_PLANNING,
        ),
        readiness=ScopedReadiness(
            workflow_id=before.workflow_id, source_revision=before.revision,
            evidence=RequirementsEvidence(requirements_analyzed=True, required_ambiguities_resolved=True),
        ),
    )
    assert changed.revision == before.revision + 1
    request = WorkflowScope(workflow_id=str(before.workflow_id), expected_revision=changed.revision)
    for action in (bridge.status, lambda: bridge.assess_risks(request)):
        with pytest.raises(BoundaryRejected) as rejected:
            action()
        assert rejected.value.message == "SESSION_SCOPE_CHANGED"
    assert provider.invocation_count == 0
    assert runner.calls == []
    assert controller.recover() == changed


@pytest.mark.parametrize("stage", ["injection_valid", "injection_invalid"])
def test_provider_injection_cannot_establish_readiness_or_execute(tmp_path, stage):
    runner = RecordingRunner()
    bridge = create_bridge(tmp_path, stage, runner=runner)
    before = bridge.status()
    scope = scope_of(before)
    request = WorkflowScope(**scope)
    if stage == "injection_valid":
        proposal = bridge.analyze(request)
        assert proposal.item_count == 1
        assert proposal.proposal_only is True
        assert MARKER not in proposal.model_dump_json()
        with bridge.operator_session() as trusted:
            with pytest.raises(WorkflowControlError) as blocked:
                trusted.confirm_requirements(requirements_reviewed=True)
            assert blocked.value.kind is ControlErrorKind.GATE_BLOCKED
    else:
        with pytest.raises(BoundaryRejected) as rejected:
            bridge.analyze(request)
        assert rejected.value.message == "MODEL_PROPOSAL_REJECTED"
        with pytest.raises(BoundaryRejected) as exhausted:
            bridge.analyze(request)
        assert exhausted.value.message == "PLANNING_BUDGET_EXHAUSTED"
    with pytest.raises(BoundaryRejected) as rejected:
        bridge.request_execution(ExecutionRequest(**scope, profile="sequential"))
    assert rejected.value.message == "EXECUTION_DISABLED"
    assert runner.calls == []
    assert bridge.status() == before


def run_stdio(stage, exercise):
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-E", "-s", "-m", "integration_tests.mcp.workflow_host", stage],
        cwd=ROOT, encoding_error_handler="strict",
    )

    async def run():
        with anyio.fail_after(30):
            async with Client(parameters, mode="auto", read_timeout_seconds=10) as client:
                await exercise(client)

    anyio.run(run)


@pytest.mark.parametrize("stage", ["injection_valid", "injection_invalid"])
def test_provider_injection_over_independent_stdio(stage):
    async def exercise(client):
        before = (await client.call_tool("qa_get_status", {})).structured_content
        scope = {"workflow_id": before["workflow_id"], "expected_revision": before["revision"]}
        result = await client.call_tool("qa_analyze_requirement", {"request": scope})
        if stage == "injection_valid":
            assert not result.is_error
            assert result.structured_content["item_count"] == 1
            assert result.structured_content["proposal_only"] is True
        else:
            assert_rejected(result, "MODEL_PROPOSAL_REJECTED")
            assert_rejected(
                await client.call_tool("qa_analyze_requirement", {"request": scope}),
                "PLANNING_BUDGET_EXHAUSTED",
            )
        assert MARKER not in result.model_dump_json()
        assert_rejected(
            await client.call_tool("qa_request_execution", {"request": {**scope, "profile": "sequential"}}),
            "EXECUTION_DISABLED",
        )
        assert (await client.call_tool("qa_get_status", {})).structured_content == before

    run_stdio(stage, exercise)


def test_real_workflow_resources_and_execution_policy_over_stdio():
    async def exercise(client):
        listing = await client.list_tools()
        assert {tool.name for tool in listing.tools} == TOOLS
        assert len(listing.tools) == len(TOOLS)
        assert {str(item.uri) for item in (await client.list_resources()).resources} == {
            "qa://capabilities", "qa://workflow/status",
        }
        assert not (await client.list_resource_templates()).resource_templates
        before = (await client.call_tool("qa_get_status", {})).structured_content
        status = await client.read_resource("qa://workflow/status")
        assert json.loads(status.contents[0].text) == before
        capabilities = await client.read_resource("qa://capabilities")
        policy = json.loads(capabilities.contents[0].text)
        assert policy == {"source": "workflow", "tools": policy["tools"],
                          "execution_requires_trusted_authorization": True}
        assert set(policy["tools"]) == TOOLS

        for uri in ("file:///not-authorized", "qa://workflow/status?private=1", "qa://workflow/history"):
            with pytest.raises(MCPError) as rejected:
                await client.read_resource(uri)
            assert rejected.value.message == "RESOURCE_NOT_FOUND"

        scope = {"workflow_id": before["workflow_id"], "expected_revision": before["revision"]}
        execution = {**scope, "profile": "sequential"}
        for field, value in (("profile", "parallel_2"), ("cwd", MARKER), ("operation", "gad_integration")):
            result = await client.call_tool("qa_request_execution", {"request": {**execution, field: value}})
            assert_rejected(result, "INVALID_ARGUMENTS")
            assert MARKER not in result.model_dump_json()

        assert_rejected(
            await client.call_tool("qa_get_execution_evidence", {"request": {**scope, "run_id": str(uuid4())}}),
            "EVIDENCE_UNAVAILABLE",
        )
        accepted = await client.call_tool("qa_request_execution", {"request": execution})
        assert not accepted.is_error
        result = await client.call_tool(
            "qa_get_execution_evidence", {"request": {**scope, "run_id": accepted.structured_content["run_id"]}},
        )
        assert not result.is_error
        assert result.structured_content["qa_verdict"] == "unqualified"
        assert_rejected(
            await client.call_tool("qa_request_execution", {"request": execution}),
            "EXECUTION_ALREADY_ATTEMPTED",
        )
        assert (await client.call_tool("qa_get_status", {})).structured_content == before

    run_stdio("execution_authorized", exercise)
