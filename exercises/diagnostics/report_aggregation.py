"""Aggregate safe evidence indexed by independently observed execution slots."""

from dataclasses import dataclass, field
from uuid import UUID

from exercises.diagnostics.context import DiagnosticContext
from exercises.diagnostics.events import Phase
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome
from exercises.diagnostics.reporting import (
    ExecutionEvidence,
    ReportIssue,
    SafeRunReport,
    SessionStatus,
    phase_from_projection,
)


@dataclass(slots=True)
class _ExecutionSlot:
    workers: set[UUID] = field(default_factory=set)
    context: DiagnosticContext | None = None
    native: dict[Phase, PhaseOutcome] = field(default_factory=dict)
    phases: dict[Phase, PhaseEvent] = field(default_factory=dict)
    disputed: set[Phase] = field(default_factory=set)
    identity_conflict: bool = False
    native_conflict: bool = False

    @property
    def native_complete(self) -> bool:
        setup = self.native.get(Phase.SETUP)
        return (
            len(self.workers) == 1
            and not self.native_conflict
            and setup is not None
            and Phase.TEARDOWN in self.native
            and (Phase.CALL in self.native) == (setup is PhaseOutcome.PASSED)
        )


class ReportCollector:
    def __init__(self, run_id: UUID):
        SafeRunReport(run_id)  # Validate the controller-generated identity.
        self.run_id = run_id
        self.issues: set[ReportIssue] = set()
        self._native_failed_phases: set[tuple[int, Phase]] = set()
        self._unattributed_native_failure = False
        self._slots: dict[int, _ExecutionSlot] = {}
        self._identity_slots: dict[UUID, set[int]] = {}

    @property
    def native_failure(self) -> bool:
        return self._unattributed_native_failure or bool(self._native_failed_phases)

    def record_unattributed_native_failure(self) -> None:
        self._unattributed_native_failure = True

    def observe(self, index: int, worker_id: UUID, phase: Phase, outcome: PhaseOutcome, projection: object) -> None:
        if outcome is PhaseOutcome.FAILED:
            self._native_failed_phases.add((index, phase))
        slot = self._slots.setdefault(index, _ExecutionSlot())
        slot.workers.add(worker_id)
        if len(slot.workers) > 1:
            slot.identity_conflict = True
            self.issues.add(ReportIssue.CONFLICTING_PROJECTION)

        if slot.native.setdefault(phase, outcome) is not outcome:
            slot.native_conflict = True
            self._dispute(slot, phase)
        if projection is None:
            self.issues.add(ReportIssue.MISSING_PROJECTION)
            return

        try:
            event = phase_from_projection(projection)
        except ValueError:
            self.issues.add(ReportIssue.INVALID_PROJECTION)
            return
        context = event.context
        if (
            context is None or context.run_id != self.run_id or context.worker_id != worker_id
            or event.phase is not phase or event.outcome is not outcome
        ):
            self.issues.add(ReportIssue.INVALID_PROJECTION)
            return

        self._identity_slots.setdefault(context.test_id, set()).add(index)
        if slot.context is None:
            slot.context = context
        elif slot.context != context:
            slot.identity_conflict = True
            self.issues.add(ReportIssue.CONFLICTING_PROJECTION)
        if phase not in slot.disputed and slot.phases.setdefault(phase, event) != event:
            self._dispute(slot, phase)

    def _dispute(self, slot: _ExecutionSlot, phase: Phase) -> None:
        slot.phases.pop(phase, None)
        slot.disputed.add(phase)
        self.issues.add(ReportIssue.CONFLICTING_PROJECTION)

    def native_coverage(self, expected: set[int]) -> bool:
        return self._slots.keys() == expected and all(slot.native_complete for slot in self._slots.values())

    def finish(self, status: SessionStatus, coverage_verified: bool) -> SafeRunReport:
        issues = self.issues.copy()
        worker_ids = {worker for slot in self._slots.values() for worker in slot.workers}
        executions = []
        unrepresented_failures = self._native_failed_phases.copy()
        for index, slot in self._slots.items():
            context = slot.context
            if context is None or slot.identity_conflict:
                continue
            if len(self._identity_slots[context.test_id]) != 1 or context.test_id in worker_ids:
                issues.add(ReportIssue.CONFLICTING_PROJECTION)
                continue
            phases = slot.phases.copy()
            setup = phases.get(Phase.SETUP)
            if setup is not None and setup.outcome is not PhaseOutcome.PASSED and Phase.CALL in phases:
                issues.add(ReportIssue.CONFLICTING_PROJECTION)
                del phases[Phase.SETUP], phases[Phase.CALL]
            executions.append(ExecutionEvidence(context, tuple(phases.values())))
            for phase, event in phases.items():
                if event.outcome is PhaseOutcome.FAILED:
                    unrepresented_failures.discard((index, phase))

        if self._unattributed_native_failure or unrepresented_failures:
            issues.add(ReportIssue.TEST_FAILURE_WITHOUT_EVIDENCE)
        return SafeRunReport(self.run_id, tuple(executions), status, coverage_verified, tuple(issues))
