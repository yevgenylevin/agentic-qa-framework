import json
import logging
from dataclasses import FrozenInstanceError, replace

import pytest

from exercises.diagnostics.event_logger import (
    LOGGER_NAME,
    emit_event,
)
from exercises.diagnostics.events import (
    DiagnosticEvent,
    EventType,
    Operation,
    Outcome,
    Phase,
)


@pytest.fixture
def event():
    return DiagnosticEvent(
        event=EventType.OPERATION_COMPLETED,
        operation=Operation.API_READ,
        phase=Phase.CALL,
        outcome=Outcome.PASSED,
        duration_ms=43,
    )


def test_event_projection(event):
    assert event.to_dict() == {
        "event": "operation_completed",
        "severity": "INFO",
        "operation": "api_read",
        "phase": "call",
        "outcome": "passed",
        "duration_ms": 43,
    }


def test_event_is_immutable(event):
    with pytest.raises(FrozenInstanceError):
        event.duration_ms = 100


def test_projection_is_independent(event):
    projection = event.to_dict()
    projection["duration_ms"] = 999

    assert event.to_dict()["duration_ms"] == 43


@pytest.mark.parametrize(
    "field,value",
    [
        ("event", "operation_completed"),
        ("operation", "api_read"),
        ("phase", "call"),
        ("outcome", "passed"),
        ("operation", Phase.CALL),
        ("duration_ms", True),
        ("duration_ms", 43.0),
        ("duration_ms", "43"),
        ("duration_ms", None),
    ],
)
def test_invalid_field_types(event, field, value):
    with pytest.raises(TypeError):
        replace(event, **{field: value})


def test_negative_duration_rejected(event):
    with pytest.raises(ValueError):
        replace(event, duration_ms=-1)


def test_zero_duration_accepted(event):
    assert replace(event, duration_ms=0).duration_ms == 0


@pytest.mark.parametrize(
    "outcome,expected_level",
    [
        (Outcome.PASSED, logging.INFO),
        (Outcome.FAILED, logging.WARNING),
    ],
)
def test_event_severity(event, outcome, expected_level):
    assert replace(event, outcome=outcome).level == expected_level


@pytest.mark.parametrize(
    "outcome",
    [Outcome.PASSED, Outcome.FAILED],
)
def test_structured_logging(event, outcome, caplog):
    selected = replace(event, outcome=outcome)

    with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
        emit_event(selected)

    records = [
        record for record in caplog.records
        if record.name == LOGGER_NAME
    ]

    assert len(records) == 1

    record = records[0]

    assert record.levelno == selected.level
    assert record.qa_event == selected.to_dict()
    assert json.loads(record.getMessage()) == selected.to_dict()
    assert record.exc_info is None
    assert record.stack_info is None


@pytest.mark.parametrize("invalid", [None, {}, "event"])
def test_logger_rejects_unvalidated_input(invalid, caplog):
    with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
        with pytest.raises(TypeError):
            emit_event(invalid)

    assert not any(
        record.name == LOGGER_NAME
        for record in caplog.records
    )


def test_logging_respects_configured_level(event, caplog):
    with caplog.at_level(logging.ERROR, logger=LOGGER_NAME):
        emit_event(event)

    assert not any(
        record.name == LOGGER_NAME
        for record in caplog.records
    )
