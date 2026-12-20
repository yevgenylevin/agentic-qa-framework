"""In-memory safe reports built from validated diagnostic phase evidence."""

from dataclasses import dataclass
from enum import Enum
from uuid import UUID

from exercises.diagnostics.context import DiagnosticContext, restore_identity, validate_identity
from exercises.diagnostics.events import Phase
from exercises.diagnostics.failures import MAX_FAILURE_MEMBERS, ErrorCategory, FailureSummary
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome


SCHEMA_VERSION = 1
PHASE_FIELDS = {"context", "event", "severity", "phase", "outcome", "duration_ms", "failure"}
CONTEXT_FIELDS = {"run_id", "worker_id", "test_id"}
FAILURE_FIELDS = {"categories", "truncated", "has_notes"}
EXECUTION_FIELDS = {"context", "phases", "missing_phases", "complete", "outcome"}
REPORT_FIELDS = {
    "schema_version", "run_id", "session_status", "coverage_verified", "complete",
    "outcome", "issues", "executions",
}


class ReportOutcome(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    UNKNOWN = "unknown"
    NO_TESTS = "no_tests"


class SessionStatus(str, Enum):
    UNKNOWN = "unknown"
    FINISHED = "finished"
    INTERRUPTED = "interrupted"


class ReportIssue(str, Enum):
    COLLECTION_FAILED = "collection_failed"
    SESSION_ERROR = "session_error"
    WORKER_LOST = "worker_lost"
    MISSING_PROJECTION = "missing_projection"
    INVALID_PROJECTION = "invalid_projection"
    CONFLICTING_PROJECTION = "conflicting_projection"
    COLLECTOR_ERROR = "collector_error"
    TEST_FAILURE_WITHOUT_EVIDENCE = "test_failure_without_evidence"


def _require_fields(value: object, fields: set[str]) -> None:
    if type(value) is not dict or any(type(key) is not str for key in value) or value.keys() != fields:
        raise ValueError("Unexpected diagnostic projection fields")


def _context_from_projection(context: object) -> DiagnosticContext:
    _require_fields(context, CONTEXT_FIELDS)
    return DiagnosticContext(
        run_id=restore_identity(context["run_id"]),
        worker_id=restore_identity(context["worker_id"]),
        test_id=restore_identity(context["test_id"]),
    )


def phase_from_projection(payload: object) -> PhaseEvent:
    """Restore a contextual phase event from its exact safe projection."""
    try:
        _require_fields(payload, PHASE_FIELDS)
        identity = _context_from_projection(payload["context"])
        failure = None
        raw_failure = payload["failure"]
        if raw_failure is not None:
            _require_fields(raw_failure, FAILURE_FIELDS)
            categories = raw_failure["categories"]
            if (
                type(categories) is not list
                or not 1 <= len(categories) <= MAX_FAILURE_MEMBERS
                or any(type(category) is not str for category in categories)
            ):
                raise ValueError("Invalid diagnostic categories")
            failure = FailureSummary(
                tuple(ErrorCategory(category) for category in categories),
                raw_failure["truncated"],
                raw_failure["has_notes"],
            )
        if any(type(payload[field]) is not str for field in ("event", "severity", "phase", "outcome")):
            raise ValueError("Invalid diagnostic projection value")
        event = PhaseEvent(
            phase=Phase(payload["phase"]),
            outcome=PhaseOutcome(payload["outcome"]),
            duration_ms=payload["duration_ms"],
            failure=failure,
            context=identity,
        )
        if event.to_dict() != payload:
            raise ValueError("Inconsistent diagnostic projection")
        return event
    except (TypeError, ValueError):
        # Enum validation can echo rejected inputs. Drop the native error chain.
        pass
    raise ValueError("Invalid diagnostic phase projection")


@dataclass(frozen=True, slots=True)
class ExecutionEvidence:
    context: DiagnosticContext
    phases: tuple[PhaseEvent, ...] = ()

    def __post_init__(self) -> None:
        if type(self.context) is not DiagnosticContext or type(self.phases) is not tuple:
            raise TypeError("Expected diagnostic context and a phase tuple")
        by_phase: dict[Phase, PhaseEvent] = {}
        for event in self.phases:
            if type(event) is not PhaseEvent or event.context != self.context:
                raise ValueError("Invalid phase evidence or execution context mismatch")
            existing = by_phase.setdefault(event.phase, event)
            if existing != event:
                raise ValueError("Conflicting phase evidence")

        setup = by_phase.get(Phase.SETUP)
        if setup is not None and setup.outcome is not PhaseOutcome.PASSED and Phase.CALL in by_phase:
            raise ValueError("Call evidence conflicts with setup")
        object.__setattr__(self, "phases", tuple(by_phase[phase] for phase in Phase if phase in by_phase))

    @classmethod
    def from_projections(cls, context: DiagnosticContext, projections: tuple[dict, ...]) -> "ExecutionEvidence":
        if type(projections) is not tuple:
            raise TypeError("Expected a diagnostic projection tuple")
        return cls(context, tuple(phase_from_projection(payload) for payload in projections))

    @property
    def missing_phases(self) -> tuple[Phase, ...]:
        outcomes = {event.phase: event.outcome for event in self.phases}
        required = (Phase.SETUP, Phase.TEARDOWN)
        if outcomes.get(Phase.SETUP) is PhaseOutcome.PASSED:
            required = (Phase.SETUP, Phase.CALL, Phase.TEARDOWN)
        return tuple(phase for phase in required if phase not in outcomes)

    @property
    def complete(self) -> bool:
        return not self.missing_phases

    @property
    def outcome(self) -> ReportOutcome:
        outcomes = {event.outcome for event in self.phases}
        if PhaseOutcome.FAILED in outcomes:
            return ReportOutcome.FAILED
        if not self.complete:
            return ReportOutcome.UNKNOWN
        if PhaseOutcome.SKIPPED in outcomes:
            return ReportOutcome.SKIPPED
        return ReportOutcome.PASSED

    def to_dict(self) -> dict:
        return {
            "context": self.context.to_dict(),
            "phases": [event.to_dict() for event in self.phases],
            "missing_phases": [phase.value for phase in self.missing_phases],
            "complete": self.complete,
            "outcome": self.outcome.value,
        }


@dataclass(frozen=True, slots=True)
class SafeRunReport:
    run_id: UUID
    executions: tuple[ExecutionEvidence, ...] = ()
    session_status: SessionStatus = SessionStatus.UNKNOWN
    coverage_verified: bool = False
    issues: tuple[ReportIssue, ...] = ()

    def __post_init__(self) -> None:
        validate_identity(self.run_id)
        if type(self.session_status) is not SessionStatus or type(self.coverage_verified) is not bool:
            raise TypeError("Invalid session status or coverage flag")
        if type(self.issues) is not tuple or any(type(issue) is not ReportIssue for issue in self.issues):
            raise TypeError("Expected a tuple of report issue codes")
        if type(self.executions) is not tuple or any(type(item) is not ExecutionEvidence for item in self.executions):
            raise TypeError("Expected a tuple of execution evidence")

        execution_ids = set()
        worker_ids = set()
        for execution in self.executions:
            context = execution.context
            if context.run_id != self.run_id:
                raise ValueError("Execution evidence has a different run identity")
            if context.test_id in execution_ids:
                raise ValueError("Duplicate execution identity")
            execution_ids.add(context.test_id)
            worker_ids.add(context.worker_id)
        if execution_ids & worker_ids:
            raise ValueError("Execution and worker identities must be distinct")

        object.__setattr__(self, "issues", tuple(sorted(set(self.issues), key=lambda issue: issue.value)))
        object.__setattr__(
            self, "executions", tuple(sorted(self.executions, key=lambda item: (item.context.worker_id, item.context.test_id)))
        )

    @property
    def complete(self) -> bool:
        return (
            self.session_status is SessionStatus.FINISHED
            and self.coverage_verified
            and not self.issues
            and all(execution.complete for execution in self.executions)
        )

    @property
    def outcome(self) -> ReportOutcome:
        if (
            ReportIssue.COLLECTION_FAILED in self.issues
            or ReportIssue.SESSION_ERROR in self.issues
            or ReportIssue.TEST_FAILURE_WITHOUT_EVIDENCE in self.issues
            or any(execution.outcome is ReportOutcome.FAILED for execution in self.executions)
        ):
            return ReportOutcome.FAILED
        if not self.complete:
            return ReportOutcome.UNKNOWN
        return ReportOutcome.PASSED if self.executions else ReportOutcome.NO_TESTS

    def to_dict(self) -> dict:
        return {
            "schema_version": SCHEMA_VERSION,
            "run_id": self.run_id.hex,
            "session_status": self.session_status.value,
            "coverage_verified": self.coverage_verified,
            "complete": self.complete,
            "outcome": self.outcome.value,
            "issues": [issue.value for issue in self.issues],
            "executions": [execution.to_dict() for execution in self.executions],
        }


def _execution_from_projection(payload: object) -> ExecutionEvidence:
    _require_fields(payload, EXECUTION_FIELDS)
    if type(payload["phases"]) is not list or type(payload["complete"]) is not bool:
        raise ValueError("Invalid execution projection")
    return ExecutionEvidence.from_projections(
        _context_from_projection(payload["context"]), tuple(payload["phases"])
    )


def safe_report_from_projection(payload: object) -> SafeRunReport:
    """Reconstruct the exact safe projection and recompute its derived fields."""
    try:
        _require_fields(payload, REPORT_FIELDS)
        if (
            type(payload["schema_version"]) is not int or payload["schema_version"] != SCHEMA_VERSION
            or type(payload["complete"]) is not bool or type(payload["executions"]) is not list
            or type(payload["issues"]) is not list
        ):
            raise ValueError("Invalid report projection")
        report = SafeRunReport(
            run_id=restore_identity(payload["run_id"]),
            executions=tuple(_execution_from_projection(item) for item in payload["executions"]),
            session_status=SessionStatus(payload["session_status"]),
            coverage_verified=payload["coverage_verified"],
            issues=tuple(ReportIssue(issue) for issue in payload["issues"]),
        )
        if report.to_dict() == payload:
            return report
    except (TypeError, ValueError):
        pass
    raise ValueError("Invalid safe report projection")
