import json
import re
import subprocess
import sys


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


def run_regression():
    print("Starting native regression: two xdist workers", flush=True)

    try:
        result = capture([
            sys.executable,
            "-m", "pytest",
            "-q", "-n", "2", "--dist", "load",
            "-rs", "--color=no",
        ])
    except OSError:
        print("Native regression process could not be started")
        return 126

    code = result.returncode

    print(f"Native pytest exit code: {code}")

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


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        raise SystemExit(run_regression())
    else:
        raise SystemExit("Unsupported invocation")
