import json
import re
import sys
from pathlib import Path

from gad_provisioning import docker
from native_regression import capture, project_success


ROOT = Path(__file__).resolve().parents[2]
BROWSERS = ("chromium", "firefox", "webkit")

ARGUMENTS = [
    "integration_tests/gad",
    "-q", "-n", "0",
    "--browser", "chromium",
    "--browser", "firefox",
    "--browser", "webkit",
    "--tracing", "off",
    "--video", "off",
    "--screenshot", "off",
    "--color=no",
]

COLLECTION_SUMMARY = re.compile(
    r"([0-9]+) tests? collected in [0-9]+(?:\.[0-9]+)?s"
)

BROWSER_PARAMETER = re.compile(
    r"(?<![a-zA-Z0-9_])(chromium|firefox|webkit)(?![a-zA-Z0-9_])"
)


def project_collection(output):
    lines = [line.strip() for line in output.splitlines() if line.strip()]

    if not lines:
        raise ValueError("Missing collection evidence")

    summary = COLLECTION_SUMMARY.fullmatch(lines[-1].strip(" ="))

    if summary is None:
        raise ValueError("Unsupported collection summary")

    node_ids = [
        line for line in lines
        if line.startswith("integration_tests/gad/") and "::" in line
    ]

    count = int(summary.group(1))

    if count != len(node_ids) or len(set(node_ids)) != count:
        raise ValueError("Collection count reconciliation failed")

    counts = dict.fromkeys(BROWSERS, 0)
    independent = 0

    for node_id in node_ids:
        parameters = node_id.partition("[")[2]
        matches = set(BROWSER_PARAMETER.findall(parameters))

        if len(matches) > 1:
            raise ValueError("Ambiguous browser parameter")

        if matches:
            counts[matches.pop()] += 1
        else:
            independent += 1

    if not all(counts.values()):
        raise ValueError("Incomplete cross-browser coverage")

    return {
        "collected": count,
        "browser_cases": counts,
        "browser_independent": independent,
    }


def verify_clean(stage):
    try:
        sys.path.insert(0, str(ROOT))

        from exercises.gad.environment import (
            RECOVERY_DIRECTORY, RUN_LABEL,
        )

        owned = docker(
            "container", "ls", "--all", "--no-trunc",
            "--filter", f"label={RUN_LABEL}",
            "--format", "{{.ID}}",
        )

        records = (
            RECOVERY_DIRECTORY.exists()
            and any(RECOVERY_DIRECTORY.iterdir())
        )

        if owned or records:
            print(f"GAD resource cleanup {stage}: FAILED")
            return False

    except Exception:
        print(f"GAD resource inspection {stage}: FAILED")
        return False

    print(f"GAD resource cleanup {stage}: VERIFIED")
    return True


def self_test():
    sample = "\n".join([
        "RAW_GAD_COLLECTION_SENTINEL",
        "integration_tests/gad/test_sample.py::test_case[chromium]",
        "integration_tests/gad/test_sample.py::test_case[firefox]",
        "integration_tests/gad/test_sample.py::test_case[webkit]",
        "integration_tests/gad/test_sample.py::test_independent",
        "4 tests collected in 0.25s",
    ])

    projected = project_collection(sample)

    if projected["collected"] != 4 or projected["browser_independent"] != 1:
        raise SystemExit("GAD collection projection failed")

    for invalid in (
        sample.replace("4 tests collected", "5 tests collected"),
        sample.replace("[webkit]", "[other]"),
    ):
        try:
            project_collection(invalid)
        except ValueError:
            pass
        else:
            raise SystemExit("Invalid GAD collection evidence accepted")

    print("GAD regression collection self-test: PASS")


def execute():
    print("Starting sequential GAD collection", flush=True)

    collection = capture([
        sys.executable, "-m", "pytest",
        *ARGUMENTS, "--collect-only",
    ])

    print(f"GAD collection exit code: {collection.returncode}")

    if collection.returncode != 0:
        print("GAD collection failed; raw output withheld")
        return collection.returncode if collection.returncode > 0 else 1

    try:
        collected = project_collection(collection.stdout)
    except ValueError:
        print("GAD collection evidence rejected; raw output withheld")
        return 1

    print("GAD collection summary: " + json.dumps(collected, sort_keys=True))

    print("Starting sequential GAD cross-browser regression", flush=True)

    result = capture([
        sys.executable, "-m", "pytest",
        *ARGUMENTS, "-rs",
    ])

    code = result.returncode

    print(f"GAD pytest exit code: {code}")

    if code != 0:
        print("GAD regression failed; raw output withheld")
        return code if code > 0 else 128 - code

    try:
        summary = project_success(result.stdout)

        if (
            summary["passed"] != collected["collected"]
            or summary["skipped"] != 0
            or summary["warnings"] != 0
        ):
            raise ValueError("Unexpected GAD regression outcomes")

    except ValueError:
        print("GAD outcome qualification failed; raw output withheld")
        return 1

    print("Hosted GAD regression summary: " + json.dumps(summary, sort_keys=True))

    return 0


def run():
    if not verify_clean("before regression"):
        return 1

    try:
        code = execute()
    except OSError:
        print("GAD process could not be started")
        code = 126

    cleanup_ok = verify_clean("after regression")

    if not cleanup_ok:
        return code or 1

    if code == 0:
        print("Sequential hosted GAD regression: PASS")

    return code


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        raise SystemExit(run())
    else:
        raise SystemExit("Unsupported invocation")
