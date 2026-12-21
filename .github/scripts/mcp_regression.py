"""Hosted MCP acceptance using the existing safe console output boundary."""

import json
import sys

from native_regression import capture, project_success

EXPECTED_PASSED = 49


def qualify(output):
    summary = project_success(output)
    if (
        summary["passed"] != EXPECTED_PASSED
        or summary["skipped"] != 0
        or summary["warnings"] != 0
    ):
        raise ValueError("Unexpected MCP regression outcomes")
    return summary


def self_test():
    sample = f"RAW_MCP_SENTINEL\n{EXPECTED_PASSED} passed in 1.25s\n"
    projected = qualify(sample)
    if projected["passed"] != EXPECTED_PASSED or "SENTINEL" in json.dumps(projected):
        raise SystemExit("MCP safe output projection failed")

    for invalid in (
        f"{EXPECTED_PASSED - 1} passed in 1.25s",
        f"{EXPECTED_PASSED} passed, 1 skipped in 1.25s",
        f"{EXPECTED_PASSED} passed, 1 warning in 1.25s",
        f"1 failed, {EXPECTED_PASSED - 1} passed in 1.25s",
        "missing summary",
    ):
        try:
            qualify(invalid)
        except ValueError:
            pass
        else:
            raise SystemExit("Invalid MCP outcomes accepted")
    print("MCP regression output boundary self-test: PASS")


def run():
    try:
        result = capture([
            sys.executable, "-m", "pytest",
            "integration_tests/mcp", "-q", "-n", "0", "-rs", "--color=no",
        ])
    except OSError:
        print("MCP regression process could not be started")
        return 126

    code = result.returncode
    print(f"MCP pytest exit code: {code}")

    if code != 0:
        print("MCP regression failed; raw output withheld")
        return code if code > 0 else 128 - code

    try:
        summary = qualify(result.stdout)
    except ValueError:
        print("MCP outcome qualification failed; raw output withheld")
        return 1

    print("Hosted MCP regression summary: " + json.dumps(summary, sort_keys=True))
    print(f"MCP acceptance: {EXPECTED_PASSED} passed, no skips")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        raise SystemExit(run())
    else:
        raise SystemExit("Unsupported invocation")
