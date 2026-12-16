import os
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


SCENARIOS = """
import os
from pathlib import Path

import pytest


Path(f"collection-{os.getpid()}").touch()


@pytest.mark.parametrize("index", range(4))
def test_capture_boundary(index):
    Path(f"executed-{index}").touch()
"""


@pytest.fixture
def capture_workspace(tmp_path):
    shutil.copyfile(
        REPOSITORY_ROOT / "conftest.py",
        tmp_path / "conftest.py",
    )

    (tmp_path / "test_capture_probe.py").write_text(
        SCENARIOS,
        encoding="utf-8",
    )

    (tmp_path / "pytest.ini").write_text(
        "[pytest]\n",
        encoding="utf-8",
    )

    output = tmp_path / "existing-output"
    output.mkdir()

    marker = output / "preserve.txt"
    marker.write_text("existing owned content", encoding="utf-8")

    return tmp_path


def run_probe(workspace, arguments=(), addopts=None, *, programmatic=False):
    environment = os.environ.copy()

    for name in ("PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
        environment.pop(name, None)

    environment.update({
        "PYTHONPATH": str(REPOSITORY_ROOT),
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    })

    if addopts is not None:
        environment["PYTEST_ADDOPTS"] = addopts

    invocation = [sys.executable, "-m", "pytest"]
    if programmatic:
        invocation = [sys.executable, "-c", (
            "import sys, pytest; from exercises.diagnostics import pytest_diagnostics; "
            "raise SystemExit(pytest.main(sys.argv[1:], plugins=[pytest_diagnostics]))"
        )]

    return subprocess.run(
        [
            *invocation,
            "-p", "pytest_playwright.pytest_playwright",
            "-p", "xdist.plugin",
            "-p", "no:cacheprovider",
            "-q",
            "-c", "pytest.ini",
            "--confcutdir", str(workspace),
            "--output", str(workspace / "existing-output"),
            "test_capture_probe.py",
            *arguments,
        ],
        cwd=workspace,
        env=environment,
        capture_output=True,
        text=True,
        timeout=60,
    )


def assert_output_preserved(workspace):
    output = workspace / "existing-output"

    assert output.is_dir()
    assert sorted(
        path.name for path in output.iterdir()
    ) == ["preserve.txt"]

    assert (output / "preserve.txt").read_text(
        encoding="utf-8"
    ) == "existing owned content"


def assert_rejected(result, workspace, sentinel=None):
    output = result.stdout + result.stderr

    if sentinel is not None and sentinel in output:
        pytest.fail(
            "Sensitive option value disclosed",
            pytrace=False,
        )

    if result.returncode != pytest.ExitCode.USAGE_ERROR:
        pytest.fail(
            "Capture policy did not reject invocation",
            pytrace=False,
        )

    assert "Diagnostic capture is currently restricted" in output
    assert not list(workspace.glob("collection-*"))
    assert not list(workspace.glob("executed-*"))
    assert not (workspace / ".qa-reports").exists()

    assert_output_preserved(workspace)


@pytest.mark.parametrize("route", [
    "default", "equals", "separate", "environment", "ini", "ini_override", "argfile", "nested_argfile",
    "early_plugin", "programmatic_plugin",
])
def test_native_debug_is_rejected_before_file_creation_or_truncation(capture_workspace, route):
    sentinel = secrets.token_hex(24)
    name = "pytestdebug.log" if route == "default" else f"{sentinel}.log"
    destination = capture_workspace / name
    if route in {"default", "separate", "ini_override", "argfile"}:
        destination.write_bytes(b"existing diagnostic file\x00")
    existing = destination.read_bytes() if destination.exists() else None
    mtime = destination.stat().st_mtime_ns if existing is not None else None
    option = f"--debug={name}"
    args = []
    addopts = None
    if route == "default":
        args = ["--debug"]
    elif route == "equals":
        args = [option]
    elif route == "separate":
        args = ["--debug", name]
    elif route == "environment":
        addopts = option
    elif route == "ini":
        (capture_workspace / "pytest.ini").write_text(f"[pytest]\naddopts = {option}\n", encoding="utf-8")
    elif route == "ini_override":
        args = ["-o", f"addopts={option}"]
    elif route in {"argfile", "nested_argfile"}:
        (capture_workspace / "arguments.txt").write_text(f"--debug\n{name}\n", encoding="utf-8")
        args = ["@arguments.txt"]
        if route == "nested_argfile":
            (capture_workspace / "outer.txt").write_text("@arguments.txt\n", encoding="utf-8")
            args = ["@outer.txt"]
    elif route == "early_plugin":
        args = ["-p", "exercises.diagnostics.pytest_diagnostics", option]
    else:
        args = [option]

    result = run_probe(capture_workspace, args, addopts=addopts, programmatic=route == "programmatic_plugin")
    assert_rejected(result, capture_workspace, sentinel)
    if existing is None:
        assert not destination.exists()
    else:
        assert destination.read_bytes() == existing
        assert destination.stat().st_mtime_ns == mtime


def test_native_debug_guard_also_applies_to_xdist_reporting(capture_workspace):
    result = run_probe(capture_workspace, ["-n", "2", *FAILURE_EVIDENCE_OPTIONS, "--debug=worker-trace.log"])
    assert_rejected(result, capture_workspace)
    assert not (capture_workspace / "worker-trace.log").exists()


def test_native_debug_abbreviation_is_not_a_pytest_option(capture_workspace):
    result = run_probe(capture_workspace, ["--debu=abbreviated.log"])
    assert result.returncode == pytest.ExitCode.USAGE_ERROR
    assert not (capture_workspace / "abbreviated.log").exists()
    assert not list(capture_workspace.glob("executed-*"))


@pytest.mark.parametrize(
    "arguments",
    [
        ["--tracing=on"],
        ["--tracing=retain-on-failure"],
        ["--video=on"],
        ["--video=retain-on-failure"],
        ["--screenshot=on"],
        ["--screenshot=only-on-failure"],
        ["--full-page-screenshot"],
        ["--playwright-debug=cli", "-s"],
        ["--showlocals"],
        ["--qa-diagnostics", "--tracing=on"],
        ["--qa-report", "--tracing=on"],
        ["--qa-report", "--qa-persist-report", "--tracing=on"],
        ["-n", "2", "--tracing=on"],
    ],
)
def test_capture_options_rejected(capture_workspace, arguments):
    result = run_probe(capture_workspace, arguments)
    assert_rejected(result, capture_workspace)


FAILURE_EVIDENCE_OPTIONS = ["--qa-report", "--qa-persist-report", "--qa-failure-evidence"]


@pytest.mark.parametrize("blocked", [
    ["--tracing=retain-on-failure"], ["--video=retain-on-failure"], ["--screenshot=only-on-failure"],
    ["--full-page-screenshot"], ["--playwright-debug=cli", "-s"], ["--showlocals"],
])
def test_failure_evidence_keeps_capture_restrictions(capture_workspace, blocked):
    assert_rejected(run_probe(capture_workspace, [*FAILURE_EVIDENCE_OPTIONS, *blocked]), capture_workspace)


@pytest.mark.parametrize(
    "option,extension",
    [
        ("--junit-xml", ".xml"),
        ("--log-file", ".log"),
    ],
)
@pytest.mark.parametrize("reporting_options", [[], ["--qa-report"], FAILURE_EVIDENCE_OPTIONS])
def test_raw_output_options_rejected(
    capture_workspace, option, extension, reporting_options
):
    sentinel = secrets.token_hex(24)
    destination = capture_workspace / (sentinel + extension)

    result = run_probe(
        capture_workspace,
        [option, str(destination), *reporting_options],
    )

    assert_rejected(result, capture_workspace, sentinel)
    assert not destination.exists()


@pytest.mark.parametrize(
    "addopts",
    [
        "--tracing=on",
        "--video=retain-on-failure",
        "--screenshot=only-on-failure",
        "--showlocals",
    ],
)
def test_environment_capture_options_rejected(
    capture_workspace, addopts
):
    result = run_probe(
        capture_workspace,
        addopts=addopts,
    )

    assert_rejected(result, capture_workspace)


@pytest.mark.parametrize(
    "addopts",
    [
        "--tracing=retain-on-failure",
        "--video=on",
        "--screenshot=on",
    ],
)
def test_ini_capture_options_rejected(capture_workspace, addopts):
    (capture_workspace / "pytest.ini").write_text(
        f"[pytest]\naddopts = {addopts}\n",
        encoding="utf-8",
    )

    result = run_probe(capture_workspace)

    assert_rejected(result, capture_workspace)


def test_ini_raw_logging_rejected(capture_workspace):
    sentinel = secrets.token_hex(24)
    destination = capture_workspace / (sentinel + ".log")

    (capture_workspace / "pytest.ini").write_text(
        f"[pytest]\nlog_file = {destination}\n",
        encoding="utf-8",
    )

    result = run_probe(capture_workspace)

    assert_rejected(result, capture_workspace, sentinel)
    assert not destination.exists()


@pytest.mark.parametrize(
    "arguments",
    [
        ["-n", "0"],
        ["-n", "0", "--qa-diagnostics"],
        ["-n", "2", "--dist", "load", "--qa-diagnostics"],
        [
            "-n", "0",
            "--tracing=off",
            "--video=off",
            "--screenshot=off",
        ],
    ],
)
def test_allowed_execution_preserves_output(
    capture_workspace, arguments
):
    result = run_probe(capture_workspace, arguments)

    if result.returncode != pytest.ExitCode.OK:
        pytest.fail(
            "Permitted execution failed",
            pytrace=False,
        )

    assert len(list(capture_workspace.glob("executed-*"))) == 4
    assert list(capture_workspace.glob("collection-*"))

    assert_output_preserved(capture_workspace)
