"""Validated, allowlisted diagnostic events."""

from dataclasses import dataclass
from enum import Enum
import logging


MAX_DURATION_MS = 86_400_000


class EventType(str, Enum):
    OPERATION_COMPLETED = "operation_completed"


class Operation(str, Enum):
    API_READ = "api_read"
    API_WRITE = "api_write"


class Phase(str, Enum):
    SETUP = "setup"
    CALL = "call"
    TEARDOWN = "teardown"


class Outcome(str, Enum):
    PASSED = "passed"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class DiagnosticEvent:
    event: EventType
    operation: Operation
    phase: Phase
    outcome: Outcome
    duration_ms: int

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        fields = (
            (self.event, EventType),
            (self.operation, Operation),
            (self.phase, Phase),
            (self.outcome, Outcome),
        )

        for value, expected in fields:
            if type(value) is not expected:
                raise TypeError("Invalid diagnostic enum field")

        if type(self.duration_ms) is not int:
            raise TypeError("Duration must be an integer")

        if self.duration_ms < 0:
            raise ValueError("Duration must not be negative")

        if self.duration_ms > MAX_DURATION_MS:
            raise ValueError("Duration exceeds diagnostic limit")

    @property
    def level(self) -> int:
        self._validate()

        if self.outcome is Outcome.FAILED:
            return logging.WARNING

        return logging.INFO

    def to_dict(self) -> dict[str, str | int]:
        self._validate()

        return {
            "event": self.event.value,
            "severity": (
                "WARNING" if self.outcome is Outcome.FAILED
                else "INFO"
            ),
            "operation": self.operation.value,
            "phase": self.phase.value,
            "outcome": self.outcome.value,
            "duration_ms": self.duration_ms,
        }
