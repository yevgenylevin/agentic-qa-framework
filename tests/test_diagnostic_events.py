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


def test_oversized_duration_rejected(event):
    with pytest.raises(ValueError):
        replace(event, duration_ms=86_400_001)


def test_extreme_duration_rejected(event):
    with pytest.raises(ValueError):
        replace(event, duration_ms=10**100)


def test_maximum_duration_accepted(event):
    assert (
        replace(event, duration_ms=86_400_000)
        .to_dict()["duration_ms"]
        == 86_400_000
    )


@pytest.mark.parametrize(
    "outcome,level,expected",
    [
        (Outcome.PASSED, logging.INFO, "INFO"),
        (Outcome.FAILED, logging.WARNING, "WARNING"),
    ],
)
def test_severity_projection_is_independent_of_registry(
    event, outcome, level, expected, monkeypatch
):
    import secrets

    sentinel = secrets.token_hex(24)

    monkeypatch.setattr(
        logging,
        "getLevelName",
        lambda value: sentinel,
    )

    payload = replace(event, outcome=outcome).to_dict()

    if sentinel in json.dumps(payload):
        pytest.fail(
            "Sensitive sentinel entered diagnostic payload",
            pytrace=False,
        )

    assert payload["severity"] == expected


@pytest.mark.parametrize(
    "field",
    ["event", "operation", "phase", "outcome", "duration_ms"],
)
def test_sensitive_input_rejected_without_disclosure(
    event, field, caplog
):
    import secrets

    from exercises.file_handling.secret_value import SecretValue

    sentinel = secrets.token_hex(24)
    secret = SecretValue(sentinel)

    with caplog.at_level(logging.DEBUG, logger=LOGGER_NAME):
        with pytest.raises(TypeError) as error:
            replace(event, **{field: secret.reveal()})

    if sentinel in str(error.value) or sentinel in caplog.text:
        pytest.fail("Sensitive diagnostic input disclosed", pytrace=False)

    assert not any(
        record.name == LOGGER_NAME
        for record in caplog.records
    )


def test_secret_object_rejected(event):
    import secrets

    from exercises.file_handling.secret_value import SecretValue

    secret = SecretValue(secrets.token_hex(24))

    with pytest.raises(TypeError):
        replace(event, operation=secret)


def test_emitted_payload_excludes_active_exception(event, caplog):
    import secrets

    sentinel = secrets.token_hex(24)

    with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
        try:
            raise RuntimeError(sentinel)
        except RuntimeError:
            emit_event(event)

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
        pytest.fail("Sensitive exception content disclosed", pytrace=False)

    assert record.exc_info is None
    assert record.exc_text is None
    assert record.stack_info is None
