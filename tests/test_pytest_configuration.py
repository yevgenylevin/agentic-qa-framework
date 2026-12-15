import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from exercises.file_handling.pytest_configuration import _read_worker_settings, resolve_profile_settings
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
        "\n@pytest.hookimpl(tryfirst=True)\n"
        "def pytest_configure(config):\n"
        "    from exercises.file_handling import pytest_configuration\n"
        "    pytest_configuration.DEFAULT_ENV_PATH = Path(__file__).with_name('.env')\n",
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

    def invoke(source, *arguments, overrides=None, addopts=None, root_hooks="", gad=False):
        if root_hooks:
            with (tmp_path / "conftest.py").open("a", encoding="utf-8") as stream:
                stream.write(root_hooks)
        if addopts is not None:
            with (tmp_path / "pytest.ini").open("a", encoding="utf-8") as stream:
                stream.write(f"\naddopts = {addopts}\n")
        suite = tests
        if gad:
            suite = tmp_path / "integration_tests" / "gad"
            suite.mkdir(parents=True)
            shutil.copyfile(REPOSITORY_ROOT / "integration_tests/gad/conftest.py", suite / "conftest.py")
        (suite / "test_probe.py").write_text(source, encoding="utf-8")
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
            timeout=60,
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


@pytest.mark.parametrize(
    ("args", "addopts", "extra_environment", "expected"),
    [
        ((), None, {}, ["firefox"]),
        (("--browser", "chromium"), None, {}, ["chromium"]),
        (("--browser", "webkit"), None, {}, ["webkit"]),
        (
            ("--browser", "firefox"),
            "--browser webkit",
            {"PYTEST_ADDOPTS": "--browser chromium"},
            ["webkit", "chromium", "firefox"],
        ),
        (("--browser", "firefox", "--browser", "firefox"), None, {}, ["firefox0", "firefox1"]),
    ],
)
def test_parsed_browser_selection_controls_collection(
    tmp_path, invoke_pytest, args, addopts, extra_environment, expected
):
    (tmp_path / ".env").write_text("QA_BROWSER=firefox\n", encoding="utf-8")
    result = invoke_pytest(
        "def test_browser(page):\n    pass\n",
        "--qa-profile=staging", "--collect-only", *args,
        overrides=extra_environment, addopts=addopts,
    )

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    node_ids = [line for line in result.stdout.splitlines() if "::test_browser" in line]
    assert node_ids == [f"tests/test_probe.py::test_browser[{browser}]" for browser in expected]


@pytest.mark.parametrize(
    ("profile", "args", "headless"),
    [("development", (), False), ("production", (), True), ("production", ("--headed",), False)],
)
def test_profile_and_cli_headless_preference_reach_the_launch_call(invoke_pytest, profile, args, headless):
    probe = f"""
from unittest.mock import Mock
from playwright.sync_api import BrowserType
import pytest

@pytest.fixture(scope="session", autouse=True)
def record_launch():
    launch = Mock()
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(BrowserType, "launch", launch)
        yield launch

def test_launch(browser, record_launch):
    assert record_launch.call_args.kwargs["headless"] is {headless}
    assert record_launch.call_args.kwargs["slow_mo"] == 25
"""
    result = invoke_pytest(probe, "--qa-profile", profile, "--slowmo", "25", *args)

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    assert "1 passed" in result.stdout


def test_real_browser_worker_uses_controller_snapshot_and_context_timeout(tmp_path, invoke_pytest):
    (tmp_path / ".env").write_text(
        "QA_BROWSER=firefox\nQA_TIMEOUT=1\nQA_API_TOKEN=synthetic-dotenv-secret\n",
        encoding="utf-8",
    )
    root_hooks = """
import os
import pytest

@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session):
    if not hasattr(session.config, "workerinput"):
        # Workers inherit invalid inputs after the controller resolves its profile.
        os.environ["QA_TIMEOUT"] = "invalid-on-worker"
        os.environ["QA_BROWSER"] = "invalid-on-worker"

@pytest.hookimpl(hookwrapper=True)
def pytest_configure_node(node):
    yield
    snapshot = node.workerinput["qa_browser_profile"]
    assert set(snapshot) == {"profile", "browser"}
    assert set(snapshot["profile"]) == {
        "environment", "browser", "requested_parallel", "requested_max_workers",
    }
    assert set(snapshot["browser"]) == {"browsers", "headless", "timeout_ms"}
    assert "synthetic-dotenv-secret" not in repr(snapshot)
    assert "synthetic-process-secret" not in repr(snapshot)
"""
    probe = """
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from time import sleep
import pytest
from playwright.sync_api import TimeoutError
from exercises.file_handling.pytest_configuration import (
    get_effective_browser_settings, get_profile_settings,
)

class SlowResponse(BaseHTTPRequestHandler):
    def do_GET(self):
        sleep(1.25)
        self.send_response(204)
        self.end_headers()

def test_browser(pytestconfig, browser, browser_name, page):
    assert hasattr(pytestconfig, "workerinput")
    assert os.environ["QA_TIMEOUT"] == "invalid-on-worker"
    assert get_profile_settings(pytestconfig).browser.browsers == ("firefox",)
    settings = get_effective_browser_settings(pytestconfig)
    assert settings.browsers == ("chromium",)
    assert settings.headless is True
    assert settings.timeout_ms == 1000
    assert browser.browser_type.name == browser_name
    page.set_content("<main><h1>Browser profile</h1></main>")
    assert page.locator("h1").text_content() == "Browser profile"
    with pytest.raises(TimeoutError, match="Timeout 1000ms exceeded"):
        page.locator("#absent").wait_for()
    with pytest.raises(TimeoutError, match="Timeout 50ms exceeded"):
        page.locator("#absent").wait_for(timeout=50)
    with ThreadingHTTPServer(("127.0.0.1", 0), SlowResponse) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            response = page.request.get(f"http://127.0.0.1:{server.server_port}/")
            assert response.status == 204
            response.dispose()
        finally:
            server.shutdown()
            thread.join(timeout=5)
    page.route("http://127.0.0.1:1/paused", lambda route: None)
    with pytest.raises(TimeoutError, match="Timeout 1000ms exceeded"):
        page.goto("http://127.0.0.1:1/paused")
"""
    result = invoke_pytest(
        probe,
        "--qa-profile=staging", "--browser=chromium", "-n", "1", "--dist", "load",
        root_hooks=root_hooks, overrides={"QA_API_TOKEN": "synthetic-process-secret"},
    )

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    assert "1 passed" in result.stdout


def test_worker_rejects_invalid_serialized_timeout():
    selection = {"browsers": ("chromium",), "headless": True, "timeout_ms": 1000}
    payload = {
        "profile": {
            "environment": "staging",
            "browser": selection,
            "requested_parallel": True,
            "requested_max_workers": 4,
        },
        "browser": {**selection, "timeout_ms": True},
    }
    with pytest.raises(pytest.UsageError, match="invalid QA settings from the xdist controller"):
        _read_worker_settings(payload, "staging")


def test_gad_context_receives_timeout_and_retains_its_restrictions(tmp_path, invoke_pytest):
    (tmp_path / ".env").write_text("QA_TIMEOUT=2\n", encoding="utf-8")
    probe = """
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock
import pytest

@pytest.fixture(scope="session")
def gad_environment():
    return SimpleNamespace(base_url="http://127.0.0.1:49823")

@pytest.fixture(scope="session")
def gad_dataset():
    return Mock()

@pytest.fixture
def browser():
    return MagicMock()

def test_context(gad_browser_context, browser):
    state = {"cookies": [], "origins": []}
    with gad_browser_context(storage_state=state) as context:
        browser.new_context.assert_called_once_with(
            base_url="http://127.0.0.1:49823", service_workers="block", storage_state=state,
        )
        event, configure_page = context.on.call_args.args
        assert event == "page"
        page = Mock()
        configure_page(page)
        page.set_default_timeout.assert_called_once_with(2000)
        context.set_default_timeout.assert_not_called()
        pattern, route_request = context.route.call_args.args
        assert pattern == "**/*"
        local = Mock()
        local.request.url = "http://127.0.0.1:49823/ready"
        route_request(local)
        local.continue_.assert_called_once()
        unrelated = Mock()
        unrelated.request.url = "http://127.0.0.1:49824/ready"
        route_request(unrelated)
        unrelated.abort.assert_called_once()
        pattern, route_socket = context.route_web_socket.call_args.args
        assert pattern == "**/*"
        socket = Mock()
        route_socket(socket)
        socket.close.assert_called_once()
    browser.new_context.return_value.__exit__.assert_called_once()
"""
    result = invoke_pytest(probe, "integration_tests/gad", "--qa-profile=staging", "-n", "0", gad=True)

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    assert "1 passed" in result.stdout
