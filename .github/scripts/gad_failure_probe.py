import json
import os
import re
import signal
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from time import monotonic, sleep

from gad_regression import verify_clean
from gad_provisioning import docker, require
from native_regression import capture


ROOT = Path(__file__).resolve().parents[2]

SENTINEL = "CI_GAD_FAILURE_DISCLOSURE_SENTINEL"

FAILURE_SUMMARY = re.compile(
    r"1 failed, 1 passed in [0-9]+(?:\.[0-9]+)?s"
    r"(?: \([0-9]+:[0-9]{2}:[0-9]{2}\))?"
)


def expected_failure(output):
    lines = [line.strip() for line in output.splitlines() if line.strip()]

    return bool(
        lines
        and FAILURE_SUMMARY.fullmatch(lines[-1].strip(" ="))
        and f"AssertionError: {SENTINEL}" in output
    )


def assertion_probe():
    if not verify_clean("before assertion probe"):
        return False

    with TemporaryDirectory(
        prefix="ci_gad_failure_",
        dir=ROOT / "integration_tests" / "gad",
    ) as directory:
        test_file = Path(directory) / "test_expected_failure.py"

        test_file.write_text(
            "def test_01_expected_failure(synthetic_account):\n"
            "    assert synthetic_account.role_id == 2\n"
            f"    assert False, '{SENTINEL}'\n"
            "\n"
            "def test_02_restored_dataset(gad_dataset):\n"
            "    gad_dataset.require_ready()\n"
            "    gad_dataset.verify()\n",
            encoding="utf-8",
        )

        result = capture([
            sys.executable, "-m", "pytest",
            str(test_file),
            "-q", "-n", "0",
            "--browser", "chromium",
            "--tracing", "off",
            "--video", "off",
            "--screenshot", "off",
            "--tb=short", "--color=no",
        ])

    print(f"Controlled GAD pytest exit code: {result.returncode}")

    cleanup_ok = verify_clean("after assertion probe")

    if (
        result.returncode != 1
        or not expected_failure(result.stdout)
        or not cleanup_ok
    ):
        return False

    print("Controlled GAD assertion failure: VERIFIED")
    print("Dataset restoration after assertion failure: VERIFIED")

    return True


def interruption_child(marker):
    sys.path.insert(0, str(ROOT))

    from exercises.gad.environment import DisposableGad

    with DisposableGad() as environment:
        temporary_marker = marker.with_suffix(".tmp")

        temporary_marker.write_text(
            json.dumps({
                "pid": os.getpid(),
                "run_id": environment.run_id,
            }),
            encoding="utf-8",
        )

        temporary_marker.replace(marker)

        Event().wait()


def interruption_probe():
    if not verify_clean("before interruption probe"):
        return False

    sys.path.insert(0, str(ROOT))

    from exercises.gad.environment import (
        GadError, RECOVERY_DIRECTORY, RUN_LABEL,
    )
    from exercises.gad.recovery import inspect_run, remove_run

    with TemporaryDirectory(prefix="qa-gad-interruption-") as directory:
        marker = Path(directory) / "ready.json"

        owner = subprocess.Popen(
            [
                sys.executable,
                str(Path(__file__).resolve()),
                "--interruption-child",
                str(marker),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        try:
            deadline = monotonic() + 90

            while (
                not marker.exists()
                and owner.poll() is None
                and monotonic() < deadline
            ):
                sleep(0.25)

            require(marker.is_file())
            require(owner.poll() is None)

            ready = json.loads(marker.read_text(encoding="utf-8"))

            require(ready["pid"] == owner.pid)

            run_id = ready["run_id"]

            require(re.fullmatch(r"[a-f0-9]{32}", run_id))

            container_id = inspect_run(run_id)

            require(container_id is not None)
            require(re.fullmatch(r"[a-f0-9]{64}", container_id))

            print("Dedicated interruption process ownership: VERIFIED")

            owner.kill()

            require(owner.wait(timeout=10) == -signal.SIGKILL)

            print("Dedicated process termination: VERIFIED")

            require(inspect_run(run_id) == container_id)

            print("Post-interruption recovery identity: VERIFIED")

            try:
                remove_run(
                    run_id,
                    container_id,
                    confirmed_terminated=False,
                )
            except GadError:
                pass
            else:
                raise RuntimeError("Unconfirmed recovery was accepted")

            require(inspect_run(run_id) == container_id)

            print("Unconfirmed recovery refusal: VERIFIED")

            require(remove_run(
                run_id,
                container_id,
                confirmed_terminated=True,
            ))

            require(inspect_run(run_id) is None)

            require(not docker(
                "container", "ls", "--all", "--no-trunc",
                "--filter", f"label={RUN_LABEL}",
                "--format", "{{.ID}}",
            ))

            recovery_path = RECOVERY_DIRECTORY / f"{run_id}.json"

            require(recovery_path.is_file())

            retained = json.loads(
                recovery_path.read_text(encoding="utf-8")
            )

            require(retained["container_id"] == container_id)

            require(
                set(RECOVERY_DIRECTORY.iterdir()) == {recovery_path}
            )

            print("Explicit owned-container recovery: VERIFIED")
            print("Recovered container absence: VERIFIED")
            print("Recovery evidence retained: VERIFIED")

        finally:
            if owner.poll() is None:
                owner.send_signal(signal.SIGINT)

                try:
                    owner.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    owner.kill()
                    owner.wait(timeout=10)

    return True


def self_test():
    sample = (
        f"AssertionError: {SENTINEL}\n"
        "1 failed, 1 passed in 2.50s"
    )

    require(expected_failure(sample))
    require(not expected_failure(sample.replace(SENTINEL, "other")))
    require(not expected_failure(sample.replace("1 passed", "2 passed")))
    require(not expected_failure(sample.replace("1 failed", "1 error")))

    print("GAD controlled failure output self-test: PASS")


def run():
    try:
        if not assertion_probe():
            print("GAD assertion qualification failed; raw output withheld")
            return 70

        if not interruption_probe():
            print("GAD interruption qualification failed; raw output withheld")
            return 71

    except Exception:
        print("Controlled GAD experiment failed; raw output withheld")
        return 72

    print("Controlled GAD failure and recovery qualification: VERIFIED")
    print("Propagating expected assertion failure exit code: 1")

    return 1


if __name__ == "__main__":
    arguments = sys.argv[1:]

    if arguments == ["--self-test"]:
        self_test()
    elif len(arguments) == 2 and arguments[0] == "--interruption-child":
        interruption_child(Path(arguments[1]))
    elif not arguments:
        raise SystemExit(run())
    else:
        raise SystemExit("Unsupported invocation")
