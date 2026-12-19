"""Controlled qualification of CI publication validation."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from report_consumption import (
    FAIL_SOURCE,
    PASS_SOURCE,
    PROBE_CONFTEST,
    REPOSITORY_ROOT,
    ReportConsumer,
    consume_report,
    expected,
    pytest,
)
from publication_validation import (
    APPROVED_FILES,
    PublicationValidationError,
    validate_publication,
)
from exercises.diagnostics.context import new_identity
from exercises.diagnostics.pytest_reporting import ReportPublication
from exercises.diagnostics.reporting import SafeRunReport, SessionStatus
from exercises.diagnostics.report_storage import (
    RunReportStorage,
    _json_bytes,
)


PREFIX = "QA_PUBLICATION_SUMMARY:"
SENTINEL = "UNTRUSTED_PUBLICATION_SENTINEL"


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
            raise ValueError("Report consumption failed")

        summary = consume_report(
            consumer.report,
            code,
            consumer.publication,
        )

        try:
            snapshot = validate_publication(
                Path.cwd(),
                consumer.report,
                consumer.publication,
            )
        except PublicationValidationError:
            summary["validation_status"] = "rejected"
            summary["validated_files"] = 0
        else:
            files = snapshot.files()
            sentinel = os.environ["QA_REPORT_SENTINEL"].encode("ascii")

            if set(files) != APPROVED_FILES:
                raise ValueError("Unexpected validated inventory")

            if any(sentinel in payload for payload in files.values()):
                raise ValueError("Publication disclosure detected")

            summary["validation_status"] = "validated"
            summary["validated_files"] = len(files)

    except Exception:
        summary = {
            "native_exit_code": code,
            "validation_status": "consumer_error",
        }

    print(PREFIX + json.dumps(summary, sort_keys=True))
    return code


def verify_session(
    name, source, arguments, wanted,
    *,
    publication_status="published",
    validation_status="validated",
    unowned_root=False,
):
    print("Checking " + name, flush=True)

    sentinel = uuid4().hex

    with TemporaryDirectory(prefix="qa-publication-session-") as directory:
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

        if unowned_root:
            root = workspace / ".qa-reports"
            root.mkdir()
            (root / "preserve.txt").write_text(
                SENTINEL, encoding="utf-8",
            )

        environment = {
            key: value for key, value in os.environ.items()
            if not key.upper().startswith("PYTEST_")
        }
        environment.update({
            "PYTHONPATH": str(REPOSITORY_ROOT),
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
            "QA_REPORT_SENTINEL": sentinel,
            "QA_REPORT_DROP_PROJECTION": "0",
        })

        result = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).resolve()),
                "--probe-child",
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
            raise ValueError("Unexpected native process exit code")

        lines = [
            line[len(PREFIX):]
            for line in result.stdout.splitlines()
            if line.startswith(PREFIX)
        ]

        if len(lines) != 1:
            raise ValueError("Missing or duplicate publication summary")

        if sentinel in lines[0] or SENTINEL in lines[0]:
            raise ValueError("Publication summary disclosed input")

        if result.returncode == 1 and sentinel not in result.stdout:
            raise ValueError("Failure disclosure probe not exercised")

        wanted = {
            **wanted,
            "publication_status": publication_status,
            "validation_status": validation_status,
            "validated_files": 4 if validation_status == "validated" else 0,
        }

        observed = json.loads(lines[0])

        if json.dumps(observed, sort_keys=True) != json.dumps(
            wanted, sort_keys=True
        ):
            raise ValueError("Unexpected publication qualification evidence")

        if unowned_root:
            root = workspace / ".qa-reports"

            if {path.name for path in root.iterdir()} != {"preserve.txt"}:
                raise ValueError("Unowned storage was modified")

            if (root / "preserve.txt").read_text(
                encoding="utf-8"
            ) != SENTINEL:
                raise ValueError("Unowned content was modified")

        print(name + ": " + json.dumps(observed, sort_keys=True))


def new_report():
    return SafeRunReport(
        new_identity(),
        session_status=SessionStatus.FINISHED,
        coverage_verified=True,
    )


def publish_fixture(checkout):
    report = new_report()

    with RunReportStorage.allocate(checkout, report.run_id) as storage:
        storage.publish(report, failure_evidence=True)

    return report, checkout / ".qa-reports" / report.run_id.hex


def require_rejection(checkout, report):
    try:
        validate_publication(
            checkout, report, ReportPublication.PUBLISHED
        )
    except PublicationValidationError as error:
        if SENTINEL in str(error):
            raise ValueError("Validation error disclosed input")
    else:
        raise ValueError("Invalid publication accepted")


def change_manifest(run, change):
    path = run / "publication.json"
    marker = json.loads(path.read_bytes())
    change(marker)
    path.write_bytes(_json_bytes(marker))


def coherent_tamper(run, filename):
    path = run / filename
    original = path.read_bytes()

    modified = original.replace(
        b'"outcome":"no_tests"',
        b'"outcome":"tampered"',
    )

    if modified == original or len(modified) != len(original):
        raise ValueError("Mutation did not exercise intended content")

    path.write_bytes(modified)

    change_manifest(
        run,
        lambda marker: marker["artifacts"].update({
            filename: hashlib.sha256(modified).hexdigest(),
        }),
    )


def inventory(run):
    result = {}

    for path in run.iterdir():
        if path.is_symlink():
            result[path.name] = ("link", str(path.readlink()))
        else:
            result[path.name] = ("file", path.read_bytes())

    return result


def verify_mutation(name, mutation):
    print("Checking " + name, flush=True)

    with TemporaryDirectory(prefix="qa-publication-mutation-") as directory:
        checkout = Path(directory)
        report, run = publish_fixture(checkout)

        validate_publication(
            checkout, report, ReportPublication.PUBLISHED
        )

        mutation(run)

        before = inventory(run)

        require_rejection(checkout, report)

        if inventory(run) != before:
            raise ValueError("Validation modified publication files")

    print(name + ": REJECTED as expected")


def session_checks():
    options = [
        "--qa-report",
        "--qa-persist-report",
        "--qa-failure-evidence",
    ]

    for workers in ("0", "2"):
        verify_session(
            f"Passing publication, workers={workers}",
            PASS_SOURCE,
            [*options, "-n", workers, "--dist", "load"],
            expected(
                0, "complete", "passed",
                passed=2, skipped=1,
                coverage=True, complete=True,
            ),
        )

        verify_session(
            f"Failing publication, workers={workers}",
            FAIL_SOURCE,
            [*options, "-n", workers, "--dist", "load"],
            expected(
                1, "complete", "failed",
                passed=1, failed=1,
                coverage=True, complete=True,
            ),
        )

    verify_session(
        "Incomplete collection-only publication",
        PASS_SOURCE,
        [*options, "-n", "0", "--collect-only"],
        expected(0, "incomplete", "unknown"),
    )

    verify_session(
        "Incomplete failed publication",
        FAIL_SOURCE,
        [*options, "-n", "0", "-x"],
        expected(1, "incomplete", "failed", failed=1),
    )

    verify_session(
        "Report-only version 1 publication",
        PASS_SOURCE,
        ["--qa-report", "--qa-persist-report", "-n", "0"],
        expected(
            0, "complete", "passed",
            passed=2, skipped=1,
            coverage=True, complete=True,
        ),
        validation_status="rejected",
    )

    verify_session(
        "Failed allocation with native test failure",
        FAIL_SOURCE,
        [*options, "-n", "0"],
        expected(
            1, "complete", "failed",
            passed=1, failed=1,
            coverage=True, complete=True,
        ),
        publication_status="allocation_failed",
        validation_status="rejected",
        unowned_root=True,
    )

    print("Actual pytest publication checks: PASS (8/8)")


def mutation_checks():
    cases = (
        (
            "Missing finalization manifest",
            lambda run: (run / "publication.json").unlink(),
        ),
        (
            "Missing evidence file",
            lambda run: (run / "failure-evidence.json").unlink(),
        ),
        (
            "Unexpected file",
            lambda run: (run / "unexpected.txt").write_text(SENTINEL),
        ),
        (
            "Invalid owner record",
            lambda run: (run / "owner.json").write_text(SENTINEL),
        ),
        (
            "Invalid root record",
            lambda run: (run.parent / "root.json").write_text(SENTINEL),
        ),
        (
            "Incorrect manifest run identity",
            lambda run: change_manifest(
                run, lambda marker: marker.update(run_id=new_identity().hex)
            ),
        ),
        (
            "Unsupported manifest version",
            lambda run: change_manifest(
                run, lambda marker: marker.update(storage_version=99)
            ),
        ),
        (
            "Manifest path injection",
            lambda run: change_manifest(
                run,
                lambda marker: marker["artifacts"].update({
                    "../unowned.json": "f" * 64,
                }),
            ),
        ),
        (
            "Malformed manifest",
            lambda run: (run / "publication.json").write_text(SENTINEL),
        ),
        (
            "Future publication timestamp",
            lambda run: change_manifest(
                run,
                lambda marker: marker.update(
                    published_at="9999-01-01T00:00:00Z"
                ),
            ),
        ),
        (
            "Incorrect manifest digest",
            lambda run: change_manifest(
                run,
                lambda marker: marker["artifacts"].update({
                    "report.json": "f" * 64,
                }),
            ),
        ),
        (
            "Coherently modified report",
            lambda run: coherent_tamper(run, "report.json"),
        ),
        (
            "Coherently modified failure evidence",
            lambda run: coherent_tamper(run, "failure-evidence.json"),
        ),
        (
            "Unexpected hard link",
            lambda run: os.link(
                run / "report.json",
                run.parent / "linked-report.json",
            ),
        ),
    )

    for name, mutation in cases:
        verify_mutation(name, mutation)

    print("Publication mutation checks: PASS (14/14)")

    if os.name == "posix":
        def substitute_symlink(run):
            target = run.parent / "unowned-report.json"
            target.write_bytes((run / "report.json").read_bytes())
            (run / "report.json").unlink()
            (run / "report.json").symlink_to(target)

        verify_mutation(
            "Symbolic-link substitution",
            substitute_symlink,
        )
        print("POSIX symbolic-link check: PASS")
    else:
        print("POSIX symbolic-link check: deferred on Windows")


def coordination_checks():
    with TemporaryDirectory(prefix="qa-publication-coordination-") as directory:
        checkout = Path(directory)
        report = new_report()

        with RunReportStorage.allocate(checkout, report.run_id) as storage:
            storage.publish(report, failure_evidence=True)
            require_rejection(checkout, report)

        print("Active controller validation refusal: PASS")

        snapshot = validate_publication(
            checkout, report, ReportPublication.PUBLISHED
        )

        require_rejection(checkout, new_report())

        print("Incorrect current report identity: PASS")

        original = snapshot.files()["report.json"]
        changed_mapping = snapshot.files()
        changed_mapping["report.json"] = b"modified mapping"

        path = checkout / ".qa-reports" / report.run_id.hex / "report.json"
        path.write_bytes(b"modified on disk")

        if snapshot.files()["report.json"] != original:
            raise ValueError("Validated snapshot was modified")

        require_rejection(checkout, report)

        print("Immutable validated snapshot isolation: PASS")

    print("Coordination and snapshot checks: PASS (3/3)")


def main():
    arguments = sys.argv[1:]

    if arguments == ["--self-test"]:
        try:
            session_checks()
            mutation_checks()
            coordination_checks()
        except Exception:
            print("Publication qualification failed; raw output withheld")
            return 1

        print("Publication validation self-test: PASS")
        return 0

    if arguments and arguments[0] == "--probe-child":
        return run_child(arguments[1:])

    print("Unsupported invocation")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
