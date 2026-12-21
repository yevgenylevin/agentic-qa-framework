"""Single-writer requirements-to-execution STLC coordination (offline-qualified)."""

from collections.abc import Mapping
from enum import StrEnum
from typing import Annotated, Self
from uuid import UUID

from pydantic import Field, UUID4, model_validator

from .budget import TokenBudget
from .contracts import _Contract
from .controller import ScopedReadiness, TransitionProposal, WorkflowTransitionController
from .data_design import DataConstraint, generate_data_candidates
from .execution import ExecutionPolicy
from .persistence import WorkflowCheckpoint
from .provider import LLMProvider
from .pytest_adapter import (
    ExecutionReceipt, ExecutionScope, PytestExecutionAdapter, _validate_proposal,
)
from .quality_gates import ExecutionEvidence, GateEvidence, RequirementsEvidence, RiskPlanningEvidence
from .report_evidence import EvidenceStatus
from .requirements import RequirementAnalysisProposal, RequirementInput, analyze_requirement
from .risk_planning import RiskAssessmentProposal, assess_requirement_risks
from .scenario_design import CatalogScenario, ScenarioDesignContext, propose_scenario_selection
from .tool_contracts import PytestToolProposal
from .traceability import (
    CoverageReviewBinding, CoverageReviewSource, CoverageScope, ReviewStatus,
    TraceabilityPlan, assess_coverage, build_traceability_plan,
)
from .workflow import WorkflowEvent, WorkflowPhase, WorkflowStatus


class PlanningCallLimits(_Contract):
    """Trusted reservation bounds for each bounded planning request."""

    input_token_upper_bound: Annotated[int, Field(ge=1)]
    max_output_tokens: Annotated[int, Field(gt=0)]


class _DesignInputs(_Contract):
    constraints: Annotated[tuple[DataConstraint, ...], Field(max_length=64)]
    catalog: Annotated[tuple[CatalogScenario, ...], Field(max_length=64)]


class OrchestrationErrorKind(StrEnum):
    SESSION_SCOPE_CHANGED = "session_scope_changed"
    WRONG_PHASE = "wrong_phase"
    MISSING_ARTIFACT = "missing_artifact"
    ARTIFACT_ALREADY_PREPARED = "artifact_already_prepared"
    ADAPTER_MISMATCH = "adapter_mismatch"
    EXECUTION_ALREADY_ATTEMPTED = "execution_already_attempted"
    COVERAGE_REVIEW_INVALID = "coverage_review_invalid"
    RECEIPT_MISMATCH = "receipt_mismatch"


class OrchestrationError(ValueError):
    def __init__(self, kind: OrchestrationErrorKind) -> None:
        self.kind = kind
        super().__init__(f"STLC orchestration rejected ({kind.value}).")


class PlannedExecution(_Contract):
    """Session-local association, not proof that individual scenarios ran."""

    review: CoverageReviewBinding
    review_id: UUID4
    execution: ExecutionReceipt

    @model_validator(mode="after")
    def _binding_matches_execution(self) -> Self:
        if (
            self.review.workflow_id != self.execution.scope.workflow_id
            or self.execution.scope.source_revision != self.review.source_revision + 1
        ):
            raise ValueError("Execution does not follow the reviewed design revision.")
        return self


class RequirementsExecutionSession:
    """Coordinate one approved requirement from fresh workflow through execution.

    The trusted application owns inputs, disclosure, review decisions and the
    profile authorization. Model outputs only propose planning artifacts.
    This is a sequential, in-memory association over the existing checkpoint
    controller, not recovery of planning artifacts or authorization on restart.
    """

    def __init__(
        self,
        workflow: WorkflowTransitionController,
        adapter: PytestExecutionAdapter,
        requirement: RequirementInput,
        *,
        provider: LLMProvider,
        policy: ExecutionPolicy,
        budget: TokenBudget,
        call_limits: PlanningCallLimits,
        reviews: CoverageReviewSource,
    ) -> None:
        checkpoint = workflow.recover()
        if (
            checkpoint.revision != 0
            or checkpoint.state.phase is not WorkflowPhase.REQUIREMENTS
            or checkpoint.state.status is not WorkflowStatus.ACTIVE
        ):
            raise OrchestrationError(OrchestrationErrorKind.WRONG_PHASE)
        if not adapter.uses_workflow(workflow):
            raise OrchestrationError(OrchestrationErrorKind.ADAPTER_MISMATCH)
        if adapter.attempts_used or adapter.reconciliation_required:
            raise OrchestrationError(OrchestrationErrorKind.EXECUTION_ALREADY_ATTEMPTED)

        self._workflow = workflow
        self._adapter = adapter
        self._checkpoint = checkpoint
        self._requirement = RequirementInput.model_validate(requirement.model_dump())
        self._provider = provider
        self._policy = policy
        self._budget = budget
        self._limits = PlanningCallLimits.model_validate(call_limits.model_dump())
        self._reviews = reviews
        self._analysis: RequirementAnalysisProposal | None = None
        self._risks: RiskAssessmentProposal | None = None
        self._context: ScenarioDesignContext | None = None
        self._plan: TraceabilityPlan | None = None
        self._review: CoverageReviewBinding | None = None
        self._review_id: UUID | None = None
        self._execution: PlannedExecution | None = None

    def _current(self, phase: WorkflowPhase) -> WorkflowCheckpoint:
        checkpoint = self._workflow.recover()
        if checkpoint != self._checkpoint:
            raise OrchestrationError(OrchestrationErrorKind.SESSION_SCOPE_CHANGED)
        if checkpoint.state.phase is not phase or checkpoint.state.status is not WorkflowStatus.ACTIVE:
            raise OrchestrationError(OrchestrationErrorKind.WRONG_PHASE)
        return checkpoint

    def _advance(
        self, phase: WorkflowPhase, event: WorkflowEvent, evidence: GateEvidence,
        *, approval_id: UUID | None = None,
    ) -> WorkflowCheckpoint:
        checkpoint = self._current(phase)
        updated = self._workflow.advance(
            TransitionProposal(
                workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision, event=event,
            ),
            readiness=ScopedReadiness(
                workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision, evidence=evidence,
            ),
            approval_id=approval_id,
        )
        self._checkpoint = updated
        return updated

    def _model_args(self) -> dict:
        return {
            "input_token_upper_bound": self._limits.input_token_upper_bound,
            "max_output_tokens": self._limits.max_output_tokens,
            "policy": self._policy,
            "budget": self._budget,
        }

    def analyze(self) -> RequirementAnalysisProposal:
        self._current(WorkflowPhase.REQUIREMENTS)
        if self._analysis is not None:
            raise OrchestrationError(OrchestrationErrorKind.ARTIFACT_ALREADY_PREPARED)
        analysis = analyze_requirement(self._requirement, self._provider, **self._model_args())
        self._current(WorkflowPhase.REQUIREMENTS)
        self._analysis = analysis
        return analysis

    def confirm_requirements(self, *, requirements_reviewed: bool) -> WorkflowCheckpoint:
        """An empty proposed finding set alone cannot establish G1 readiness.

        This forward-only slice does not resolve findings; clarification and
        revised requirements belong to the subsequent feedback-loop lesson.
        """
        self._current(WorkflowPhase.REQUIREMENTS)
        if self._analysis is None:
            raise OrchestrationError(OrchestrationErrorKind.MISSING_ARTIFACT)
        evidence = RequirementsEvidence(
            requirements_analyzed=requirements_reviewed,
            required_ambiguities_resolved=not self._analysis.findings,
        )
        return self._advance(
            WorkflowPhase.REQUIREMENTS, WorkflowEvent.REQUEST_RISK_PLANNING, evidence,
        )

    def assess_risks(self) -> RiskAssessmentProposal:
        self._current(WorkflowPhase.RISK_PLANNING)
        if self._risks is not None:
            raise OrchestrationError(OrchestrationErrorKind.ARTIFACT_ALREADY_PREPARED)
        risks = assess_requirement_risks(self._requirement, self._provider, **self._model_args())
        self._current(WorkflowPhase.RISK_PLANNING)
        self._risks = risks
        return risks

    def prepare_design(
        self, *, constraints: tuple[DataConstraint, ...], catalog: tuple[CatalogScenario, ...],
        risk_assessment_complete: bool, required_test_data_ready: bool,
    ) -> ScenarioDesignContext:
        self._current(WorkflowPhase.RISK_PLANNING)
        if self._risks is None:
            raise OrchestrationError(OrchestrationErrorKind.MISSING_ARTIFACT)
        evidence = RiskPlanningEvidence(
            risk_assessment_complete=risk_assessment_complete,
            required_test_data_ready=required_test_data_ready,
        )
        inputs = _DesignInputs(constraints=constraints, catalog=catalog)
        # Revalidate nested trusted inputs, including constructed model instances.
        inputs = _DesignInputs.model_validate(inputs.model_dump(warnings="error"))
        candidates = tuple(
            candidate for constraint in inputs.constraints
            for candidate in generate_data_candidates(self._requirement, constraint)
        )
        context = ScenarioDesignContext(
            requirement=self._requirement, risks=self._risks,
            data_candidates=candidates, catalog=inputs.catalog,
        )
        self._advance(WorkflowPhase.RISK_PLANNING, WorkflowEvent.REQUEST_TEST_DESIGN, evidence)
        self._context = context
        return context

    def select_scenarios(
        self, *, required_scenario_ids: tuple[str, ...], required_risk_ids: tuple[str, ...],
        required_data_candidate_ids: tuple[str, ...],
    ) -> TraceabilityPlan:
        self._current(WorkflowPhase.TEST_DESIGN)
        if self._context is None:
            raise OrchestrationError(OrchestrationErrorKind.MISSING_ARTIFACT)
        if self._plan is not None:
            raise OrchestrationError(OrchestrationErrorKind.ARTIFACT_ALREADY_PREPARED)
        scope = CoverageScope(
            context=self._context, required_scenario_ids=required_scenario_ids,
            required_risk_ids=required_risk_ids, required_data_candidate_ids=required_data_candidate_ids,
        )
        proposal = propose_scenario_selection(self._context, self._provider, **self._model_args())
        plan = build_traceability_plan((scope,), (proposal,))
        self._current(WorkflowPhase.TEST_DESIGN)
        self._plan = plan
        return plan

    def enter_execution(self, *, review_id: UUID, approval_id: UUID) -> WorkflowCheckpoint:
        checkpoint = self._current(WorkflowPhase.TEST_DESIGN)
        if self._plan is None:
            raise OrchestrationError(OrchestrationErrorKind.MISSING_ARTIFACT)
        assessment = assess_coverage(
            self._plan, workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
            reviews=self._reviews, review_id=review_id,
        )
        updated = self._advance(
            WorkflowPhase.TEST_DESIGN, WorkflowEvent.REQUEST_EXECUTION,
            assessment.readiness.evidence, approval_id=approval_id,
        )
        self._review = assessment.binding
        self._review_id = review_id
        return updated

    def execute(
        self, proposal: PytestToolProposal | Mapping[str, object], *, authorization_id: UUID,
    ) -> PlannedExecution:
        checkpoint = self._current(WorkflowPhase.EXECUTION)
        if self._plan is None or self._review is None or self._review_id is None:
            raise OrchestrationError(OrchestrationErrorKind.MISSING_ARTIFACT)
        if self._adapter.attempts_used or self._adapter.reconciliation_required:
            raise OrchestrationError(OrchestrationErrorKind.EXECUTION_ALREADY_ATTEMPTED)

        proposal = _validate_proposal(proposal)
        # A previously approved plan is not a perpetual grant. Verify its
        # original review before the separately authorized tool invocation.
        assessment = assess_coverage(
            self._plan, workflow_id=self._review.workflow_id,
            source_revision=self._review.source_revision, reviews=self._reviews,
            review_id=self._review_id,
        )
        if (
            assessment.binding != self._review or assessment.gaps
            or assessment.review_status is not ReviewStatus.APPROVED
        ):
            raise OrchestrationError(OrchestrationErrorKind.COVERAGE_REVIEW_INVALID)
        self._current(WorkflowPhase.EXECUTION)
        scope = ExecutionScope(workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision)
        result = self._adapter.execute(proposal, authorization_id=authorization_id, expected_scope=scope)
        self._current(WorkflowPhase.EXECUTION)
        receipt = self._adapter.last_execution
        if receipt is None or receipt.scope != scope or receipt.proposal != proposal or receipt.result != result:
            raise OrchestrationError(OrchestrationErrorKind.RECEIPT_MISMATCH)
        self._execution = PlannedExecution(
            review=self._review, review_id=self._review_id, execution=receipt,
        )
        return self._execution

    def enter_triage(self) -> WorkflowCheckpoint:
        """G4 handoff; a complete failed run is evidence, not a passing run."""
        self._current(WorkflowPhase.EXECUTION)
        if self._execution is None:
            raise OrchestrationError(OrchestrationErrorKind.MISSING_ARTIFACT)
        receipt = self._execution.execution
        if (
            self._adapter.last_execution != receipt or self._adapter.attempts_used != 1
            or self._adapter.reconciliation_required != receipt.result.reconciliation_required
        ):
            raise OrchestrationError(OrchestrationErrorKind.RECEIPT_MISMATCH)
        result = receipt.result
        evidence = ExecutionEvidence(
            execution_evidence_validated=(
                result.report_evidence.status is EvidenceStatus.COMPLETE
                and result.report_evidence.execution_count > 0
                and not result.reconciliation_required
            ),
            actual_outcomes_preserved=True,
        )
        return self._advance(WorkflowPhase.EXECUTION, WorkflowEvent.REQUEST_TRIAGE, evidence)
