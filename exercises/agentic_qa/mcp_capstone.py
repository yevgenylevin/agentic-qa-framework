"""Local, scripted inventory QA capstone using the existing MCP/STLC boundary."""

from __future__ import annotations

import json
import sys
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID, uuid4

import anyio
from mcp.client import Client

from exercises.diagnostics.context import DiagnosticContext, new_identity
from exercises.diagnostics.events import Phase
from exercises.diagnostics.failures import ErrorCategory, FailureSummary
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome
from exercises.diagnostics.reporting import ExecutionEvidence, SafeRunReport, SessionStatus
from exercises.diagnostics.report_storage import RunReportStorage

from .budget import TokenBudget
from .closure import (
    ClosureRequest, DispositionInput, DispositionStatus, OpenFinding,
    ReleaseRecommendation, StrictSecurityEvidence, TrustedClosureReview,
)
from .contracts import ModelResponse, TokenUsage
from .controller import (
    ApprovalBinding, ControlErrorKind, TrustedApproval, WorkflowControlError,
    WorkflowTransitionController,
)
from .data_design import IntegerRangeConstraint, generate_data_candidates
from .execution import ExecutionPolicy
from .failure_classification import TriageSubject
from .mcp_workflow import ExecutionReference, TrustedSelection, WorkflowMCPBridge, build_workflow_server
from .mock_provider import MockProvider
from .orchestration import PlanningCallLimits, RequirementsExecutionSession
from .persistence import WorkflowLimits
from .process_runner import DirectChildRunner, ProcessOutcome, ProcessStatus
from .pytest_adapter import (
    ExecutionScope, PytestExecutionAdapter, PytestExecutionAuthorization, PytestExecutionLimits,
)
from .quality_gates import CoverageEvidence
from .requirements import RequirementAnalysisProposal, RequirementInput
from .risk_planning import RiskAssessmentProposal, RiskFinding
from .scenario_design import CatalogScenario, ScenarioDesignContext, ScenarioSelectionProposal, SelectedScenario
from .tool_contracts import RegressionToolProposal
from .traceability import CoverageReviewBinding, CoverageScope, TrustedCoverageReview, build_traceability_plan
from .workflow import WorkflowEvent, WorkflowPhase, WorkflowState, WorkflowStatus

NATIVE_TIMEOUT_SECONDS = 600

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


class SimulatedCapstoneRunner:
    """Inert, clearly synthetic publication fixture; never starts a process."""

    def __init__(self, root: Path, case: str):
        require(case in ("passed", "failed", "missing"), "UNKNOWN_SIMULATION_CASE")
        self.root = root
        self.case = case

    def run(self, invocation):
        failed = self.case == "failed"
        if self.case != "missing":
            run_id = UUID(hex=invocation.argv[-1])
            context = DiagnosticContext(run_id, new_identity(), new_identity())
            execution = ExecutionEvidence(
                context,
                tuple(
                    PhaseEvent(
                        phase, PhaseOutcome.FAILED if failed and phase is Phase.CALL else PhaseOutcome.PASSED,
                        12,
                        FailureSummary((ErrorCategory.ASSERTION,), False, False)
                        if failed and phase is Phase.CALL else None,
                        context,
                    )
                    for phase in Phase
                ),
            )
            report = SafeRunReport(run_id, (execution,), SessionStatus.FINISHED, True)
            with RunReportStorage.allocate(self.root, run_id) as storage:
                storage.publish(report, failure_evidence=True)
        return ProcessOutcome(
            status=ProcessStatus.COMPLETED, native_exit_code=1 if failed else 0,
            cleanup_confirmed=True,
        )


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
            limits=PytestExecutionLimits(max_attempts=1, timeout_seconds=NATIVE_TIMEOUT_SECONDS),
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


    def review_design(self, digest: str):
        """Scripted local G3 decision, bound to the independently reviewed catalog."""
        require(digest == expected_plan().digest, "UNEXPECTED_COVERAGE_PLAN")
        with self.bridge.operator_session() as session:
            checkpoint = session.current_checkpoint()
            review_id, approval_id = uuid4(), uuid4()
            self.reviews.records[review_id] = TrustedCoverageReview(
                review_id=review_id, approved=True,
                binding=CoverageReviewBinding(
                    workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
                    plan_digest=digest,
                ),
            )
            self.approvals.records[approval_id] = TrustedApproval(
                approval_id=approval_id, approved=True,
                binding=ApprovalBinding(
                    workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
                    event=WorkflowEvent.REQUEST_EXECUTION,
                    target=WorkflowState(phase=WorkflowPhase.EXECUTION),
                    evidence=CoverageEvidence(
                        required_coverage_mapped=True, required_coverage_approved=True,
                    ),
                ),
            )
            return session.enter_execution(review_id=review_id, approval_id=approval_id)

    def authorize_execution(self, *, approved: bool):
        """Separate trusted local decision; never derives authority from MCP input."""
        require(approved is True, "LOCAL_EXECUTION_NOT_APPROVED")
        with self.bridge.operator_session() as session:
            checkpoint = session.current_checkpoint()
            require(checkpoint.state.phase is WorkflowPhase.EXECUTION, "UNEXPECTED_WORKFLOW_STATE")
            reference = ExecutionReference(
                scope=ExecutionScope(
                    workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
                ),
                proposal=RegressionToolProposal(operation="pytest_regression", profile="sequential"),
                authorization_id=uuid4(),
            )
            self.authorizations.records[reference.authorization_id] = PytestExecutionAuthorization(
                authorization_id=reference.authorization_id,
                workflow_id=reference.scope.workflow_id,
                source_revision=reference.scope.source_revision,
                proposal=reference.proposal, approved=True,
            )
        self.bridge.bind_execution_reference(reference)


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


def failure_observation(evidence: dict) -> str:
    """Report bounded observations rather than assigning a root cause or defect."""
    if evidence["process_status"] != "completed":
        return "native_process_not_completed"
    if evidence["reported_outcome"] == "failed":
        return "reported_failure_cause_unconfirmed"
    if evidence["reported_outcome"] == "no_tests":
        return "no_tests_reported"
    if evidence["native_exit_code"] != 0:
        return "native_nonzero_cause_unconfirmed"
    if evidence["evidence_status"] != "complete":
        return "insufficient_validated_evidence"
    return "no_failure_reported_not_release_approval"


async def execute_capstone(host: CapstoneHost, client: Client, *, approved: bool) -> dict:
    """Continue the same reviewed session. No automatic reexecution or closure."""
    require(approved is True, "LOCAL_EXECUTION_NOT_APPROVED")
    summary = await plan_capstone(host, client)
    workflow_id = summary["workflow_id"]
    host.review_design(summary["plan_digest"])
    status = await scoped_status(client, "execution", 3, workflow_id)
    request = {"request": {**scope_of(status), "profile": "sequential"}}

    denied = await client.call_tool("qa_request_execution", request)
    require(
        denied.is_error and denied.structured_content is None
        and len(denied.content) == 1 and denied.content[0].type == "text"
        and denied.content[0].text == "EXECUTION_DISABLED"
        and host.adapter.attempts_used == 0,
        "UNEXPECTED_UNAUTHORIZED_EXECUTION",
    )
    await scoped_status(client, "execution", 3, workflow_id)
    host.authorize_execution(approved=approved)
    receipt = await call_projection(client, "qa_request_execution", request)
    require(
        receipt.get("workflow_id") == workflow_id and receipt.get("revision") == 3
        and receipt.get("attempt_recorded") is True
        and receipt.get("qa_verdict") == "not_projected"
        and receipt.get("profile") == "sequential",
        "UNEXPECTED_EXECUTION_RECEIPT",
    )
    evidence = await call_projection(
        client, "qa_get_execution_evidence",
        {"request": {**scope_of(status), "run_id": receipt["run_id"]}},
    )
    require(
        evidence.get("workflow_id") == workflow_id and evidence.get("revision") == 3
        and evidence.get("run_id") == receipt["run_id"]
        and evidence.get("attempt") == host.adapter.attempts_used == 1,
        "UNEXPECTED_EXECUTION_EVIDENCE",
    )
    # Only attempt the existing G4 handoff when evidence is visibly insufficient.
    # A qualified simulated run is left in execution for the reviewed 10.4.4 lane.
    g4 = "not_evaluated"
    if (
        evidence["reconciliation_required"] or evidence["evidence_status"] != "complete"
        or evidence["execution_count"] == 0
    ):
        with host.bridge.operator_session() as session:
            try:
                session.enter_triage()
            except WorkflowControlError as error:
                require(error.kind is ControlErrorKind.GATE_BLOCKED, "UNEXPECTED_G4_REJECTION")
            else:
                raise CapstoneError("UNQUALIFIED_G4_ADVANCE")
        g4 = "blocked"
    await scoped_status(client, "execution", 3, workflow_id)
    return {
        **summary, "phase": "execution", "revision": 3, "execution_attempts": 1,
        "unauthorized_attempt_denied": True, "g4": g4,
        "execution_evidence": evidence,
        "failure_observation": failure_observation(evidence),
    }


async def native_demo(workspace: Path, *, repository_root: Path, approved: bool) -> dict:
    require(approved is True, "LOCAL_EXECUTION_NOT_APPROVED")
    host = CapstoneHost(workspace, repository_root=repository_root, runner=DirectChildRunner())
    async with Client(
        build_workflow_server(host.bridge), mode="auto", cache=None,
        read_timeout_seconds=NATIVE_TIMEOUT_SECONDS + 30,
    ) as client:
        summary = await execute_capstone(host, client, approved=approved)
    return {**summary, "execution_source": "real_native", "authorization": "explicit_local_invocation"}


def review_simulated_closure(host: CapstoneHost, *, finalize: bool) -> dict:
    """Trusted, scripted review for a qualified synthetic run only."""
    with host.bridge.operator_session() as session:
        receipt = session.current_execution_receipt()
        evidence = receipt.result.report_evidence
        require(evidence.diagnostics is not None, "MISSING_DIAGNOSTICS")
        subjects = tuple(
            TriageSubject(run_id=receipt.result.run_id, test_id=item.test_id)
            for item in evidence.diagnostics.executions
        ) + tuple(
            TriageSubject(run_id=receipt.result.run_id, issue=issue)
            for issue in evidence.issues
        )
        session.enter_triage()
        # Keep every observed synthetic failure open; no inferred root cause.
        request = ClosureRequest(
            binding=session.closure_binding(),
            dispositions=tuple(
                DispositionInput(
                    disposition_id=uuid4(), review_id=uuid4(), subject=subject,
                    status=DispositionStatus.OPEN_BLOCKING,
                )
                for subject in subjects
            ),
            open_findings=(
                OpenFinding(finding_id="SEC-IMG-001", release_blocking=True),
                OpenFinding(finding_id="ISSUE-80", release_blocking=True),
                OpenFinding(finding_id="ARCH-008", release_blocking=False),
            ),
            # Scripted reference to the previously recorded blocked security facts,
            # not a new scan, actual evidence ID, or permission to promote an image.
            security=StrictSecurityEvidence(evidence_id=uuid4(), exit_code=42, high_findings=14),
            findings_reviewed=True, evidence_gaps_reviewed=True,
        )
        report = session.prepare_closure(request)
        require(
            not report.missing_subjects and report.recommendation is ReleaseRecommendation.NO_GO,
            "UNEXPECTED_CLOSURE_REPORT",
        )
        checkpoint = session.enter_closure(report)
        binding = session.closure_review_binding()
        require(binding.report_digest == report.digest, "UNEXPECTED_CLOSURE_BINDING")
        review_id = uuid4()
        host.closure_reviews.records[review_id] = TrustedClosureReview(
            review_id=review_id, binding=binding, approved=True,
        )
        # A reviewed report alone cannot finalize the workflow.
        approval_id = uuid4()
        try:
            session.finalize_closure(review_id=review_id, approval_id=approval_id)
        except WorkflowControlError as error:
            require(error.kind is ControlErrorKind.APPROVAL_NOT_FOUND, "UNEXPECTED_FINALIZATION_REJECTION")
        else:
            raise CapstoneError("UNAUTHORIZED_FINALIZATION")
        require(session.current_checkpoint() == checkpoint, "UNEXPECTED_WORKFLOW_STATE")
        if finalize:
            host.approvals.records[approval_id] = TrustedApproval(
                approval_id=approval_id, approved=True,
                binding=ApprovalBinding(
                    workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
                    event=WorkflowEvent.FINALIZE_CLOSURE,
                    target=WorkflowState(phase=WorkflowPhase.CLOSURE, status=WorkflowStatus.FINALIZED),
                    evidence=None,
                ),
            )
            checkpoint = session.finalize_closure(review_id=review_id, approval_id=approval_id)
        return {
            "phase": checkpoint.state.phase.value, "revision": checkpoint.revision,
            "workflow_status": checkpoint.state.status.value, "g4": "passed",
            "closure_report_digest": report.digest, "closure_review": "scripted_local",
            "unauthorized_finalization_denied": True,
            "recommendation": report.recommendation.value,
            "release_reasons": [reason.value for reason in report.reasons],
            "evidence_gaps": [gap.kind.value for gap in report.evidence_gaps],
            "disposition_count": len(report.dispositions), "missing_disposition_count": len(report.missing_subjects),
            "open_findings": [item.finding_id for item in request.open_findings],
            "security_status": request.security.status.value,
            "security_evidence_source": "historical_scripted_fixture",
            "strict_security_exit_code": request.security.exit_code,
            "strict_security_high_findings": request.security.high_findings,
            "finalized": checkpoint.state.status is WorkflowStatus.FINALIZED,
        }


async def simulated_demo(workspace: Path, *, case: str) -> dict:
    """Fresh synthetic session: passed, failed, or missing evidence."""
    host = CapstoneHost(workspace, runner=SimulatedCapstoneRunner(workspace, case))
    async with Client(build_workflow_server(host.bridge), mode="auto", cache=None,
                      read_timeout_seconds=10) as client:
        summary = await execute_capstone(host, client, approved=True)
        evidence = summary["execution_evidence"]
        require(
            evidence["qa_verdict"] == ("unqualified" if case == "missing" else case),
            "UNEXPECTED_SIMULATED_OUTCOME",
        )
        if summary["g4"] == "blocked":
            result = {
                **summary, "workflow_status": "active", "finalized": False,
                "recommendation": None, "closure_review": "not_reached",
            }
        else:
            result = {**summary, **review_simulated_closure(host, finalize=case == "passed")}
        status = await call_projection(client, "qa_get_status", {})
        require(
            status["workflow_id"] == summary["workflow_id"]
            and status["phase"] == result["phase"] and status["revision"] == result["revision"]
            and status["status"] == result["workflow_status"],
            "UNEXPECTED_WORKFLOW_STATE",
        )
    return {**result, "execution_source": "simulated", "simulation_case": case,
            "authorization": "scripted_local", "release_authorized": False}


def main() -> None:
    if sys.argv[1:] not in ([], ["--native"], ["--reviewed"], ["--degraded"]):
        raise SystemExit("Usage: python -m exercises.agentic_qa.mcp_capstone [--native|--reviewed|--degraded]")
    native = sys.argv[1:] == ["--native"]
    simulation = {"--reviewed": "passed", "--degraded": "failed"}.get(sys.argv[1] if sys.argv[1:] else "")
    if version("mcp") != "2.4.0" or version("mcp-types") != "2.4.0":
        raise SystemExit("Install the pinned MCP environment")
    try:
        with TemporaryDirectory(prefix="qa-capstone-") as directory:
            async def run():
                with anyio.fail_after(NATIVE_TIMEOUT_SECONDS + 60 if native else 30):
                    if native:
                        return await native_demo(
                            Path(directory), repository_root=Path(__file__).resolve().parents[2],
                            approved=True,
                        )
                    if simulation is not None:
                        return await simulated_demo(Path(directory), case=simulation)
                    return await planning_demo(Path(directory))

            summary = anyio.run(run)
    except Exception:
        raise SystemExit(
            "CAPSTONE_NATIVE_FAILED" if native else
            "CAPSTONE_SIMULATION_FAILED" if simulation is not None else "CAPSTONE_PLANNING_FAILED"
        ) from None
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
