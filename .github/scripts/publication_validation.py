"""CI comparison of the current publication against trusted controller evidence."""

from pathlib import Path

from exercises.diagnostics.failure_evidence import FailureEvidence
from exercises.diagnostics.publication_validation import (
    APPROVED_FILES,
    PublicationValidationError,
    ValidatedPublication,
    read_publication,
)
from exercises.diagnostics.pytest_reporting import ReportPublication
from exercises.diagnostics.report_storage import _json_bytes
from exercises.diagnostics.reporting import SafeRunReport


def validate_publication(
    checkout: Path, report: SafeRunReport, publication: ReportPublication
) -> ValidatedPublication:
    """Require exact agreement with the independently observed controller report."""
    if type(report) is not SafeRunReport or publication is not ReportPublication.PUBLISHED:
        raise PublicationValidationError("Current publication unavailable")

    expected_report = _json_bytes(report.to_dict())
    expected_evidence = _json_bytes(FailureEvidence(report).to_dict())
    snapshot = read_publication(
        checkout, report.run_id,
        report_limit=len(expected_report), evidence_limit=len(expected_evidence),
    )
    if snapshot.report != expected_report or snapshot.failure_evidence != expected_evidence:
        raise PublicationValidationError("Publication content mismatch")
    return snapshot
