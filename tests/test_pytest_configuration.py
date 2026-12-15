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

    def invoke(
        source, *arguments, overrides=None, addopts=None, root_hooks="",
        gad=False, default_source=None, local_fixtures=False,
    ):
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
        if default_source is not None:
            (tests / "test_default_probe.py").write_text(default_source, encoding="utf-8")
        if local_fixtures:
            shutil.copyfile(REPOSITORY_ROOT / "tests/conftest.py", tests / "conftest.py")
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
from exercises.file_handling.pytest_configuration import get_default_suite_execution, get_profile_settings

def test_profile(pytestconfig, browser_name):
    settings = get_profile_settings(pytestconfig)
    assert get_profile_settings(pytestconfig) is settings
    assert settings.environment == "staging"
    assert settings.browser.browsers == ("firefox",)
    assert settings.browser.timeout_ms == 22000
    assert (settings.requested_parallel, settings.requested_max_workers) == (True, 4)
    assert hasattr(pytestconfig, "workerinput") is {parallel}
    execution = get_default_suite_execution(pytestconfig)
    assert execution.worker_count == int({parallel})
    assert execution.mode == ("xdist" if {parallel} else "sequential")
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
from exercises.file_handling.pytest_configuration import get_default_suite_execution, get_profile_settings

def test_legacy(pytestconfig, browser_name):
    assert get_profile_settings(pytestconfig) is None
    assert browser_name == "firefox"
    assert not hasattr(pytestconfig, "workerinput")
    assert get_default_suite_execution(pytestconfig).worker_count == 0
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
from exercises.file_handling.pytest_configuration import get_default_suite_execution

@pytest.fixture(scope="session")
def gad_environment():
    return SimpleNamespace(base_url="http://127.0.0.1:49823")

@pytest.fixture(scope="session")
def gad_dataset():
    dataset = Mock()
    dataset.owned_resource.side_effect = lambda resource: resource
    return dataset

@pytest.fixture
def browser():
    return MagicMock()

def test_context(gad_browser_context, browser, browser_name, pytestconfig):
    assert get_default_suite_execution(pytestconfig).mode == "sequential"
    assert browser_name in {"webkit", "chromium"}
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
    result = invoke_pytest(
        probe, "integration_tests/gad", "--qa-profile=staging", "-n", "0",
        "--browser=webkit", "--browser=chromium", gad=True,
        overrides={"QA_PARALLEL": "true", "QA_GAD_BASE_URL": "https://profile.invalid"},
    )

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    assert "2 passed" in result.stdout


@pytest.mark.parametrize(
    ("worker_options", "workers"),
    [
        ((), 0),
        (("--dist=load",), 0),
        (("--dist=no", "--tx=popen"), 0),
        (("--numprocesses=2", "--dist=no", "--maxprocesses=1"), 1),
        (("-n", "auto", "--maxprocesses=1"), 1),
        (("-n", "logical"), 2),
        (("-d", "--tx=2*popen"), 2),
    ],
)
def test_default_execution_reports_xdist_resolved_worker_pool(invoke_pytest, worker_options, workers):
    probe = f"""
from exercises.file_handling.pytest_configuration import get_default_suite_execution

def test_execution(pytestconfig):
    execution = get_default_suite_execution(pytestconfig)
    assert execution.worker_count == {workers}
    assert execution.mode == {"xdist" if workers else "sequential"!r}
    assert hasattr(pytestconfig, "workerinput") == {bool(workers)}
"""
    root_hooks = f"""
@pytest.hookimpl
def pytest_sessionfinish(session):
    from exercises.file_handling.pytest_configuration import get_default_suite_execution
    assert get_default_suite_execution(session.config).worker_count == {workers}
"""
    result = invoke_pytest(
        probe, *worker_options, root_hooks=root_hooks,
        overrides={"PYTEST_XDIST_AUTO_NUM_WORKERS": "2", "QA_PARALLEL": "true"},
    )

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    assert "1 passed" in result.stdout


@pytest.mark.parametrize(
    ("selection", "worker_options"),
    [
        (("integration_tests/gad",), ("-n", "1")),
        (("integration_tests/gad/test_probe.py::test_gad",), ("-d", "--tx=popen")),
        (("tests", "integration_tests/gad"), ("-n", "1", "--dist=no")),
    ],
    ids=["directory", "single-item", "mixed-with-default"],
)
def test_distributed_gad_is_rejected_before_any_selected_fixture_setup(
    tmp_path, invoke_pytest, selection, worker_options
):
    probe = """
def test_gad(gad_environment):
    raise AssertionError("GAD body executed")
"""
    default_source = """
from pathlib import Path

def test_local():
    Path("default-started").touch()
"""
    root_hooks = """
@pytest.hookimpl
def pytest_sessionstart(session):
    if hasattr(session.config, "workerinput"):
        from exercises.gad import environment

        def unexpected_docker():
            Path("docker-started").touch()
            raise AssertionError("Docker setup executed")

        environment.DisposableGad = unexpected_docker
"""
    result = invoke_pytest(
        probe, *selection, *worker_options, gad=True, default_source=default_source,
        root_hooks=root_hooks,
    )

    output = result.stdout + result.stderr
    assert result.returncode == pytest.ExitCode.USAGE_ERROR, output
    assert "GAD tests require sequential execution. Use -n 0." in output
    assert "GAD body executed" not in output
    assert not (tmp_path / "docker-started").exists()
    assert not (tmp_path / "default-started").exists()


def test_gad_collect_only_can_show_a_matrix_even_with_worker_options(invoke_pytest):
    probe = """
def test_gad(gad_environment, browser_name):
    raise AssertionError("GAD body executed during collection")
"""
    result = invoke_pytest(
        probe, "integration_tests/gad", "--collect-only", "-n", "2",
        "--browser=chromium", "--browser=webkit", gad=True,
    )

    output = result.stdout + result.stderr
    assert result.returncode == pytest.ExitCode.OK, output
    assert "test_probe.py::test_gad[chromium]" in output
    assert "test_probe.py::test_gad[webkit]" in output
    assert "2 tests collected" in output
    assert "bringing up nodes" not in output


def test_gad_deselected_from_a_mixed_distribution_allows_default_suite(invoke_pytest):
    result = invoke_pytest(
        "def test_gad(gad_environment):\n    raise AssertionError('GAD ran')\n",
        "tests", "integration_tests/gad", "-k", "default_only", "-n", "1", gad=True,
        default_source="def test_default_only():\n    pass\n",
    )

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    assert "1 passed" in result.stdout


def test_profile_and_ambient_values_cannot_redirect_local_fixtures(tmp_path, invoke_pytest):
    dotenv_database = tmp_path / "dotenv.sqlite"
    ambient_database = tmp_path / "ambient.sqlite"
    (tmp_path / ".env").write_text(
        f"QA_DATABASE_PATH={dotenv_database.as_posix()}\n"
        "QA_DATABASE_CREATE_IF_MISSING=true\nQA_API_TOKEN=synthetic-dotenv-token\n",
        encoding="utf-8",
    )
    netrc = tmp_path / "netrc"
    netrc.write_text("machine 127.0.0.1 login synthetic-user password synthetic-password\n", encoding="utf-8")
    probe = """
import os
from pathlib import Path
from urllib.parse import urlsplit

import requests
from exercises.file_handling.pytest_configuration import get_profile_settings

def test_local_fixtures(
    pytestconfig, monkeypatch, local_api_server, crud_client, persistent_inventory_client,
    inventory_database_path, inventory_database_observer, memory_database_client,
    file_database_client, tmp_path,
):
    assert get_profile_settings(pytestconfig).environment == "production"
    send = requests.Session.send
    seen = []

    def guarded_send(session, request, **kwargs):
        url = urlsplit(request.url)
        assert (url.scheme, url.hostname) == ("http", "127.0.0.1")
        assert url.port not in (None, 3000)
        assert session.trust_env is False
        assert not kwargs.get("proxies")
        assert "Authorization" not in request.headers
        assert "X-API-Key" not in request.headers
        seen.append(url.netloc)
        return send(session, request, **kwargs)

    monkeypatch.setattr(requests.Session, "send", guarded_send)
    for client in (crud_client, persistent_inventory_client):
        with client.get("/items") as response:
            assert response.status_code == 200
            assert response.json() == []

    assert seen[0] == urlsplit(local_api_server).netloc
    assert seen[0] != seen[1]
    assert memory_database_client.connection.execute("PRAGMA database_list").fetchone()[2] == ""
    assert Path(file_database_client.connection.execute("PRAGMA database_list").fetchone()[2]) == (
        tmp_path / "inventory.sqlite3"
    )
    assert Path(inventory_database_observer.execute("PRAGMA database_list").fetchone()[2]) == (
        inventory_database_path
    )
    assert not Path(os.environ["QA_DATABASE_PATH"]).exists()
    assert os.environ["HTTP_PROXY"] == "http://127.0.0.1:1"
    with requests.Session() as unrelated_session:
        assert unrelated_session.trust_env is True
"""
    result = invoke_pytest(
        probe, "--qa-profile=production", local_fixtures=True,
        overrides={
            "QA_DATABASE_PATH": str(ambient_database),
            "QA_API_TOKEN": "synthetic-process-token",
            "QA_API_TIMEOUT": "1",
            "HTTP_PROXY": "http://127.0.0.1:1",
            "HTTPS_PROXY": "http://127.0.0.1:1",
            "ALL_PROXY": "http://127.0.0.1:1",
            "NO_PROXY": "",
            "NETRC": str(netrc),
        },
    )

    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    assert "1 passed" in result.stdout
    assert not dotenv_database.exists()
    assert not ambient_database.exists()


@pytest.mark.parametrize("profile_selected", [True, False], ids=["profile", "no-profile"])
@pytest.mark.parametrize("distributed", [False, True], ids=["sequential", "xdist"])
def test_safe_projection_agrees_across_pytest_processes(
    tmp_path, invoke_pytest, profile_selected, distributed
):
    sentinel = "synthetic_metadata_marker"
    env_filename = f"{sentinel}.env"
    (tmp_path / env_filename).write_text(
        f"QA_TIMEOUT=5\nQA_API_TOKEN={sentinel}_dotenv\n", encoding="utf-8"
    )
    expected = {
        "profile": "staging" if profile_selected else None,
        "browser_defaults": {
            "browsers": ["firefox", "chromium", "firefox"],
            "headless": False,
            "page_timeout_ms": 22000,
        } if profile_selected else None,
        "execution": {
            "mode": "xdist" if distributed else "sequential",
            "initial_worker_count": int(distributed),
        },
    }
    root_hooks = f"""
import os
from exercises.file_handling.pytest_configuration import get_safe_effective_settings

@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session):
    if not hasattr(session.config, "workerinput"):
        projection = get_safe_effective_settings(session.config)
        assert projection == {{**{expected!r}, "execution": None}}
        if {distributed}:
            os.environ["QA_TIMEOUT"] = "{sentinel}_invalid_worker_timeout"
            os.environ["QA_BROWSER"] = "{sentinel}_invalid_worker_browser"

@pytest.hookimpl(optionalhook=True)
def pytest_configure_node(node):
    assert get_safe_effective_settings(node.config) == {expected!r}
"""
    probe = f"""
import json
import os
from exercises.file_handling.pytest_configuration import (
    get_profile_settings, get_safe_effective_settings,
)

def test_metadata(pytestconfig):
    assert hasattr(pytestconfig, "workerinput") is {distributed}
    if {distributed}:
        assert os.environ["QA_TIMEOUT"] == "{sentinel}_invalid_worker_timeout"
    metadata = get_safe_effective_settings(pytestconfig)
    assert metadata == {expected!r}
    if {profile_selected}:
        requested = get_profile_settings(pytestconfig)
        assert requested.browser.browsers == ("chromium",)
        assert requested.browser.headless is True
        assert requested.requested_max_workers == 4
    serialized = json.dumps(metadata)
    assert json.loads(serialized) == {expected!r}
    assert "{sentinel}" not in serialized
    assert "{sentinel}" not in repr(metadata)
"""
    profile_options = (
        "--qa-profile=staging", "--qa-env-file", env_filename
    ) if profile_selected else ()
    worker_options = ("-n", "1") if distributed else ()
    result = invoke_pytest(
        probe, *profile_options, *worker_options,
        "--browser=firefox", "--browser=chromium", "--browser=firefox", "--headed",
        root_hooks=root_hooks,
        overrides={"QA_TIMEOUT": "22", "QA_API_TOKEN": f"{sentinel}_process"},
    )

    output = result.stdout + result.stderr
    assert result.returncode == pytest.ExitCode.OK, output
    assert "1 passed" in output
    assert "initial_worker_count" not in output
    assert sentinel not in output


def test_collection_only_projects_sequential_mode_after_collection(tmp_path, invoke_pytest):
    (tmp_path / ".env").write_text("QA_TIMEOUT=13\n", encoding="utf-8")
    root_hooks = """
from exercises.file_handling.pytest_configuration import get_safe_effective_settings

@pytest.hookimpl(hookwrapper=True)
def pytest_collection_finish(session):
    yield
    assert get_safe_effective_settings(session.config) == {
        "profile": "development",
        "browser_defaults": {
            "browsers": ["chromium"], "headless": False, "page_timeout_ms": 13000,
        },
        "execution": {"mode": "sequential", "initial_worker_count": 0},
    }
"""
    result = invoke_pytest(
        "def test_metadata():\n    raise AssertionError('unexpected execution')\n",
        "--qa-profile=development", "--collect-only", "-n", "2", root_hooks=root_hooks,
    )

    output = result.stdout + result.stderr
    assert result.returncode == pytest.ExitCode.OK, output
    assert "1 test collected" in output
    assert "bringing up nodes" not in output
    assert "initial_worker_count" not in output
