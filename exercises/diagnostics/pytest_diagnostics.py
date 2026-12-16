"""Opt-in safe pytest phase diagnostics."""

import math

import pytest

from exercises.diagnostics.event_logger import emit_event
from exercises.diagnostics.events import MAX_DURATION_MS, Phase
from exercises.diagnostics.failures import (
    ErrorCategory,
    FailureSummary,
    summarize_failure,
)
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("qa diagnostics")

    group.addoption(
        "--qa-diagnostics",
        action="store_true",
        default=False,
        help="Enable restricted QA phase diagnostic events.",
    )


def _duration_ms(duration: float) -> int:
    if type(duration) not in (float, int):
        raise TypeError("Invalid report duration")

    if not math.isfinite(duration) or duration < 0:
        raise ValueError("Invalid report duration")

    if duration > MAX_DURATION_MS / 1000:
        raise ValueError("Report duration exceeds diagnostic limit")

    return int(duration * 1000)


def _failure_summary(call: pytest.CallInfo) -> FailureSummary:
    if call.excinfo is None:
        return FailureSummary(
            categories=(ErrorCategory.OTHER,),
            truncated=False,
            has_notes=False,
        )

    return summarize_failure(call.excinfo.value)


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_makereport(
    item: pytest.Item,
    call: pytest.CallInfo,
):
    report = yield

    if not item.config.getoption("--qa-diagnostics"):
        return report

    try:
        phase = Phase(report.when)
        outcome = PhaseOutcome(report.outcome)

        event = PhaseEvent(
            phase=phase,
            outcome=outcome,
            duration_ms=_duration_ms(report.duration),
            failure=(
                _failure_summary(call)
                if outcome is PhaseOutcome.FAILED
                else None
            ),
        )

        emit_event(event)

    except Exception:
        # Diagnostic processing must not replace native test outcomes.
        # Invalid diagnostic events are omitted rather than exposing
        # unrestricted diagnostic processing exceptions.
        pass

    return report
