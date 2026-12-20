"""Authorize a bounded execution of an existing pytest regression profile."""

import os
from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path
from types import MappingProxyType
from typing import Annotated, Protocol, Self
from uuid import UUID

from pydantic import UUID4, Field, ValidationError, model_validator
from pydantic_core import PydanticSerializationError

from .contracts import _Contract
from .controller import WorkflowControlError, WorkflowTransitionController
from .persistence import CheckpointError
from .process_runner import (
    ProcessInvocation,
    ProcessOutcome,
    ProcessRunner,
    ProcessStatus,
    _validate_native_exit_code,
)
from .tool_contracts import RegressionToolProposal, pytest_regression_args
from .workflow import WorkflowPhase, WorkflowStatus

_REPORT_FLAGS = ("--qa-report", "--qa-persist-report", "--qa-failure-evidence")
_RUNTIME_ENVIRONMENT = frozenset(
    {
        "PATH", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATHEXT",
        "TEMP", "TMP", "TMPDIR", "HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA",
        "LANG", "LC_ALL", "LC_CTYPE", "XDG_CACHE_HOME", "PLAYWRIGHT_BROWSERS_PATH",
    }
)


class PytestExecutionLimits(_Contract):
    """Application-owned limits for one sequential execution session."""

    max_attempts: Annotated[int, Field(ge=0)]
    timeout_seconds: Annotated[float, Field(gt=0, allow_inf_nan=False)]


class PytestExecutionAuthorization(_Contract):
    """A decision for one invocation, issued by the trusted application."""

    authorization_id: UUID4
    workflow_id: UUID4
    source_revision: Annotated[int, Field(ge=0)]
    proposal: RegressionToolProposal
    approved: bool


class PytestAuthorizationSource(Protocol):
    """Look up a pytest authorization independently of workflow transition approvals."""

    def lookup(self, authorization_id: UUID) -> PytestExecutionAuthorization | None:
        ...


class PytestRejectionKind(StrEnum):
    INVALID_PROPOSAL = "invalid_proposal"
    WORKFLOW_UNAVAILABLE = "workflow_unavailable"
    WORKFLOW_NOT_EXECUTING = "workflow_not_executing"
    AUTHORIZATION_REQUIRED = "authorization_required"
    AUTHORIZATION_NOT_FOUND = "authorization_not_found"
    AUTHORIZATION_DENIED = "authorization_denied"
    AUTHORIZATION_MISMATCH = "authorization_mismatch"
    AUTHORIZATION_STALE = "authorization_stale"
    AUTHORIZATION_REUSED = "authorization_reused"
    AUTHORIZATION_LOOKUP_FAILED = "authorization_lookup_failed"
    ATTEMPT_LIMIT = "attempt_limit"
    EXECUTION_IN_PROGRESS = "execution_in_progress"
    RECONCILIATION_REQUIRED = "reconciliation_required"


class PytestExecutionRejected(ValueError):
    """A sanitized rejection before an execution attempt was reserved."""

    def __init__(self, kind: PytestRejectionKind) -> None:
        self.kind = kind
        super().__init__(f"Pytest execution rejected ({kind.value}).")


class PytestExecutionResult(_Contract):
    """Native process status for one attempt, without a report or workflow verdict."""

    attempt: Annotated[int, Field(gt=0)]
    status: ProcessStatus
    native_exit_code: int | None
    reconciliation_required: bool

    @model_validator(mode="after")
    def _validate_completion(self) -> Self:
        _validate_native_exit_code(self.status, self.native_exit_code)
        return self


class PytestExecutionAdapter:
    """Run one invocation at a time. Attempt and reconciliation state are session-local."""

    def __init__(
        self,
        workflow: WorkflowTransitionController,
        *,
        authorizations: PytestAuthorizationSource,
        runner: ProcessRunner,
        limits: PytestExecutionLimits,
        python_executable: Path,
        repository_root: Path,
        environment: Mapping[str, str] | None = None,
    ) -> None:
        if not python_executable.is_absolute() or not repository_root.is_absolute():
            raise ValueError("Pytest execution requires absolute application-owned paths.")
        self._workflow = workflow
        self._authorizations = authorizations
        self._runner = runner
        self._limits = limits
        self._python = python_executable
        self._root = repository_root
        source = os.environ if environment is None else environment
        self._environment = MappingProxyType(
            {name: value for name, value in source.items() if name.upper() in _RUNTIME_ENVIRONMENT}
        )
        self._attempts_used = 0
        self._used_authorizations: set[UUID] = set()
        self._in_progress = False
        self._reconciliation_required = False

    @property
    def attempts_used(self) -> int:
        return self._attempts_used

    def execute(
        self,
        proposal: RegressionToolProposal | Mapping[str, object],
        *,
        authorization_id: UUID | None = None,
    ) -> PytestExecutionResult:
        if self._in_progress:
            raise PytestExecutionRejected(PytestRejectionKind.EXECUTION_IN_PROGRESS)
        if self._reconciliation_required:
            raise PytestExecutionRejected(PytestRejectionKind.RECONCILIATION_REQUIRED)

        self._in_progress = True
        try:
            return self._execute(_validate_proposal(proposal), authorization_id)
        finally:
            self._in_progress = False

    def _execute(
        self, proposal: RegressionToolProposal, authorization_id: UUID | None
    ) -> PytestExecutionResult:
        verified_id = self._authorize(proposal, authorization_id)
        if self._attempts_used >= self._limits.max_attempts:
            raise PytestExecutionRejected(PytestRejectionKind.ATTEMPT_LIMIT)

        invocation = ProcessInvocation(
            argv=(str(self._python), *pytest_regression_args(proposal), *_REPORT_FLAGS),
            cwd=self._root,
            environment=self._environment,
            timeout_seconds=self._limits.timeout_seconds,
        )
        self._attempts_used += 1
        self._used_authorizations.add(verified_id)

        # An interrupted or malformed runner response cannot establish cleanup.
        self._reconciliation_required = True
        outcome = self._run(invocation)
        self._reconciliation_required = not outcome.cleanup_confirmed
        return PytestExecutionResult(
            attempt=self._attempts_used,
            status=outcome.status,
            native_exit_code=outcome.native_exit_code,
            reconciliation_required=self._reconciliation_required,
        )

    def _authorize(self, proposal: RegressionToolProposal, authorization_id: UUID | None) -> UUID:
        try:
            checkpoint = self._workflow.recover()
        except (CheckpointError, WorkflowControlError):
            pass
        else:
            if (
                checkpoint.state.phase is not WorkflowPhase.EXECUTION
                or checkpoint.state.status is not WorkflowStatus.ACTIVE
            ):
                raise PytestExecutionRejected(PytestRejectionKind.WORKFLOW_NOT_EXECUTING)
            if authorization_id is None:
                raise PytestExecutionRejected(PytestRejectionKind.AUTHORIZATION_REQUIRED)
            if type(authorization_id) is not UUID or authorization_id.version != 4:
                raise PytestExecutionRejected(PytestRejectionKind.AUTHORIZATION_MISMATCH)
            if authorization_id in self._used_authorizations:
                raise PytestExecutionRejected(PytestRejectionKind.AUTHORIZATION_REUSED)
            authorization = self._lookup(authorization_id)
            if (
                authorization.authorization_id != authorization_id
                or authorization.workflow_id != checkpoint.workflow_id
                or authorization.proposal != proposal
            ):
                raise PytestExecutionRejected(PytestRejectionKind.AUTHORIZATION_MISMATCH)
            if authorization.source_revision != checkpoint.revision:
                raise PytestExecutionRejected(PytestRejectionKind.AUTHORIZATION_STALE)
            if not authorization.approved:
                raise PytestExecutionRejected(PytestRejectionKind.AUTHORIZATION_DENIED)
            return authorization.authorization_id
        raise PytestExecutionRejected(PytestRejectionKind.WORKFLOW_UNAVAILABLE)

    def _lookup(self, authorization_id: UUID) -> PytestExecutionAuthorization:
        try:
            authorization = self._authorizations.lookup(authorization_id)
        except Exception:
            pass
        else:
            if authorization is None:
                raise PytestExecutionRejected(PytestRejectionKind.AUTHORIZATION_NOT_FOUND)
            if type(authorization) is not PytestExecutionAuthorization:
                raise PytestExecutionRejected(PytestRejectionKind.AUTHORIZATION_MISMATCH)
            try:
                return PytestExecutionAuthorization.model_validate(
                    authorization.model_dump(warnings="error")
                )
            except (ValidationError, PydanticSerializationError):
                pass
            raise PytestExecutionRejected(PytestRejectionKind.AUTHORIZATION_MISMATCH)
        raise PytestExecutionRejected(PytestRejectionKind.AUTHORIZATION_LOOKUP_FAILED)

    def _run(self, invocation: ProcessInvocation) -> ProcessOutcome:
        try:
            outcome = self._runner.run(invocation)
            if type(outcome) is ProcessOutcome:
                return ProcessOutcome.model_validate(dict(outcome))
        except Exception:
            pass
        return ProcessOutcome(status=ProcessStatus.SUPERVISION_FAILED, cleanup_confirmed=False)


def _validate_proposal(proposal: RegressionToolProposal | Mapping[str, object]) -> RegressionToolProposal:
    if isinstance(proposal, (RegressionToolProposal, Mapping)):
        try:
            return RegressionToolProposal.model_validate(dict(proposal), strict=True)
        except ValidationError:
            pass
    raise PytestExecutionRejected(PytestRejectionKind.INVALID_PROPOSAL)
