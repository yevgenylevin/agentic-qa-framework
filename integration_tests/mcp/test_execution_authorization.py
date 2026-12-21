"""Verify the real adapter's authorization and budget boundary without running QA."""

import sys
from uuid import UUID, uuid4

import anyio
import pytest
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters

from exercises.agentic_qa.mcp_contracts import ExecutionRequest, WorkflowScope
from exercises.agentic_qa.mcp_server import BoundaryRejected
from integration_tests.mcp.test_workflow import ROOT, assert_rejected
from integration_tests.mcp.workflow_host import RecordingRunner, create_bridge


@pytest.mark.parametrize(("stage", "reason"), [
    ("execution_unbound", "EXECUTION_DISABLED"),
    ("execution_missing", "AUTHORIZATION_REJECTED"),
    ("execution_denied", "AUTHORIZATION_REJECTED"),
    ("execution_stale", "AUTHORIZATION_REJECTED"),
    ("execution_mismatch", "AUTHORIZATION_REJECTED"),
    ("execution_budget", "EXECUTION_BUDGET_EXHAUSTED"),
])
def test_rejections_do_not_invoke_runner(tmp_path, stage, reason):
    runner = RecordingRunner()
    bridge = create_bridge(tmp_path, stage, runner=runner)
    before = bridge.status()
    request = ExecutionRequest(
        workflow_id=str(before.workflow_id), expected_revision=before.revision, profile="sequential",
    )
    with pytest.raises(BoundaryRejected) as rejected:
        bridge.request_execution(request)
    assert rejected.value.message == reason
    assert bridge.status() == before
    assert runner.calls == []
    with bridge.operator_session() as session:
        assert session.execution_history == ()


def test_authorized_exact_scope_and_no_replay(tmp_path):
    runner = RecordingRunner()
    bridge = create_bridge(tmp_path, "execution_authorized", runner=runner)
    before = bridge.status()
    request = ExecutionRequest(
        workflow_id=str(before.workflow_id), expected_revision=before.revision, profile="sequential",
    )
    for changes, reason in (
        ({"workflow_id": str(uuid4())}, "FOREIGN_WORKFLOW"),
        ({"expected_revision": before.revision - 1}, "STALE_REVISION"),
    ):
        with pytest.raises(BoundaryRejected) as rejected:
            bridge.request_execution(request.model_copy(update=changes))
        assert rejected.value.message == reason
        assert runner.calls == []
        assert bridge.status() == before

    receipt = bridge.request_execution(request)
    assert receipt.workflow_id == before.workflow_id
    assert receipt.revision == before.revision
    assert receipt.attempt_recorded is True
    assert receipt.qa_verdict == "not_projected"
    assert len(runner.calls) == 1
    invocation = runner.calls[0]
    assert invocation.argv[:7] == (sys.executable, "-m", "pytest", "-q", "-n", "0", "--qa-report")
    assert invocation.timeout_seconds == 30
    assert dict(invocation.environment) == {"PATH": "trusted"}
    with bridge.operator_session() as session:
        assert len(session.execution_history) == 1
        assert not session.execution_history[0].receipt.execution.result.report_evidence.available
    with pytest.raises(BoundaryRejected) as duplicate:
        bridge.request_execution(request)
    assert duplicate.value.message == "EXECUTION_ALREADY_ATTEMPTED"
    assert len(runner.calls) == 1
    assert bridge.status() == before


def test_planning_budget_denies_further_proposals(tmp_path):
    bridge = create_bridge(tmp_path, "risk_budget")
    before = bridge.status()
    request = WorkflowScope(workflow_id=str(before.workflow_id), expected_revision=before.revision)
    with pytest.raises(BoundaryRejected) as rejected:
        bridge.assess_risks(request)
    assert rejected.value.message == "PLANNING_BUDGET_EXHAUSTED"
    assert bridge.status() == before


@pytest.mark.parametrize("stage", ["execution_authorized", "execution_denied"])
def test_execution_approval_over_independent_stdio(stage):
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-E", "-s", "-m", "integration_tests.mcp.workflow_host", stage],
        cwd=ROOT, encoding_error_handler="strict",
    )

    async def exercise():
        with anyio.fail_after(30):
            async with Client(parameters, mode="auto", read_timeout_seconds=10) as client:
                before = (await client.call_tool("qa_get_status", {})).structured_content
                assert before["phase"] == "execution"
                request = {
                    "workflow_id": before["workflow_id"],
                    "expected_revision": before["revision"],
                    "profile": "sequential",
                }
                for field, value in (
                    ("authorization_id", str(uuid4())), ("approved", True),
                    ("max_attempts", 50), ("args", ["--collect-only"]),
                ):
                    assert_rejected(
                        await client.call_tool(
                            "qa_request_execution", {"request": {**request, field: value}},
                        ),
                        "INVALID_ARGUMENTS",
                    )
                result = await client.call_tool("qa_request_execution", {"request": request})
                if stage == "execution_denied":
                    assert_rejected(result, "AUTHORIZATION_REJECTED")
                else:
                    assert not result.is_error
                    run_id = result.structured_content["run_id"]
                    assert UUID(run_id).version == 4
                    assert result.structured_content == {
                        "source": "workflow", "workflow_id": before["workflow_id"],
                        "revision": before["revision"], "operation": "pytest_regression",
                        "profile": "sequential", "run_id": run_id,
                        "attempt_recorded": True, "qa_verdict": "not_projected",
                    }
                    assert_rejected(
                        await client.call_tool("qa_request_execution", {"request": request}),
                        "EXECUTION_ALREADY_ATTEMPTED",
                    )
                assert (await client.call_tool("qa_get_status", {})).structured_content == before

    anyio.run(exercise)
