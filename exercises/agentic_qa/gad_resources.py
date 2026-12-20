"""Read-only inspection of disposable GAD resources on a trusted local daemon."""

from collections.abc import Mapping
from pathlib import Path
from stat import S_ISDIR
from typing import Protocol, Self

from pydantic import model_validator

from exercises.gad.environment import (
    CONTAINER_NAME_PREFIX,
    RECOVERY_DIRECTORY,
    RUN_LABEL,
    DisposableGad,
    GadError,
    _CONTAINER_ID,
    _DAEMON_ID,
    _LOCAL_DOCKER_ENDPOINT,
)

from .contracts import _Contract


class GadResourceInventory(_Contract):
    endpoint: str
    daemon_id: str
    has_containers: bool
    has_recovery_records: bool

    @model_validator(mode="after")
    def _validate_binding(self) -> Self:
        if not _LOCAL_DOCKER_ENDPOINT.fullmatch(self.endpoint) or not _DAEMON_ID.fullmatch(
            self.daemon_id
        ):
            raise ValueError("Invalid local GAD Docker binding.")
        return self


class GadResourceInspector(Protocol):
    def inspect(self, repository_root: Path, environment: Mapping[str, str]) -> GadResourceInventory:
        ...


class LocalGadResourceInspector:
    """Inspect marked containers and recovery evidence without acquiring resources."""

    def inspect(self, repository_root: Path, environment: Mapping[str, str]) -> GadResourceInventory:
        if repository_root.resolve() != RECOVERY_DIRECTORY.parent.resolve():
            raise GadError("GAD inventory requires the fixture checkout")
        docker = DisposableGad()
        docker._bind_local_docker(environment)
        daemon_id = docker._docker_daemon_id()
        has_containers = False
        for selector in (f"label={RUN_LABEL}", f"name={CONTAINER_NAME_PREFIX}"):
            output = docker._docker(
                "container", "ls", "--all", "--no-trunc", "--filter", selector, "--format", "{{.ID}}",
            )
            if output is None or any(not _CONTAINER_ID.fullmatch(line) for line in output.splitlines()):
                raise GadError("GAD container inventory was inconclusive")
            has_containers = has_containers or bool(output)
        has_records = _has_recovery_evidence(RECOVERY_DIRECTORY)
        if docker._docker_daemon_id() != daemon_id:
            raise GadError("GAD Docker daemon changed during inventory")
        return GadResourceInventory(
            endpoint=docker._docker_host,
            daemon_id=daemon_id,
            has_containers=has_containers,
            has_recovery_records=has_records,
        )


def _has_recovery_evidence(directory: Path) -> bool:
    try:
        mode = directory.lstat().st_mode
    except FileNotFoundError:
        return False
    if not S_ISDIR(mode) or directory.is_symlink() or directory.is_junction():
        raise GadError("GAD recovery inventory was inconclusive")
    return next(directory.iterdir(), None) is not None
