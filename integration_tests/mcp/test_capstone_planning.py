"""Inventory capstone: actual MCP SDK dispatch and trusted local review steps."""

import anyio

from exercises.agentic_qa.mcp_capstone import expected_plan, planning_demo


def test_capstone_reviewed_boundary_mapping():
    plan = expected_plan()
    assert not plan.gaps
    assert len(plan.links) == 4
    scope = plan.scopes[0]
    candidates = {candidate.candidate_id: candidate for candidate in scope.context.data_candidates}
    assert {
        candidates[candidate_id].value: candidates[candidate_id].expected_acceptance
        for candidate_id in scope.required_data_candidate_ids
    } == {1: "accept", 100: "accept", 0: "reject", 101: "reject"}
    assert {link.scenario_id: (link.risk_ids, link.data_candidate_ids) for link in plan.links} == {
        "SCN-LIMIT-MIN": (("R-ACCEPT",), ("LIMIT:minimum",)),
        "SCN-LIMIT-MAX": (("R-ACCEPT",), ("LIMIT:maximum",)),
        "SCN-LIMIT-BELOW": (("R-REJECT",), ("LIMIT:below_min",)),
        "SCN-LIMIT-ABOVE": (("R-REJECT",), ("LIMIT:above_max",)),
    }


def test_capstone_mcp_planning_in_one_session(tmp_path):
    async def run():
        with anyio.fail_after(30):
            return await planning_demo(tmp_path)

    summary = anyio.run(run)
    assert summary["source"] == "capstone"
    assert summary["transport"] == "sdk_in_process"
    assert summary["model"] == "scripted"
    assert summary["reviews"] == "synthetic_local"
    assert summary["requirement_id"] == "REQ-INV-LIMIT"
    assert summary["phase"] == "test_design"
    assert summary["revision"] == 2
    assert summary["risk_count"] == 2
    assert summary["scenario_count"] == summary["required_boundary_count"] == 4
    assert summary["gap_count"] == 0
    assert summary["plan_digest"] == expected_plan().digest
    assert summary["model_attempts"] == 3
    assert summary["reported_synthetic_tokens"] == 45
    assert summary["execution_attempts"] == 0
