import json
import os
import secrets
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from exercises.diagnostics.context import RUN_ID_COLLISION_EXIT_CODE, RUN_ID_OPTION, new_identity
from exercises.diagnostics.report_storage import RunReportStorage
from exercises.diagnostics.reporting import SafeRunReport


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]

REPORT_PLUGIN = """
import json
import os

import pytest

from exercises.diagnostics.pytest_reporting import get_report_publication, get_safe_run_report

pytest_plugins = (
    'exercises.diagnostics.pytest_diagnostics',
    'exercises.file_handling.pytest_configuration',
)

@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_logreport(report):
    mode = os.environ.get('QA_REPORT_PROBE')
    if hasattr(report, 'qa_diagnostic_event'):
        if mode == 'missing':
            del report.qa_diagnostic_event
        elif mode == 'mixed_missing' and report.when == 'call' and report.nodeid.endswith('::test_fail'):
            del report.qa_diagnostic_event
        elif mode == 'invalid' and report.when == 'call':
            report.qa_diagnostic_event['message'] = os.environ['QA_SYNTHETIC_SENTINEL']
        elif mode == 'worker_identity' and report.when == 'call':
            from exercises.diagnostics.context import new_identity
            report.qa_diagnostic_event['context']['worker_id'] = new_identity().hex
    return (yield)

@pytest.hookimpl(wrapper=True)
def pytest_sessionfinish(session):
    result = yield
    if hasattr(session.config, 'workerinput'):
        assert get_safe_run_report(session.config) is None
    return result

@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    mode = os.environ.get('QA_REPORT_PROBE')
    if mode == 'internal_error':
        raise RuntimeError(os.environ['QA_SYNTHETIC_SENTINEL'])
    if mode == 'collector_error':
        from exercises.diagnostics.report_aggregation import ReportCollector

        def broken_collector(*args):
            raise RuntimeError(os.environ['QA_SYNTHETIC_SENTINEL'])

        ReportCollector.finish = broken_collector
    if mode == 'conflicting':
        from exercises.diagnostics.report_aggregation import ReportCollector

        original = ReportCollector.observe

        def observe(collector, index, worker, phase, outcome, projection):
            original(collector, index, worker, phase, outcome, projection)
            if phase.value == 'call' and projection is not None:
                conflict = {**projection, 'duration_ms': projection['duration_ms'] + 1}
                original(collector, index, worker, phase, outcome, conflict)

        ReportCollector.observe = observe

def pytest_unconfigure(config):
    report = get_safe_run_report(config)
    if hasattr(config, 'workerinput'):
        assert report is None and get_report_publication(config) is None
    if report is not None:
        print('QA_SAFE_REPORT:' + json.dumps(report.to_dict()))

@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session):
    mode = os.environ.get('QA_REPORT_PROBE')
    if mode == 'generation_error':
        from exercises.diagnostics.failure_evidence import FailureEvidence

        def fail_projection(self):
            raise ValueError(os.environ['QA_SYNTHETIC_SENTINEL'])

        FailureEvidence.to_dict = fail_projection
    errors_by_mode = {'publication_error': 'report.json', 'attachment_error': 'failure-evidence.json',
                      'manifest_error': 'publication.json'}
    if mode in errors_by_mode or mode == 'attachment_interrupt':
        from exercises.diagnostics import report_storage

        original = report_storage._Directory.link

        def link(directory, source, destination):
            if destination == errors_by_mode.get(mode):
                raise OSError(os.environ['QA_SYNTHETIC_SENTINEL'])
            if mode == 'attachment_interrupt' and destination == 'failure-evidence.json':
                os._exit(8)
            return original(directory, source, destination)

        report_storage._Directory.link = link
"""

REPORT_SUCCESS = """
import os
import pytest

@pytest.mark.parametrize('value', range(5), ids=lambda _: os.environ['QA_SYNTHETIC_SENTINEL'])
def test_selected(value):
    assert 0 <= value < 5

def test_deselected():
    pytest.fail('selection did not apply')
"""

REPORT_FAILURES = """
import os
import pytest

@pytest.fixture
def bad_setup():
    raise RuntimeError(os.environ['QA_SYNTHETIC_SENTINEL'])

@pytest.fixture
def skipped_setup():
    pytest.skip('setup skip')

@pytest.fixture
def bad_teardown():
    yield
    raise RuntimeError(os.environ['QA_SYNTHETIC_SENTINEL'])

def test_pass():
    pass

def test_fail():
    assert False, os.environ['QA_SYNTHETIC_SENTINEL']

def test_failed_setup(bad_setup):
    pass

def test_skipped_setup(skipped_setup):
    pass

def test_failed_teardown(bad_teardown):
    pass
"""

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


def run_report_probe(
    tmp_path, source, *options, mode="", expected=0, enabled=True, finalized=True,
    publication=None, artifact_root=None,
):
    sentinel = secrets.token_hex(24)
    (tmp_path / "conftest.py").write_text(REPORT_PLUGIN, encoding="utf-8")
    (tmp_path / "test_report_probe.py").write_text(source, encoding="utf-8")
    (tmp_path / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    environment = {
        key: value for key, value in os.environ.items()
        if key not in ("PYTEST_ADDOPTS", "PYTEST_PLUGINS") and not key.startswith("PYTEST_XDIST_")
    }
    environment.update({
        "PYTHONPATH": str(REPOSITORY_ROOT),
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        "QA_SYNTHETIC_SENTINEL": sentinel,
        "QA_REPORT_PROBE": mode,
    })
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "xdist.plugin", "-p", "no:cacheprovider",
         "--color=no", "-q", "--log-cli-level=INFO", "test_report_probe.py", *options,
         *(["--qa-report"] if enabled else [])],
        cwd=tmp_path, env=environment, capture_output=True, text=True, timeout=60,
    )
    if result.returncode != expected:
        pytest.fail(f"Expected pytest exit {expected}, received {result.returncode}", pytrace=False)
    prefix = "QA_SAFE_REPORT:"
    if any("phase_completed" in line for line in result.stdout.splitlines() if not line.startswith(prefix)):
        pytest.fail("Reporting unexpectedly enabled diagnostic logging", pytrace=False)
    payloads = extract_payloads(result.stdout, prefix, sentinel)
    assert len(payloads) == int(enabled and finalized)
    report = payloads[0] if payloads else None
    if publication is not None:
        statuses = [line for line in result.stdout.splitlines() if line.startswith("QA report storage ")]
        if any(sentinel in line for line in statuses):
            pytest.fail("Storage status disclosed sensitive input", pytrace=False)
        assert statuses == [f"QA report storage {publication}"]
        report_root = (artifact_root or tmp_path) / ".qa-reports"
        if publication == "published":
            owned = report_root / report["run_id"]
            assert json.loads((owned / "report.json").read_bytes()) == report
            expected_names = {"report.json", "owner.json", "publication.json"}
            if "--qa-failure-evidence" in options:
                expected_names.add("failure-evidence.json")
            assert {path.name for path in owned.iterdir()} == expected_names
            paths = [report_root / "root.json", report_root / "coordination.lock", owned, *owned.iterdir()]
        else:
            paths = report_root.rglob("*")
        for path in paths:
            if sentinel in path.name or (path.is_file() and sentinel.encode("ascii") in path.read_bytes()):
                pytest.fail("Sensitive data reached report storage", pytrace=False)
    return report


FAILURE_OPTIONS = ("--qa-persist-report", "--qa-failure-evidence")


@pytest.mark.parametrize("workers", ["0", "2"])
def test_application_run_id_reaches_report_and_worker_phases(tmp_path, workers):
    run_id = new_identity()
    report = run_report_probe(
        tmp_path, "def test_probe():\n    assert True\n",
        *FAILURE_OPTIONS, RUN_ID_OPTION, run_id.hex, "-n", workers, "--dist", "load",
    )

    assert report["run_id"] == run_id.hex
    assert len(report["executions"]) == 1
    execution = report["executions"][0]
    assert execution["context"]["run_id"] == run_id.hex
    assert all(phase["context"] == execution["context"] for phase in execution["phases"])


def test_invalid_application_run_id_is_rejected_by_pytest(tmp_path):
    run_report_probe(
        tmp_path, "def test_probe():\n    assert True\n",
        *FAILURE_OPTIONS, RUN_ID_OPTION, "../invalid", expected=4, finalized=False,
    )
    assert not (tmp_path / ".qa-reports").exists()


def test_explicit_run_id_collision_aborts_without_adopting_the_publication(tmp_path):
    run_id = new_identity()
    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        storage.publish(SafeRunReport(run_id), failure_evidence=True)
    manifest = tmp_path / ".qa-reports" / run_id.hex / "publication.json"
    original = manifest.read_bytes()

    run_report_probe(
        tmp_path, "def test_probe():\n    assert False\n",
        *FAILURE_OPTIONS, RUN_ID_OPTION, run_id.hex,
        expected=RUN_ID_COLLISION_EXIT_CODE, finalized=False,
    )

    assert manifest.read_bytes() == original


def read_failure_attachment(tmp_path, report):
    path = tmp_path / ".qa-reports" / report["run_id"] / "failure-evidence.json"
    evidence = json.loads(path.read_bytes())
    assert evidence["run_id"] == report["run_id"]
    assert evidence["complete"] == report["complete"]
    return evidence


@pytest.mark.parametrize("workers", [0, 2])
def test_failure_attachment_with_assertion_setup_and_teardown_failures(tmp_path, workers):
    report = run_report_probe(tmp_path, REPORT_FAILURES, *FAILURE_OPTIONS, "-n", str(workers),
                              "--dist", "load", expected=1, publication="published")
    evidence = read_failure_attachment(tmp_path, report)
    assert evidence["outcome"] == "failed"
    assert len(evidence["executions"]) == 3
    assert {phase["phase"] for item in evidence["executions"] for phase in item["failed_phases"]} == {
        "setup", "call", "teardown",
    }
    assert len({item["context"]["worker_id"] for item in report["executions"]}) == (workers or 1)


def test_failure_attachment_for_passing_run_is_empty(tmp_path):
    report = run_report_probe(tmp_path, REPORT_SUCCESS, *FAILURE_OPTIONS, "-k", "test_selected",
                              publication="published")
    evidence = read_failure_attachment(tmp_path, report)
    assert evidence["outcome"] == "passed" and evidence["executions"] == [] and evidence["issues"] == []


@pytest.mark.parametrize("workers", [0, 2])
def test_failure_attachment_flags_missing_native_failure_alongside_known_failures(tmp_path, workers):
    report = run_report_probe(tmp_path, REPORT_FAILURES, *FAILURE_OPTIONS, "-n", str(workers), "--dist", "load",
                              mode="mixed_missing", expected=1, publication="published")
    evidence = read_failure_attachment(tmp_path, report)
    assert report["outcome"] == evidence["outcome"] == "failed"
    assert report["coverage_verified"] and not report["complete"]
    assert report["issues"] == evidence["issues"] == ["missing_projection", "test_failure_without_evidence"]
    (unknown,) = (item for item in evidence["executions"] if item["outcome"] == "unknown")
    assert unknown["missing_phases"] == ["call"] and unknown["failed_phases"] == []
    assert {phase["phase"] for item in evidence["executions"] for phase in item["failed_phases"]} == {"setup", "teardown"}


def test_failure_attachment_excludes_captured_streams_and_logs(tmp_path):
    source = """
import logging
import os
import sys

def test_failure():
    private = os.environ['QA_SYNTHETIC_SENTINEL']
    print(private)
    print(private, file=sys.stderr)
    logging.warning(private)
    raise AssertionError(private)
"""
    report = run_report_probe(tmp_path, source, *FAILURE_OPTIONS, expected=1, publication="published")
    evidence = read_failure_attachment(tmp_path, report)
    assert evidence["executions"][0]["failed_phases"][0]["categories"] == ["assertion"]


@pytest.mark.parametrize("enabled,options", [(False, FAILURE_OPTIONS), (True, ("--qa-failure-evidence",))])
def test_failure_attachment_requires_both_earlier_options(tmp_path, enabled, options):
    run_report_probe(tmp_path, REPORT_SUCCESS, *options, enabled=enabled, finalized=False, expected=4)
    assert not (tmp_path / ".qa-reports").exists()


@pytest.mark.parametrize("mode,source,expected,issue,outcome", [
    ("missing", REPORT_FAILURES, 1, "test_failure_without_evidence", "failed"),
    ("invalid", REPORT_SUCCESS, 0, "invalid_projection", "unknown"),
    ("conflicting", REPORT_SUCCESS, 0, "conflicting_projection", "unknown"),
    ("collector_error", REPORT_FAILURES, 1, "collector_error", "failed"),
    ("internal_error", REPORT_SUCCESS, 3, "session_error", "failed"),
])
def test_failure_attachment_preserves_unavailable_evidence(tmp_path, mode, source, expected, issue, outcome):
    selection = ("-k", "test_selected") if source == REPORT_SUCCESS else ()
    report = run_report_probe(tmp_path, source, *FAILURE_OPTIONS, *selection, mode=mode, expected=expected,
                              publication="published")
    evidence = read_failure_attachment(tmp_path, report)
    assert issue in evidence["issues"] and evidence["outcome"] == outcome
    assert not evidence["complete"]
    if issue == "session_error":
        assert evidence["executions"] == []


@pytest.mark.parametrize("source,options,expected,issue", [
    ("raise RuntimeError('controlled collection failure')", (), 2, "collection_failed"),
    ("import os\ndef test_exit():\n    os._exit(8)\n", ("-n", "2", "--max-worker-restart=0"), 1, "worker_lost"),
])
def test_failure_attachment_records_session_failures(tmp_path, source, options, expected, issue):
    report = run_report_probe(tmp_path, source, *FAILURE_OPTIONS, *options, expected=expected, publication="published")
    evidence = read_failure_attachment(tmp_path, report)
    assert issue in evidence["issues"] and evidence["outcome"] == "failed"
    if issue == "collection_failed":
        assert evidence["executions"] == []


@pytest.mark.parametrize("mode,staged", [
    ("generation_error", set()),
    ("attachment_error", {"report.json"}),
    ("manifest_error", {"report.json", "failure-evidence.json"}),
])
def test_failure_attachment_errors_preserve_native_failure_and_leave_no_manifest(tmp_path, mode, staged):
    report = run_report_probe(tmp_path, REPORT_FAILURES, *FAILURE_OPTIONS, mode=mode, expected=1,
                              publication="publication_failed")
    assert report["complete"] and report["outcome"] == "failed"
    owned = tmp_path / ".qa-reports" / report["run_id"]
    assert {item.name for item in owned.iterdir()} == {"owner.json"} | staged


def test_interrupted_failure_attachment_leaves_no_manifest(tmp_path):
    run_report_probe(tmp_path, REPORT_FAILURES, *FAILURE_OPTIONS, mode="attachment_interrupt", expected=8,
                     finalized=False)
    (owned,) = (path for path in (tmp_path / ".qa-reports").iterdir() if path.is_dir())
    assert {item.name for item in owned.iterdir()} == {"owner.json", "report.json", ".failure-evidence.json.tmp"}


@pytest.mark.parametrize("workers", [0, 2])
def test_safe_report_selected_executions(tmp_path, workers):
    report = run_report_probe(
        tmp_path, REPORT_SUCCESS, "-n", str(workers), "--dist", "load", "-k", "test_selected",
        "--qa-profile", "development",
    )
    assert report["session_status"] == "finished"
    assert report["coverage_verified"] and report["complete"]
    assert report["outcome"] == "passed"
    assert len(report["executions"]) == 5
    assert len({item["context"]["worker_id"] for item in report["executions"]}) == (workers or 1)
    assert len({item["context"]["test_id"] for item in report["executions"]}) == 5


def test_safe_report_disabled_and_independent_runs(tmp_path):
    run_report_probe(tmp_path, REPORT_SUCCESS, "-k", "test_selected", enabled=False)
    first = run_report_probe(tmp_path, REPORT_SUCCESS, "-k", "test_selected")
    second = run_report_probe(tmp_path, REPORT_SUCCESS, "-k", "test_selected")
    assert not (tmp_path / ".qa-reports").exists()
    assert first["run_id"] != second["run_id"]
    for field in ("worker_id", "test_id"):
        left = {item["context"][field] for item in first["executions"]}
        assert left.isdisjoint(item["context"][field] for item in second["executions"])


@pytest.mark.parametrize("workers", [0, 2])
def test_safe_report_preserves_native_failures(tmp_path, workers):
    report = run_report_probe(tmp_path, REPORT_FAILURES, "-n", str(workers), "--dist", "load", expected=1)
    assert report["complete"]
    assert report["outcome"] == "failed"
    assert sorted(item["outcome"] for item in report["executions"]) == ["failed"] * 3 + ["passed", "skipped"]
    assert sorted(phase["phase"] for item in report["executions"] for phase in item["phases"] if phase["failure"]) == [
        "call", "setup", "teardown",
    ]


@pytest.mark.parametrize(
    "mode,issue,workers,executions",
    [("missing", "missing_projection", 0, 0), ("invalid", "invalid_projection", 0, 5),
     ("worker_identity", "invalid_projection", 2, 5)],
)
def test_safe_report_rejects_unusable_projections(tmp_path, mode, issue, workers, executions):
    report = run_report_probe(
        tmp_path, REPORT_SUCCESS, "-n", str(workers), "--dist", "load", "-k", "test_selected", mode=mode,
    )
    assert report["coverage_verified"]
    assert not report["complete"] and report["outcome"] == "unknown"
    assert report["issues"] == [issue]
    assert len(report["executions"]) == executions


def test_safe_report_retains_failure_with_no_projections(tmp_path):
    report = run_report_probe(tmp_path, REPORT_FAILURES, mode="missing", expected=1)
    assert report["coverage_verified"] and not report["complete"]
    assert report["outcome"] == "failed"
    assert report["executions"] == []
    assert report["issues"] == ["missing_projection", "test_failure_without_evidence"]


def test_safe_report_session_error_and_early_stop(tmp_path):
    errored = run_report_probe(tmp_path, REPORT_SUCCESS, mode="internal_error", expected=3)
    assert errored["issues"] == ["session_error"]
    assert not errored["coverage_verified"] and errored["outcome"] == "failed"
    stopped = run_report_probe(tmp_path, REPORT_FAILURES, "-x", expected=1)
    assert not stopped["coverage_verified"] and stopped["outcome"] == "failed"


def test_safe_report_collector_error_preserves_exit_and_failure(tmp_path):
    report = run_report_probe(tmp_path, REPORT_FAILURES, mode="collector_error", expected=1)
    assert report["issues"] == ["collector_error", "test_failure_without_evidence"]
    assert not report["coverage_verified"] and report["outcome"] == "failed"


@pytest.mark.parametrize(
    "source,options,exitcode,complete,outcome,issue",
    [
        ("pass", (), 5, True, "no_tests", None),
        (REPORT_SUCCESS, ("--collect-only",), 0, False, "unknown", None),
        (REPORT_SUCCESS, ("--setup-only",), 0, False, "unknown", None),
        (REPORT_SUCCESS, ("-n", "2", "--dist", "each", "-k", "test_selected"), 0, False, "unknown", None),
        ("raise RuntimeError('failed collection')", (), 2, False, "failed", "collection_failed"),
        ("raise RuntimeError('failed collection')", ("-n", "2"), 1, False, "failed", "collection_failed"),
        ("def test_interrupt():\n    raise KeyboardInterrupt\n", (), 2, False, "unknown", None),
        ("import os\ndef test_exit():\n    os._exit(8)\n", ("-n", "2", "--max-worker-restart=0"),
         1, False, "failed", "worker_lost"),
    ],
    ids=["empty", "collection_only", "setup_only", "unsupported_each", "collection_failure", "worker_collection_failure",
         "interrupt", "worker_loss"],
)
def test_safe_report_session_boundaries(tmp_path, source, options, exitcode, complete, outcome, issue):
    report = run_report_probe(tmp_path, source, *options, expected=exitcode)
    assert report["complete"] is complete
    assert report["outcome"] == outcome
    if issue:
        assert issue in report["issues"]
    if source.startswith("def test_interrupt"):
        assert report["session_status"] == "interrupted"


@pytest.mark.parametrize("workers", [0, 2])
def test_safe_report_persistence_only_writes_controller_report(tmp_path, workers):
    report = run_report_probe(
        tmp_path, REPORT_SUCCESS, "-n", str(workers), "--dist", "load", "-k", "test_selected",
        "--qa-persist-report", publication="published",
    )
    root = tmp_path / ".qa-reports"
    assert {path.name for path in root.iterdir()} == {"root.json", "coordination.lock", report["run_id"]}
    assert report["complete"]
    assert len({item["context"]["worker_id"] for item in report["executions"]}) == (workers or 1)


def test_safe_report_persists_native_failure_and_excludes_exception_text(tmp_path):
    report = run_report_probe(
        tmp_path, REPORT_FAILURES, "--qa-persist-report", expected=1, publication="published",
    )
    assert report["outcome"] == "failed" and report["complete"]


def test_safe_report_allocation_failure_preserves_unowned_root(tmp_path):
    root = tmp_path / ".qa-reports"
    root.mkdir()
    marker = root / "preserve.txt"
    marker.write_bytes(b"unowned content")
    report = run_report_probe(
        tmp_path, REPORT_SUCCESS, "-k", "test_selected", "--qa-persist-report", publication="allocation_failed",
    )
    assert report["complete"] and report["outcome"] == "passed"
    assert tuple(root.iterdir()) == (marker,)
    assert marker.read_bytes() == b"unowned content"


def test_safe_report_publication_failure_preserves_report_and_native_exit(tmp_path):
    report = run_report_probe(
        tmp_path, REPORT_FAILURES, "--qa-persist-report",
        mode="publication_error", expected=1, publication="publication_failed",
    )
    run = tmp_path / ".qa-reports" / report["run_id"]
    assert report["complete"] and report["outcome"] == "failed"
    assert {path.name for path in run.iterdir()} == {"owner.json"}


def test_safe_report_requires_both_flags(tmp_path):
    run_report_probe(tmp_path, REPORT_SUCCESS, "--qa-persist-report", enabled=False, expected=4)
    assert not (tmp_path / ".qa-reports").exists()


def test_safe_report_hard_exit_leaves_allocation_only(tmp_path):
    run_report_probe(
        tmp_path, "import os\ndef test_exit():\n    os._exit(8)\n",
        "--qa-persist-report", expected=8, finalized=False,
    )
    root = tmp_path / ".qa-reports"
    (run,) = (child for child in root.iterdir() if child.is_dir())
    assert {path.name for path in run.iterdir()} == {"owner.json"}


def test_safe_report_concurrent_pytest_invocations_share_only_storage_root(tmp_path):
    def invoke(index):
        workspace = tmp_path / f"invocation-{index}"
        workspace.mkdir()
        return run_report_probe(
            workspace, REPORT_SUCCESS, "-k", "test_selected", "--qa-persist-report",
            "--rootdir", str(tmp_path), publication="published", artifact_root=tmp_path,
        )["run_id"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        run_ids = set(pool.map(invoke, range(2)))
    assert len(run_ids) == 2
    assert {path.name for path in (tmp_path / ".qa-reports").iterdir()} == {"root.json", "coordination.lock", *run_ids}
