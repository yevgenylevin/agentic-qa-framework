"""Failure-oriented projection of an existing validated safe run report."""

from dataclasses import dataclass

from exercises.diagnostics.phase_events import PhaseOutcome
from exercises.diagnostics.reporting import ExecutionEvidence, ReportOutcome, SafeRunReport


def _execution_projection(execution: ExecutionEvidence) -> dict:
    failed_phases = []
    for event in execution.phases:
        if event.outcome is PhaseOutcome.FAILED:
            failed_phases.append({
                "phase": event.phase.value,
                "duration_ms": event.duration_ms,
                "categories": [category.value for category in event.failure.categories],
                "truncated": event.failure.truncated,
            })
    return {
        "worker_id": execution.context.worker_id.hex,
        "test_id": execution.context.test_id.hex,
        "outcome": execution.outcome.value,
        "complete": execution.complete,
        "missing_phases": [phase.value for phase in execution.missing_phases],
        "failed_phases": failed_phases,
    }


@dataclass(frozen=True, slots=True)
class FailureEvidence:
    report: SafeRunReport

    def __post_init__(self) -> None:
        if type(self.report) is not SafeRunReport:
            raise TypeError("Failure evidence requires a validated safe report")

    def to_dict(self) -> dict:
        report = self.report
        return {
            "schema_version": 1,
            "run_id": report.run_id.hex,
            "session_status": report.session_status.value,
            "coverage_verified": report.coverage_verified,
            "complete": report.complete,
            "outcome": report.outcome.value,
            "issues": [issue.value for issue in report.issues],
            "executions": [
                _execution_projection(execution)
                for execution in report.executions
                if execution.outcome is ReportOutcome.FAILED or not execution.complete
            ],
        }
