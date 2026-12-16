import logging
import os

import pytest

from exercises.file_handling.secret_value import (
    SecretValue,
)

from exercises.file_handling.credential_loader import (
    load_required_secret,
)

from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
)


@pytest.mark.parametrize(
    "value",
    [
        "dummy-token",
        "  dummy-token  ",
    ],
)
def test_secret_value_preservation(value):

    secret = SecretValue(value)

    assert secret.reveal() == value


@pytest.mark.parametrize(
    "value, exception",
    [
        ("", ValueError),
        ("   ", ValueError),
        (None, TypeError),
        (123, TypeError),
    ],
)
def test_secret_value_invalid(value, exception):

    with pytest.raises(exception):
        SecretValue(value)


def test_secret_representations():

    secret = SecretValue("dummy-sensitive-token")

    representations = [
        str(secret),
        repr(secret),
        f"{secret}",
        f"{secret!r}",
        repr({"token": secret}),
        repr([secret]),
    ]

    for representation in representations:

        assert "dummy-sensitive-token" not in representation
        assert "[REDACTED]" in representation


def test_secret_console_redaction(capsys):

    secret = SecretValue("dummy-sensitive-token")

    print(secret)
    print(repr(secret))
    print({"token": secret})

    captured = capsys.readouterr()

    assert "dummy-sensitive-token" not in captured.out
    assert captured.out.count("[REDACTED]") == 3


def test_secret_logging_redaction(caplog):

    secret = SecretValue("dummy-sensitive-token")

    logger = logging.getLogger(__name__)

    with caplog.at_level(logging.INFO):

        logger.info("Credential: %s", secret)
        logger.info("Credential representation: %r", secret)

    assert "dummy-sensitive-token" not in caplog.text
    assert caplog.text.count("[REDACTED]") == 2


@pytest.mark.parametrize(
    "process_environment, expected",
    [
        ({}, "dummy-file-token"),
        (
            {"QA_API_TOKEN": "dummy-process-token"},
            "dummy-process-token",
        ),
        (
            {"QA_API_TOKEN": "  dummy-process-token  "},
            "  dummy-process-token  ",
        ),
    ],
)
def test_credential_precedence(
    tmp_path,
    process_environment,
    expected,
):

    env_path = tmp_path / ".env"

    env_path.write_text(
        "QA_API_TOKEN=dummy-file-token\n",
        encoding="utf-8",
    )

    original_environment = dict(os.environ)
    original_mapping = process_environment.copy()
    original_file = env_path.read_bytes()

    secret = load_required_secret(
        "QA_API_TOKEN",
        env_path=env_path,
        process_environment=process_environment,
    )

    assert secret.reveal() == expected

    assert dict(os.environ) == original_environment
    assert process_environment == original_mapping
    assert env_path.read_bytes() == original_file


@pytest.mark.parametrize(
    "dotenv_content, process_environment, message",
    [
        (
            "QA_API_TOKEN=dummy-file-token\n",
            {"QA_API_TOKEN": ""},
            "cannot be blank",
        ),
        (
            "QA_API_TOKEN=dummy-file-token\n",
            {"QA_API_TOKEN": "   "},
            "cannot be blank",
        ),
        (
            "QA_API_TOKEN=\n",
            {},
            "cannot be blank",
        ),
        (
            "QA_API_TOKEN='   '\n",
            {},
            "cannot be blank",
        ),
        (
            "QA_API_TOKEN\n",
            {},
            "is missing",
        ),
        (
            "QA_BROWSER=chromium\n",
            {},
            "is missing",
        ),
        (
            "",
            {"QA_API_TOKEN": 123},
            "must be a string",
        ),
    ],
)
def test_invalid_credentials(
    tmp_path,
    dotenv_content,
    process_environment,
    message,
):

    env_path = tmp_path / ".env"

    env_path.write_text(
        dotenv_content,
        encoding="utf-8",
    )

    with pytest.raises(
        EnvironmentVariableError,
        match=message,
    ) as error:

        load_required_secret(
            "QA_API_TOKEN",
            env_path=env_path,
            process_environment=process_environment,
        )

    assert "dummy-file-token" not in str(error.value)


def test_missing_credential_file(tmp_path):

    with pytest.raises(
        EnvironmentVariableError,
        match="is missing",
    ):

        load_required_secret(
            "QA_API_TOKEN",
            env_path=tmp_path / ".env",
            process_environment={},
        )


def test_process_credential_without_file(tmp_path):

    secret = load_required_secret(
        "QA_API_TOKEN",
        env_path=tmp_path / ".env",
        process_environment={
            "QA_API_TOKEN": "dummy-process-token",
        },
    )

    assert secret.reveal() == "dummy-process-token"


def test_process_credential_bypasses_invalid_file(tmp_path):

    env_path = tmp_path / ".env"

    env_path.write_bytes(b"\xff\xfe\xff")

    secret = load_required_secret(
        "QA_API_TOKEN",
        env_path=env_path,
        process_environment={
            "QA_API_TOKEN": "dummy-process-token",
        },
    )

    assert secret.reveal() == "dummy-process-token"


def test_actual_process_credential(tmp_path, monkeypatch):

    monkeypatch.setenv(
        "QA_API_TOKEN",
        "dummy-process-token",
    )

    secret = load_required_secret(
        "QA_API_TOKEN",
        env_path=tmp_path / ".env",
    )

    assert secret.reveal() == "dummy-process-token"

def test_loaded_credential_excluded_from_failure_diagnostics(tmp_path, caplog):
    import json
    import secrets

    from exercises.diagnostics.event_logger import LOGGER_NAME, emit_event
    from exercises.diagnostics.events import Phase
    from exercises.diagnostics.failures import summarize_failure
    from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome

    sentinel = secrets.token_hex(24)

    secret = load_required_secret(
        "QA_API_TOKEN",
        env_path=tmp_path / ".env",
        process_environment={"QA_API_TOKEN": sentinel},
    )

    if secret.reveal() != sentinel:
        pytest.fail("Credential loading failed", pytrace=False)

    with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
        try:
            raise RuntimeError(secret.reveal())
        except RuntimeError as error:
            emit_event(
                PhaseEvent(
                    phase=Phase.SETUP,
                    outcome=PhaseOutcome.FAILED,
                    duration_ms=0,
                    failure=summarize_failure(error),
                )
            )

    records = [
        record for record in caplog.records
        if record.name == LOGGER_NAME
    ]

    assert len(records) == 1

    if (
        sentinel in caplog.text
        or sentinel in json.dumps(records[0].qa_event)
    ):
        pytest.fail("Credential exposed in diagnostics", pytrace=False)

    assert records[0].qa_event["phase"] == "setup"
    assert records[0].qa_event["failure"]["categories"] == ["runtime"]
    assert records[0].exc_info is None
