import json
import os
import secrets
import subprocess
import sys
from pathlib import Path

import pytest


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]

PLUGIN = """
import json
import logging
import os

from exercises.diagnostics import pytest_diagnostics

pytest_plugins = (
    "exercises.diagnostics.pytest_diagnostics",
)


class DiagnosticHandler(logging.Handler):
    def emit(self, record):
        if hasattr(record, "qa_event"):
            print(
                "\\nQA_EVENT:" + json.dumps(record.qa_event),
                flush=True,
            )


handler = DiagnosticHandler()


def broken_emitter(event):
    raise RuntimeError(os.environ["QA_SYNTHETIC_SENTINEL"])


def pytest_configure(config):
    logger = logging.getLogger("qa.diagnostics")
    logger.setLevel(logging.INFO)
    logger.addHandler(handler)

    if os.environ["QA_PROBE_MODE"] == "emitter_failure":
        pytest_diagnostics.emit_event = broken_emitter


def pytest_unconfigure(config):
    logging.getLogger("qa.diagnostics").removeHandler(handler)


def pytest_runtest_logreport(report):
    print(
        "\\nQA_NATIVE:" + json.dumps({
            "phase": report.when,
            "outcome": report.outcome,
            "event": getattr(report, "qa_diagnostic_event", None),
        }),
        flush=True,
    )
"""

SCENARIOS = """
import os
import pytest


def sensitive():
    return os.environ["QA_SYNTHETIC_SENTINEL"]


@pytest.fixture
def broken_setup():
    raise RuntimeError(sensitive())


@pytest.fixture
def broken_cleanup():
    yield
    raise RuntimeError(sensitive())


@pytest.fixture
def skipped_setup():
    pytest.skip(sensitive())


def test_success():
    assert True


def test_setup_failure(broken_setup):
    pass


def test_call_failure():
    raise AssertionError(sensitive())


def test_cleanup_failure(broken_cleanup):
    assert True


def test_combined_failure(broken_cleanup):
    raise AssertionError(sensitive())


def test_setup_skip(skipped_setup):
    pass


def test_call_skip():
    pytest.skip(sensitive())


@pytest.mark.xfail(reason="synthetic expected failure")
def test_expected_failure():
    raise AssertionError(sensitive())


@pytest.mark.xfail(strict=True, reason="synthetic strict xfail")
def test_unexpected_pass():
    assert True


@pytest.mark.parametrize("value", [0], ids=[sensitive()])
def test_grouped_failure(value):
    primary = AssertionError(sensitive())
    primary.add_note(sensitive())

    raise ExceptionGroup(
        sensitive(),
        [primary, RuntimeError(sensitive())],
    )
"""


EXPECTED = [
    ("setup", "passed"),
    ("call", "passed"),
    ("teardown", "passed"),

    ("setup", "failed"),
    ("teardown", "passed"),

    ("setup", "passed"),
    ("call", "failed"),
    ("teardown", "passed"),

    ("setup", "passed"),
    ("call", "passed"),
    ("teardown", "failed"),

    ("setup", "passed"),
    ("call", "failed"),
    ("teardown", "failed"),

    ("setup", "skipped"),
    ("teardown", "passed"),

    ("setup", "passed"),
    ("call", "skipped"),
    ("teardown", "passed"),

    ("setup", "passed"),
    ("call", "skipped"),
    ("teardown", "passed"),

    ("setup", "passed"),
    ("call", "failed"),
    ("teardown", "passed"),

    ("setup", "passed"),
    ("call", "failed"),
    ("teardown", "passed"),
]


def extract_payloads(output, prefix, sentinel):
    payloads = []

    for line in output.splitlines():
        if not line.startswith(prefix):
            continue

        raw = line[len(prefix):]

        if sentinel in raw:
            pytest.fail(
                "Sensitive value entered approved projection",
                pytrace=False,
            )

        try:
            payloads.append(json.loads(raw))
        except ValueError:
            pytest.fail(
                "Invalid diagnostic JSON",
                pytrace=False,
            )

    return payloads


@pytest.mark.parametrize(
    "mode",
    ["disabled", "enabled", "emitter_failure"],
)
def test_phase_diagnostics_subprocess(tmp_path, mode):
    sentinel = secrets.token_hex(24)

    (tmp_path / "conftest.py").write_text(
        PLUGIN, encoding="utf-8"
    )

    (tmp_path / "test_scenarios.py").write_text(
        SCENARIOS, encoding="utf-8"
    )

    (tmp_path / "pytest.ini").write_text(
        "[pytest]\n", encoding="utf-8"
    )

    environment = os.environ.copy()

    for name in ("PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
        environment.pop(name, None)

    environment.update({
        "PYTHONPATH": str(REPOSITORY_ROOT),
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        "QA_SYNTHETIC_SENTINEL": sentinel,
        "QA_PROBE_MODE": mode,
    })

    arguments = [
        sys.executable,
        "-m", "pytest",
        "-q", "-s",
        "-p", "no:cacheprovider",
        "-c", "pytest.ini",
        "--confcutdir", str(tmp_path),
        "test_scenarios.py",
    ]

    if mode != "disabled":
        arguments.append("--qa-diagnostics")

    result = subprocess.run(
        arguments,
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        timeout=60,
    )

    if result.returncode != 1:
        pytest.fail(
            "Unexpected subprocess exit status",
            pytrace=False,
        )

    native = extract_payloads(
        result.stdout, "QA_NATIVE:", sentinel
    )

    events = extract_payloads(
        result.stdout, "QA_EVENT:", sentinel
    )

    actual = [
        (record["phase"], record["outcome"])
        for record in native
    ]

    assert actual == EXPECTED

    if not (
        sentinel in result.stdout
        or sentinel in result.stderr
    ):
        pytest.fail(
            "Synthetic native disclosure probe not reproduced",
            pytrace=False,
        )

    projected = [
        record["event"]
        for record in native
        if record["event"] is not None
    ]

    if mode == "disabled":
        assert events == []
        assert projected == []
        return

    assert len(projected) == 28

    if mode == "emitter_failure":
        assert events == []
    else:
        assert events == projected

    events = projected

    assert len(events) == 28

    assert [
        (event["phase"], event["outcome"])
        for event in events
    ] == EXPECTED

    for event in events:
        assert set(event) == {
            "context",
            "event",
            "severity",
            "phase",
            "outcome",
            "duration_ms",
            "failure",
        }

        assert event["event"] == "phase_completed"
        assert 0 <= event["duration_ms"] <= 86_400_000

        if event["outcome"] == "failed":
            assert event["severity"] == "WARNING"
            assert event["failure"] is not None
        else:
            assert event["severity"] == "INFO"
            assert event["failure"] is None

    failures = [
        event["failure"]
        for event in events
        if event["outcome"] == "failed"
    ]

    assert [
        failure["categories"]
        for failure in failures
    ] == [
        ["runtime"],
        ["assertion"],
        ["runtime"],
        ["assertion"],
        ["runtime"],
        ["other"],
        ["assertion", "runtime"],
    ]

    assert failures[-1]["has_notes"] is True
    assert failures[-1]["truncated"] is False


CONTEXT_PLUGIN = """
import json
import os

import pytest

from exercises.diagnostics import pytest_diagnostics


pytest_plugins = (
    "exercises.diagnostics.pytest_diagnostics",
)

is_worker = False


def pytest_configure(config):
    global is_worker
    is_worker = hasattr(config, "workerinput")


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_configure_node(node):
    result = yield

    if os.environ["QA_PROBE_MODE"] == "missing_run":
        node.workerinput.pop(
            pytest_diagnostics.WORKER_RUN_FIELD,
            None,
        )
    elif os.environ["QA_PROBE_MODE"] == "invalid_run":
        node.workerinput[
            pytest_diagnostics.WORKER_RUN_FIELD
        ] = "invalid-transported-identity"

    return result


def pytest_runtest_logreport(report):
    if is_worker:
        return

    print(
        "\\nQA_CONTEXT_REPORT:" + json.dumps({
            "phase": report.when,
            "outcome": report.outcome,
            "event": getattr(
                report, "qa_diagnostic_event", None
            ),
        }),
        flush=True,
    )


def pytest_sessionfinish(session):
    if any(
        pytest_diagnostics.CONTEXT_KEY in item.stash
        for item in session.items
    ):
        raise RuntimeError("Test diagnostic context was not cleared")
"""


CONTEXT_SCENARIOS = """
import os
import time

import pytest


@pytest.mark.parametrize(
    "index",
    range(8),
    ids=[
        os.environ["QA_SYNTHETIC_SENTINEL"] + str(index)
        for index in range(8)
    ],
)
def test_parallel_context(index):
    time.sleep(0.05)
    assert index >= 0
"""


def run_context_probe(tmp_path, mode):
    sentinel = secrets.token_hex(24)

    (tmp_path / "conftest.py").write_text(
        CONTEXT_PLUGIN, encoding="utf-8"
    )

    (tmp_path / "test_context_probe.py").write_text(
        CONTEXT_SCENARIOS, encoding="utf-8"
    )

    (tmp_path / "pytest.ini").write_text(
        "[pytest]\n", encoding="utf-8"
    )

    environment = os.environ.copy()

    for name in ("PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
        environment.pop(name, None)

    environment.update({
        "PYTHONPATH": str(REPOSITORY_ROOT),
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        "QA_SYNTHETIC_SENTINEL": sentinel,
        "QA_PROBE_MODE": mode,
    })

    workers = "2" if mode in ("parallel", "missing_run", "invalid_run") else "0"

    arguments = [
        sys.executable,
        "-m", "pytest",
        "-p", "xdist.plugin",
        "-p", "no:cacheprovider",
        "-n", workers,
        "--dist", "load",
        "-q", "-s",
        "-c", "pytest.ini",
        "--confcutdir", str(tmp_path),
        "test_context_probe.py",
    ]

    if mode != "disabled":
        arguments.append("--qa-diagnostics")

    result = subprocess.run(
        arguments,
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        timeout=60,
    )

    if result.returncode != 0:
        pytest.fail(
            "Context subprocess failed",
            pytrace=False,
        )

    reports = extract_payloads(
        result.stdout,
        "QA_CONTEXT_REPORT:",
        sentinel,
    )

    assert len(reports) == 24

    assert all(
        report["outcome"] == "passed"
        for report in reports
    )

    events = [
        report["event"]
        for report in reports
        if report["event"] is not None
    ]

    if mode in ("disabled", "missing_run", "invalid_run"):
        assert events == []
        return set()

    assert len(events) == 24

    from exercises.diagnostics.context import restore_identity

    runs = set()
    workers = set()
    tests = {}

    for report in reports:
        event = report["event"]

        assert event["phase"] == report["phase"]
        assert event["outcome"] == report["outcome"]

        context = event["context"]

        assert set(context) == {
            "run_id", "worker_id", "test_id",
        }

        for value in context.values():
            restore_identity(value)

        runs.add(context["run_id"])
        workers.add(context["worker_id"])

        tests.setdefault(
            context["test_id"], []
        ).append(event)

    assert len(runs) == 1
    assert len(workers) == (2 if mode == "parallel" else 1)
    assert len(tests) == 8

    for records in tests.values():
        assert sorted(
            event["phase"] for event in records
        ) == ["call", "setup", "teardown"]

        assert all(
            event["context"] == records[0]["context"]
            for event in records
        )

    identities = runs | workers | set(tests)

    assert len(identities) == 1 + len(workers) + 8

    return identities


@pytest.mark.parametrize(
    "mode",
    ["sequential", "parallel", "missing_run", "invalid_run", "disabled"],
)
def test_diagnostic_context_execution(tmp_path, mode):
    run_context_probe(tmp_path, mode)


def test_diagnostic_context_cross_run_isolation(tmp_path):
    first = run_context_probe(tmp_path, "parallel")
    second = run_context_probe(tmp_path, "parallel")

    assert len(first) == 11
    assert len(second) == 11
    assert first.isdisjoint(second)
