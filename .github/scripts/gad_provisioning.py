import json
import re
import subprocess
import sys
from pathlib import Path
from time import monotonic

from native_regression import capture


ENDPOINT = "unix:///var/run/docker.sock"

PHASES = (
    "Pinned GAD image: VERIFIED",
    "GAD ownership and loopback isolation: VERIFIED",
    "GAD HTTP readiness: VERIFIED",
    "GAD recovery evidence: VERIFIED",
    "GAD default dataset: VERIFIED",
    "Owned container and recovery evidence cleanup: VERIFIED",
)

IMAGE_ID = re.compile(r"Verified GAD image ID: (sha256:[a-f0-9]{64})")


def require(condition):
    if not condition:
        raise RuntimeError("GAD provisioning qualification failed")


def docker(*arguments, timeout=20):
    return subprocess.run(
        ["docker", "--host", ENDPOINT, *arguments],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=True,
    ).stdout.strip()


def provision():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

    from exercises.gad.dataset import DefaultDataset
    from exercises.gad.environment import (
        DisposableGad, RECOVERY_DIRECTORY, RUN_LABEL,
    )

    gad = DisposableGad()

    require(gad.platform == "linux/amd64")

    docker(
        "pull", "--platform", gad.platform, gad.image,
        timeout=180,
    )

    image, = json.loads(docker("image", "inspect", gad.image))
    image_id = image["Id"]

    require(re.fullmatch(r"sha256:[a-f0-9]{64}", image_id))
    require(gad.image in image["RepoDigests"])
    require(f'{image["Os"]}/{image["Architecture"]}' == gad.platform)

    print(f"Verified GAD image ID: {image_id}", flush=True)
    print(PHASES[0], flush=True)

    recovery_path = RECOVERY_DIRECTORY / f"{gad.run_id}.json"

    require(not recovery_path.exists())

    with gad:
        gad.verify_ownership()

        print(PHASES[1], flush=True)
        print(PHASES[2], flush=True)

        record = json.loads(recovery_path.read_text(encoding="utf-8"))

        container_id = record["container_id"]

        require(re.fullmatch(r"[a-f0-9]{64}", container_id))
        require(record["run_id"] == gad.run_id)
        require(record["docker_endpoint"] == ENDPOINT)
        require(record["daemon_id"] == docker("info", "--format", "{{.ID}}"))
        require(record["image"] == gad.image)
        require(record["image_id"] == image_id)
        require(record["platform"] == gad.platform)

        container, = json.loads(
            docker("container", "inspect", container_id)
        )

        require(container["Id"] == container_id)
        require(container["Image"] == image_id)
        require(container["Name"] == f"/{gad.name}")
        require(
            container["Config"]["Labels"][RUN_LABEL] == gad.run_id
        )

        print(PHASES[3], flush=True)

        dataset = DefaultDataset(gad)
        dataset.verify()
        dataset.require_ready()

        print(PHASES[4], flush=True)

    require(not recovery_path.exists())

    require(not docker(
        "container", "ls", "--all", "--no-trunc",
        "--filter", f"id={container_id}",
        "--format", "{{.ID}}",
    ))

    require(not docker(
        "container", "ls", "--all", "--no-trunc",
        "--filter", f"label={RUN_LABEL}={gad.run_id}",
        "--format", "{{.ID}}",
    ))

    print(PHASES[5], flush=True)


def project(output):
    lines = output.splitlines()

    markers = tuple(line for line in lines if line in PHASES)

    identities = [
        match.group(1)
        for line in lines
        if (match := IMAGE_ID.fullmatch(line))
    ]

    if markers != PHASES or len(identities) != 1:
        raise ValueError("Incomplete provisioning evidence")

    return identities[0]


def self_test():
    synthetic_id = "sha256:" + "a" * 64

    sample = "\n".join([
        "RAW_GAD_DISCLOSURE_SENTINEL",
        f"Verified GAD image ID: {synthetic_id}",
        *PHASES,
    ])

    require(project(sample) == synthetic_id)

    for invalid in (
        sample.replace(PHASES[-1], ""),
        sample.replace(synthetic_id, "invalid"),
    ):
        try:
            project(invalid)
        except ValueError:
            pass
        else:
            raise SystemExit("Invalid evidence was accepted")

    print("GAD provisioning output self-test: PASS")


def run():
    started = monotonic()

    result = capture([
        sys.executable, str(Path(__file__).resolve()), "--child"
    ])

    code = result.returncode

    print(f"GAD provisioning process exit code: {code}")

    if code != 0:
        for phase in PHASES:
            if phase in result.stdout.splitlines():
                print(phase)

        print("GAD provisioning failed; raw output withheld")

        return code if code > 0 else 128 - code

    try:
        image_id = project(result.stdout)
    except ValueError:
        print("GAD evidence qualification failed; raw output withheld")
        return 1

    print(f"Verified GAD image ID: {image_id}")

    for phase in PHASES:
        print(phase)

    print(f"GAD provisioning duration: {monotonic() - started:.2f} seconds")
    print("Hosted GAD provisioning and readiness: PASS")

    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif sys.argv[1:] == ["--child"]:
        provision()
    elif not sys.argv[1:]:
        raise SystemExit(run())
    else:
        raise SystemExit("Unsupported invocation")
