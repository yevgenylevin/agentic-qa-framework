"""Reproducible synthetic capstone closure, never a native run or release."""

import json

import anyio
import pytest

from exercises.agentic_qa.mcp_capstone import simulated_demo


@pytest.mark.parametrize(("case", "verdict", "phase", "revision", "status", "recommendation"), [
    ("passed", "passed", "closure", 6, "finalized", "NO GO"),
    ("failed", "failed", "closure", 5, "active", "NO GO"),
    ("missing", "unqualified", "execution", 3, "active", None),
])
def test_reviewed_capstone_lanes(tmp_path, case, verdict, phase, revision, status, recommendation):
    async def execute():
        with anyio.fail_after(30):
            return await simulated_demo(tmp_path, case=case)

    summary = anyio.run(execute)
    assert summary["execution_source"] == "simulated"
    assert summary["simulation_case"] == case
    assert summary["model"] == "scripted"
    assert summary["authorization"] == "scripted_local"
    assert summary["reviews"] == "synthetic_local"
    assert summary["unauthorized_attempt_denied"]
    assert summary["execution_attempts"] == 1
    assert summary["execution_evidence"]["qa_verdict"] == verdict
    assert (summary["phase"], summary["revision"], summary["workflow_status"]) == (phase, revision, status)
    assert summary["finalized"] == (case == "passed")
    assert summary["release_authorized"] is False
    assert summary["recommendation"] == recommendation
    if case == "missing":
        assert summary["g4"] == "blocked"
        assert summary["closure_review"] == "not_reached"
        assert "closure_report_digest" not in summary
    else:
        assert summary["g4"] == "passed"
        assert summary["unauthorized_finalization_denied"]
        assert summary["closure_review"] == "scripted_local"
        assert len(summary["closure_report_digest"]) == 64
        assert summary["security_status"] == "blocked"
        assert summary["security_evidence_source"] == "historical_scripted_fixture"
        assert summary["strict_security_exit_code"] == 42
        assert summary["strict_security_high_findings"] == 14
        assert set(summary["open_findings"]) == {"SEC-IMG-001", "ISSUE-80", "ARCH-008"}
        assert "security_blocked" in summary["release_reasons"]
        assert "scenario_execution_unqualified" in summary["evidence_gaps"]
        assert summary["missing_disposition_count"] == 0
        assert summary["disposition_count"] == (1 if case == "failed" else 0)
        if case == "failed":
            assert "current_execution_not_passing" in summary["release_reasons"]
            assert "open_blocking_disposition" in summary["release_reasons"]
    for private in (str(tmp_path), "authorization_id", "test_id", "worker_id", "approval_id", "argv"):
        assert private not in json.dumps(summary)
