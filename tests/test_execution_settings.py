import json
from dataclasses import FrozenInstanceError, asdict, replace

import pytest

from exercises.file_handling.configuration_constraints import (
    MAX_BROWSER_TIMEOUT_MS,
    MIN_BROWSER_TIMEOUT_MS,
)
from exercises.file_handling.execution_settings import (
    BrowserSettings,
    DefaultSuiteExecution,
    ProfileExecutionSettings,
    project_safe_effective_settings,
)
from exercises.file_handling.unified_configuration_loader import load_unified_configuration
from exercises.file_handling.yaml_strict_parser import ConfigurationError


@pytest.fixture
def configuration(tmp_path):
    return load_unified_configuration(
        "staging", env_path=tmp_path / ".env", process_environment={}
    )


@pytest.mark.parametrize(
    ("environment", "headless", "timeout_ms", "parallel", "workers"),
    [
        ("development", False, 60000, False, 1),
        ("staging", True, 30000, True, 4),
        ("production", True, 15000, False, 1),
    ],
)
def test_model_uses_resolved_profile(tmp_path, environment, headless, timeout_ms, parallel, workers):
    configuration = load_unified_configuration(
        environment, env_path=tmp_path / ".env", process_environment={}
    )

    settings = ProfileExecutionSettings.from_configuration(configuration)

    assert type(configuration) is dict
    assert settings == ProfileExecutionSettings(
        environment, BrowserSettings(("chromium",), headless, timeout_ms), parallel, workers
    )
    assert type(settings.environment) is str
    assert type(settings.browser.browsers) is tuple
    assert type(settings.browser.browsers[0]) is str
    assert type(settings.browser.headless) is bool
    assert type(settings.browser.timeout_ms) is int
    assert type(settings.requested_parallel) is bool
    assert type(settings.requested_max_workers) is int


@pytest.mark.parametrize(
    ("process_environment", "runtime_overrides", "expected_browser", "expected_timeout"),
    [
        ({"QA_BROWSER": "firefox", "QA_TIMEOUT": "1"}, None, "firefox", 1000),
        ({"QA_BROWSER": "webkit", "QA_TIMEOUT": "300"}, None, "webkit", 300000),
        ({"QA_TIMEOUT": "1"}, {"browser": {"timeout": 125}}, "chromium", 125),
    ],
)
def test_model_preserves_milliseconds_from_the_loader(
    tmp_path, process_environment, runtime_overrides, expected_browser, expected_timeout
):
    configuration = load_unified_configuration(
        "staging",
        env_path=tmp_path / ".env",
        process_environment=process_environment,
        runtime_overrides=runtime_overrides,
    )

    settings = ProfileExecutionSettings.from_configuration(configuration)

    assert settings.browser.browsers == (expected_browser,)
    assert settings.browser.timeout_ms == expected_timeout


@pytest.mark.parametrize("timeout_ms", [MIN_BROWSER_TIMEOUT_MS, MAX_BROWSER_TIMEOUT_MS])
def test_browser_settings_support_ordered_matrix_and_timeout_boundaries(timeout_ms):
    settings = BrowserSettings(("firefox", "chromium", "webkit"), True, timeout_ms)
    assert settings.browsers == ("firefox", "chromium", "webkit")
    assert settings.timeout_ms == timeout_ms


@pytest.mark.parametrize(
    ("field", "invalid", "message"),
    [
        ("browsers", ["chromium"], "browser selection"),
        ("browsers", "chromium", "browser selection"),
        ("browsers", (), "browser selection"),
        ("browsers", ("chromium", "safari"), "browser name"),
        ("browsers", (True,), "browser name"),
        ("headless", 1, "browser.headless"),
        ("headless", "false", "browser.headless"),
        ("timeout_ms", MIN_BROWSER_TIMEOUT_MS - 1, "browser timeout"),
        ("timeout_ms", MAX_BROWSER_TIMEOUT_MS + 1, "browser timeout"),
        ("timeout_ms", True, "browser timeout"),
        ("timeout_ms", "1000", "browser timeout"),
        ("timeout_ms", 1000.0, "browser timeout"),
    ],
)
def test_direct_browser_construction_rejects_invalid_values(field, invalid, message):
    settings = BrowserSettings(("chromium",), True, 30000)
    with pytest.raises(ConfigurationError, match=message):
        replace(settings, **{field: invalid})


@pytest.mark.parametrize(
    ("field", "invalid", "message"),
    [
        ("environment", "preview", "environment"),
        ("browser", {"browsers": ("chromium",)}, "browser"),
        ("requested_parallel", 1, "execution.parallel"),
        ("requested_max_workers", True, "execution.max_workers"),
        ("requested_max_workers", 0, "execution.max_workers"),
    ],
)
def test_direct_profile_construction_rejects_invalid_values(configuration, field, invalid, message):
    settings = ProfileExecutionSettings.from_configuration(configuration)
    with pytest.raises(ConfigurationError, match=message):
        replace(settings, **{field: invalid})


@pytest.mark.parametrize(
    ("section", "key", "message"),
    [
        (None, "environment", "environment"),
        (None, "browser", "browser"),
        (None, "execution", "execution"),
        ("browser", "name", "browser name"),
        ("browser", "headless", "browser.headless"),
        ("browser", "timeout", "browser timeout"),
        ("execution", "parallel", "execution.parallel"),
        ("execution", "max_workers", "execution.max_workers"),
    ],
)
def test_adapter_rejects_missing_required_values(configuration, section, key, message):
    source = configuration if section is None else configuration[section]
    del source[key]
    with pytest.raises(ConfigurationError, match=message):
        ProfileExecutionSettings.from_configuration(configuration)


def test_profile_is_an_immutable_snapshot(configuration):
    settings = ProfileExecutionSettings.from_configuration(configuration)
    configuration["environment"] = "production"
    configuration["browser"]["name"] = "firefox"
    configuration["execution"]["max_workers"] = 1

    assert settings.environment == "staging"
    assert settings.browser.browsers == ("chromium",)
    assert settings.requested_max_workers == 4
    with pytest.raises(FrozenInstanceError):
        settings.requested_max_workers = 1
    with pytest.raises(FrozenInstanceError):
        settings.browser.headless = False
    with pytest.raises(TypeError):
        settings.browser.browsers[0] = "webkit"


def test_profile_parallelism_does_not_select_worker_mode(configuration):
    profile = ProfileExecutionSettings.from_configuration(configuration)
    default_execution = DefaultSuiteExecution()
    explicit_execution = DefaultSuiteExecution(worker_count=1)

    assert profile.requested_parallel is True
    assert profile.requested_max_workers == 4
    assert (default_execution.mode, default_execution.worker_count) == ("sequential", 0)
    assert (explicit_execution.mode, explicit_execution.worker_count) == ("xdist", 1)
    with pytest.raises(FrozenInstanceError):
        explicit_execution.worker_count = 2


@pytest.mark.parametrize("worker_count", [True, False, -1, "2", 2.0])
def test_default_suite_rejects_invalid_worker_count(worker_count):
    with pytest.raises(ConfigurationError, match="default suite worker count"):
        DefaultSuiteExecution(worker_count=worker_count)


def test_adapter_copies_only_execution_fields_and_does_not_echo_invalid_choices(configuration):
    sentinel = "synthetic-secret-marker"
    configuration["api"]["authentication"] = {"mode": "bearer", "credential_name": sentinel}
    configuration["database"] = {"path": sentinel}
    configuration["reporting"]["output_directory"] = sentinel
    configuration["browser"]["unrelated_secret"] = sentinel
    configuration["environment_snapshot"] = {"QA_API_TOKEN": sentinel}

    settings = ProfileExecutionSettings.from_configuration(configuration)

    assert asdict(settings) == {
        "environment": "staging",
        "browser": {"browsers": ("chromium",), "headless": True, "timeout_ms": 30000},
        "requested_parallel": True,
        "requested_max_workers": 4,
    }
    assert sentinel not in repr(settings)
    configuration["browser"]["name"] = sentinel
    with pytest.raises(ConfigurationError, match="browser name") as error:
        ProfileExecutionSettings.from_configuration(configuration)
    assert sentinel not in str(error.value)


def test_safe_projection_has_exact_fields_and_is_independent_of_internal_settings(tmp_path):
    sentinel = "synthetic_projection_marker"
    env_file = tmp_path / f"{sentinel}.env"
    env_file.write_text(f"QA_API_TOKEN={sentinel}_dotenv\n", encoding="utf-8")
    configuration = load_unified_configuration(
        "staging",
        env_path=env_file,
        process_environment={
            "QA_API_TOKEN": f"{sentinel}_process",
            "QA_DATABASE_PATH": str(tmp_path / f"{sentinel}.sqlite3"),
        },
        runtime_overrides={
            "api": {
                "base_url": f"https://unrelated.invalid/{sentinel}",
                "authentication": {"mode": "bearer", "credential_name": f"{sentinel}_reference"},
            },
            "reporting": {"output_directory": f"{sentinel}_output"},
        },
    )
    profile = ProfileExecutionSettings.from_configuration(configuration)
    browser = BrowserSettings(("firefox", "chromium", "firefox"), False, 1250)
    execution = DefaultSuiteExecution(worker_count=2)

    projection = project_safe_effective_settings(
        profile=profile, browser=browser, execution=execution
    )
    expected = {
        "profile": "staging",
        "browser_defaults": {
            "browsers": ["firefox", "chromium", "firefox"],
            "headless": False,
            "page_timeout_ms": 1250,
        },
        "execution": {"mode": "xdist", "initial_worker_count": 2},
    }

    assert profile.requested_parallel is True
    assert profile.requested_max_workers == 4
    assert projection == expected
    serialized = json.dumps(projection)
    assert json.loads(serialized) == expected
    assert sentinel not in repr(projection)
    assert sentinel not in serialized

    assert projection["browser_defaults"] is not None
    assert projection["execution"] is not None
    projection["browser_defaults"]["browsers"].clear()
    projection["execution"]["initial_worker_count"] = 99
    assert browser.browsers == ("firefox", "chromium", "firefox")
    assert execution.worker_count == 2
    assert project_safe_effective_settings(
        profile=profile, browser=browser, execution=execution
    ) == expected


@pytest.mark.parametrize("field", ["profile", "browser", "execution"])
def test_safe_projection_rejects_unvalidated_inputs_without_echoing_them(field):
    sentinel = "synthetic_error_marker"
    inputs = dict.fromkeys(("profile", "browser", "execution"))
    inputs[field] = {"unapproved": sentinel}

    with pytest.raises(TypeError, match="Expected validated") as error:
        project_safe_effective_settings(**inputs)

    assert sentinel not in str(error.value)
    assert sentinel not in repr(error.value)
