import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from exercises.file_handling.pytest_configuration import resolve_profile_settings
from exercises.file_handling.yaml_strict_parser import ConfigurationError


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def test_runtime_adapter_preserves_five_layer_precedence_and_timeout_units(tmp_path):
    env_file = tmp_path / "profile.env"
    env_file.write_text("QA_TIMEOUT=11\nQA_BROWSER=firefox\n", encoding="utf-8")

    profile = resolve_profile_settings(
        "development", env_file=tmp_path / ".env", process_environment={}
    )
    dotenv = resolve_profile_settings("development", env_file=env_file, process_environment={})
    process = resolve_profile_settings(
        "development", env_file=env_file, process_environment={"QA_TIMEOUT": "22"}
    )
    runtime = resolve_profile_settings(
        "development",
        env_file=env_file,
        process_environment={"QA_TIMEOUT": "22"},
        runtime_overrides={"browser": {"timeout": 333}},
    )

    # Base YAML supplies chromium and 30000 ms. Development overrides the timeout to 60000 ms.
    assert (profile.browser.browsers, profile.browser.timeout_ms) == (("chromium",), 60000)
    assert (dotenv.browser.browsers, dotenv.browser.timeout_ms) == (("firefox",), 11000)
    assert (process.browser.browsers, process.browser.timeout_ms) == (("firefox",), 22000)
    assert (runtime.browser.browsers, runtime.browser.timeout_ms) == (("firefox",), 333)
    assert runtime.browser.headless is False


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"browser": {"timeout": True}}, "browser.timeout"),
        ({"browser": {"name": "safari"}}, "browser.name"),
        ({"environment": "production"}, "selected environment"),
    ],
)
def test_runtime_adapter_reuses_existing_validation(tmp_path, overrides, message):
    with pytest.raises(ConfigurationError, match=message):
        resolve_profile_settings(
            "development",
            env_file=tmp_path / ".env",
            process_environment={},
            runtime_overrides=overrides,
        )


@pytest.fixture
def invoke_pytest(tmp_path):
    root_conftest = (REPOSITORY_ROOT / "conftest.py").read_text(encoding="utf-8")
    # Exercise the real root entry point while keeping its default dotenv inside the test.
    (tmp_path / "conftest.py").write_text(
        root_conftest
        + "\nfrom pathlib import Path\n"
        "from exercises.file_handling import pytest_configuration\n"
        "pytest_configuration.DEFAULT_ENV_PATH = Path(__file__).with_name('.env')\n",
        encoding="utf-8",
    )
    shutil.copyfile(REPOSITORY_ROOT / "pytest.ini", tmp_path / "pytest.ini")
    tests = tmp_path / "tests"
    tests.mkdir()
    environment = {
        key: value
        for key, value in os.environ.items()
        if not key.upper().startswith(("QA_", "PYTEST_", "PYTHONPATH"))
    }
    environment.update(PYTHONPATH=str(REPOSITORY_ROOT), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")

    def invoke(source, *arguments, overrides=None):
        (tests / "test_probe.py").write_text(source, encoding="utf-8")
        return subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-p", "xdist.plugin",
                "-p", "pytest_playwright.pytest_playwright",
                "-q",
                *arguments,
            ],
            cwd=tmp_path,
            env={**environment, **(overrides or {})},
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
            check=False,
        )

    return invoke


@pytest.mark.parametrize("parallel", [False, True], ids=["sequential", "explicit-xdist"])
def test_selected_profile_is_frozen_and_keeps_standard_browser_and_worker_options(
    tmp_path, invoke_pytest, parallel
):
    (tmp_path / ".env").write_text("QA_TIMEOUT=invalid\n", encoding="utf-8")
    (tmp_path / "chosen.env").write_text(
        "QA_TIMEOUT=11\nQA_BROWSER=firefox\nQA_API_TOKEN=synthetic-file-secret\n", encoding="utf-8"
    )
    probe = f"""
from dataclasses import FrozenInstanceError
import pytest
from exercises.file_handling.pytest_configuration import get_profile_settings

def test_profile(pytestconfig, browser_name):
    settings = get_profile_settings(pytestconfig)
    assert get_profile_settings(pytestconfig) is settings
    assert settings.environment == "staging"
    assert settings.browser.browsers == ("firefox",)
    assert settings.browser.timeout_ms == 22000
    assert (settings.requested_parallel, settings.requested_max_workers) == (True, 4)
    assert hasattr(pytestconfig, "workerinput") is {parallel}
    assert browser_name == "webkit"
    assert "synthetic-file-secret" not in repr(settings)
    assert "synthetic-process-secret" not in repr(settings)
    with pytest.raises(FrozenInstanceError):
        settings.browser.timeout_ms = 3
"""
    worker_options = ("-n", "1", "--dist", "load") if parallel else ()
    result = invoke_pytest(
        probe, "--qa-profile", "staging", "--qa-env-file", "chosen.env", "--browser", "webkit",
        *worker_options, overrides={"QA_TIMEOUT": "22", "QA_API_TOKEN": "synthetic-process-secret"},
    )

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    assert "1 passed" in result.stdout
    assert "synthetic-file-secret" not in result.stdout + result.stderr
    assert "synthetic-process-secret" not in result.stdout + result.stderr


def test_legacy_invocation_ignores_ambient_qa_values_and_workspace_dotenv(tmp_path, invoke_pytest):
    (tmp_path / ".env").write_text("QA_TIMEOUT=invalid\n", encoding="utf-8")
    probe = """
from exercises.file_handling.pytest_configuration import get_profile_settings

def test_legacy(pytestconfig, browser_name):
    assert get_profile_settings(pytestconfig) is None
    assert browser_name == "firefox"
    assert not hasattr(pytestconfig, "workerinput")
"""
    result = invoke_pytest(
        probe, "--browser", "firefox", "-n", "0",
        overrides={"QA_ENVIRONMENT": "staging", "QA_TIMEOUT": "invalid"},
    )

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    assert "1 passed" in result.stdout


def test_collection_resolves_the_default_dotenv_without_running_tests(tmp_path, invoke_pytest):
    (tmp_path / ".env").write_text("QA_TIMEOUT=13\n", encoding="utf-8")
    probe = """
from exercises.file_handling.pytest_configuration import get_profile_settings

def pytest_generate_tests(metafunc):
    assert get_profile_settings(metafunc.config).browser.timeout_ms == 13000

def test_collection():
    raise AssertionError("collection-only must not run the test")
"""
    result = invoke_pytest(probe, "--qa-profile=development", "--collect-only")

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    assert "test_probe.py::test_collection" in result.stdout


@pytest.mark.parametrize(
    ("options", "message"),
    [
        (("--qa-profile", "synthetic-invalid-value"), "choose a QA profile"),
        (("--qa-env-file", "missing.env"), "--qa-env-file requires --qa-profile"),
        (
            ("--qa-profile", "staging", "--qa-env-file", "missing.env"),
            "--qa-env-file must name an existing file",
        ),
        (("--qa-profile", "staging"), "Invalid QA override for profile 'staging'"),
    ],
)
def test_invalid_configuration_is_a_usage_error_before_collection(invoke_pytest, options, message):
    result = invoke_pytest(
        "raise AssertionError('collection entered')\n",
        *options, overrides={"QA_TIMEOUT": "synthetic-invalid-value"},
    )

    output = result.stdout + result.stderr
    assert result.returncode == pytest.ExitCode.USAGE_ERROR, output
    assert message in output
    assert "collection entered" not in output
    assert "synthetic-invalid-value" not in output


def test_help_lists_qa_options_without_resolving_the_profile(invoke_pytest):
    result = invoke_pytest(
        "raise AssertionError('collection entered')\n",
        "--help", "--qa-profile=staging", "--qa-env-file=missing.env",
        overrides={"QA_TIMEOUT": "invalid"},
    )

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    assert "--qa-profile=PROFILE" in result.stdout
    assert "--qa-env-file=PATH" in result.stdout
