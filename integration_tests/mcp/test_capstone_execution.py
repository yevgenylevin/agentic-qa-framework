"""Capstone execution boundary with synthetic runners; no real QA process."""

import json

import anyio
import pytest
from mcp.client import Client

from exercises.agentic_qa.mcp_capstone import (
    CapstoneError, CapstoneHost, execute_capstone,
)
from exercises.agentic_qa.mcp_workflow import build_workflow_server
from integration_tests.mcp.workflow_host import PublishingRunner, RecordingRunner


@pytest.mark.parametrize(("case", "native", "verdict", "g4", "observation"), [
    ("cleanup", 0, "unqualified", "blocked", "no_failure_reported_not_release_approval"),
    ("failed", 1, "failed", "not_evaluated", "reported_failure_cause_unconfirmed"),
    ("missing", 0, "unqualified", "blocked", "insufficient_validated_evidence"),
    ("timeout", None, "unqualified", "blocked", "native_process_not_completed"),
    ("passed", 0, "passed", "not_evaluated", "no_failure_reported_not_release_approval"),
])
def test_capstone_execution(tmp_path, case, native, verdict, g4, observation):
    runner = RecordingRunner() if case == "missing" else PublishingRunner(tmp_path, case)
    host = CapstoneHost(tmp_path, runner=runner)

    async def exercise():
        with anyio.fail_after(30):
            async with Client(build_workflow_server(host.bridge), mode="auto", cache=None,
                              read_timeout_seconds=10) as client:
                with pytest.raises(CapstoneError, match="LOCAL_EXECUTION_NOT_APPROVED"):
                    await execute_capstone(host, client, approved=False)
                assert runner.calls == []
                assert host.adapter.attempts_used == 0
                return await execute_capstone(host, client, approved=True)

    summary = anyio.run(exercise)
    assert summary["unauthorized_attempt_denied"]
    assert summary["execution_attempts"] == len(runner.calls) == 1
    assert summary["phase"] == "execution"
    assert summary["revision"] == 3
    assert summary["g4"] == g4
    assert summary["failure_observation"] == observation
    evidence = summary["execution_evidence"]
    assert evidence["native_exit_code"] == native
    assert evidence["qa_verdict"] == verdict
    assert evidence["run_id"] == str(host.adapter.last_execution.result.run_id)
    assert evidence["workflow_id"] == summary["workflow_id"]
    assert evidence["reconciliation_required"] == (case == "cleanup")
    assert host.bridge.status().revision == 3
    for private in (str(tmp_path), "authorization_id", "argv", "worker_id", "test_id"):
        assert private not in json.dumps(summary)
