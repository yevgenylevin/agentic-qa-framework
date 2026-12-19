"""Controlled qualification of validated artifact transfer staging."""

import hashlib
import json
import os
import re
import subprocess
import sys
from contextlib import ExitStack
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
from publication_qualification import new_report, publish_fixture
from publication_validation import APPROVED_FILES
from artifact_transfer import (
    TRANSFER_DIRECTORY,
    TransferPreparationError,
    describe_transfer,
    stage_publication,
)
from exercises.diagnostics.pytest_reporting import ReportPublication
from exercises.diagnostics.report_retention import (
    _file_identity,
    _verify_files,
)
from exercises.diagnostics.report_storage import (
    _Directory,
    _open_checkout,
    _open_verified_file,
)


PREFIX = "QA_TRANSFER_SUMMARY:"
QUALIFICATION_FILE_LIMIT = 64 * 1024


def verify_controlled_failure_evidence(payload):
    """Check the expected synthetic assertion-failure projection."""

    evidence = json.loads(payload)

    if (
        evidence["outcome"] != "failed"
        or evidence["session_status"] != "finished"
        or evidence["coverage_verified"] is not True
        or evidence["complete"] is not True
        or evidence["issues"] != []
        or len(evidence["executions"]) != 1
    ):
        raise TransferPreparationError("Unexpected failure evidence")

    execution = evidence["executions"][0]

    if (
        execution["outcome"] != "failed"
        or execution["complete"] is not True
        or execution["missing_phases"] != []
        or len(execution["failed_phases"]) != 1
    ):
        raise TransferPreparationError("Unexpected failed execution")

    phase = execution["failed_phases"][0]

    if (
        phase["phase"] != "call"
        or phase["categories"] != ["assertion"]
        or phase["truncated"] is not False
    ):
        raise TransferPreparationError("Unexpected failure classification")


def verify_staged_files(
    staging_root, metadata, sentinel=None, *, require_failure=False
):
    """Independently reconcile staged synthetic artifact bytes."""

    if type(metadata) is not dict or metadata.keys() != APPROVED_FILES:
        raise TransferPreparationError("Unexpected transfer metadata")

    with ExitStack() as stack:
        parent = _open_checkout(staging_root, stack)

        directory = _Directory(
            parent.path / TRANSFER_DIRECTORY,
            stack,
            parent=parent,
            windows=parent.windows,
            private=True,
        )

        identities = {
            name: _file_identity(directory, name)
            for name in APPROVED_FILES
        }

        _verify_files(directory, identities)

        for name, properties in metadata.items():
            if (
                type(properties) is not dict
                or properties.keys() != {"size", "sha256"}
            ):
                raise TransferPreparationError("Invalid transfer metadata")

            size = properties["size"]
            digest = properties["sha256"]

            if (
                type(size) is not int
                or not 0 < size <= QUALIFICATION_FILE_LIMIT
                or type(digest) is not str
                or re.fullmatch(r"[0-9a-f]{64}", digest) is None
            ):
                raise TransferPreparationError("Invalid transfer metadata")

            with os.fdopen(
                _open_verified_file(directory, name, os.O_RDONLY),
                "rb",
            ) as stream:
                payload = stream.read(size + 1)

            if (
                len(payload) != size
                or hashlib.sha256(payload).hexdigest() != digest
            ):
                raise TransferPreparationError("Staged artifact mismatch")

            if sentinel is not None and sentinel in payload:
                raise TransferPreparationError("Staged artifact disclosure")

            if require_failure and name == "failure-evidence.json":
                verify_controlled_failure_evidence(payload)

        _verify_files(directory, identities)

    if require_failure:
        print("Sanitized assertion failure evidence: PASS")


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
            snapshot = stage_publication(
                Path.cwd(),
                consumer.report,
                consumer.publication,
                Path(os.environ["QA_TRANSFER_STAGING_ROOT"]),
            )
        except TransferPreparationError:
            summary["transfer_status"] = "rejected"
            summary["transfer_files"] = {}
        else:
            summary["transfer_status"] = "ready"
            summary["transfer_files"] = describe_transfer(snapshot)

    except Exception:
        summary = {
            "native_exit_code": code,
            "transfer_status": "consumer_error",
        }

    print(PREFIX + json.dumps(summary, sort_keys=True))
    return code


def verify_session(name, source, arguments, wanted, staging_root, ready=True):
    print("Checking " + name, flush=True)

    sentinel = uuid4().hex

    with TemporaryDirectory(prefix="qa-transfer-session-") as directory:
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
            "QA_REPORT_DROP_PROJECTION": "0",
            "QA_TRANSFER_STAGING_ROOT": str(staging_root),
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

        if len(lines) != 1 or sentinel in lines[0]:
            raise ValueError("Invalid transfer summary")

        if result.returncode == 1 and sentinel not in result.stdout:
            raise ValueError("Failure disclosure probe not exercised")

        observed = json.loads(lines[0])
        metadata = observed.pop("transfer_files")

        wanted = {
            **wanted,
            "publication_status": "published",
            "transfer_status": "ready" if ready else "rejected",
        }

        if json.dumps(observed, sort_keys=True) != json.dumps(
            wanted, sort_keys=True
        ):
            raise ValueError("Unexpected transfer outcome")

        if ready:
            verify_staged_files(
                staging_root,
                metadata,
                sentinel.encode("ascii"),
                require_failure=source == FAIL_SOURCE,
            )
        elif metadata != {} or (
            staging_root / TRANSFER_DIRECTORY
        ).exists():
            raise ValueError("Rejected publication entered staging")

        observed["transfer_files"] = metadata

    print(name + ": " + json.dumps(observed, sort_keys=True))


def require_rejection(checkout, report, staging_root):
    try:
        stage_publication(
            checkout,
            report,
            ReportPublication.PUBLISHED,
            staging_root,
        )
    except TransferPreparationError:
        return

    raise ValueError("Unexpected transfer preparation acceptance")


def staging_checks():
    with TemporaryDirectory(prefix="qa-transfer-staging-") as directory:
        root = Path(directory)

        checkout = root / "checkout"
        checkout.mkdir()

        staging_root = root / "staging"
        staging_root.mkdir()

        report, source = publish_fixture(checkout)

        snapshot = stage_publication(
            checkout,
            report,
            ReportPublication.PUBLISHED,
            staging_root,
        )

        metadata = describe_transfer(snapshot)
        verify_staged_files(staging_root, metadata)

        print("Exact approved transfer staging: PASS")

        require_rejection(checkout, report, staging_root)
        verify_staged_files(staging_root, metadata)

        print("Existing staging destination preserved: PASS")

        (source / "report.json").write_bytes(b"modified source")
        verify_staged_files(staging_root, metadata)

        print("Staged snapshot isolated from source mutation: PASS")

        rejected_root = root / "rejected"
        rejected_root.mkdir()

        require_rejection(checkout, report, rejected_root)

        if (rejected_root / TRANSFER_DIRECTORY).exists():
            raise ValueError("Invalid source entered staging")

        print("Modified source refused before staging: PASS")

        require_rejection(checkout, new_report(), rejected_root)

        if (rejected_root / TRANSFER_DIRECTORY).exists():
            raise ValueError("Incorrect run entered staging")

        print("Incorrect run identity refused before staging: PASS")

        staged = staging_root / TRANSFER_DIRECTORY
        (staged / "report.json").write_bytes(b"modified staged payload")

        try:
            verify_staged_files(staging_root, metadata)
        except TransferPreparationError:
            print("Modified staged payload rejected: PASS")
        else:
            raise ValueError("Modified staged payload accepted")

    print("Transfer staging checks: PASS (6/6)")


def session_checks():
    options = [
        "--qa-report",
        "--qa-persist-report",
        "--qa-failure-evidence",
        "-n", "0",
    ]

    cases = (
        (
            "Passing synthetic transfer",
            PASS_SOURCE,
            options,
            expected(
                0, "complete", "passed",
                passed=2, skipped=1,
                coverage=True, complete=True,
            ),
            True,
        ),
        (
            "Failing synthetic transfer",
            FAIL_SOURCE,
            options,
            expected(
                1, "complete", "failed",
                passed=1, failed=1,
                coverage=True, complete=True,
            ),
            True,
        ),
        (
            "Incomplete synthetic transfer",
            PASS_SOURCE,
            [*options, "--collect-only"],
            expected(0, "incomplete", "unknown"),
            True,
        ),
        (
            "Unsupported publication transfer",
            PASS_SOURCE,
            ["--qa-report", "--qa-persist-report", "-n", "0"],
            expected(
                0, "complete", "passed",
                passed=2, skipped=1,
                coverage=True, complete=True,
            ),
            False,
        ),
    )

    for name, source, arguments, wanted, ready in cases:
        with TemporaryDirectory(prefix="qa-transfer-output-") as staging:
            verify_session(
                name, source, arguments, wanted, Path(staging), ready
            )

    print("Actual pytest transfer checks: PASS (4/4)")


def prepare_approved_artifact():
    required = {
        "GITHUB_ACTIONS": "true",
        "GITHUB_REPOSITORY": "yevgenylevin/agentic-qa-framework",
        "GITHUB_REF": "refs/heads/feature/lesson-8.5",
        "GITHUB_EVENT_NAME": "push",
        "GITHUB_RUN_ATTEMPT": "1",
    }

    if any(os.environ.get(key) != value for key, value in required.items()):
        raise TransferPreparationError("Unapproved preparation environment")

    verify_session(
        "Approved failing artifact",
        FAIL_SOURCE,
        [
            "--qa-report",
            "--qa-persist-report",
            "--qa-failure-evidence",
            "-n", "0",
        ],
        expected(
            1, "complete", "failed",
            passed=1, failed=1,
            coverage=True, complete=True,
        ),
        Path(os.environ["RUNNER_TEMP"]),
    )

    print("Approved synthetic artifact preparation: PASS")


def main():
    arguments = sys.argv[1:]

    if arguments and arguments[0] == "--probe-child":
        return run_child(arguments[1:])

    try:
        if arguments == ["--self-test"]:
            staging_checks()
            session_checks()
            print("Artifact transfer qualification: PASS (10/10)")
            return 0

        if arguments == ["--prepare"]:
            prepare_approved_artifact()
            return 0

        print("Unsupported invocation")
        return 2

    except Exception:
        print("Transfer qualification failed; raw output withheld")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
