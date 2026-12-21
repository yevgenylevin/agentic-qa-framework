"""Offer scoped planning operations over the existing application-owned session."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from threading import Lock
from typing import Literal

import anyio
from mcp.server import MCPServer
from mcp_types import CallToolResult
from pydantic import UUID4, Field

from .mcp_contracts import ExecutionRequest, McpContract, WorkflowScope, bounded_json
from .mcp_server import BoundaryRejected, BoundedMCPServer, RESOURCE_URIS
from .orchestration import OrchestrationError, RequirementsExecutionSession
from .tool_contracts import RegressionToolProposal
from .workflow import WorkflowPhase, WorkflowStatus

WORKFLOW_TOOLS = (
    "qa_get_status", "qa_analyze_requirement", "qa_assess_risks",
    "qa_propose_scenarios", "qa_request_execution",
)


class WorkflowStatusProjection(McpContract):
    source: Literal["workflow"] = "workflow"
    workflow_id: UUID4
    revision: int = Field(ge=0)
    phase: WorkflowPhase
    status: WorkflowStatus


class PlanningProjection(McpContract):
    source: Literal["workflow"] = "workflow"
    kind: Literal["requirement_analysis", "risk_assessment", "scenario_plan"]
    workflow_id: UUID4
    revision: int = Field(ge=0)
    requirement_revision: int = Field(ge=0)
    item_count: int = Field(ge=0)
    proposal_only: Literal[True] = True
    gap_count: int | None = Field(default=None, ge=0)
    plan_digest: str | None = None


@dataclass(frozen=True, slots=True)
class TrustedSelection:
    """Application-owned required coverage; never received as MCP arguments."""

    required_scenario_ids: tuple[str, ...]
    required_risk_ids: tuple[str, ...]
    required_data_candidate_ids: tuple[str, ...]


def profile_proposal(request: ExecutionRequest) -> RegressionToolProposal:
    """Translate only the fixed profile to the existing tool registry contract."""
    return RegressionToolProposal(operation="pytest_regression", profile=request.profile)


class WorkflowMCPBridge:
    """Own one session; neither expose its controller nor manufacture approvals."""

    def __init__(self, session: RequirementsExecutionSession, selection: TrustedSelection):
        self._session = session
        self._selection = selection
        self._lock = Lock()

    @contextmanager
    def operator_session(self):
        """Trusted local application access; not registered as an MCP operation."""
        if not self._lock.acquire(blocking=False):
            raise BoundaryRejected("SESSION_BUSY")
        try:
            yield self._session
        finally:
            self._lock.release()

    @contextmanager
    def _scoped(self, request: WorkflowScope | None, phase: WorkflowPhase | None = None):
        with self.operator_session() as session:
            try:
                checkpoint = session.current_checkpoint()
                if request is not None:
                    if request.workflow_id != str(checkpoint.workflow_id):
                        raise BoundaryRejected("FOREIGN_WORKFLOW")
                    if request.expected_revision != checkpoint.revision:
                        raise BoundaryRejected("STALE_REVISION")
                if phase is not None and (
                    checkpoint.state.phase is not phase
                    or checkpoint.state.status is not WorkflowStatus.ACTIVE
                ):
                    raise BoundaryRejected("WRONG_PHASE")
                yield session, checkpoint
            except OrchestrationError as exc:
                reason = {
                    "session_scope_changed": "SESSION_SCOPE_CHANGED",
                    "wrong_phase": "WRONG_PHASE",
                    "artifact_already_prepared": "ARTIFACT_ALREADY_PREPARED",
                }.get(exc.kind.value, "ORCHESTRATION_REJECTED")
                raise BoundaryRejected(reason) from None

    def status(self) -> WorkflowStatusProjection:
        with self._scoped(None) as (_, checkpoint):
            return WorkflowStatusProjection(
                workflow_id=checkpoint.workflow_id,
                revision=checkpoint.revision,
                phase=checkpoint.state.phase,
                status=checkpoint.state.status,
            )

    def analyze(self, request: WorkflowScope) -> PlanningProjection:
        with self._scoped(request, WorkflowPhase.REQUIREMENTS) as (session, checkpoint):
            proposal = session.analyze()
            return PlanningProjection(
                kind="requirement_analysis",
                workflow_id=checkpoint.workflow_id,
                revision=checkpoint.revision,
                requirement_revision=proposal.revision,
                item_count=len(proposal.findings),
            )

    def assess_risks(self, request: WorkflowScope) -> PlanningProjection:
        with self._scoped(request, WorkflowPhase.RISK_PLANNING) as (session, checkpoint):
            proposal = session.assess_risks()
            return PlanningProjection(
                kind="risk_assessment",
                workflow_id=checkpoint.workflow_id,
                revision=checkpoint.revision,
                requirement_revision=proposal.revision,
                item_count=len(proposal.risks),
            )

    def propose_scenarios(self, request: WorkflowScope) -> PlanningProjection:
        with self._scoped(request, WorkflowPhase.TEST_DESIGN) as (session, checkpoint):
            plan = session.select_scenarios(
                required_scenario_ids=self._selection.required_scenario_ids,
                required_risk_ids=self._selection.required_risk_ids,
                required_data_candidate_ids=self._selection.required_data_candidate_ids,
            )
            return PlanningProjection(
                kind="scenario_plan",
                workflow_id=checkpoint.workflow_id,
                revision=checkpoint.revision,
                requirement_revision=session.requirement.revision,
                item_count=len(plan.links),
                gap_count=len(plan.gaps),
                plan_digest=plan.digest,
            )

    def request_execution(self, request: ExecutionRequest) -> None:
        with self._scoped(request):
            profile_proposal(request)
            raise BoundaryRejected("EXECUTION_DISABLED")


class WorkflowServer(BoundedMCPServer):
    request_contracts = {
        "qa_get_status": None,
        "qa_analyze_requirement": WorkflowScope,
        "qa_assess_risks": WorkflowScope,
        "qa_propose_scenarios": WorkflowScope,
        "qa_request_execution": ExecutionRequest,
    }
    resource_uris = RESOURCE_URIS


def build_workflow_server(bridge: WorkflowMCPBridge) -> MCPServer:
    """Register only the explicit operations of an application-owned bridge."""
    server = WorkflowServer(
        "agentic-qa-workflow",
        instructions="Scoped STLC planning proposals; no execution authorization.",
    )

    @server.tool()
    async def qa_get_status() -> WorkflowStatusProjection:
        """Read only the current session-bound workflow projection."""
        return await anyio.to_thread.run_sync(bridge.status)

    @server.tool()
    async def qa_analyze_requirement(request: WorkflowScope) -> PlanningProjection:
        """Analyze the preloaded requirement; return proposal counts, not readiness."""
        return await anyio.to_thread.run_sync(bridge.analyze, request)

    @server.tool()
    async def qa_assess_risks(request: WorkflowScope) -> PlanningProjection:
        """Assess risks in the current approved planning phase."""
        return await anyio.to_thread.run_sync(bridge.assess_risks, request)

    @server.tool()
    async def qa_propose_scenarios(request: WorkflowScope) -> PlanningProjection:
        """Propose scenarios against the trusted application-owned coverage scope."""
        return await anyio.to_thread.run_sync(bridge.propose_scenarios, request)

    @server.tool()
    async def qa_request_execution(request: ExecutionRequest) -> CallToolResult:
        """Validate a fixed execution profile, but deny execution at this checkpoint."""
        await anyio.to_thread.run_sync(bridge.request_execution, request)
        raise BoundaryRejected("EXECUTION_DISABLED")

    @server.resource(RESOURCE_URIS[0], mime_type="application/json")
    def capabilities() -> str:
        return bounded_json({
            "source": "workflow", "tools": list(WORKFLOW_TOOLS), "execution_allowed": False,
        })

    @server.resource(RESOURCE_URIS[1], mime_type="application/json")
    async def workflow_status() -> str:
        snapshot = await anyio.to_thread.run_sync(bridge.status)
        return bounded_json(snapshot.model_dump(mode="json"))

    return server
