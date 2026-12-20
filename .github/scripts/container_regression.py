import json
import re
import sys

from native_regression import capture, project_success


def docker_checked(*arguments):
    result = capture(["docker", *arguments])

    if result.returncode != 0:
        raise RuntimeError("Docker command failed")

    return result.stdout.strip()


def inspect_container(container_id):
    return json.loads(
        docker_checked("container", "inspect", container_id)
    )[0]


def verify_resources(container_id, image_id):
    details = inspect_container(container_id)
    config = details["HostConfig"]

    expected = {
        "NanoCpus": 2_000_000_000,
        "Memory": 3_221_225_472,
        "MemorySwap": 3_221_225_472,
        "ShmSize": 536_870_912,
        "NetworkMode": "none",
        "IpcMode": "private",
        "Init": True,
        "Privileged": False,
    }

    if details["Image"] != image_id:
        raise ValueError("Container image identity mismatch")

    if any(config.get(key) != value for key, value in expected.items()):
        raise ValueError("Container resource contract mismatch")

    if details["Mounts"]:
        raise ValueError("Unexpected container mounts")

    if details["State"]["Status"] != "created":
        raise ValueError("Unexpected initial container state")

    print("Container resource budget: PASS")
    print("CPU limit: 2")
    print("Memory limit: 3221225472 bytes")
    print("Combined memory and swap limit: 3221225472 bytes")
    print("Shared memory limit: 536870912 bytes")
    print("Container networking: none")
    print("External mounts: 0")


def execute_regression(container_id, failure_probe=False):
    if failure_probe:
        print("Starting controlled container assertion failure probe", flush=True)
    else:
        print("Starting container regression: two xdist workers", flush=True)

    result = capture([
        "docker", "container", "start", "--attach", container_id,
    ])

    state = inspect_container(container_id)["State"]

    if state["Status"] != "exited" or state["Error"]:
        raise RuntimeError("Container execution state invalid")

    code = state["ExitCode"]

    print(f"Container exit code: {code}")
    print(f"Docker attach exit code: {result.returncode}")

    if state["OOMKilled"]:
        print("Container exceeded memory budget")
        return code or 1

    print("Container OOM kill: false")

    if failure_probe:
        if (
            code != 1
            or result.returncode != 1
            or "CI_CONTAINER_FAILURE_DISCLOSURE_SENTINEL" not in result.stdout
        ):
            print("Controlled container failure qualification failed")
            return 70

        print("Controlled container assertion failure: VERIFIED")

    if code != 0:
        print("Container regression failed; raw output withheld")
        return code

    if result.returncode != 0:
        print("Docker attach failed; raw output withheld")
        return 1

    summary = project_success(result.stdout)

    print("Hosted container regression summary: " +
          json.dumps(summary, sort_keys=True))

    if (
        summary["passed"] != 2746
        or summary["skipped"] != 1
        or summary["windows_junction_skips"] != 1
        or summary["warnings"] != 0
    ):
        print("Container regression baseline mismatch")
        return 1

    print("Container regression acceptance: PASS")
    return 0


def regression_command(failure_probe):
    if not failure_probe:
        return [
            "python", "-m", "pytest",
            "-q", "-n", "2", "--dist", "load",
            "-rs", "--color=no",
        ]

    return [
        "python",
        "-c",
        """import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory(prefix="qa-container-probe-") as directory:
    test_file = Path(directory) / "test_expected_failure.py"

    test_file.write_text(
        "def test_expected_failure():\\n"
        "    assert False, 'CI_CONTAINER_FAILURE_DISCLOSURE_SENTINEL'\\n",
        encoding="utf-8",
    )

    raise SystemExit(subprocess.call(
        [sys.executable, "-m", "pytest", "-q", "-n", "0",
         "--color=no", str(test_file)],
        cwd=directory,
    ))
""",
    ]


def main(image_id, failure_probe=False):
    if not re.fullmatch(r"sha256:[a-f0-9]{64}", image_id):
        print("Invalid image identity")
        return 1

    container_id = None
    code = 1

    try:
        created_id = docker_checked(
            "container", "create",
            "--pull", "never",
            "--init",
            "--network", "none",
            "--cpus", "2",
            "--memory", "3g",
            "--memory-swap", "3g",
            "--shm-size", "512m",
            image_id,
            *regression_command(failure_probe),
        )

        if not re.fullmatch(r"[a-f0-9]{64}", created_id):
            raise ValueError("Invalid container identity")

        container_id = created_id

        verify_resources(container_id, image_id)
        code = execute_regression(container_id, failure_probe)

    except (OSError, RuntimeError, ValueError, KeyError, TypeError):
        print("Container qualification failed; raw output withheld")

    finally:
        if container_id is not None:
            try:
                docker_checked("container", "rm", "--force", container_id)
                print("Regression container cleanup: PASS")
            except (OSError, RuntimeError):
                print("Regression container cleanup: FAIL")
                code = 1

    return code


if __name__ == "__main__":
    if len(sys.argv) == 2:
        raise SystemExit(main(sys.argv[1]))

    if len(sys.argv) == 3 and sys.argv[2] == "--failure-probe":
        raise SystemExit(main(sys.argv[1], failure_probe=True))

    raise SystemExit("Unsupported invocation")
