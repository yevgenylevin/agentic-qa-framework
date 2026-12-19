import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


SUMMARY = re.compile(
    r"(?P<passed>[0-9]+) passed"
    r"(?:, (?P<skipped>[0-9]+) skipped)?"
    r"(?:, (?P<warnings>[0-9]+) warnings?)?"
    r" in (?P<seconds>[0-9]+(?:\.[0-9]+)?)s"
    r"(?: \([0-9]+:[0-9]{2}:[0-9]{2}\))?"
)

EXPECTED_SKIP = re.compile(
    r"SKIPPED \[([0-9]+)\] "
    r"tests/test_report_storage\.py:[0-9]+: Windows junction test"
)


def capture(command):
    return subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def project_success(output):
    lines = [line.strip() for line in output.splitlines() if line.strip()]

    if not lines:
        raise ValueError("Missing pytest summary")

    match = SUMMARY.fullmatch(lines[-1].strip(" ="))

    if match is None:
        raise ValueError("Unsupported pytest summary")

    passed = int(match.group("passed"))
    skipped = int(match.group("skipped") or 0)
    recognized = 0

    for line in lines:
        if line.startswith("SKIPPED "):
            skip_match = EXPECTED_SKIP.fullmatch(line)

            if skip_match is None:
                raise ValueError("Unrecognized skip reason")

            recognized += int(skip_match.group(1))

    if recognized != skipped:
        raise ValueError("Skip count reconciliation failed")

    if passed == 0:
        raise ValueError("No passing tests")

    return {
        "passed": passed,
        "skipped": skipped,
        "warnings": int(match.group("warnings") or 0),
        "duration_seconds": float(match.group("seconds")),
        "windows_junction_skips": recognized,
    }


def self_test():
    probe = capture([
        sys.executable,
        "-c",
        "import sys; "
        "print('RAW_STDOUT_SENTINEL', flush=True); "
        "print('RAW_STDERR_SENTINEL', file=sys.stderr, flush=True); "
        "print('SKIPPED [1] tests/test_report_storage.py:1: Windows junction test'); "
        "print('2 passed, 1 skipped in 1.25s')",
    ])

    if probe.returncode != 0:
        raise SystemExit("Capture probe failed")

    for sentinel in ("RAW_STDOUT_SENTINEL", "RAW_STDERR_SENTINEL"):
        if sentinel not in probe.stdout:
            raise SystemExit("Capture probe evidence missing")

    projected = json.dumps(project_success(probe.stdout))

    if "SENTINEL" in projected:
        raise SystemExit("Unsafe output projection")

    for invalid in (
        "missing summary",
        probe.stdout.replace("Windows junction test", "unknown reason"),
    ):
        try:
            project_success(invalid)
        except ValueError:
            pass
        else:
            raise SystemExit("Invalid summary was accepted")

    print("Safe output self-test: PASS")


def run_pytest(arguments, verify_controlled_failure=False):
    try:
        result = capture([
            sys.executable,
            "-m", "pytest",
            *arguments,
        ])
    except OSError:
        print("Native regression process could not be started")
        return 126

    code = result.returncode

    print(f"Native pytest exit code: {code}")

    if verify_controlled_failure:
        if code != 1 or "CI_FAILURE_DISCLOSURE_SENTINEL" not in result.stdout:
            print("Controlled failure qualification failed; raw output withheld")
            return 70

        print("Controlled assertion failure: VERIFIED")

    if code != 0:
        print("Native regression failed; raw output withheld")
        return code if code > 0 else 128 - code

    try:
        summary = project_success(result.stdout)
    except ValueError:
        print("CI evidence qualification failed; raw output withheld")
        return 1

    print("Hosted regression summary: " + json.dumps(summary, sort_keys=True))
    return 0


def run_regression():
    print("Starting native regression: two xdist workers", flush=True)

    return run_pytest([
        "-q", "-n", "2", "--dist", "load",
        "-rs", "--color=no",
    ])


def run_failure_probe():
    print("Starting controlled assertion failure probe", flush=True)

    with TemporaryDirectory(prefix="qa-ci-failure-") as directory:
        test_file = Path(directory) / "test_expected_failure.py"

        test_file.write_text(
            "def test_expected_failure():\n"
            "    assert False, 'CI_FAILURE_DISCLOSURE_SENTINEL'\n",
            encoding="utf-8",
        )

        return run_pytest(
            ["-q", "-n", "0", "--color=no", str(test_file)],
            verify_controlled_failure=True,
        )


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif sys.argv[1:] == ["--failure-probe"]:
        raise SystemExit(run_failure_probe())
    elif not sys.argv[1:]:
        raise SystemExit(run_regression())
    else:
        raise SystemExit("Unsupported invocation")
