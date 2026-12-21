"""Qualify MCP consumption of real publication validation with synthetic runs."""

import sys
from uuid import uuid4

import anyio
import pytest
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters

from exercises.agentic_qa.mcp_contracts import ExecutionEvidenceRequest, ExecutionRequest
from exercises.agentic_qa.mcp_server import BoundaryRejected
from integration_tests.mcp.test_workflow import ROOT, assert_rejected
from integration_tests.mcp.workflow_host import PublishingRunner, RecordingRunner, create_bridge


@pytest.mark.parametrize(("case", "native", "status", "outcome", "verdict", "observations"), [
    ("passed", 0, "complete", "passed", "passed", 0),
    ("failed", 1, "complete", "failed", "failed", 1),
    ("no_tests", 5, "complete", "no_tests", "no_tests", 0),
    ("missing", 0, "unavailable", None, "unqualified", None),
    ("invalid", 0, "invalid", None, "unqualified", None),
    ("incomplete", 1, "incomplete", "failed", "unqualified", 1),
    ("inconsistent", 0, "inconsistent", "failed", "unqualified", 1),
    ("timeout", None, "unavailable", None, "unqualified", None),
    ("cleanup", 0, "complete", "passed", "unqualified", 0),
])
def test_evidence_projection_preserves_independent_facts(
    tmp_path, case, native, status, outcome, verdict, observations,
):
    runner = RecordingRunner() if case == "missing" else PublishingRunner(tmp_path, case)
    bridge = create_bridge(tmp_path, "execution_authorized", runner=runner)
    before = bridge.status()
    scope = {"workflow_id": str(before.workflow_id), "expected_revision": before.revision}
    invoked = bridge.request_execution(ExecutionRequest(**scope, profile="sequential"))
    request = ExecutionEvidenceRequest(**scope, run_id=str(invoked.run_id))
    evidence = bridge.execution_evidence(request)
    assert evidence.workflow_id == before.workflow_id
    assert evidence.revision == before.revision
    assert evidence.run_id == invoked.run_id
    assert evidence.attempt == 1
    assert evidence.native_exit_code == native
    assert evidence.process_status.value == ("timed_out" if case == "timeout" else "completed")
    assert evidence.reconciliation_required == (case == "cleanup")
    assert evidence.evidence_status.value == status
    assert evidence.reported_outcome == outcome
    assert evidence.qa_verdict == verdict
    assert evidence.report_coverage_verified == (status in ("complete", "inconsistent"))
    assert evidence.execution_count == (0 if observations is None or case == "no_tests" else 1)
    assert evidence.diagnostic_observation_count == observations
    assert evidence.diagnostic_omitted_count == (None if observations is None else 0)
    assert bridge.execution_evidence(request) == evidence
    assert len(runner.calls) == 1
    assert bridge.status() == before
    serialized = evidence.model_dump_json()
    for private in ("Private-MCP-marker", "authorization_id", "worker_id", "test_id", "argv", str(tmp_path)):
        assert private not in serialized


def test_evidence_requires_invoked_run_and_current_revision(tmp_path):
    runner = PublishingRunner(tmp_path, "passed")
    bridge = create_bridge(tmp_path, "execution_authorized", runner=runner)
    before = bridge.status()
    scope = {"workflow_id": str(before.workflow_id), "expected_revision": before.revision}
    with pytest.raises(BoundaryRejected) as rejected:
        bridge.execution_evidence(ExecutionEvidenceRequest(**scope, run_id=str(uuid4())))
    assert rejected.value.message == "EVIDENCE_UNAVAILABLE"
    assert runner.calls == []
    receipt = bridge.request_execution(ExecutionRequest(**scope, profile="sequential"))
    request = ExecutionEvidenceRequest(**scope, run_id=str(receipt.run_id))

    for changes, reason in (
        ({"workflow_id": str(uuid4())}, "FOREIGN_WORKFLOW"),
        ({"expected_revision": before.revision - 1}, "STALE_REVISION"),
        ({"run_id": str(uuid4())}, "EVIDENCE_UNAVAILABLE"),
    ):
        with pytest.raises(BoundaryRejected) as rejected:
            bridge.execution_evidence(request.model_copy(update=changes))
        assert rejected.value.message == reason
        assert bridge.status() == before

    with bridge.operator_session() as trusted:
        triage = trusted.enter_triage()
    assert triage.revision == before.revision + 1
    with pytest.raises(BoundaryRejected) as rejected:
        bridge.execution_evidence(request.model_copy(update={"expected_revision": triage.revision}))
    assert rejected.value.message == "WRONG_PHASE"
    assert len(runner.calls) == 1


@pytest.mark.parametrize(("stage", "verdict"), [
    ("evidence_passed", "passed"), ("evidence_failed", "failed"), ("execution_authorized", "unqualified"),
])
def test_evidence_is_typed_and_read_only_over_stdio(stage, verdict):
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-E", "-s", "-m", "integration_tests.mcp.workflow_host", stage],
        cwd=ROOT, encoding_error_handler="strict",
    )

    async def exercise():
        with anyio.fail_after(30):
            async with Client(parameters, mode="auto", read_timeout_seconds=10) as client:
                before = (await client.call_tool("qa_get_status", {})).structured_content
                scope = {
                    "workflow_id": before["workflow_id"],
                    "expected_revision": before["revision"],
                }
                result = await client.call_tool(
                    "qa_request_execution", {"request": {**scope, "profile": "sequential"}},
                )
                assert not result.is_error
                request = {**scope, "run_id": result.structured_content["run_id"]}
                for tampered, reason in (
                    ({"run_id": str(uuid4())}, "EVIDENCE_UNAVAILABLE"),
                    ({"run_id": "../publication.json"}, "INVALID_ARGUMENTS"),
                    ({"path": "publication.json"}, "INVALID_ARGUMENTS"),
                ):
                    assert_rejected(
                        await client.call_tool("qa_get_execution_evidence", {"request": {**request, **tampered}}),
                        reason,
                    )
                evidence = await client.call_tool("qa_get_execution_evidence", {"request": request})
                assert not evidence.is_error
                projected = evidence.structured_content
                assert projected["run_id"] == request["run_id"]
                assert projected["qa_verdict"] == verdict
                assert not set(projected) - {
                    "source", "workflow_id", "revision", "run_id", "attempt", "process_status",
                    "native_exit_code", "reconciliation_required", "evidence_status", "reported_outcome",
                    "report_coverage_verified", "execution_count", "diagnostic_observation_count",
                    "diagnostic_omitted_count", "qa_verdict",
                }
                assert "authorization_id" not in evidence.model_dump_json()
                again = await client.call_tool("qa_get_execution_evidence", {"request": request})
                assert again.structured_content == projected
                assert (await client.call_tool("qa_get_status", {})).structured_content == before

    anyio.run(exercise)
