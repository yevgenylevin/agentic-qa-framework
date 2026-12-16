"""Validated phase outcomes for framework diagnostics."""

import logging
from dataclasses import dataclass
from enum import Enum

from exercises.diagnostics.context import DiagnosticContext
from exercises.diagnostics.events import MAX_DURATION_MS, Phase
from exercises.diagnostics.failures import FailureSummary


class PhaseOutcome(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass(frozen=True, slots=True)
class PhaseEvent:
    phase: Phase
    outcome: PhaseOutcome
    duration_ms: int
    failure: FailureSummary | None = None
    context: DiagnosticContext | None = None

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        if type(self.phase) is not Phase:
            raise TypeError("Invalid diagnostic phase")

        if type(self.outcome) is not PhaseOutcome:
            raise TypeError("Invalid phase outcome")

        if type(self.duration_ms) is not int:
            raise TypeError("Duration must be an integer")

        if not 0 <= self.duration_ms <= MAX_DURATION_MS:
            raise ValueError("Duration outside diagnostic limits")

        if self.context is not None:
            if type(self.context) is not DiagnosticContext:
                raise TypeError("Invalid diagnostic context")
            self.context._validate()

        if self.failure is not None:
            if type(self.failure) is not FailureSummary:
                raise TypeError("Invalid failure summary")

            self.failure.__post_init__()

        if self.outcome is PhaseOutcome.FAILED:
            if self.failure is None:
                raise ValueError("Failed phase requires a failure summary")
        elif self.failure is not None:
            raise ValueError("Nonfailed phase cannot include a failure summary")

    @property
    def level(self) -> int:
        self._validate()

        return (
            logging.WARNING
            if self.outcome is PhaseOutcome.FAILED
            else logging.INFO
        )

    def to_dict(self) -> dict:
        self._validate()

        return {
            **({"context": self.context.to_dict()}
               if self.context is not None else {}),
            "event": "phase_completed",
            "severity": (
                "WARNING" if self.outcome is PhaseOutcome.FAILED
                else "INFO"
            ),
            "phase": self.phase.value,
            "outcome": self.outcome.value,
            "duration_ms": self.duration_ms,
            "failure": (
                self.failure.to_dict()
                if self.failure is not None
                else None
            ),
        }
