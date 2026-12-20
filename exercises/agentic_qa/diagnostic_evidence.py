"""Bounded, safe observations from a validated run report, not root causes."""

from typing import Annotated, Self

from pydantic import Field, UUID4, model_validator

from exercises.diagnostics.events import MAX_DURATION_MS, Phase
from exercises.diagnostics.failures import MAX_FAILURE_MEMBERS, ErrorCategory
from exercises.diagnostics.phase_events import PhaseOutcome
from exercises.diagnostics.reporting import ExecutionEvidence, ReportOutcome, SafeRunReport

from .contracts import _Contract


MAX_DIAGNOSTIC_EXECUTIONS = 256


class FailedPhaseObservation(_Contract):
    phase: Phase
    duration_ms: Annotated[int, Field(ge=0, le=MAX_DURATION_MS)]
    categories: Annotated[
        tuple[ErrorCategory, ...], Field(min_length=1, max_length=MAX_FAILURE_MEMBERS)
    ]
    truncated: bool


class DiagnosticExecution(_Contract):
    worker_id: UUID4
    test_id: UUID4
    outcome: ReportOutcome
    missing_phases: Annotated[tuple[Phase, ...], Field(max_length=3)]
    failed_phases: Annotated[tuple[FailedPhaseObservation, ...], Field(max_length=3)]

    @model_validator(mode="after")
    def _validate_observations(self) -> Self:
        failed = tuple(item.phase for item in self.failed_phases)
        missing = self.missing_phases
        if self.worker_id == self.test_id:
            raise ValueError("Diagnostic execution and worker identities must differ.")
        for phases in (failed, missing):
            if phases != tuple(phase for phase in Phase if phase in phases):
                raise ValueError("Diagnostic phases must be unique and ordered.")
        if set(failed) & set(missing):
            raise ValueError("Observed failed phases cannot be missing.")
        if Phase.SETUP in failed and (Phase.CALL in failed or Phase.CALL in missing):
            raise ValueError("Failed setup cannot require call evidence.")
        if self.outcome is ReportOutcome.FAILED and failed:
            return self
        if self.outcome is ReportOutcome.UNKNOWN and missing and not failed:
            return self
        raise ValueError("Diagnostic execution must retain a failure or unresolved outcome.")

    @property
    def complete(self) -> bool:
        return not self.missing_phases


def _observation_key(item: DiagnosticExecution):
    return (item.outcome is not ReportOutcome.FAILED, item.worker_id, item.test_id)


class DiagnosticSnapshot(_Contract):
    """Application-owned safe subset; omission is explicit, not a passing verdict."""

    run_id: UUID4
    executions: Annotated[tuple[DiagnosticExecution, ...], Field(max_length=MAX_DIAGNOSTIC_EXECUTIONS)]
    omitted_execution_count: Annotated[int, Field(ge=0)] = 0

    @model_validator(mode="after")
    def _validate_snapshot(self) -> Self:
        test_ids = {item.test_id for item in self.executions}
        worker_ids = {item.worker_id for item in self.executions}
        if (
            len(test_ids) != len(self.executions)
            or test_ids & worker_ids
            or self.run_id in test_ids | worker_ids
        ):
            raise ValueError("Diagnostic execution identities conflict.")
        if self.executions != tuple(sorted(self.executions, key=_observation_key)):
            raise ValueError("Diagnostic observations must use canonical order.")
        if self.omitted_execution_count and len(self.executions) != MAX_DIAGNOSTIC_EXECUTIONS:
            raise ValueError("Diagnostic omissions require a full bounded projection.")
        return self


def _project_execution(execution: ExecutionEvidence) -> DiagnosticExecution:
    return DiagnosticExecution(
        worker_id=execution.context.worker_id,
        test_id=execution.context.test_id,
        outcome=execution.outcome,
        missing_phases=execution.missing_phases,
        failed_phases=tuple(
            FailedPhaseObservation(
                phase=event.phase,
                duration_ms=event.duration_ms,
                categories=event.failure.categories,
                truncated=event.failure.truncated,
            )
            for event in execution.phases
            if event.outcome is PhaseOutcome.FAILED
        ),
    )


def project_diagnostic_evidence(report: SafeRunReport) -> DiagnosticSnapshot:
    """Project only validated observations, prioritizing known failures.

    The caller owns authorization and report provenance. This projection
    does not read files, invoke a model, classify a root cause or grant access.
    """
    if type(report) is not SafeRunReport:
        raise TypeError("Diagnostic projection requires a validated safe report.")
    selected = []
    relevant_count = 0
    # SafeRunReport already orders executions by worker and execution identity.
    # Prefer known failures over incomplete executions without observed failures.
    for outcome in (ReportOutcome.FAILED, ReportOutcome.UNKNOWN):
        for execution in report.executions:
            if execution.outcome is outcome:
                relevant_count += 1
                if len(selected) < MAX_DIAGNOSTIC_EXECUTIONS:
                    selected.append(_project_execution(execution))
    return DiagnosticSnapshot(
        run_id=report.run_id,
        executions=tuple(selected),
        omitted_execution_count=relevant_count - len(selected),
    )
