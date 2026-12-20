"""Validate and summarize publication evidence independently of process outcomes."""

from enum import StrEnum
from pathlib import Path
from typing import Annotated, Self
from uuid import UUID

from pydantic import Field, model_validator

from exercises.diagnostics.failure_evidence import FailureEvidence
from exercises.diagnostics.publication_validation import (
    PublicationUnavailable,
    PublicationValidationError,
    read_publication,
)
from exercises.diagnostics.report_storage import _json_bytes
from exercises.diagnostics.reporting import ReportIssue, ReportOutcome, SessionStatus, safe_report_from_projection
from exercises.structured_data.json_strict_parsing import parse_json_strict

from .contracts import _Contract
from .diagnostic_evidence import DiagnosticSnapshot, project_diagnostic_evidence


class EvidenceStatus(StrEnum):
    UNAVAILABLE = "unavailable"
    INVALID = "invalid"
    INCOMPLETE = "incomplete"
    INCONSISTENT = "inconsistent"
    COMPLETE = "complete"


_OUTCOMES_BY_EXIT_CODE = {
    0: ReportOutcome.PASSED,
    1: ReportOutcome.FAILED,
    5: ReportOutcome.NO_TESTS,
}


def native_exit_matches_report(native_exit_code: int, outcome: ReportOutcome | None) -> bool:
    return outcome is not None and _OUTCOMES_BY_EXIT_CODE.get(native_exit_code) is outcome


class ReportEvidence(_Contract):
    status: EvidenceStatus
    outcome: ReportOutcome | None = None
    session_status: SessionStatus | None = None
    coverage_verified: bool = False
    execution_count: Annotated[int, Field(ge=0)] = 0
    issues: tuple[ReportIssue, ...] = ()
    diagnostics: DiagnosticSnapshot | None = None

    @property
    def available(self) -> bool:
        return self.status not in (EvidenceStatus.UNAVAILABLE, EvidenceStatus.INVALID)

    @model_validator(mode="after")
    def _validate_report_facts(self) -> Self:
        if not self.available:
            if (
                self.outcome is not None or self.session_status is not None
                or self.coverage_verified or self.execution_count or self.issues
                or self.diagnostics is not None
            ):
                raise ValueError("Unavailable or invalid evidence cannot contain report facts.")
            return self

        if self.outcome is None or self.session_status is None:
            raise ValueError("Available evidence requires a report outcome and session status.")
        if self.diagnostics is not None:
            self._validate_diagnostics()
        if self.status is EvidenceStatus.INCOMPLETE:
            if self.outcome not in (ReportOutcome.UNKNOWN, ReportOutcome.FAILED):
                raise ValueError("Incomplete evidence requires an unknown or failed outcome.")
            return self

        if (
            self.session_status is not SessionStatus.FINISHED or not self.coverage_verified
            or self.issues or self.outcome not in _OUTCOMES_BY_EXIT_CODE.values()
        ):
            raise ValueError("Complete report facts require a finished, covered session without issues.")
        if (self.execution_count == 0) != (self.outcome is ReportOutcome.NO_TESTS):
            raise ValueError("Execution count does not match the complete report outcome.")
        return self

    def _validate_diagnostics(self) -> None:
        snapshot = self.diagnostics
        observed = snapshot.executions
        relevant_count = len(observed) + snapshot.omitted_execution_count
        if relevant_count > self.execution_count:
            raise ValueError("Diagnostic observations exceed report execution count.")
        if any(item.outcome is ReportOutcome.FAILED for item in observed):
            if self.outcome is not ReportOutcome.FAILED:
                raise ValueError("Diagnostic failures disagree with report outcome.")
        if self.status in (EvidenceStatus.COMPLETE, EvidenceStatus.INCONSISTENT):
            if any(not item.complete for item in observed):
                raise ValueError("Complete report cannot contain missing execution phases.")
            if (self.outcome is ReportOutcome.FAILED) != bool(relevant_count):
                raise ValueError("Complete report outcome disagrees with diagnostic observations.")


def assess_publication(checkout: Path, run_id: UUID, native_exit_code: int) -> ReportEvidence:
    """Return approved report facts for one completed invocation."""
    try:
        publication = read_publication(checkout, run_id)
        report = safe_report_from_projection(parse_json_strict(publication.report.decode("utf-8")))
        evidence = parse_json_strict(publication.failure_evidence.decode("utf-8"))
        if (
            report.run_id != run_id
            or _json_bytes(evidence) != _json_bytes(FailureEvidence(report).to_dict())
        ):
            return ReportEvidence(status=EvidenceStatus.INVALID)
        diagnostics = project_diagnostic_evidence(report)
    except PublicationUnavailable:
        return ReportEvidence(status=EvidenceStatus.UNAVAILABLE)
    except (PublicationValidationError, TypeError, ValueError, RecursionError):
        return ReportEvidence(status=EvidenceStatus.INVALID)

    if not report.complete:
        status = EvidenceStatus.INCOMPLETE
    elif native_exit_matches_report(native_exit_code, report.outcome):
        status = EvidenceStatus.COMPLETE
    else:
        status = EvidenceStatus.INCONSISTENT

    return ReportEvidence(
        status=status,
        outcome=report.outcome,
        session_status=report.session_status,
        coverage_verified=report.coverage_verified,
        execution_count=len(report.executions),
        issues=report.issues,
        diagnostics=diagnostics,
    )
