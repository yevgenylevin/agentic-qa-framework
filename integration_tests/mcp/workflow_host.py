"""Trusted test-only application host for real-session stdio integration."""

from __future__ import annotations

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from exercises.agentic_qa.budget import TokenBudget
from exercises.agentic_qa.contracts import ModelResponse, TokenUsage
from exercises.agentic_qa.controller import WorkflowTransitionController
from exercises.agentic_qa.data_design import IntegerRangeConstraint
from exercises.agentic_qa.execution import ExecutionPolicy
from exercises.agentic_qa.mcp_workflow import (
    TrustedSelection, WorkflowMCPBridge, build_workflow_server,
)
from exercises.agentic_qa.mock_provider import MockProvider
from exercises.agentic_qa.orchestration import PlanningCallLimits, RequirementsExecutionSession
from exercises.agentic_qa.persistence import WorkflowLimits
from exercises.agentic_qa.pytest_adapter import PytestExecutionAdapter, PytestExecutionLimits
from exercises.agentic_qa.requirements import RequirementAnalysisProposal, RequirementInput
from exercises.agentic_qa.risk_planning import RiskAssessmentProposal, RiskFinding
from exercises.agentic_qa.scenario_design import CatalogScenario, ScenarioSelectionProposal, SelectedScenario


class EmptyLookup:
    def lookup(self, reference):
        return None


class NeverRunner:
    def run(self, invocation):
        raise AssertionError("No QA execution is authorized in this test host")


def response(proposal):
    return ModelResponse(
        provider="mock", model="script", content=proposal.model_dump_json(),
        usage=TokenUsage(input_tokens=10, output_tokens=5),
    )


def create_bridge(root: Path, stage: str) -> WorkflowMCPBridge:
    requirement = RequirementInput(
        requirement_id="REQ-MCP", revision=1,
        text="Private-MCP-marker: page size is a strict integer from 1 to 100.",
    )
    constraint = IntegerRangeConstraint(
        constraint_id="C1", requirement_id="REQ-MCP", revision=1,
        excerpt="strict integer from 1 to 100", minimum=1, maximum=100,
    )
    catalog = CatalogScenario(
        scenario_id="SCN-MCP", requirement_id="REQ-MCP", revision=1,
        description="Reviewed boundary test.",
    )
    analysis = RequirementAnalysisProposal(requirement_id="REQ-MCP", revision=1, findings=())
    risk = RiskFinding(
        risk_id="R1", category="functional", excerpt=constraint.excerpt,
        description="Invalid page size could be accepted.", rationale="Estimated risk.",
        impact=4, likelihood=3,
    )
    risks = RiskAssessmentProposal(requirement_id="REQ-MCP", revision=1, risks=(risk,))
    selection = ScenarioSelectionProposal(
        requirement_id="REQ-MCP", revision=1,
        selected=(SelectedScenario(
            scenario_id="SCN-MCP", risk_ids=("R1",),
            data_candidate_ids=("C1:minimum", "C1:below_min"),
            rationale="Proposed boundary coverage.",
        ),),
        proposed=(),
    )

    controller = WorkflowTransitionController(
        root / "workflow.json",
        limits=WorkflowLimits(max_rollbacks=0, max_reexecutions=0),
        approvals=EmptyLookup(),
    )
    controller.initialize()
    adapter = PytestExecutionAdapter(
        controller, authorizations=EmptyLookup(), runner=NeverRunner(),
        limits=PytestExecutionLimits(max_attempts=1, timeout_seconds=30),
        python_executable=Path(sys.executable), repository_root=root,
        environment={"PATH": "trusted"},
    )
    session = RequirementsExecutionSession(
        controller, adapter, requirement,
        provider=MockProvider([response(p) for p in (analysis, risks, selection)]),
        policy=ExecutionPolicy(max_attempts=1, attempt_timeout_seconds=2.0, total_timeout_seconds=5.0),
        budget=TokenBudget(max_tokens=1000, max_attempts=3),
        call_limits=PlanningCallLimits(input_token_upper_bound=100, max_output_tokens=100),
        reviews=EmptyLookup(),
    )
    bridge = WorkflowMCPBridge(
        session,
        TrustedSelection(("SCN-MCP",), ("R1",), ("C1:minimum", "C1:below_min")),
    )

    # These decisions are fixed test-application setup, not remote MCP calls.
    with bridge.operator_session() as trusted:
        if stage in ("risk_planning", "test_design"):
            trusted.analyze()
            trusted.confirm_requirements(requirements_reviewed=True)
        if stage == "test_design":
            trusted.assess_risks()
            trusted.prepare_design(
                constraints=(constraint,), catalog=(catalog,),
                risk_assessment_complete=True, required_test_data_ready=True,
            )

    return bridge


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in ("requirements", "risk_planning", "test_design"):
        raise SystemExit("Expected fixed trusted test stage")
    with TemporaryDirectory(prefix="qa-mcp-workflow-") as directory:
        bridge = create_bridge(Path(directory), sys.argv[1])
        build_workflow_server(bridge).run(transport="stdio")


if __name__ == "__main__":
    main()
