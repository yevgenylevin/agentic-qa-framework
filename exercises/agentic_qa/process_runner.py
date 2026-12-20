"""Bounded direct-child process supervision for manually supervised local runs."""

import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Protocol, Self

from pydantic import model_validator

from .contracts import _Contract


@dataclass(frozen=True, slots=True)
class ProcessInvocation:
    """Application-owned invocation sent only to the trusted process runner."""

    argv: tuple[str, ...]
    cwd: Path
    environment: Mapping[str, str]
    timeout_seconds: float


class ProcessStatus(StrEnum):
    COMPLETED = "completed"
    LAUNCH_FAILED = "launch_failed"
    TIMED_OUT = "timed_out"
    SUPERVISION_FAILED = "supervision_failed"


def _validate_native_exit_code(status: ProcessStatus, native_exit_code: int | None) -> None:
    if (status is ProcessStatus.COMPLETED) != (native_exit_code is not None):
        raise ValueError("A native exit code is required only for completed processes.")


class ProcessOutcome(_Contract):
    """Process facts without native output or internal diagnostics."""

    status: ProcessStatus
    native_exit_code: int | None = None
    cleanup_confirmed: bool

    @model_validator(mode="after")
    def _validate_completion(self) -> Self:
        _validate_native_exit_code(self.status, self.native_exit_code)
        return self


class ProcessRunner(Protocol):
    """A trusted runner that reports process-tree cleanup only when established."""

    def run(self, invocation: ProcessInvocation) -> ProcessOutcome:
        ...


class DirectChildRunner:
    """Supervise the immediate child locally. Descendants require manual reconciliation."""

    def run(self, invocation: ProcessInvocation) -> ProcessOutcome:
        try:
            child = subprocess.Popen(
                invocation.argv,
                cwd=invocation.cwd,
                env=invocation.environment,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                shell=False,
            )
        except OSError:
            return ProcessOutcome(status=ProcessStatus.LAUNCH_FAILED, cleanup_confirmed=True)

        try:
            code = child.wait(timeout=invocation.timeout_seconds)
        except subprocess.TimeoutExpired:
            _stop_child(child)
            return ProcessOutcome(status=ProcessStatus.TIMED_OUT, cleanup_confirmed=False)
        except BaseException:
            _stop_child(child)
            raise

        return ProcessOutcome(
            status=ProcessStatus.COMPLETED, native_exit_code=code, cleanup_confirmed=False
        )


def _stop_child(child: subprocess.Popen) -> None:
    try:
        child.kill()
    except OSError:
        pass
    try:
        child.wait(timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        pass
