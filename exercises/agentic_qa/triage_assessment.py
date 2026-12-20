"""Deterministic evidence sufficiency and qualitative uncertainty for triage."""

from enum import StrEnum
from typing import Self

from pydantic import UUID4, computed_field, model_validator

from exercises.diagnostics.reporting import ReportIssue, ReportOutcome, SessionStatus

from .contracts import _Contract
from .failure_classification import (
    MAX_CORROBORATING_FACTS,
    CorroboratingFact,
    FailureClassificationProposal,
    TriageBindingError,
    TriageSubject,
    _CaseDigest,
    bind_failure_classification,
    prepare_triage_case,
)
from .process_runner import ProcessStatus, _validate_native_exit_code
from .pytest_adapter import PytestExecutionResult
from .report_evidence import EvidenceStatus, native_exit_matches_report


class EvidenceSufficiency(StrEnum):
    NOT_APPLICABLE = "not_applicable"
    INSUFFICIENT = "insufficient"
    LIMITED = "limited"
    SUFFICIENT_FOR_HYPOTHESIS = "sufficient_for_hypothesis"


class QualitativeConfidence(StrEnum):
    NONE = "none"
    LOW = "low"
    MODERATE = "moderate"


class UncertaintyReason(StrEnum):
    RUN_ID_UNAVAILABLE = "run_id_unavailable"
    PROCESS_NOT_COMPLETED = "process_not_completed"
    REPORT_UNAVAILABLE = "report_unavailable"
    REPORT_INVALID = "report_invalid"
    REPORT_INCOMPLETE = "report_incomplete"
    REPORT_INCONSISTENT = "report_inconsistent"
    DIAGNOSTICS_UNAVAILABLE = "diagnostics_unavailable"
    COVERAGE_UNVERIFIED = "coverage_unverified"
    SESSION_NOT_FINISHED = "session_not_finished"
    RUN_ISSUES_PRESENT = "run_issues_present"
    OBSERVATIONS_OMITTED = "observations_omitted"
    NO_TESTS = "no_tests"
    SUBJECT_REQUIRED = "subject_required"
    SUBJECT_NOT_OBSERVED = "subject_not_observed"
    MISSING_PHASES = "missing_phases"
    TRUNCATED_FAILURE_SUMMARY = "truncated_failure_summary"
    UNKNOWN_EXECUTION_OUTCOME = "unknown_execution_outcome"
    NO_CORROBORATION = "no_corroboration"
    MULTIPLE_PLAUSIBLE_CAUSES = "multiple_plausible_causes"
    CLASSIFICATION_NOT_PROPOSED = "classification_not_proposed"
    CLASSIFICATION_INSUFFICIENT = "classification_insufficient"
    RECONCILIATION_REQUIRED = "reconciliation_required"
    CORROBORATION_PROVENANCE_UNQUALIFIED = "corroboration_provenance_unqualified"


_STATUS_REASONS = {
    EvidenceStatus.UNAVAILABLE: UncertaintyReason.REPORT_UNAVAILABLE,
    EvidenceStatus.INVALID: UncertaintyReason.REPORT_INVALID,
    EvidenceStatus.INCOMPLETE: UncertaintyReason.REPORT_INCOMPLETE,
    EvidenceStatus.INCONSISTENT: UncertaintyReason.REPORT_INCONSISTENT,
}


# Provenance is an explicit limitation of the entire current scope, even
# when the available observations support a hypothesis. It never confers
# high confidence or confirmed causality.
_LIMITING_REASONS = frozenset({
    UncertaintyReason.REPORT_INCOMPLETE,
    UncertaintyReason.COVERAGE_UNVERIFIED,
    UncertaintyReason.SESSION_NOT_FINISHED,
    UncertaintyReason.RUN_ISSUES_PRESENT,
    UncertaintyReason.OBSERVATIONS_OMITTED,
    UncertaintyReason.MISSING_PHASES,
    UncertaintyReason.TRUNCATED_FAILURE_SUMMARY,
    UncertaintyReason.UNKNOWN_EXECUTION_OUTCOME,
    UncertaintyReason.MULTIPLE_PLAUSIBLE_CAUSES,
    UncertaintyReason.RECONCILIATION_REQUIRED,
})
_INSUFFICIENT_REASONS = frozenset(UncertaintyReason) - _LIMITING_REASONS - {
    UncertaintyReason.CORROBORATION_PROVENANCE_UNQUALIFIED,
}


class TriageAssessment(_Contract):
    """An application assessment, not a disposition or authorization."""

    run_id: UUID4 | None
    process_status: ProcessStatus
    native_exit_code: int | None
    report_status: EvidenceStatus
    report_outcome: ReportOutcome | None
    run_issues: tuple[ReportIssue, ...]
    reconciliation_required: bool
    subject: TriageSubject | None
    case_digest: _CaseDigest | None
    proposal: FailureClassificationProposal | None
    sufficiency: EvidenceSufficiency
    reasons: tuple[UncertaintyReason, ...]

    @computed_field
    @property
    def confidence(self) -> QualitativeConfidence:
        if self.sufficiency is EvidenceSufficiency.SUFFICIENT_FOR_HYPOTHESIS:
            return QualitativeConfidence.MODERATE
        if self.sufficiency is EvidenceSufficiency.LIMITED:
            return QualitativeConfidence.LOW
        return QualitativeConfidence.NONE

    @property
    def subject_observed(self) -> bool:
        return self.case_digest is not None

    @model_validator(mode="after")
    def _validate_assessment(self) -> Self:
        _validate_native_exit_code(self.process_status, self.native_exit_code)
        available = self.report_status not in (EvidenceStatus.UNAVAILABLE, EvidenceStatus.INVALID)
        if available:
            if self.run_id is None or self.process_status is not ProcessStatus.COMPLETED or self.report_outcome is None:
                raise ValueError("Available report facts require a completed identified execution.")
            if self.report_status in (EvidenceStatus.COMPLETE, EvidenceStatus.INCONSISTENT):
                matches = native_exit_matches_report(self.native_exit_code, self.report_outcome)
                if matches != (self.report_status is EvidenceStatus.COMPLETE) or self.run_issues:
                    raise ValueError("Assessment report status disagrees with native outcome or run issues.")
            elif self.report_outcome not in (ReportOutcome.FAILED, ReportOutcome.UNKNOWN):
                raise ValueError("Incomplete evidence cannot establish a successful outcome.")
        elif self.report_outcome is not None or self.run_issues or self.case_digest is not None:
            raise ValueError("Unavailable or invalid report cannot establish report facts or an observed case.")
        reasons = set(self.reasons)
        for status, reason in _STATUS_REASONS.items():
            if (reason in reasons) != (self.report_status is status):
                raise ValueError("Report uncertainty does not match its status.")
        for fact, reason in (
            (self.run_id is None, UncertaintyReason.RUN_ID_UNAVAILABLE),
            (self.process_status is not ProcessStatus.COMPLETED, UncertaintyReason.PROCESS_NOT_COMPLETED),
            (self.reconciliation_required, UncertaintyReason.RECONCILIATION_REQUIRED),
            (bool(self.run_issues), UncertaintyReason.RUN_ISSUES_PRESENT),
            (self.report_outcome is ReportOutcome.NO_TESTS, UncertaintyReason.NO_TESTS),
            (self.proposal is None and self.case_digest is not None, UncertaintyReason.CLASSIFICATION_NOT_PROPOSED),
            (self.proposal is not None and self.proposal.category == "insufficient_evidence",
             UncertaintyReason.CLASSIFICATION_INSUFFICIENT),
        ):
            if (reason in reasons) != fact:
                raise ValueError("Uncertainty reason disagrees with assessment facts.")
        if self.subject is not None and self.subject.run_id != self.run_id:
            raise ValueError("Assessment subject must match the execution run.")
        if self.case_digest is not None and self.subject is None:
            raise ValueError("Observed case requires a subject.")
        if self.proposal is not None and self.proposal.case_digest != self.case_digest:
            raise ValueError("Assessment proposal must match the observed case.")
        if self.reasons != tuple(reason for reason in UncertaintyReason if reason in self.reasons):
            raise ValueError("Uncertainty reasons must be unique and canonically ordered.")
        supported = self.proposal is not None and self.proposal.category != "insufficient_evidence"
        if self.sufficiency in (EvidenceSufficiency.LIMITED, EvidenceSufficiency.SUFFICIENT_FOR_HYPOTHESIS):
            if not supported or self.case_digest is None or set(self.reasons) & _INSUFFICIENT_REASONS:
                raise ValueError("Hypothesis requires bound proposal and sufficient underlying evidence.")
            if UncertaintyReason.CORROBORATION_PROVENANCE_UNQUALIFIED not in self.reasons:
                raise ValueError("Current corroboration provenance limitation must be recorded.")
            limited = bool(set(self.reasons) & _LIMITING_REASONS)
            if limited != (self.sufficiency is EvidenceSufficiency.LIMITED):
                raise ValueError("Sufficiency must reflect recorded uncertainty.")
        elif supported:
            raise ValueError("Unsupported assessment cannot contain a cause proposal.")
        if self.sufficiency is EvidenceSufficiency.INSUFFICIENT and not (reasons & _INSUFFICIENT_REASONS):
            raise ValueError("Insufficient evidence must record an explicit gap.")
        if self.sufficiency is EvidenceSufficiency.NOT_APPLICABLE:
            if (
                self.subject is not None or self.proposal is not None
                or self.report_status is not EvidenceStatus.COMPLETE
                or self.report_outcome is not ReportOutcome.PASSED
                or self.native_exit_code != 0 or self.process_status is not ProcessStatus.COMPLETED
                or reasons - {UncertaintyReason.RECONCILIATION_REQUIRED}
            ):
                raise ValueError("Not applicable requires a complete passing run without selected triage.")
        return self


def assess_triage_evidence(
    result: PytestExecutionResult,
    subject: TriageSubject | None = None,
    corroboration: tuple[CorroboratingFact, ...] = (),
    proposal: FailureClassificationProposal | None = None,
) -> TriageAssessment:
    """Assess the actual available case; never call a model, execute, or close a finding.

    The caller owns evidence provenance and disclosure approval. A missing
    observation is not silently converted into a passing or classified test.
    """
    if type(result) is not PytestExecutionResult:
        raise TriageBindingError("Assessment requires an application-owned execution result.")
    if subject is not None and (
        type(subject) is not TriageSubject or subject.run_id != result.run_id
    ):
        raise TriageBindingError("Assessment subject does not match the execution run.")
    if (
        type(corroboration) is not tuple or len(corroboration) > MAX_CORROBORATING_FACTS
        or any(type(fact) is not CorroboratingFact or fact.subject != subject for fact in corroboration)
        or len({fact.fact_id for fact in corroboration}) != len(corroboration)
    ):
        raise TriageBindingError("Assessment corroboration requires bounded application-owned facts.")
    evidence = result.report_evidence
    snapshot = evidence.diagnostics
    reasons: set[UncertaintyReason] = set()
    if result.run_id is None:
        reasons.add(UncertaintyReason.RUN_ID_UNAVAILABLE)
    if result.status is not ProcessStatus.COMPLETED:
        reasons.add(UncertaintyReason.PROCESS_NOT_COMPLETED)
    if evidence.status in _STATUS_REASONS:
        reasons.add(_STATUS_REASONS[evidence.status])
    if evidence.available:
        if not evidence.coverage_verified:
            reasons.add(UncertaintyReason.COVERAGE_UNVERIFIED)
        if evidence.session_status is not SessionStatus.FINISHED:
            reasons.add(UncertaintyReason.SESSION_NOT_FINISHED)
        if evidence.issues:
            reasons.add(UncertaintyReason.RUN_ISSUES_PRESENT)
        if evidence.outcome is ReportOutcome.NO_TESTS:
            reasons.add(UncertaintyReason.NO_TESTS)
    if snapshot is None:
        reasons.add(UncertaintyReason.DIAGNOSTICS_UNAVAILABLE)
    elif snapshot.omitted_execution_count:
        reasons.add(UncertaintyReason.OBSERVATIONS_OMITTED)
    if result.reconciliation_required:
        reasons.add(UncertaintyReason.RECONCILIATION_REQUIRED)

    case = None
    not_applicable = (
        subject is None and snapshot is not None and evidence.status is EvidenceStatus.COMPLETE
        and evidence.outcome is ReportOutcome.PASSED
    )
    if subject is None and not not_applicable:
        reasons.add(UncertaintyReason.SUBJECT_REQUIRED)
    elif subject is not None and snapshot is not None:
        observed = (
            any(item.test_id == subject.test_id for item in snapshot.executions)
            if subject.test_id is not None else subject.issue in evidence.issues
        )
        if observed:
            case = prepare_triage_case(result, subject, corroboration)
        else:
            # Absence cannot distinguish an omitted observation from a
            # nonexistent execution; do not establish a false case identity.
            reasons.add(UncertaintyReason.SUBJECT_NOT_OBSERVED)

    if case is None and (corroboration or proposal is not None):
        raise TriageBindingError("Unobserved assessment subject cannot bind a proposal or corroboration.")
    if case is not None:
        execution = case.execution
        if execution is not None:
            if execution.missing_phases:
                reasons.add(UncertaintyReason.MISSING_PHASES)
            if any(phase.truncated for phase in execution.failed_phases):
                reasons.add(UncertaintyReason.TRUNCATED_FAILURE_SUMMARY)
            if execution.outcome is ReportOutcome.UNKNOWN:
                reasons.add(UncertaintyReason.UNKNOWN_EXECUTION_OUTCOME)
        if not case.corroboration:
            reasons.add(UncertaintyReason.NO_CORROBORATION)
        else:
            reasons.add(UncertaintyReason.CORROBORATION_PROVENANCE_UNQUALIFIED)
            if len({fact.kind for fact in case.corroboration}) > 1:
                reasons.add(UncertaintyReason.MULTIPLE_PLAUSIBLE_CAUSES)
        if proposal is None:
            reasons.add(UncertaintyReason.CLASSIFICATION_NOT_PROPOSED)
        else:
            proposal = bind_failure_classification(proposal, case)
            if proposal.category == "insufficient_evidence":
                reasons.add(UncertaintyReason.CLASSIFICATION_INSUFFICIENT)

    if not_applicable:
        sufficiency = EvidenceSufficiency.NOT_APPLICABLE
    elif proposal is None or proposal.category == "insufficient_evidence":
        sufficiency = EvidenceSufficiency.INSUFFICIENT
    elif reasons & _LIMITING_REASONS:
        sufficiency = EvidenceSufficiency.LIMITED
    else:
        sufficiency = EvidenceSufficiency.SUFFICIENT_FOR_HYPOTHESIS

    return TriageAssessment(
        run_id=result.run_id, process_status=result.status, native_exit_code=result.native_exit_code,
        report_status=evidence.status, report_outcome=evidence.outcome,
        run_issues=evidence.issues, reconciliation_required=result.reconciliation_required,
        subject=subject, case_digest=case.digest if case is not None else None,
        proposal=proposal, sufficiency=sufficiency,
        reasons=tuple(reason for reason in UncertaintyReason if reason in reasons),
    )
