import json
import logging
import secrets
from dataclasses import replace

import pytest

from exercises.diagnostics.event_logger import LOGGER_NAME, emit_event
from exercises.diagnostics.events import Phase
from exercises.diagnostics.failures import summarize_failure
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome


@pytest.fixture
def phase_event():
    return PhaseEvent(
        phase=Phase.CALL,
        outcome=PhaseOutcome.PASSED,
        duration_ms=25,
    )


@pytest.mark.parametrize(
    "outcome,severity",
    [
        (PhaseOutcome.PASSED, "INFO"),
        (PhaseOutcome.SKIPPED, "INFO"),
        (PhaseOutcome.FAILED, "WARNING"),
    ],
)
def test_phase_event_projection(phase_event, outcome, severity):
    failure = (
        summarize_failure(AssertionError())
        if outcome is PhaseOutcome.FAILED
        else None
    )

    selected = replace(
        phase_event,
        outcome=outcome,
        failure=failure,
    )

    assert selected.to_dict() == {
        "event": "phase_completed",
        "severity": severity,
        "phase": "call",
        "outcome": outcome.value,
        "duration_ms": 25,
        "failure": failure.to_dict() if failure else None,
    }


@pytest.mark.parametrize("phase", list(Phase))
def test_supported_phases(phase_event, phase):
    assert replace(phase_event, phase=phase).to_dict()["phase"] == phase.value


def test_failed_phase_requires_summary(phase_event):
    with pytest.raises(ValueError):
        replace(phase_event, outcome=PhaseOutcome.FAILED)


@pytest.mark.parametrize(
    "outcome",
    [PhaseOutcome.PASSED, PhaseOutcome.SKIPPED],
)
def test_nonfailed_phase_rejects_summary(phase_event, outcome):
    with pytest.raises(ValueError):
        replace(
            phase_event,
            outcome=outcome,
            failure=summarize_failure(RuntimeError()),
        )


@pytest.mark.parametrize(
    "field,value,error",
    [
        ("phase", "call", TypeError),
        ("outcome", "passed", TypeError),
        ("duration_ms", True, TypeError),
        ("duration_ms", 1.5, TypeError),
        ("duration_ms", -1, ValueError),
        ("duration_ms", 86_400_001, ValueError),
        ("failure", {}, TypeError),
    ],
)
def test_invalid_phase_event_fields(phase_event, field, value, error):
    with pytest.raises(error):
        replace(phase_event, **{field: value})


def test_emit_failed_phase_without_sensitive_content(phase_event, caplog):
    sentinel = secrets.token_hex(24)

    error = ExceptionGroup(
        sentinel,
        [AssertionError(sentinel), RuntimeError(sentinel)],
    )

    selected = replace(
        phase_event,
        outcome=PhaseOutcome.FAILED,
        failure=summarize_failure(error),
    )

    with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
        emit_event(selected)

    records = [
        record for record in caplog.records
        if record.name == LOGGER_NAME
    ]

    assert len(records) == 1

    record = records[0]

    if (
        sentinel in record.getMessage()
        or sentinel in json.dumps(record.qa_event)
        or sentinel in caplog.text
    ):
        pytest.fail("Sensitive phase content disclosed", pytrace=False)

    assert record.levelno == logging.WARNING
    assert record.qa_event == selected.to_dict()
    assert json.loads(record.getMessage()) == selected.to_dict()
    assert record.exc_info is None
    assert record.stack_info is None


def test_phase_projection_is_independent(phase_event):
    selected = replace(
        phase_event,
        outcome=PhaseOutcome.FAILED,
        failure=summarize_failure(RuntimeError()),
    )

    projection = selected.to_dict()
    projection["failure"]["categories"].append("unexpected")

    assert selected.to_dict()["failure"]["categories"] == ["runtime"]


def test_phase_event_with_context(phase_event):
    from exercises.diagnostics.context import (
        DiagnosticContext,
        new_identity,
    )

    context = DiagnosticContext(
        run_id=new_identity(),
        worker_id=new_identity(),
        test_id=new_identity(),
    )

    selected = replace(phase_event, context=context)

    assert selected.to_dict()["context"] == context.to_dict()


def test_invalid_phase_event_context(phase_event):
    with pytest.raises(TypeError):
        replace(phase_event, context={"run_id": "untrusted"})


def test_phase_event_context_projection_is_independent(phase_event):
    from exercises.diagnostics.context import (
        DiagnosticContext,
        new_identity,
    )

    context = DiagnosticContext(
        run_id=new_identity(),
        worker_id=new_identity(),
        test_id=new_identity(),
    )

    selected = replace(phase_event, context=context)

    projection = selected.to_dict()
    projection["context"]["run_id"] = "unexpected"

    assert selected.to_dict()["context"] == context.to_dict()
