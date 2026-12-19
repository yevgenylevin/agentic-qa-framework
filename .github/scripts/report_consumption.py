"""CI-only structured report consumption and controlled qualification."""

import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from unittest.mock import patch

import pytest


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY_ROOT))

from exercises.diagnostics.context import new_identity
from exercises.diagnostics.pytest_reporting import (
    get_report_publication,
    get_safe_run_report,
)
from exercises.diagnostics.reporting import (
    SCHEMA_VERSION,
    SafeRunReport,
    SessionStatus,
)

PREFIX = "QA_REPORT_SUMMARY:"


def consume_report(report, native_exit_code, publication=None):
    """Project approved controller evidence without altering pytest's verdict."""

    counts = dict(passed=0, failed=0, skipped=0, unknown=0)

    if report is None:
        status = "unavailable"
        outcome = None
        coverage = False
        complete = False
        issues = []
        session_status = None
        schema_version = None
    else:
        if type(report) is not SafeRunReport:
            raise ValueError("Unsupported report model")

        for execution in report.executions:
            counts[execution.outcome.value] += 1

        outcome = report.outcome.value
        coverage = report.coverage_verified
        complete = report.complete
        issues = [issue.value for issue in report.issues]
        session_status = report.session_status.value
        schema_version = SCHEMA_VERSION

        if not complete:
            status = "incomplete"
        elif {0: "passed", 1: "failed", 5: "no_tests"}.get(
            native_exit_code
        ) == outcome:
            status = "complete"
        else:
            status = "inconsistent"

    return {
        "schema_version": schema_version,
        "native_exit_code": native_exit_code,
        "report_status": status,
        "outcome": outcome,
        "session_status": session_status,
        "coverage_verified": coverage,
        "complete": complete,
        "issues": issues,
        "execution_counts": counts,
        "publication_status": (
            publication.value if publication is not None else "not_requested"
        ),
    }


class ReportConsumer:
    """Read finalized controller evidence through the existing public interface."""

    def __init__(self):
        self.report = None
        self.publication = None
        self.read_failed = False

    def pytest_unconfigure(self, config):
        if hasattr(config, "workerinput"):
            return

        try:
            self.report = get_safe_run_report(config)
            self.publication = get_report_publication(config)
        except Exception:
            self.read_failed = True


def run_child(arguments):
    consumer = ReportConsumer()

    code = int(pytest.main(
        [
            "-p", "xdist.plugin",
            "-p", "no:cacheprovider",
            "-q", "--color=no",
            "test_report_probe.py",
            *arguments,
        ],
        plugins=[consumer],
    ))

    try:
        if consumer.read_failed:
            raise ValueError("Report unavailable to consumer")

        summary = consume_report(
            consumer.report,
            code,
            consumer.publication,
        )
    except Exception:
        summary = {
            "native_exit_code": code,
            "report_status": "consumer_error",
        }

    print(PREFIX + json.dumps(summary, sort_keys=True))

    # Preserve the native pytest process outcome.
    return code


PROBE_CONFTEST = """
import os
import pytest

pytest_plugins = (
    "exercises.diagnostics.pytest_diagnostics",
    "exercises.file_handling.pytest_configuration",
)

@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_logreport(report):
    if (
        os.environ.get("QA_REPORT_DROP_PROJECTION") == "1"
        and hasattr(report, "qa_diagnostic_event")
    ):
        del report.qa_diagnostic_event
    return (yield)
"""


PASS_SOURCE = """
import pytest

def test_pass_one():
    assert True

def test_pass_two():
    assert True

@pytest.mark.skip(reason="controlled skip")
def test_skip():
    pass
"""


FAIL_SOURCE = """
import os

def test_fail():
    assert False, os.environ["QA_REPORT_SENTINEL"]

def test_pass():
    assert True
"""


def expected(
    code, status, outcome=None, *,
    passed=0, failed=0, skipped=0, unknown=0,
    coverage=False, complete=False, issues=(),
):
    available = status != "unavailable"

    return {
        "schema_version": 1 if available else None,
        "native_exit_code": code,
        "report_status": status,
        "outcome": outcome,
        "session_status": "finished" if available else None,
        "coverage_verified": coverage,
        "complete": complete,
        "issues": list(issues),
        "execution_counts": {
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "unknown": unknown,
        },
        "publication_status": "not_requested",
    }


def run_fault_child(fault, arguments):
    """Inject a controlled consumer fault without changing pytest's outcome."""

    if fault == "inconsistent":
        replacement = SafeRunReport(
            new_identity(),
            session_status=SessionStatus.FINISHED,
            coverage_verified=True,
        )
        override = patch.object(
            sys.modules[__name__],
            "get_safe_run_report",
            return_value=replacement,
        )
    elif fault == "read_error":
        override = patch.object(
            sys.modules[__name__],
            "get_safe_run_report",
            side_effect=RuntimeError(os.environ["QA_REPORT_SENTINEL"]),
        )
    else:
        return 2

    with override as getter:
        code = run_child(arguments)

        if getter.call_count != 1:
            return 2

    return code


def verify_probe(name, source, arguments, wanted, drop=False, *, fault=None):
    sentinel = uuid4().hex

    with TemporaryDirectory(prefix="qa-ci-report-") as directory:
        workspace = Path(directory)

        (workspace / "pytest.ini").write_text(
            "[pytest]\n", encoding="utf-8",
        )
        (workspace / "conftest.py").write_text(
            PROBE_CONFTEST, encoding="utf-8",
        )
        (workspace / "test_report_probe.py").write_text(
            source, encoding="utf-8",
        )

        environment = {
            key: value for key, value in os.environ.items()
            if not key.upper().startswith("PYTEST_")
        }
        environment.update({
            "PYTHONPATH": str(REPOSITORY_ROOT),
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
            "QA_REPORT_SENTINEL": sentinel,
            "QA_REPORT_DROP_PROJECTION": "1" if drop else "0",
        })

        invocation = (
            ["--probe-child"] if fault is None
            else ["--fault-child", fault]
        )

        result = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).resolve()),
                *invocation,
                *arguments,
            ],
            cwd=workspace,
            env=environment,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            check=False,
        )

        if result.returncode != wanted["native_exit_code"]:
            raise ValueError("Unexpected native exit code")

        lines = [
            line[len(PREFIX):]
            for line in result.stdout.splitlines()
            if line.startswith(PREFIX)
        ]

        if len(lines) != 1:
            raise ValueError("Missing or duplicate consumer summary")

        if sentinel in lines[0]:
            raise ValueError("Consumer disclosure detected")

        if wanted["native_exit_code"] == 1:
            if sentinel not in result.stdout:
                raise ValueError("Failure disclosure probe not exercised")

        summary = json.loads(lines[0])

        if (
            json.dumps(summary, sort_keys=True)
            != json.dumps(wanted, sort_keys=True)
        ):
            raise ValueError("Unexpected structured report evidence")

        if (workspace / ".qa-reports").exists():
            raise ValueError("Unexpected report persistence")

        # Emit only the independently reconciled approved summary.
        print(name + ": " + json.dumps(summary, sort_keys=True))


def self_test():
    for workers in ("0", "2"):
        verify_probe(
            f"Passing session, workers={workers}",
            PASS_SOURCE,
            ["--qa-report", "-n", workers, "--dist", "load"],
            expected(
                0, "complete", "passed",
                passed=2, skipped=1,
                coverage=True, complete=True,
            ),
        )

        verify_probe(
            f"Failing session, workers={workers}",
            FAIL_SOURCE,
            ["--qa-report", "-n", workers, "--dist", "load"],
            expected(
                1, "complete", "failed",
                passed=1, failed=1,
                coverage=True, complete=True,
            ),
        )

    verify_probe(
        "Empty collection",
        "pass\n",
        ["--qa-report", "-n", "0"],
        expected(
            5, "complete", "no_tests",
            coverage=True, complete=True,
        ),
    )

    verify_probe(
        "Collection-only execution",
        PASS_SOURCE,
        ["--qa-report", "-n", "0", "--collect-only"],
        expected(0, "incomplete", "unknown"),
    )

    verify_probe(
        "Missing diagnostic projections",
        PASS_SOURCE,
        ["--qa-report", "-n", "0"],
        expected(
            0, "incomplete", "unknown",
            coverage=True,
            issues=("missing_projection",),
        ),
        drop=True,
    )

    verify_probe(
        "Early termination after failure",
        FAIL_SOURCE,
        ["--qa-report", "-n", "0", "-x"],
        expected(1, "incomplete", "failed", failed=1),
    )

    verify_probe(
        "Reporting disabled",
        PASS_SOURCE,
        ["-n", "0"],
        expected(0, "unavailable"),
    )

    for source, code in ((PASS_SOURCE, 0), (FAIL_SOURCE, 1)):
        verify_probe(
            f"Inconsistent report, native exit={code}",
            source,
            ["--qa-report", "-n", "0"],
            expected(
                code, "inconsistent", "no_tests",
                coverage=True, complete=True,
            ),
            fault="inconsistent",
        )

        verify_probe(
            f"Consumer read error, native exit={code}",
            source,
            ["--qa-report", "-n", "0"],
            {
                "native_exit_code": code,
                "report_status": "consumer_error",
            },
            fault="read_error",
        )

    print("Structured report consumption self-test: PASS (13/13)")
    return 0


def main():
    arguments = sys.argv[1:]

    if arguments == ["--self-test"]:
        try:
            return self_test()
        except Exception:
            print("Report consumption qualification failed; raw output withheld")
            return 1

    if arguments and arguments[0] == "--probe-child":
        return run_child(arguments[1:])

    if len(arguments) >= 2 and arguments[0] == "--fault-child":
        return run_fault_child(arguments[1], arguments[2:])

    print("Unsupported invocation")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
