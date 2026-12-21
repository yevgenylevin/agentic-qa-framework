"""Offer scoped planning and authorized execution operations over the existing application-owned session."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from threading import Lock
from typing import Literal
from uuid import UUID

import anyio
from mcp.server import MCPServer
from pydantic import UUID4, Field

from .budget import BudgetUnavailableError
from exercises.diagnostics.reporting import ReportOutcome

from .mcp_contracts import (
    ExecutionEvidenceRequest, ExecutionRequest, McpContract, WorkflowScope, bounded_json,
)
from .mcp_server import BoundaryRejected, BoundedMCPServer, RESOURCE_URIS
from .orchestration import OrchestrationError, RequirementsExecutionSession
from .process_runner import ProcessStatus
from .pytest_adapter import ExecutionReceipt, ExecutionScope, PytestExecutionRejected, PytestRejectionKind
from .report_evidence import EvidenceStatus
from .requirements import AnalysisBindingError
from .structured_output import StructuredOutputError
from .tool_contracts import RegressionToolProposal
from .workflow import WorkflowPhase, WorkflowStatus

WORKFLOW_TOOLS = (
    "qa_get_status", "qa_analyze_requirement", "qa_assess_risks",
    "qa_propose_scenarios", "qa_request_execution", "qa_get_execution_evidence",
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


class ExecutionReference(McpContract):
    """Trusted host selection of a grant; never accepted from MCP."""

    scope: ExecutionScope
    proposal: RegressionToolProposal
    authorization_id: UUID4


class ExecutionReceiptProjection(McpContract):
    source: Literal["workflow"] = "workflow"
    workflow_id: UUID4
    revision: int = Field(ge=0)
    operation: Literal["pytest_regression"] = "pytest_regression"
    profile: Literal["sequential"] = "sequential"
    run_id: UUID4
    attempt_recorded: Literal[True] = True
    qa_verdict: Literal["not_projected"] = "not_projected"


class ExecutionEvidenceProjection(McpContract):
    """Bounded observations, not a release, coverage or closure decision."""

    source: Literal["workflow"] = "workflow"
    workflow_id: UUID4
    revision: int = Field(ge=0)
    run_id: UUID4
    attempt: int = Field(gt=0)
    process_status: ProcessStatus
    native_exit_code: int | None
    reconciliation_required: bool
    evidence_status: EvidenceStatus
    reported_outcome: ReportOutcome | None
    report_coverage_verified: bool
    execution_count: int = Field(ge=0)
    diagnostic_observation_count: int | None = Field(ge=0)
    diagnostic_omitted_count: int | None = Field(ge=0)
    qa_verdict: Literal["passed", "failed", "no_tests", "unqualified"]


def project_execution_evidence(receipt: ExecutionReceipt) -> ExecutionEvidenceProjection:
    """Consume only adapter-validated facts; never read a caller-selected publication."""
    result = receipt.result
    evidence = result.report_evidence
    verdict = "unqualified"
    if (
        evidence.status is EvidenceStatus.COMPLETE
        and result.status is ProcessStatus.COMPLETED
        and not result.reconciliation_required
    ):
        verdict = {
            ReportOutcome.PASSED: "passed",
            ReportOutcome.FAILED: "failed",
            ReportOutcome.NO_TESTS: "no_tests",
        }.get(evidence.outcome, "unqualified")
    diagnostics = evidence.diagnostics
    return ExecutionEvidenceProjection(
        workflow_id=receipt.scope.workflow_id,
        revision=receipt.scope.source_revision,
        run_id=result.run_id,
        attempt=result.attempt,
        process_status=result.status,
        native_exit_code=result.native_exit_code,
        reconciliation_required=result.reconciliation_required,
        evidence_status=evidence.status,
        reported_outcome=evidence.outcome,
        report_coverage_verified=evidence.coverage_verified,
        execution_count=evidence.execution_count,
        diagnostic_observation_count=len(diagnostics.executions) if diagnostics is not None else None,
        diagnostic_omitted_count=diagnostics.omitted_execution_count if diagnostics is not None else None,
        qa_verdict=verdict,
    )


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
        self._execution_reference: ExecutionReference | None = None
        self._invoked_run_id: UUID | None = None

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
                    "execution_already_attempted": "EXECUTION_ALREADY_ATTEMPTED",
                    "coverage_review_invalid": "AUTHORIZATION_REJECTED",
                }.get(exc.kind.value, "ORCHESTRATION_REJECTED")
                raise BoundaryRejected(reason) from None
            except (StructuredOutputError, AnalysisBindingError):
                raise BoundaryRejected("MODEL_PROPOSAL_REJECTED") from None
            except BudgetUnavailableError:
                raise BoundaryRejected("PLANNING_BUDGET_EXHAUSTED") from None
            except PytestExecutionRejected as exc:
                reason = {
                    PytestRejectionKind.ATTEMPT_LIMIT: "EXECUTION_BUDGET_EXHAUSTED",
                    PytestRejectionKind.AUTHORIZATION_REUSED: "EXECUTION_ALREADY_ATTEMPTED",
                    PytestRejectionKind.RECONCILIATION_REQUIRED: "RECONCILIATION_REQUIRED",
                }.get(exc.kind, "AUTHORIZATION_REJECTED")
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

    def bind_execution_reference(self, reference: ExecutionReference) -> None:
        """Select a pre-existing grant locally, without issuing any approval."""
        with self._scoped(None, WorkflowPhase.EXECUTION) as (_, checkpoint):
            reference = ExecutionReference.model_validate(reference.model_dump())
            if (
                reference.scope.workflow_id != checkpoint.workflow_id
                or reference.scope.source_revision != checkpoint.revision
                or reference.proposal.profile != "sequential"
            ):
                raise BoundaryRejected("AUTHORIZATION_REJECTED")
            self._execution_reference = reference

    def request_execution(self, request: ExecutionRequest) -> ExecutionReceiptProjection:
        with self._scoped(request) as (session, checkpoint):
            reference = self._execution_reference
            if reference is None:
                raise BoundaryRejected("EXECUTION_DISABLED")
            if (
                checkpoint.state.phase is not WorkflowPhase.EXECUTION
                or checkpoint.state.status is not WorkflowStatus.ACTIVE
            ):
                raise BoundaryRejected("WRONG_PHASE")
            proposal = profile_proposal(request)
            if (
                reference.scope.workflow_id != checkpoint.workflow_id
                or reference.scope.source_revision != checkpoint.revision
                or reference.proposal != proposal
            ):
                raise BoundaryRejected("AUTHORIZATION_REJECTED")
            # The application-owned adapter independently rechecks the live
            # grant, coverage review, exact scope, replay and attempt limits.
            receipt = session.execute(proposal, authorization_id=reference.authorization_id)
            run_id = receipt.execution.result.run_id
            if run_id is None:
                raise BoundaryRejected("EVIDENCE_UNAVAILABLE")
            self._invoked_run_id = run_id
            return ExecutionReceiptProjection(
                workflow_id=receipt.execution.scope.workflow_id,
                revision=receipt.execution.scope.source_revision,
                run_id=run_id,
            )

    def execution_evidence(self, request: ExecutionEvidenceRequest) -> ExecutionEvidenceProjection:
        with self._scoped(request, WorkflowPhase.EXECUTION) as (session, checkpoint):
            # Only a run invoked through this bridge is eligible for disclosure.
            # An arbitrary UUID or a prior revision's run cannot select a file.
            if self._invoked_run_id is None or request.run_id != str(self._invoked_run_id):
                raise BoundaryRejected("EVIDENCE_UNAVAILABLE")
            try:
                receipt = session.current_execution_receipt()
            except OrchestrationError:
                raise BoundaryRejected("EVIDENCE_UNAVAILABLE") from None
            if (
                receipt.scope.workflow_id != checkpoint.workflow_id
                or receipt.scope.source_revision != checkpoint.revision
                or receipt.result.run_id != self._invoked_run_id
            ):
                raise BoundaryRejected("EVIDENCE_UNAVAILABLE")
            return project_execution_evidence(receipt)


class WorkflowServer(BoundedMCPServer):
    request_contracts = {
        "qa_get_status": None,
        "qa_analyze_requirement": WorkflowScope,
        "qa_assess_risks": WorkflowScope,
        "qa_propose_scenarios": WorkflowScope,
        "qa_request_execution": ExecutionRequest,
        "qa_get_execution_evidence": ExecutionEvidenceRequest,
    }
    resource_uris = RESOURCE_URIS


def build_workflow_server(bridge: WorkflowMCPBridge) -> MCPServer:
    """Register only the explicit operations of an application-owned bridge."""
    server = WorkflowServer(
        "agentic-qa-workflow",
        instructions="Scoped STLC planning and separately authorized execution.",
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
    async def qa_request_execution(request: ExecutionRequest) -> ExecutionReceiptProjection:
        """Request the fixed profile only with a separately issued trusted grant."""
        return await anyio.to_thread.run_sync(bridge.request_execution, request)

    @server.tool()
    async def qa_get_execution_evidence(request: ExecutionEvidenceRequest) -> ExecutionEvidenceProjection:
        """Read the current authorized run's bounded, validated evidence facts."""
        return await anyio.to_thread.run_sync(bridge.execution_evidence, request)

    @server.resource(RESOURCE_URIS[0], mime_type="application/json")
    def capabilities() -> str:
        return bounded_json({
            "source": "workflow", "tools": list(WORKFLOW_TOOLS),
            "execution_requires_trusted_authorization": True,
        })

    @server.resource(RESOURCE_URIS[1], mime_type="application/json")
    async def workflow_status() -> str:
        snapshot = await anyio.to_thread.run_sync(bridge.status)
        return bounded_json(snapshot.model_dump(mode="json"))

    return server
