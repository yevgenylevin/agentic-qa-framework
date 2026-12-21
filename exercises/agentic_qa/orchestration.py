"""Single-writer requirements-to-execution STLC coordination (offline-qualified)."""

from collections.abc import Mapping
from enum import StrEnum
from typing import Annotated, Self
from uuid import UUID

from pydantic import Field, UUID4, model_validator

from .budget import TokenBudget
from .closure import (
    ClarificationSummary, ClosureBinding, ClosureReport, ClosureRequest, ClosureReviewBinding,
    ClosureReviewSource, ClosureRun, ClosureSource, FeedbackSummary, TrustedClosureReview,
    build_closure_report,
)
from .contracts import _Contract
from .controller import ScopedReadiness, TransitionProposal, WorkflowTransitionController
from .data_design import DataConstraint, generate_data_candidates
from .execution import ExecutionPolicy
from .feedback import (
    ClarificationRecord, FeedbackBinding, FeedbackRecord, FeedbackRequest, requirement_digest,
)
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
from .workflow import (
    TransitionRequest, WorkflowEvent, WorkflowPhase, WorkflowStatus, resolve_candidate_transition,
)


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
    FEEDBACK_SCOPE_MISMATCH = "feedback_scope_mismatch"
    FEEDBACK_REUSED = "feedback_reused"
    CLARIFICATION_MISMATCH = "clarification_mismatch"
    CLARIFICATION_LIMIT = "clarification_limit"
    CLOSURE_REPORT_MISMATCH = "closure_report_mismatch"
    CLOSURE_REVIEW_INVALID = "closure_review_invalid"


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


class HistoricalExecution(_Contract):
    """Internal retained plan and receipt; only the safe projection is shareable."""

    plan: TraceabilityPlan
    receipt: PlannedExecution

    @model_validator(mode="after")
    def _validate_association(self) -> Self:
        if self.plan.digest != self.receipt.review.plan_digest:
            raise ValueError("Historical execution does not match its reviewed plan.")
        return self

    def safe_projection(self) -> dict:
        return {
            "plan": self.plan.safe_projection(),
            "receipt": self.receipt.model_dump(mode="json"),
        }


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
        max_clarifications: int = 0,
        closure_reviews: ClosureReviewSource | None = None,
    ) -> None:
        if type(max_clarifications) is not int or max_clarifications < 0:
            raise ValueError("Clarification allowance must be a nonnegative integer.")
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
        self._max_clarifications = max_clarifications
        self._feedback: list[FeedbackRecord] = []
        self._clarifications: list[ClarificationRecord] = []
        self._history: list[HistoricalExecution] = []
        self._pending_specification_feedback: UUID | None = None
        self._closure_reviews = closure_reviews
        self._prepared_closure: ClosureReport | None = None
        self._closure_report: ClosureReport | None = None
        self._closure_review: TrustedClosureReview | None = None

    def current_checkpoint(self) -> WorkflowCheckpoint:
        """Read the session-bound checkpoint; reject out-of-band state changes."""
        checkpoint = self._workflow.recover()
        if checkpoint != self._checkpoint:
            raise OrchestrationError(OrchestrationErrorKind.SESSION_SCOPE_CHANGED)
        return checkpoint

    def _current(self, phase: WorkflowPhase) -> WorkflowCheckpoint:
        checkpoint = self.current_checkpoint()
        if checkpoint.state.phase is not phase or checkpoint.state.status is not WorkflowStatus.ACTIVE:
            raise OrchestrationError(OrchestrationErrorKind.WRONG_PHASE)
        return checkpoint

    def _advance(
        self, phase: WorkflowPhase, event: WorkflowEvent, evidence: GateEvidence | None,
        *, approval_id: UUID | None = None,
    ) -> WorkflowCheckpoint:
        checkpoint = self._current(phase)
        updated = self._workflow.advance(
            TransitionProposal(
                workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision, event=event,
            ),
            readiness=(
                ScopedReadiness(
                    workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision, evidence=evidence,
                ) if evidence is not None else None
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

    @property
    def requirement(self) -> RequirementInput:
        return self._requirement

    @property
    def feedback_records(self) -> tuple[FeedbackRecord, ...]:
        return tuple(self._feedback)

    @property
    def clarification_records(self) -> tuple[ClarificationRecord, ...]:
        return tuple(self._clarifications)

    @property
    def execution_history(self) -> tuple[HistoricalExecution, ...]:
        return tuple(self._history)

    def feedback_binding(self) -> FeedbackBinding:
        checkpoint = self._current(self._checkpoint.state.phase)
        return FeedbackBinding(
            workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
            source_phase=checkpoint.state.phase, requirement_id=self._requirement.requirement_id,
            requirement_revision=self._requirement.revision,
            requirement_digest=requirement_digest(self._requirement),
        )

    def _invalidate(self, target: WorkflowPhase) -> None:
        # Retain historical plans and receipts. None of them grants coverage
        # review, transition approval or execution authority for a new revision.
        if target is WorkflowPhase.REQUIREMENTS:
            self._analysis = None
        if target in (WorkflowPhase.REQUIREMENTS, WorkflowPhase.RISK_PLANNING):
            self._risks = None
            self._context = None
        self._plan = None
        self._review = None
        self._review_id = None
        self._execution = None
        self._prepared_closure = None

    def _adapter_matches_history(self) -> bool:
        previous = self._history[-1].receipt.execution if self._history else None
        attempts = previous.result.attempt if previous is not None else 0
        return (
            self._adapter.attempts_used == attempts
            and self._adapter.last_execution == previous
            and not self._adapter.reconciliation_required
        )

    def apply_feedback(self, request: FeedbackRequest, *, approval_id: UUID) -> FeedbackRecord:
        """Apply only a separately approved, budgeted rollback through the controller."""
        expected = self.feedback_binding()
        request = FeedbackRequest.model_validate(request.model_dump(warnings="error"))
        if request.binding != expected or (
            expected.source_phase is WorkflowPhase.TRIAGE
            and (self._execution is None or request.run_id != self._execution.execution.result.run_id)
        ):
            raise OrchestrationError(OrchestrationErrorKind.FEEDBACK_SCOPE_MISMATCH)
        if any(item.request.feedback_id == request.feedback_id for item in self._feedback):
            raise OrchestrationError(OrchestrationErrorKind.FEEDBACK_REUSED)
        if not self._adapter_matches_history():
            raise OrchestrationError(OrchestrationErrorKind.RECEIPT_MISMATCH)

        # Validate the exact candidate record before the side effect; the
        # controller independently checks approval, phase, revision and budget.
        checkpoint = self._current(expected.source_phase)
        target = resolve_candidate_transition(
            TransitionRequest(state=checkpoint.state, event=request.event)
        ).target.phase
        record = FeedbackRecord(
            request=request, approval_id=approval_id,
            target_revision=expected.source_revision + 1, target_phase=target,
        )
        self._advance(expected.source_phase, request.event, None, approval_id=approval_id)
        self._invalidate(target)
        if target is WorkflowPhase.REQUIREMENTS:
            self._pending_specification_feedback = request.feedback_id
        self._feedback.append(record)
        return record

    def apply_clarification(self, record: ClarificationRecord) -> RequirementInput:
        """Record a trusted application-supplied answer; never infer its truth.

        Revision changes to the requirement stay separate from checkpoint
        transition revisions. Reanalysis and explicit G1 review remain required.
        """
        self._current(WorkflowPhase.REQUIREMENTS)
        record = ClarificationRecord.model_validate(record.model_dump(warnings="error"))
        findings = self._analysis.findings if self._analysis is not None else ()
        if (
            record.binding != self.feedback_binding()
            or record.questions != findings
            or record.feedback_id != self._pending_specification_feedback
            or record.revised_requirement.text == self._requirement.text
            or any(item.clarification_id == record.clarification_id for item in self._clarifications)
        ):
            raise OrchestrationError(OrchestrationErrorKind.CLARIFICATION_MISMATCH)
        if len(self._clarifications) >= self._max_clarifications:
            raise OrchestrationError(OrchestrationErrorKind.CLARIFICATION_LIMIT)

        self._requirement = record.revised_requirement
        self._invalidate(WorkflowPhase.REQUIREMENTS)
        self._pending_specification_feedback = None
        self._clarifications.append(record)
        return self._requirement

    def analyze(self) -> RequirementAnalysisProposal:
        self._current(WorkflowPhase.REQUIREMENTS)
        if self._analysis is not None:
            raise OrchestrationError(OrchestrationErrorKind.ARTIFACT_ALREADY_PREPARED)
        analysis = analyze_requirement(self._requirement, self._provider, **self._model_args())
        self._current(WorkflowPhase.REQUIREMENTS)
        self._analysis = analysis
        return analysis

    def confirm_requirements(self, *, requirements_reviewed: bool) -> WorkflowCheckpoint:
        """An empty finding set alone cannot establish G1 or resolve feedback."""
        self._current(WorkflowPhase.REQUIREMENTS)
        if self._analysis is None:
            raise OrchestrationError(OrchestrationErrorKind.MISSING_ARTIFACT)
        evidence = RequirementsEvidence(
            requirements_analyzed=requirements_reviewed,
            required_ambiguities_resolved=(
                not self._analysis.findings and self._pending_specification_feedback is None
            ),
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
        catalog: tuple[CatalogScenario, ...] | None = None,
    ) -> TraceabilityPlan:
        self._current(WorkflowPhase.TEST_DESIGN)
        if self._context is None:
            raise OrchestrationError(OrchestrationErrorKind.MISSING_ARTIFACT)
        if self._plan is not None:
            raise OrchestrationError(OrchestrationErrorKind.ARTIFACT_ALREADY_PREPARED)
        context = self._context
        if catalog is not None:
            # A trusted catalog may be corrected on return to test design;
            # the new plan still needs mapping and a new digest-bound review.
            context = ScenarioDesignContext(
                requirement=context.requirement, risks=context.risks,
                data_candidates=context.data_candidates, catalog=catalog,
            )
            context = ScenarioDesignContext.model_validate(context.model_dump(warnings="error"))
        scope = CoverageScope(
            context=context, required_scenario_ids=required_scenario_ids,
            required_risk_ids=required_risk_ids, required_data_candidate_ids=required_data_candidate_ids,
        )
        proposal = propose_scenario_selection(context, self._provider, **self._model_args())
        plan = build_traceability_plan((scope,), (proposal,))
        self._current(WorkflowPhase.TEST_DESIGN)
        self._context = context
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
        if self._execution is not None or not self._adapter_matches_history():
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
        if not self._adapter_matches_history():
            raise OrchestrationError(OrchestrationErrorKind.EXECUTION_ALREADY_ATTEMPTED)
        scope = ExecutionScope(workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision)
        result = self._adapter.execute(proposal, authorization_id=authorization_id, expected_scope=scope)
        self._current(WorkflowPhase.EXECUTION)
        receipt = self._adapter.last_execution
        if receipt is None or receipt.scope != scope or receipt.proposal != proposal or receipt.result != result:
            raise OrchestrationError(OrchestrationErrorKind.RECEIPT_MISMATCH)
        self._execution = PlannedExecution(
            review=self._review, review_id=self._review_id, execution=receipt,
        )
        self._history.append(HistoricalExecution(plan=self._plan, receipt=self._execution))
        return self._execution

    def current_execution_receipt(self) -> ExecutionReceipt:
        """Return the current session receipt only while its adapter facts match."""
        checkpoint = self._current(WorkflowPhase.EXECUTION)
        if self._execution is None:
            raise OrchestrationError(OrchestrationErrorKind.MISSING_ARTIFACT)
        receipt = self._execution.execution
        if (
            receipt.scope != ExecutionScope(
                workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
            )
            or not self._history or self._history[-1].receipt != self._execution
            or self._adapter.last_execution != receipt
            or self._adapter.attempts_used != receipt.result.attempt
            or self._adapter.reconciliation_required != receipt.result.reconciliation_required
        ):
            raise OrchestrationError(OrchestrationErrorKind.RECEIPT_MISMATCH)
        return receipt

    def enter_triage(self) -> WorkflowCheckpoint:
        """G4 handoff; a complete failed run is evidence, not a passing run."""
        result = self.current_execution_receipt().result
        evidence = ExecutionEvidence(
            execution_evidence_validated=(
                result.report_evidence.status is EvidenceStatus.COMPLETE
                and result.report_evidence.execution_count > 0
                and not result.reconciliation_required
            ),
            actual_outcomes_preserved=True,
        )
        return self._advance(WorkflowPhase.EXECUTION, WorkflowEvent.REQUEST_TRIAGE, evidence)


    def _closure_source(self) -> ClosureSource:
        checkpoint = self._current(WorkflowPhase.TRIAGE)
        if (
            self._execution is None or not self._history
            or self._history[-1].receipt != self._execution
            or self._history[-1].plan != self._plan
            or not self._adapter_matches_history()
        ):
            raise OrchestrationError(OrchestrationErrorKind.RECEIPT_MISMATCH)
        return ClosureSource(
            workflow_id=checkpoint.workflow_id, triage_revision=checkpoint.revision,
            runs=tuple(ClosureRun(
                review=item.receipt.review, review_id=item.receipt.review_id,
                links=item.plan.links, execution=item.receipt.execution,
            ) for item in self._history),
            feedback=tuple(FeedbackSummary.project(record) for record in self._feedback),
            clarifications=tuple(ClarificationSummary.project(record) for record in self._clarifications),
        )

    def closure_binding(self) -> ClosureBinding:
        """Obtain the exact current triage snapshot identity for trusted disposition input."""
        return self._closure_source().binding

    def prepare_closure(self, request: ClosureRequest) -> ClosureReport:
        """Produce a safe draft. A draft with missing dispositions cannot pass G5."""
        source = self._closure_source()
        self._prepared_closure = None
        report = build_closure_report(source, request)
        self._current(WorkflowPhase.TRIAGE)
        self._prepared_closure = report
        return report

    def enter_closure(self, report: ClosureReport) -> WorkflowCheckpoint:
        """Record G5 readiness; a documented NO GO is permitted to reach closure."""
        source = self._closure_source()
        expected = self._prepared_closure
        if (
            expected is None or type(report) is not ClosureReport or report != expected
            or expected.source != source
        ):
            raise OrchestrationError(OrchestrationErrorKind.CLOSURE_REPORT_MISMATCH)
        updated = self._advance(
            WorkflowPhase.TRIAGE, WorkflowEvent.REQUEST_CLOSURE, expected.readiness,
        )
        self._closure_report = expected
        self._prepared_closure = None
        return updated

    @property
    def closure_report(self) -> ClosureReport | None:
        return self._closure_report

    @property
    def closure_review(self) -> TrustedClosureReview | None:
        return self._closure_review

    def closure_review_binding(self) -> ClosureReviewBinding:
        checkpoint = self._current(WorkflowPhase.CLOSURE)
        if self._closure_report is None:
            raise OrchestrationError(OrchestrationErrorKind.MISSING_ARTIFACT)
        return ClosureReviewBinding(
            workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision,
            report_digest=self._closure_report.digest,
        )

    def finalize_closure(self, *, review_id: UUID, approval_id: UUID) -> WorkflowCheckpoint:
        """Review the exact closure report, then require separate finalization approval."""
        expected = self.closure_review_binding()
        if (
            self._closure_reviews is None or type(review_id) is not UUID or review_id.version != 4
            or not self._adapter_matches_history()
        ):
            raise OrchestrationError(OrchestrationErrorKind.CLOSURE_REVIEW_INVALID)
        try:
            review = self._closure_reviews.lookup(review_id)
            if type(review) is not TrustedClosureReview:
                raise ValueError("Missing or invalid closure review.")
            review = TrustedClosureReview.model_validate(review.model_dump(warnings="error"))
        except Exception:
            # Trusted source failure cannot confer approval or disclose private errors.
            raise OrchestrationError(OrchestrationErrorKind.CLOSURE_REVIEW_INVALID) from None
        if review.review_id != review_id or review.binding != expected or not review.approved:
            raise OrchestrationError(OrchestrationErrorKind.CLOSURE_REVIEW_INVALID)
        if self.closure_review_binding() != expected or not self._adapter_matches_history():
            raise OrchestrationError(OrchestrationErrorKind.CLOSURE_REVIEW_INVALID)
        updated = self._advance(
            WorkflowPhase.CLOSURE, WorkflowEvent.FINALIZE_CLOSURE, None, approval_id=approval_id,
        )
        self._closure_review = review
        return updated
