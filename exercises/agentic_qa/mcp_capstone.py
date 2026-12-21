"""Local, scripted inventory QA capstone using the existing MCP/STLC boundary."""

from __future__ import annotations

import json
import sys
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID

import anyio
from mcp.client import Client

from .budget import TokenBudget
from .contracts import ModelResponse, TokenUsage
from .controller import WorkflowTransitionController
from .data_design import IntegerRangeConstraint, generate_data_candidates
from .execution import ExecutionPolicy
from .mcp_workflow import TrustedSelection, WorkflowMCPBridge, build_workflow_server
from .mock_provider import MockProvider
from .orchestration import PlanningCallLimits, RequirementsExecutionSession
from .persistence import WorkflowLimits
from .pytest_adapter import PytestExecutionAdapter, PytestExecutionLimits
from .requirements import RequirementAnalysisProposal, RequirementInput
from .risk_planning import RiskAssessmentProposal, RiskFinding
from .scenario_design import CatalogScenario, ScenarioDesignContext, ScenarioSelectionProposal, SelectedScenario
from .traceability import CoverageScope, build_traceability_plan

LIMIT_EXCERPT = "The inventory GET /items/paginated limit parameter is an ASCII-decimal integer with inclusive bounds 1 to 100."
ACCEPT_EXCERPT = "In-range limits return HTTP 200 with the requested limit and consistent page metadata."
REJECT_EXCERPT = "Out-of-range limits return HTTP 400 with error code invalid_query."
REQUIREMENT = RequirementInput(
    requirement_id="REQ-INV-LIMIT", revision=1,
    text=f"{LIMIT_EXCERPT} {ACCEPT_EXCERPT} {REJECT_EXCERPT}",
)
CONSTRAINT = IntegerRangeConstraint(
    requirement_id=REQUIREMENT.requirement_id, revision=REQUIREMENT.revision,
    constraint_id="LIMIT", excerpt=LIMIT_EXCERPT, minimum=1, maximum=100,
)
ANALYSIS = RequirementAnalysisProposal(
    requirement_id=REQUIREMENT.requirement_id, revision=1, findings=(),
)
RISKS = RiskAssessmentProposal(
    requirement_id=REQUIREMENT.requirement_id, revision=1,
    risks=(
        RiskFinding(
            risk_id="R-ACCEPT", category="functional", excerpt=ACCEPT_EXCERPT,
            description="Valid edge values are rejected or metadata is incorrect.",
            rationale="Scripted boundary-risk estimate.", impact=4, likelihood=3,
        ),
        RiskFinding(
            risk_id="R-REJECT", category="functional", excerpt=REJECT_EXCERPT,
            description="Out-of-range limits are accepted or the error is incorrect.",
            rationale="Scripted boundary-risk estimate.", impact=4, likelihood=3,
        ),
    ),
)

# Catalog identities are metadata, not executable test selectors.
CASE_ROWS = (
    ("SCN-LIMIT-MIN", "R-ACCEPT", "minimum", "Limit 1, second item of two, correct page metadata."),
    ("SCN-LIMIT-MAX", "R-ACCEPT", "maximum", "Limit 100, empty collection, correct page metadata."),
    ("SCN-LIMIT-BELOW", "R-REJECT", "below_min", "Limit 0 returns HTTP 400 invalid_query."),
    ("SCN-LIMIT-ABOVE", "R-REJECT", "above_max", "Limit 101 returns HTTP 400 invalid_query."),
)
CATALOG = tuple(
    CatalogScenario(
        requirement_id=REQUIREMENT.requirement_id, revision=1,
        scenario_id=scenario, description=description,
    )
    for scenario, _, _, description in CASE_ROWS
)
SELECTION = TrustedSelection(
    tuple(scenario for scenario, _, _, _ in CASE_ROWS),
    ("R-ACCEPT", "R-REJECT"),
    tuple(f"LIMIT:{kind}" for _, _, kind, _ in CASE_ROWS),
)
PROPOSAL = ScenarioSelectionProposal(
    requirement_id=REQUIREMENT.requirement_id, revision=1,
    selected=tuple(
        SelectedScenario(
            scenario_id=scenario, risk_ids=(risk,), data_candidate_ids=(f"LIMIT:{kind}",),
            rationale="Reviewed existing boundary scenario.",
        )
        for scenario, risk, kind, _ in CASE_ROWS
    ),
    proposed=(),
)


class CapstoneError(RuntimeError):
    """A fixed local demo rejection; no raw proposal or report content."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CapstoneError(message)


class _Lookup:
    """Application-owned, session-local demonstration review sources."""

    def __init__(self):
        self.records: dict[UUID, object] = {}

    def lookup(self, reference):
        return self.records.get(reference)


class PlanningOnlyRunner:
    def run(self, invocation):
        raise AssertionError("Planning-only demo cannot launch QA")


def _response(proposal):
    return ModelResponse(
        provider="mock", model="inventory-script", content=proposal.model_dump_json(),
        usage=TokenUsage(input_tokens=10, output_tokens=5),
    )


def expected_plan():
    """Recompute the application-reviewed scripted catalog for digest comparison."""
    context = ScenarioDesignContext(
        requirement=REQUIREMENT, risks=RISKS,
        data_candidates=generate_data_candidates(REQUIREMENT, CONSTRAINT),
        catalog=CATALOG,
    )
    return build_traceability_plan(
        (CoverageScope(
            context=context,
            required_scenario_ids=SELECTION.required_scenario_ids,
            required_risk_ids=SELECTION.required_risk_ids,
            required_data_candidate_ids=SELECTION.required_data_candidate_ids,
        ),),
        (PROPOSAL,),
    )


class CapstoneHost:
    """Trusted local application; no approval or operator routes registered in MCP."""

    def __init__(self, workspace: Path, *, repository_root: Path | None = None, runner=None):
        self.approvals = _Lookup()
        self.reviews = _Lookup()
        self.authorizations = _Lookup()
        self.closure_reviews = _Lookup()
        controller = WorkflowTransitionController(
            workspace / "workflow.json",
            limits=WorkflowLimits(max_rollbacks=0, max_reexecutions=0),
            approvals=self.approvals,
        )
        controller.initialize()
        self.provider = MockProvider([_response(p) for p in (ANALYSIS, RISKS, PROPOSAL)])
        self.budget = TokenBudget(max_tokens=3000, max_attempts=3)
        self.adapter = PytestExecutionAdapter(
            controller,
            authorizations=self.authorizations,
            runner=runner if runner is not None else PlanningOnlyRunner(),
            limits=PytestExecutionLimits(max_attempts=1, timeout_seconds=600),
            python_executable=Path(sys.executable),
            repository_root=repository_root if repository_root is not None else workspace,
        )
        session = RequirementsExecutionSession(
            controller, self.adapter, REQUIREMENT,
            provider=self.provider, budget=self.budget,
            policy=ExecutionPolicy(max_attempts=1, attempt_timeout_seconds=2, total_timeout_seconds=5),
            call_limits=PlanningCallLimits(input_token_upper_bound=400, max_output_tokens=400),
            reviews=self.reviews, closure_reviews=self.closure_reviews,
        )
        self.bridge = WorkflowMCPBridge(session, SELECTION)

    def review_requirements(self):
        # Local scripted reviewer; the existing gate checks unresolved findings.
        with self.bridge.operator_session() as session:
            return session.confirm_requirements(requirements_reviewed=True)

    def review_risks_and_data(self):
        with self.bridge.operator_session() as session:
            return session.prepare_design(
                constraints=(CONSTRAINT,), catalog=CATALOG,
                risk_assessment_complete=True, required_test_data_ready=True,
            )


async def call_projection(client: Client, tool: str, arguments: dict) -> dict:
    result = await client.call_tool(tool, arguments)
    require(not result.is_error and isinstance(result.structured_content, dict), "MCP_TOOL_REJECTED")
    return result.structured_content


async def scoped_status(client: Client, phase: str, revision: int, workflow_id: str | None = None) -> dict:
    status = await call_projection(client, "qa_get_status", {})
    require(
        status.get("source") == "workflow" and status.get("phase") == phase
        and status.get("revision") == revision and status.get("status") == "active"
        and (workflow_id is None or status.get("workflow_id") == workflow_id),
        "UNEXPECTED_WORKFLOW_STATE",
    )
    return status


def scope_of(status: dict) -> dict:
    return {"workflow_id": status["workflow_id"], "expected_revision": status["revision"]}


def require_proposal(result: dict, status: dict, kind: str, count: int) -> None:
    require(
        result.get("source") == "workflow" and result.get("kind") == kind
        and result.get("workflow_id") == status["workflow_id"]
        and result.get("revision") == status["revision"]
        and result.get("requirement_revision") == 1
        and result.get("proposal_only") is True and result.get("item_count") == count,
        "UNEXPECTED_PLANNING_PROJECTION",
    )


async def plan_capstone(host: CapstoneHost, client: Client) -> dict:
    """One live session: MCP calls alternate with separate local reviewer actions."""
    require(client.protocol_version == "2026-07-28", "UNEXPECTED_MCP_PROTOCOL")
    status = await scoped_status(client, "requirements", 0)
    workflow_id = status["workflow_id"]
    analysis = await call_projection(client, "qa_analyze_requirement", {"request": scope_of(status)})
    require_proposal(analysis, status, "requirement_analysis", 0)
    await scoped_status(client, "requirements", 0, workflow_id)
    host.review_requirements()

    status = await scoped_status(client, "risk_planning", 1, workflow_id)
    risks = await call_projection(client, "qa_assess_risks", {"request": scope_of(status)})
    require_proposal(risks, status, "risk_assessment", 2)
    await scoped_status(client, "risk_planning", 1, workflow_id)
    host.review_risks_and_data()

    status = await scoped_status(client, "test_design", 2, workflow_id)
    design = await call_projection(client, "qa_propose_scenarios", {"request": scope_of(status)})
    require_proposal(design, status, "scenario_plan", 4)
    reviewed = expected_plan()
    require(
        not reviewed.gaps and design.get("gap_count") == 0
        and design.get("plan_digest") == reviewed.digest,
        "UNEXPECTED_COVERAGE_PLAN",
    )
    final = await scoped_status(client, "test_design", 2, workflow_id)
    require(
        host.provider.invocation_count == host.budget.attempts_used == 3
        and host.budget.reported_tokens == 45 and host.adapter.attempts_used == 0,
        "UNEXPECTED_BUDGET_ACCOUNTING",
    )
    return {
        "source": "capstone", "model": "scripted", "reviews": "synthetic_local",
        "transport": "sdk_in_process", "requirement_id": REQUIREMENT.requirement_id,
        "requirement_revision": 1, "workflow_id": workflow_id,
        "phase": final["phase"], "revision": final["revision"],
        "risk_count": 2, "scenario_count": 4, "required_boundary_count": 4,
        "gap_count": 0, "plan_digest": reviewed.digest, "model_attempts": 3,
        "reported_synthetic_tokens": 45, "execution_attempts": 0,
    }


async def planning_demo(workspace: Path) -> dict:
    host = CapstoneHost(workspace)
    # Official SDK v2.4.0's direct in-process peer path; not a stdio wire test.
    async with Client(build_workflow_server(host.bridge), mode="auto", cache=None,
                      read_timeout_seconds=10) as client:
        return await plan_capstone(host, client)


def main() -> None:
    if sys.argv[1:]:
        raise SystemExit("Usage: python -m exercises.agentic_qa.mcp_capstone")
    if version("mcp") != "2.4.0" or version("mcp-types") != "2.4.0":
        raise SystemExit("Install the pinned MCP environment")
    try:
        with TemporaryDirectory(prefix="qa-capstone-") as directory:
            async def run():
                with anyio.fail_after(30):
                    return await planning_demo(Path(directory))

            summary = anyio.run(run)
    except Exception:
        raise SystemExit("CAPSTONE_PLANNING_FAILED") from None
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
