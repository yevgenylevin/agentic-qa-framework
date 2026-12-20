"""Session-bound controlled reruns and safe, unpublished defect drafts."""

from enum import StrEnum
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import Field, model_validator

from exercises.diagnostics.reporting import ReportOutcome

from .contracts import _Contract
from .controller import TransitionProposal, WorkflowTransitionController
from .diagnostic_evidence import DiagnosticExecution
from .failure_classification import (
    CorroboratingFact, FailureClassificationProposal, TriageCase, TriageSubject,
    bind_failure_classification, prepare_triage_case,
)
from .persistence import WorkflowCheckpoint
from .process_runner import ProcessStatus
from .pytest_adapter import ExecutionReceipt, ExecutionScope, PytestExecutionAdapter
from .report_evidence import EvidenceStatus
from .tool_contracts import PytestToolProposal
from .triage_assessment import EvidenceSufficiency, TriageAssessment, assess_triage_evidence
from .workflow import WorkflowEvent, WorkflowPhase, WorkflowStatus


class TriageActionRejected(ValueError):
    """A fixed control rejection without raw diagnostics or credentials."""


class RerunReason(StrEnum):
    INVESTIGATE_EVIDENCE_GAP = "investigate_evidence_gap"
    CHECK_ENVIRONMENT = "check_environment"
    CHECK_REPRODUCIBILITY = "check_reproducibility"


class RerunPlan(_Contract):
    """A proposal, not approval or execution authority."""

    original: ExecutionReceipt
    assessment: TriageAssessment
    triage_revision: Annotated[int, Field(ge=1)]
    reason: RerunReason

    @model_validator(mode="after")
    def _validate_plan(self) -> Self:
        result = self.original.result
        assessment = self.assessment
        if self.triage_revision != self.original.scope.source_revision + 1:
            raise ValueError("Rerun plan must follow the original execution revision.")
        if (
            result.run_id is None or assessment.run_id != result.run_id
            or assessment.native_exit_code != result.native_exit_code
            or assessment.report_status != result.report_evidence.status
            or assessment.report_outcome != result.report_evidence.outcome
            or assessment.process_status != result.status
            or assessment.reconciliation_required != result.reconciliation_required
            or assessment.run_issues != result.report_evidence.issues
            or not assessment.subject_observed
            or result.status is not ProcessStatus.COMPLETED
            or result.reconciliation_required
            or result.report_evidence.status not in (EvidenceStatus.COMPLETE, EvidenceStatus.INCOMPLETE)
            or result.report_evidence.outcome not in (ReportOutcome.FAILED, ReportOutcome.UNKNOWN)
        ):
            raise ValueError("Rerun requires observed, reconciled diagnostic evidence.")
        if self.reason != _rerun_reason(assessment):
            raise ValueError("Rerun reason disagrees with the assessment.")
        return self


class RerunOutcome(_Contract):
    """Retain original and new execution separately; never replace a verdict."""

    plan: RerunPlan
    rerun: ExecutionReceipt

    @model_validator(mode="after")
    def _validate_rerun(self) -> Self:
        original = self.plan.original
        if (
            self.rerun.scope.workflow_id != original.scope.workflow_id
            or self.rerun.scope.source_revision != self.plan.triage_revision + 1
            or self.rerun.proposal != original.proposal
            or self.rerun.result.attempt != original.result.attempt + 1
            or self.rerun.result.run_id is None
            or self.rerun.result.run_id == original.result.run_id
        ):
            raise ValueError("Rerun receipt must represent a new scoped invocation.")
        return self


def _rerun_reason(assessment: TriageAssessment) -> RerunReason:
    category = assessment.proposal.category if assessment.proposal is not None else "insufficient_evidence"
    if category in ("specification_gap", "test_defect"):
        raise TriageActionRejected("Specification or test defects require review, not a direct rerun.")
    if category == "environment_or_infrastructure_issue":
        return RerunReason.CHECK_ENVIRONMENT
    if category == "suspected_product_defect":
        return RerunReason.CHECK_REPRODUCIBILITY
    return RerunReason.INVESTIGATE_EVIDENCE_GAP


class ControlledRerun:
    """One manually coordinated adapter session, not durable plan approval storage.

    A workflow transition and a separately authorized pytest invocation are
    distinct operations. Rejection of the latter leaves the authorized workflow
    transition recorded; it does not launch or automatically retry a process.
    """

    def __init__(self, workflow: WorkflowTransitionController, adapter: PytestExecutionAdapter) -> None:
        if type(adapter) is not PytestExecutionAdapter or not adapter.uses_workflow(workflow):
            raise TriageActionRejected("Rerun coordinator and adapter must share the workflow controller.")
        self._workflow = workflow
        self._adapter = adapter
        self._prepared: RerunPlan | None = None
        self._pending: RerunPlan | None = None

    def _live_receipt(self) -> ExecutionReceipt:
        receipt = self._adapter.last_execution
        if receipt is None or self._adapter.attempts_used != receipt.result.attempt:
            raise TriageActionRejected("Rerun requires the latest execution in the same adapter session.")
        if self._adapter.reconciliation_required or receipt.result.reconciliation_required:
            raise TriageActionRejected("Resource reconciliation is required before any rerun.")
        if not self._adapter.attempts_remaining:
            raise TriageActionRejected("Execution attempt allowance is exhausted.")
        return receipt

    @staticmethod
    def _triage_matches(checkpoint: WorkflowCheckpoint, receipt: ExecutionReceipt) -> bool:
        return (
            checkpoint.workflow_id == receipt.scope.workflow_id
            and checkpoint.revision == receipt.scope.source_revision + 1
            and checkpoint.state.phase is WorkflowPhase.TRIAGE
            and checkpoint.state.status is WorkflowStatus.ACTIVE
            and checkpoint.history[-1].request.event is WorkflowEvent.REQUEST_TRIAGE
        )

    def prepare(
        self, subject: TriageSubject, corroboration: tuple[CorroboratingFact, ...] = (),
        proposal: FailureClassificationProposal | None = None,
    ) -> RerunPlan:
        if self._pending is not None:
            raise TriageActionRejected("An authorized rerun transition is already pending execution.")
        self._prepared = None
        receipt = self._live_receipt()
        checkpoint = self._workflow.recover()
        if not self._triage_matches(checkpoint, receipt):
            raise TriageActionRejected("Current triage revision does not match the latest execution.")
        checkpoint.check_allowance(WorkflowEvent.REQUEST_REEXECUTION)
        assessment = assess_triage_evidence(receipt.result, subject, corroboration, proposal)
        try:
            plan = RerunPlan(
                original=receipt, assessment=assessment, triage_revision=checkpoint.revision,
                reason=_rerun_reason(assessment),
            )
        except ValueError:
            raise TriageActionRejected("Selected triage evidence does not support a controlled rerun.") from None
        self._prepared = plan
        return plan

    def authorize_transition(
        self, plan: RerunPlan, *, transition_approval_id: UUID | None = None,
    ) -> WorkflowCheckpoint:
        expected = self._prepared
        if expected is None or type(plan) is not RerunPlan or plan != expected:
            raise TriageActionRejected("Rerun plan does not match the prepared session plan.")
        receipt = self._live_receipt()
        checkpoint = self._workflow.recover()
        if receipt != expected.original or not self._triage_matches(checkpoint, receipt):
            raise TriageActionRejected("Prepared rerun plan is stale.")
        updated = self._workflow.advance(
            TransitionProposal(
                workflow_id=checkpoint.workflow_id, source_revision=expected.triage_revision,
                event=WorkflowEvent.REQUEST_REEXECUTION,
            ),
            approval_id=transition_approval_id,
        )
        self._pending = expected
        self._prepared = None
        return updated

    def execute(
        self, plan: RerunPlan, *, execution_authorization_id: UUID | None = None,
    ) -> RerunOutcome:
        expected = self._pending
        if expected is None or type(plan) is not RerunPlan or plan != expected:
            raise TriageActionRejected("Rerun requires the matching session-authorized transition.")
        receipt = self._live_receipt()
        checkpoint = self._workflow.recover()
        if (
            receipt != expected.original
            or checkpoint.workflow_id != receipt.scope.workflow_id
            or checkpoint.revision != expected.triage_revision + 1
            or checkpoint.state.phase is not WorkflowPhase.EXECUTION
            or checkpoint.state.status is not WorkflowStatus.ACTIVE
            or checkpoint.history[-1].request.event is not WorkflowEvent.REQUEST_REEXECUTION
        ):
            raise TriageActionRejected("Authorized rerun plan is stale.")
        scope = ExecutionScope(workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision)
        self._adapter.execute(
            receipt.proposal, authorization_id=execution_authorization_id, expected_scope=scope,
        )
        rerun = self._adapter.last_execution
        self._pending = None
        if rerun is None:
            raise TriageActionRejected("Rerun did not establish an execution receipt.")
        return RerunOutcome(plan=expected, rerun=rerun)


class DefectDraft(_Contract):
    """A safe internal draft, not an externally published or confirmed defect."""

    title: Literal["Suspected product defect - observed failed execution"] = (
        "Suspected product defect - observed failed execution"
    )
    status: Literal["suspected_unpublished"] = "suspected_unpublished"
    scope: ExecutionScope
    profile: Annotated[PytestToolProposal, Field(discriminator="operation")]
    assessment: TriageAssessment
    case: TriageCase
    missing_details: tuple[
        Literal["reproduction_steps"], Literal["expected_product_behavior"],
        Literal["actual_product_behavior_detail"], Literal["build_and_environment"],
        Literal["severity"],
    ] = ("reproduction_steps", "expected_product_behavior", "actual_product_behavior_detail",
         "build_and_environment", "severity")

    @property
    def observation(self) -> DiagnosticExecution:
        return self.case.execution

    @model_validator(mode="after")
    def _validate_draft(self) -> Self:
        assessment = self.assessment
        case = self.case
        if (
            assessment.proposal is None or assessment.proposal.category != "suspected_product_defect"
            or assessment.sufficiency not in (EvidenceSufficiency.LIMITED, EvidenceSufficiency.SUFFICIENT_FOR_HYPOTHESIS)
            or assessment.subject != case.subject or assessment.case_digest != case.digest
            or assessment.native_exit_code != case.native_exit_code
            or assessment.report_status != case.report_status
            or assessment.report_outcome != case.report_outcome
            or case.execution is None or case.execution.outcome is not ReportOutcome.FAILED
        ):
            raise ValueError("Defect draft requires a supported suspected product failure observation.")
        bind_failure_classification(assessment.proposal, case)
        return self


def draft_suspected_defect(
    receipt: ExecutionReceipt, subject: TriageSubject,
    corroboration: tuple[CorroboratingFact, ...], proposal: FailureClassificationProposal,
) -> DefectDraft:
    """Generate an internal draft solely from an application-owned receipt.

    No external issue creation, invented reproduction steps or severity.
    """
    if type(receipt) is not ExecutionReceipt:
        raise TriageActionRejected("Defect drafting requires an application-owned execution receipt.")
    assessment = assess_triage_evidence(receipt.result, subject, corroboration, proposal)
    if not assessment.subject_observed:
        raise TriageActionRejected("Defect draft requires observed failure evidence.")
    case = prepare_triage_case(receipt.result, subject, corroboration)
    try:
        return DefectDraft(
            scope=receipt.scope, profile=receipt.proposal, assessment=assessment, case=case,
        )
    except ValueError:
        raise TriageActionRejected("Only a supported suspected product defect may be drafted.") from None
