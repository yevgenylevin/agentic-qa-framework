"""Inspect or explicitly recover one interrupted disposable GAD run."""

import argparse
import sys

from exercises.gad.environment import (
    _CONTAINER_ID,
    _DAEMON_ID,
    _IMAGE_ID,
    _LOCAL_DOCKER_ENDPOINT,
    _RUN_ID,
    DisposableGad,
    GadError,
)
from exercises.structured_data.json_defensive_parsing import ResponseValidationError
from exercises.structured_data.json_strict_parsing import parse_json_strict


def _recorded_environment(run_id: str) -> DisposableGad:
    if not _RUN_ID.fullmatch(run_id):
        raise GadError("Expected a full disposable GAD run ID")
    environment = DisposableGad()
    environment.run_id = run_id
    try:
        path = environment._recovery_path
        if path.is_symlink() or not path.is_file():
            raise GadError("Missing or invalid GAD recovery record")
        record = parse_json_strict(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ResponseValidationError):
        raise GadError("Unreadable or malformed GAD recovery record") from None
    if not isinstance(record, dict) or set(record) != {
        "run_id", "docker_endpoint", "daemon_id", "image", "image_id", "platform", "container_id",
    }:
        raise GadError("Malformed GAD recovery record")
    endpoint, daemon_id = record["docker_endpoint"], record["daemon_id"]
    image_id, container_id = record["image_id"], record["container_id"]
    if (
        record["run_id"] != run_id
        or not isinstance(endpoint, str) or not _LOCAL_DOCKER_ENDPOINT.fullmatch(endpoint)
        or not isinstance(daemon_id, str) or not _DAEMON_ID.fullmatch(daemon_id)
        or not isinstance(image_id, str) or not _IMAGE_ID.fullmatch(image_id)
        or (container_id is not None
            and (not isinstance(container_id, str) or not _CONTAINER_ID.fullmatch(container_id)))
    ):
        raise GadError("Malformed or mismatched GAD recovery identity")
    if (record["image"], record["platform"]) != (environment.image, environment.platform):
        raise GadError("GAD recovery image or platform differs from the current Compose pin")
    environment._bind_local_docker()
    if environment._docker_host != endpoint or environment._docker_daemon_id() != daemon_id:
        raise GadError("GAD recovery Docker endpoint or daemon differs from the recorded one")
    environment._daemon_id = daemon_id
    environment._id = container_id
    environment._image_id = image_id
    return environment


def _inspect_owned_container(environment: DisposableGad) -> str | None:
    try:
        record = environment._owned(missing_ok=True)
        if record is None:
            if environment._id is not None and environment._inspect("container", environment.name, missing_ok=True):
                raise GadError("Recorded GAD container ID is absent but its name now exists")
            return None

        state = record["State"]
        if (
            record["HostConfig"].get("Privileged") is not False
            or any(key.startswith("com.docker.compose.") for key in record["Config"]["Labels"])
            or state.get("Status") not in ("created", "exited", "running")
            or state.get("Running") is not (state["Status"] == "running")
            or set(record["NetworkSettings"].get("Networks") or {}) - {"bridge"}
        ):
            raise GadError("GAD recovery container isolation or state could not be verified")
        environment._verify_isolation(record, allow_stopped=True)
        return record["Id"]
    except (KeyError, TypeError, AttributeError, ValueError):
        raise GadError("Docker returned malformed GAD recovery inspection data") from None


def inspect_run(run_id: str) -> str | None:
    """Return the verified full container ID, or None if no container was found."""
    return _inspect_owned_container(_recorded_environment(run_id))


def remove_run(run_id: str, container_id: str, *, confirmed_terminated: bool) -> bool:
    """Remove the inspected container once after fresh verification."""
    if confirmed_terminated is not True:
        raise GadError("Confirm that the owning execution has terminated before GAD recovery")
    if not _CONTAINER_ID.fullmatch(container_id):
        raise GadError("Expected the full container ID from GAD recovery inspection")
    environment = _recorded_environment(run_id)
    if environment._id not in (None, container_id):
        raise GadError("The inspected container ID differs from the recorded GAD container")
    verified_id = _inspect_owned_container(environment)
    if verified_id is None:
        return False
    if verified_id != container_id:
        raise GadError("The container ID has changed since GAD recovery inspection")
    if environment._id is None:
        environment._id = verified_id
        environment._write_recovery_record()
    environment._docker("rm", "--force", verified_id)
    # Retain the record so a later request can verify absence by the same full ID.
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect_parser = commands.add_parser("inspect", help="Verify ownership without changes")
    inspect_parser.add_argument("run_id")
    remove_parser = commands.add_parser("remove", help="Remove one freshly verified container")
    remove_parser.add_argument("run_id")
    remove_parser.add_argument("--container-id", required=True, help="Full ID from inspection")
    remove_parser.add_argument(
        "--confirm-terminated", action="store_true",
        help="Confirm you independently verified that the owning execution has terminated",
    )
    args = parser.parse_args()
    try:
        if args.command == "inspect":
            identifier = inspect_run(args.run_id)
            print(f"Verified container: {identifier}" if identifier else "No container found; evidence retained.")
        else:
            removed = remove_run(args.run_id, args.container_id, confirmed_terminated=args.confirm_terminated)
            print("Verified container removed." if removed else "No container found; evidence retained.")
    except GadError as error:
        print(f"GAD recovery refused: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
