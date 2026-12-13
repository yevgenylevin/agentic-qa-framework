import os

from copy import deepcopy

import pytest

from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
)

from exercises.file_handling.unified_configuration_loader import (
    load_unified_configuration,
)

from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
)


@pytest.mark.parametrize(
    (
        "dotenv_content",
        "process_environment",
        "runtime_overrides",
        "expected_exception",
        "expected_message",
    ),
    [
        pytest.param(
            "QA_BROWSER=safari\n",
            {"QA_BROWSER": "chromium"},
            None,
            EnvironmentVariableError,
            "QA_BROWSER",
            id="invalid-dotenv-not-masked",
        ),
        pytest.param(
            "QA_BROWSER\n",
            {},
            None,
            EnvironmentVariableError,
            "cannot be blank",
            id="dotenv-value-missing",
        ),
        pytest.param(
            "",
            {"QA_HEADLESS": "maybe"},
            {"browser": {"headless": True}},
            EnvironmentVariableError,
            "must be a boolean",
            id="invalid-process-not-masked",
        ),
        pytest.param(
            "",
            {"QA_TIMEOUT": "301"},
            None,
            EnvironmentVariableError,
            "must be between",
            id="invalid-process-boundary",
        ),
        pytest.param(
            "",
            {},
            {"browser": {"unknown": True}},
            ConfigurationError,
            "unexpected fields",
            id="unexpected-runtime-field",
        ),
        pytest.param(
            "",
            {},
            {"environment": "production"},
            ConfigurationError,
            "cannot change",
            id="environment-change-rejected",
        ),
        pytest.param(
            "",
            {},
            {"browser": {"headless": "false"}},
            ConfigurationError,
            "must be bool",
            id="invalid-runtime-type",
        ),
        pytest.param(
            "",
            {},
            [],
            ConfigurationError,
            "must be a mapping",
            id="invalid-runtime-mapping",
        ),
    ],
)
def test_invalid_configuration_layers(
    tmp_path,
    dotenv_content,
    process_environment,
    runtime_overrides,
    expected_exception,
    expected_message,
):

    env_path = tmp_path / ".env"

    env_path.write_text(
        dotenv_content,
        encoding="utf-8",
    )

    with pytest.raises(
        expected_exception,
        match=expected_message,
    ):

        load_unified_configuration(
            "staging",
            env_path=env_path,
            process_environment=process_environment,
            runtime_overrides=runtime_overrides,
        )


def test_missing_dotenv_file(tmp_path):

    configuration = load_unified_configuration(
        "staging",
        env_path=tmp_path / ".env",
        process_environment={},
    )

    assert configuration["browser"]["name"] == "chromium"
    assert configuration["browser"]["timeout"] == 30000
    assert configuration["execution"]["parallel"] is True


def test_invalid_dotenv_encoding(tmp_path):

    env_path = tmp_path / ".env"

    env_path.write_bytes(b"\xff\xfe\xff")

    with pytest.raises(
        ConfigurationError,
        match="Cannot read environment configuration",
    ):

        load_unified_configuration(
            "staging",
            env_path=env_path,
            process_environment={},
        )


def test_dotenv_path_is_directory(tmp_path):

    env_path = tmp_path / ".env"

    env_path.mkdir()

    with pytest.raises(
        ConfigurationError,
        match="Cannot read environment configuration",
    ):

        load_unified_configuration(
            "staging",
            env_path=env_path,
            process_environment={},
        )


def test_empty_injected_environment(
    tmp_path,
    monkeypatch,
):

    monkeypatch.setenv("QA_BROWSER", "firefox")

    configuration = load_unified_configuration(
        "staging",
        env_path=tmp_path / ".env",
        process_environment={},
    )

    assert configuration["browser"]["name"] == "chromium"
    assert os.environ["QA_BROWSER"] == "firefox"


def test_actual_process_environment(
    tmp_path,
    monkeypatch,
):

    monkeypatch.setenv("QA_BROWSER", "webkit")
    monkeypatch.setenv("QA_TIMEOUT", "120")

    # Remove unrelated supported variables to isolate
    # this test from developer-specific settings.

    for name in (
        "QA_HEADLESS",
        "QA_RETRIES",
        "QA_API_TIMEOUT",
        "QA_VERIFY_SSL",
        "QA_PARALLEL",
        "QA_MAX_WORKERS",
        "QA_DATABASE_PATH",
        "QA_DATABASE_TIMEOUT",
        "QA_DATABASE_CREATE_IF_MISSING",
    ):
        monkeypatch.delenv(name, raising=False)

    configuration = load_unified_configuration(
        "staging",
        env_path=tmp_path / ".env",
    )

    assert configuration["browser"]["name"] == "webkit"
    assert configuration["browser"]["timeout"] == 120000


def test_configuration_precedence_and_isolation(
    tmp_path,
):

    env_path = tmp_path / ".env"

    env_path.write_text(
        "QA_BROWSER=firefox\n"
        "QA_TIMEOUT=60\n"
        "QA_HEADLESS=false\n"
        "QA_RETRIES=4\n"
        "QA_API_TOKEN=dummy-file-token\n",
        encoding="utf-8",
    )

    process_environment = {
        "QA_BROWSER": "webkit",
        "QA_TIMEOUT": "120",
        "QA_RETRIES": "0",
        "QA_API_TOKEN": "dummy-process-token",
    }

    runtime_overrides = {
        "browser": {
            "name": "chromium",
            "timeout": 90000,
        },
    }

    original_environment = dict(os.environ)

    original_process = deepcopy(
        process_environment
    )

    original_runtime = deepcopy(
        runtime_overrides
    )

    original_file = env_path.read_bytes()

    configuration = load_unified_configuration(
        "staging",
        env_path=env_path,
        process_environment=process_environment,
        runtime_overrides=runtime_overrides,
    )

    assert configuration["browser"]["name"] == "chromium"
    assert configuration["browser"]["timeout"] == 90000
    assert configuration["browser"]["headless"] is False

    assert configuration["execution"]["retries"] == 0
    assert configuration["execution"]["parallel"] is True

    assert dict(os.environ) == original_environment
    assert process_environment == original_process
    assert runtime_overrides == original_runtime
    assert env_path.read_bytes() == original_file

    assert "dummy-file-token" not in repr(configuration)
    assert "dummy-process-token" not in repr(configuration)

def test_repeated_environment_switching(tmp_path):

    scenarios = [
        ("development", 60000, False, 0),
        ("staging", 30000, True, 2),
        ("production", 15000, True, 0),
        ("development", 60000, False, 0),
    ]

    for environment, timeout, headless, retries in scenarios:

        configuration = load_unified_configuration(
            environment,
            env_path=tmp_path / ".env",
            process_environment={},
        )

        assert configuration["environment"] == environment
        assert configuration["browser"]["timeout"] == timeout
        assert configuration["browser"]["headless"] is headless
        assert configuration["execution"]["retries"] == retries

def test_configuration_override_leakage(tmp_path):

    env_path = tmp_path / ".env"

    first = load_unified_configuration(
        "staging",
        env_path=env_path,
        process_environment={
            "QA_BROWSER": "firefox",
            "QA_HEADLESS": "false",
        },
        runtime_overrides={
            "browser": {
                "timeout": 90000,
            },
            "execution": {
                "retries": 5,
            },
        },
    )

    assert first["browser"]["name"] == "firefox"
    assert first["browser"]["timeout"] == 90000
    assert first["browser"]["headless"] is False
    assert first["execution"]["retries"] == 5

    first["reporting"]["formats"].append("xml")

    second = load_unified_configuration(
        "staging",
        env_path=env_path,
        process_environment={},
    )

    assert second["browser"]["name"] == "chromium"
    assert second["browser"]["timeout"] == 30000
    assert second["browser"]["headless"] is True
    assert second["execution"]["retries"] == 2
    assert second["reporting"]["formats"] == ["json", "csv"]

    assert first is not second
    assert first["browser"] is not second["browser"]
    assert first["reporting"] is not second["reporting"]
    assert (
        first["reporting"]["formats"]
        is not second["reporting"]["formats"]
    )

def test_recovery_after_failed_configuration_load(tmp_path):

    env_path = tmp_path / ".env"

    baseline = load_unified_configuration(
        "staging",
        env_path=env_path,
        process_environment={},
    )

    original_baseline = deepcopy(baseline)

    with pytest.raises(
        ConfigurationError,
        match="execution.retries",
    ):
        load_unified_configuration(
            "staging",
            env_path=env_path,
            process_environment={
                "QA_BROWSER": "firefox",
                "QA_HEADLESS": "false",
            },
            runtime_overrides={
                "browser": {
                    "timeout": 90000,
                },
                "execution": {
                    "retries": 6,
                },
            },
        )

    recovered = load_unified_configuration(
        "staging",
        env_path=env_path,
        process_environment={},
    )

    assert baseline == original_baseline
    assert recovered == original_baseline

    assert recovered is not baseline
    assert recovered["browser"] is not baseline["browser"]

    assert recovered["browser"]["name"] == "chromium"
    assert recovered["browser"]["timeout"] == 30000
    assert recovered["browser"]["headless"] is True
    assert recovered["execution"]["retries"] == 2
