"""Deterministic, safe QA closure reports and advisory release recommendations."""

from enum import StrEnum
from hashlib import sha256
import json
from typing import Annotated, Protocol, Self
from uuid import UUID

from pydantic import Field, UUID4, computed_field, model_validator

from exercises.diagnostics.reporting import ReportOutcome

from .contracts import _Contract
from .failure_classification import (
    MAX_CORROBORATING_FACTS, CorroboratingFact, FailureClassificationProposal, TriageSubject,
)
from .feedback import ClarificationRecord, FeedbackRecord, requirement_digest
from .process_runner import ProcessStatus
from .pytest_adapter import ExecutionReceipt
from .quality_gates import TriageEvidence
from .report_evidence import EvidenceStatus
from .requirements import _RequirementId, _Revision
from .traceability import CoverageReviewBinding, TraceabilityLink
from .triage_assessment import EvidenceSufficiency, TriageAssessment, assess_triage_evidence
from .workflow import WorkflowEvent, WorkflowPhase

_Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
_WorkflowRevision = Annotated[int, Field(ge=0)]
_Count = Annotated[int, Field(ge=0)]
_MAX_RUNS = 64
_MAX_DISPOSITIONS = 17000


def _digest(value: _Contract) -> str:
    encoded = json.dumps(
        value.model_dump(mode="json"),
        sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("utf-8")
    return sha256(encoded).hexdigest()


class ClosureRun(_Contract):
    """Safe reviewed plan mapping plus authoritative scoped execution receipt."""

    review: CoverageReviewBinding
    review_id: UUID4
    links: Annotated[tuple[TraceabilityLink, ...], Field(min_length=1, max_length=1024)]
    execution: ExecutionReceipt

    @model_validator(mode="after")
    def _validate_scope(self) -> Self:
        if (
            self.review.workflow_id != self.execution.scope.workflow_id
            or self.execution.scope.source_revision != self.review.source_revision + 1
            or self.execution.result.run_id is None
        ):
            raise ValueError("Closure run must match the reviewed execution scope.")
        if len({(link.requirement_id, link.revision) for link in self.links}) != 1:
            raise ValueError("Closure run must represent one requirement revision.")
        if len({link.scenario_id for link in self.links}) != len(self.links):
            raise ValueError("Duplicate closure scenario mapping.")
        return self


class FeedbackSummary(_Contract):
    feedback_id: UUID4
    approval_id: UUID4
    source_revision: _WorkflowRevision
    target_revision: _WorkflowRevision
    requirement_id: _RequirementId
    requirement_revision: _Revision
    event: WorkflowEvent
    target_phase: WorkflowPhase
    run_id: UUID4 | None

    @classmethod
    def project(cls, record: FeedbackRecord) -> Self:
        return cls(
            feedback_id=record.request.feedback_id, approval_id=record.approval_id,
            source_revision=record.request.binding.source_revision, target_revision=record.target_revision,
            requirement_id=record.request.binding.requirement_id,
            requirement_revision=record.request.binding.requirement_revision,
            event=record.request.event, target_phase=record.target_phase, run_id=record.request.run_id,
        )


class ClarificationSummary(_Contract):
    clarification_id: UUID4
    feedback_id: UUID4 | None
    source_revision: _WorkflowRevision
    requirement_id: _RequirementId
    previous_revision: _Revision
    revised_revision: _Revision
    previous_digest: _Digest
    revised_digest: _Digest
    question_count: _Count

    @classmethod
    def project(cls, record: ClarificationRecord) -> Self:
        return cls(
            clarification_id=record.clarification_id, feedback_id=record.feedback_id,
            source_revision=record.binding.source_revision, requirement_id=record.binding.requirement_id,
            previous_revision=record.binding.requirement_revision,
            revised_revision=record.revised_requirement.revision,
            previous_digest=record.binding.requirement_digest,
            revised_digest=requirement_digest(record.revised_requirement),
            question_count=len(record.questions),
        )


class ClosureBinding(_Contract):
    workflow_id: UUID4
    triage_revision: _WorkflowRevision
    source_digest: _Digest


class ClosureSource(_Contract):
    """Application-owned, session-local safe snapshot of the current lineage."""

    workflow_id: UUID4
    triage_revision: Annotated[int, Field(ge=1)]
    runs: Annotated[tuple[ClosureRun, ...], Field(min_length=1, max_length=_MAX_RUNS)]
    feedback: Annotated[tuple[FeedbackSummary, ...], Field(max_length=1024)]
    clarifications: Annotated[tuple[ClarificationSummary, ...], Field(max_length=1024)]

    @model_validator(mode="after")
    def _validate_lineage(self) -> Self:
        receipts = tuple(run.execution for run in self.runs)
        if (
            any(receipt.scope.workflow_id != self.workflow_id for receipt in receipts)
            or len({receipt.result.run_id for receipt in receipts}) != len(receipts)
            or tuple(receipt.result.attempt for receipt in receipts) != tuple(range(1, len(receipts) + 1))
            or any(a.scope.source_revision >= b.scope.source_revision for a, b in zip(receipts, receipts[1:]))
            or receipts[-1].scope.source_revision + 1 != self.triage_revision
            or len({link.requirement_id for run in self.runs for link in run.links}) != 1
        ):
            raise ValueError("Closure source must retain ordered, distinct executions for the active workflow.")
        run_ids = {receipt.result.run_id for receipt in receipts}
        feedback_ids = {record.feedback_id for record in self.feedback}
        if (
            len(feedback_ids) != len(self.feedback)
            or any(record.run_id is not None and record.run_id not in run_ids for record in self.feedback)
            or len({record.clarification_id for record in self.clarifications}) != len(self.clarifications)
            or any(
                record.feedback_id is not None and record.feedback_id not in feedback_ids
                for record in self.clarifications
            )
        ):
            raise ValueError("Closure feedback and clarification identities do not match the lineage.")
        return self

    @property
    def binding(self) -> ClosureBinding:
        return ClosureBinding(
            workflow_id=self.workflow_id, triage_revision=self.triage_revision, source_digest=_digest(self),
        )

    @property
    def required_subjects(self) -> tuple[TriageSubject, ...]:
        subjects = []
        for run in self.runs:
            result = run.execution.result
            evidence = result.report_evidence
            if evidence.diagnostics is not None:
                subjects.extend(
                    TriageSubject(run_id=result.run_id, test_id=item.test_id)
                    for item in evidence.diagnostics.executions
                )
                subjects.extend(TriageSubject(run_id=result.run_id, issue=issue) for issue in evidence.issues)
        return tuple(subjects)


class DispositionStatus(StrEnum):
    OPEN_BLOCKING = "open_blocking"
    OPEN_CONDITION = "open_condition"
    REVIEWED_RESOLVED = "reviewed_resolved"


class DispositionInput(_Contract):
    """Trusted record reference and bounded triage inputs; not proof of causality."""

    disposition_id: UUID4
    review_id: UUID4
    subject: TriageSubject
    status: DispositionStatus
    resolution_reference: UUID4 | None = None
    corroboration: Annotated[tuple[CorroboratingFact, ...], Field(max_length=MAX_CORROBORATING_FACTS)] = ()
    proposal: FailureClassificationProposal | None = None

    @model_validator(mode="after")
    def _validate_reference(self) -> Self:
        if (self.status is DispositionStatus.REVIEWED_RESOLVED) != (self.resolution_reference is not None):
            raise ValueError("Resolution requires an application-owned reference; open findings cannot claim one.")
        return self


class ClosureDisposition(_Contract):
    record: DispositionInput
    assessment: TriageAssessment

    @model_validator(mode="after")
    def _validate_assessment(self) -> Self:
        if (
            self.assessment.subject != self.record.subject
            or self.assessment.proposal != self.record.proposal
            or not self.assessment.subject_observed
        ):
            raise ValueError("Disposition assessment must match its observed subject.")
        return self


class SecurityStatus(StrEnum):
    ACCEPTED = "accepted"
    BLOCKED = "blocked"
    UNKNOWN = "unknown"


class StrictSecurityEvidence(_Contract):
    """Application-supplied strict gate facts, not an image scan or waiver."""

    evidence_id: UUID4 | None = None
    exit_code: _Count | None = None
    high_findings: _Count | None = None
    critical_findings: _Count | None = None

    @model_validator(mode="after")
    def _validate_reference(self) -> Self:
        if self.evidence_id is None and any(
            field is not None for field in (self.exit_code, self.high_findings, self.critical_findings)
        ):
            raise ValueError("Security gate facts require an application-owned evidence reference.")
        return self

    @computed_field
    @property
    def status(self) -> SecurityStatus:
        if (
            self.exit_code not in (None, 0) or (self.high_findings or 0) > 0
            or (self.critical_findings or 0) > 0
        ):
            return SecurityStatus.BLOCKED
        if self.evidence_id is not None and self.exit_code == self.high_findings == self.critical_findings == 0:
            return SecurityStatus.ACCEPTED
        return SecurityStatus.UNKNOWN


class OpenFinding(_Contract):
    """Application-owned open finding ID and release-blocking designation."""

    finding_id: _RequirementId
    release_blocking: bool


class ClosureRequest(_Contract):
    binding: ClosureBinding
    dispositions: Annotated[tuple[DispositionInput, ...], Field(max_length=_MAX_DISPOSITIONS)]
    open_findings: Annotated[tuple[OpenFinding, ...], Field(max_length=1024)]
    security: StrictSecurityEvidence
    findings_reviewed: bool
    evidence_gaps_reviewed: bool

    @model_validator(mode="after")
    def _validate_unique(self) -> Self:
        if (
            len({item.disposition_id for item in self.dispositions}) != len(self.dispositions)
            or len({item.subject for item in self.dispositions}) != len(self.dispositions)
            or len({item.finding_id for item in self.open_findings}) != len(self.open_findings)
        ):
            raise ValueError("Duplicate closure disposition or open finding.")
        return self


class GapKind(StrEnum):
    REPORT_NOT_COMPLETE = "report_not_complete"
    RECONCILIATION_REQUIRED = "reconciliation_required"
    NO_TESTS = "no_tests"
    DIAGNOSTICS_UNAVAILABLE = "diagnostics_unavailable"
    OBSERVATIONS_OMITTED = "observations_omitted"
    TRUNCATED_SUMMARY = "truncated_summary"
    SCENARIO_EXECUTION_UNQUALIFIED = "scenario_execution_unqualified"
    SECURITY_UNKNOWN = "security_unknown"


class EvidenceGap(_Contract):
    kind: GapKind
    run_id: UUID4 | None = None
    omitted_count: Annotated[int, Field(gt=0)] | None = None


class ReleaseRecommendation(StrEnum):
    GO = "GO"
    CONDITIONAL_GO = "CONDITIONAL GO"
    NO_GO = "NO GO"


class ReleaseReason(StrEnum):
    CURRENT_EXECUTION_NOT_PASSING = "current_execution_not_passing"
    SECURITY_BLOCKED = "security_blocked"
    SECURITY_UNKNOWN = "security_unknown"
    DISPOSITIONS_MISSING = "dispositions_missing"
    FINDINGS_NOT_REVIEWED = "findings_not_reviewed"
    EVIDENCE_GAPS_NOT_REVIEWED = "evidence_gaps_not_reviewed"
    OPEN_BLOCKING_FINDING = "open_blocking_finding"
    OPEN_BLOCKING_DISPOSITION = "open_blocking_disposition"
    INSUFFICIENT_TRIAGE_EVIDENCE = "insufficient_triage_evidence"
    EXECUTION_EVIDENCE_GAP = "execution_evidence_gap"
    OPEN_CONDITIONAL_FINDING = "open_conditional_finding"
    OPEN_CONDITIONAL_DISPOSITION = "open_conditional_disposition"
    HISTORICAL_NONPASSING_EXECUTION = "historical_nonpassing_execution"
    SCENARIO_EXECUTION_UNQUALIFIED = "scenario_execution_unqualified"


_CONDITIONS = frozenset({
    ReleaseReason.OPEN_CONDITIONAL_FINDING, ReleaseReason.OPEN_CONDITIONAL_DISPOSITION,
    ReleaseReason.HISTORICAL_NONPASSING_EXECUTION, ReleaseReason.SCENARIO_EXECUTION_UNQUALIFIED,
})


def _passing(receipt: ExecutionReceipt) -> bool:
    result = receipt.result
    return (
        result.status is ProcessStatus.COMPLETED and result.native_exit_code == 0
        and result.report_evidence.status is EvidenceStatus.COMPLETE
        and result.report_evidence.outcome is ReportOutcome.PASSED
        and result.report_evidence.execution_count > 0 and not result.reconciliation_required
    )


class ClosureReport(_Contract):
    """Safe advisory output; counts and mappings never alter execution verdicts."""

    source: ClosureSource
    request: ClosureRequest
    dispositions: Annotated[tuple[ClosureDisposition, ...], Field(max_length=_MAX_DISPOSITIONS)]

    @model_validator(mode="after")
    def _validate_report(self) -> Self:
        if self.request.binding != self.source.binding:
            raise ValueError("Closure report request has a stale or mismatched source binding.")
        if tuple(item.record for item in self.dispositions) != self.request.dispositions:
            raise ValueError("Closure report dispositions do not match the supplied records.")
        known = set(self.source.required_subjects)
        if any(item.record.subject not in known for item in self.dispositions):
            raise ValueError("Closure disposition refers to an unobserved subject.")
        # Recompute rather than trust a caller-supplied assessment.
        by_run = {run.execution.result.run_id: run.execution.result for run in self.source.runs}
        for item in self.dispositions:
            record = item.record
            if item.assessment != assess_triage_evidence(
                by_run[record.subject.run_id], record.subject, record.corroboration, record.proposal,
            ):
                raise ValueError("Closure disposition assessment does not match retained execution evidence.")
        return self

    @property
    def digest(self) -> str:
        return _digest(self)

    def safe_projection(self) -> dict:
        """Export only typed safe report facts and the exact report digest."""
        return self.model_dump(mode="json") | {"report_digest": self.digest}

    @computed_field
    @property
    def missing_subjects(self) -> tuple[TriageSubject, ...]:
        documented = {item.record.subject for item in self.dispositions}
        return tuple(subject for subject in self.source.required_subjects if subject not in documented)

    @computed_field
    @property
    def evidence_gaps(self) -> tuple[EvidenceGap, ...]:
        gaps = [EvidenceGap(kind=GapKind.SCENARIO_EXECUTION_UNQUALIFIED)]
        if self.request.security.status is SecurityStatus.UNKNOWN:
            gaps.append(EvidenceGap(kind=GapKind.SECURITY_UNKNOWN))
        for run in self.source.runs:
            result = run.execution.result
            evidence = result.report_evidence
            if evidence.status is not EvidenceStatus.COMPLETE:
                gaps.append(EvidenceGap(kind=GapKind.REPORT_NOT_COMPLETE, run_id=result.run_id))
            if result.reconciliation_required:
                gaps.append(EvidenceGap(kind=GapKind.RECONCILIATION_REQUIRED, run_id=result.run_id))
            if evidence.outcome is ReportOutcome.NO_TESTS:
                gaps.append(EvidenceGap(kind=GapKind.NO_TESTS, run_id=result.run_id))
            snapshot = evidence.diagnostics
            if snapshot is None:
                gaps.append(EvidenceGap(kind=GapKind.DIAGNOSTICS_UNAVAILABLE, run_id=result.run_id))
            else:
                if snapshot.omitted_execution_count:
                    gaps.append(EvidenceGap(
                        kind=GapKind.OBSERVATIONS_OMITTED, run_id=result.run_id,
                        omitted_count=snapshot.omitted_execution_count,
                    ))
                if any(phase.truncated for item in snapshot.executions for phase in item.failed_phases):
                    gaps.append(EvidenceGap(kind=GapKind.TRUNCATED_SUMMARY, run_id=result.run_id))
        return tuple(gaps)

    @computed_field
    @property
    def readiness(self) -> TriageEvidence:
        return TriageEvidence(
            required_dispositions_documented=not self.missing_subjects,
            unresolved_findings_documented=self.request.findings_reviewed,
            evidence_gaps_documented=self.request.evidence_gaps_reviewed,
        )

    @computed_field
    @property
    def reasons(self) -> tuple[ReleaseReason, ...]:
        reasons = {ReleaseReason.SCENARIO_EXECUTION_UNQUALIFIED}
        if not _passing(self.source.runs[-1].execution):
            reasons.add(ReleaseReason.CURRENT_EXECUTION_NOT_PASSING)
        if any(not _passing(run.execution) for run in self.source.runs[:-1]):
            reasons.add(ReleaseReason.HISTORICAL_NONPASSING_EXECUTION)
        if self.request.security.status is SecurityStatus.BLOCKED:
            reasons.add(ReleaseReason.SECURITY_BLOCKED)
        if self.request.security.status is SecurityStatus.UNKNOWN:
            reasons.add(ReleaseReason.SECURITY_UNKNOWN)
        if self.missing_subjects:
            reasons.add(ReleaseReason.DISPOSITIONS_MISSING)
        if not self.request.findings_reviewed:
            reasons.add(ReleaseReason.FINDINGS_NOT_REVIEWED)
        if not self.request.evidence_gaps_reviewed:
            reasons.add(ReleaseReason.EVIDENCE_GAPS_NOT_REVIEWED)
        for finding in self.request.open_findings:
            reasons.add(ReleaseReason.OPEN_BLOCKING_FINDING if finding.release_blocking
                        else ReleaseReason.OPEN_CONDITIONAL_FINDING)
        for item in self.dispositions:
            if item.record.status is DispositionStatus.OPEN_BLOCKING:
                reasons.add(ReleaseReason.OPEN_BLOCKING_DISPOSITION)
            elif item.record.status is DispositionStatus.OPEN_CONDITION:
                reasons.add(ReleaseReason.OPEN_CONDITIONAL_DISPOSITION)
            if item.assessment.sufficiency is EvidenceSufficiency.INSUFFICIENT:
                reasons.add(ReleaseReason.INSUFFICIENT_TRIAGE_EVIDENCE)
        if any(gap.kind not in (GapKind.SCENARIO_EXECUTION_UNQUALIFIED, GapKind.SECURITY_UNKNOWN)
               for gap in self.evidence_gaps):
            reasons.add(ReleaseReason.EXECUTION_EVIDENCE_GAP)
        return tuple(reason for reason in ReleaseReason if reason in reasons)

    @computed_field
    @property
    def recommendation(self) -> ReleaseRecommendation:
        if set(self.reasons) - _CONDITIONS:
            return ReleaseRecommendation.NO_GO
        if self.reasons:
            return ReleaseRecommendation.CONDITIONAL_GO
        # Reserved for a future qualified profile with scenario execution traceability.
        return ReleaseRecommendation.GO


def build_closure_report(source: ClosureSource, request: ClosureRequest) -> ClosureReport:
    """Build a deterministic report without LLM calls, external actions or release authority."""
    # Strictly reconstruct application-owned inputs, including copied models.
    source = ClosureSource.model_validate(source.model_dump(exclude_computed_fields=True, warnings="error"))
    request = ClosureRequest.model_validate(request.model_dump(exclude_computed_fields=True, warnings="error"))
    if request.binding != source.binding:
        raise ValueError("Closure request is stale or refers to another source.")
    expected = set(source.required_subjects)
    by_run = {run.execution.result.run_id: run.execution.result for run in source.runs}
    dispositions = []
    for record in request.dispositions:
        if record.subject not in expected:
            raise ValueError("Closure disposition refers to an unobserved subject.")
        assessment = assess_triage_evidence(
            by_run[record.subject.run_id], record.subject, record.corroboration, record.proposal,
        )
        dispositions.append(ClosureDisposition(record=record, assessment=assessment))
    return ClosureReport(source=source, request=request, dispositions=tuple(dispositions))


class ClosureReviewBinding(_Contract):
    workflow_id: UUID4
    source_revision: _WorkflowRevision
    report_digest: _Digest


class TrustedClosureReview(_Contract):
    """Approval of the report content, explicitly not approval to release."""

    review_id: UUID4
    binding: ClosureReviewBinding
    approved: bool


class ClosureReviewSource(Protocol):
    def lookup(self, review_id: UUID) -> TrustedClosureReview | None:
        ...
