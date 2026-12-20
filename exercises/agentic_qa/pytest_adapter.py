"""Authorize bounded execution of existing pytest regression and GAD profiles."""

import os
from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path
from types import MappingProxyType
from typing import Annotated, Protocol, Self
from uuid import UUID

from pydantic import UUID4, Field, TypeAdapter, ValidationError, model_validator
from pydantic_core import PydanticSerializationError

from exercises.diagnostics.context import RUN_ID_COLLISION_EXIT_CODE, RUN_ID_OPTION, new_identity
from exercises.diagnostics.publication_validation import (
    PublicationCollision,
    PublicationValidationError,
    require_unused_run_identity,
)
from exercises.gad.environment import EXPECTED_DAEMON_ID_ENV, EXPECTED_DOCKER_HOST_ENV

from .contracts import _Contract
from .controller import WorkflowControlError, WorkflowTransitionController
from .gad_resources import GadResourceInspector, GadResourceInventory
from .persistence import CheckpointError
from .process_runner import (
    ProcessInvocation,
    ProcessOutcome,
    ProcessRunner,
    ProcessStatus,
    _validate_native_exit_code,
)
from .report_evidence import EvidenceStatus, ReportEvidence, assess_publication, native_exit_matches_report
from .tool_contracts import GadToolProposal, PytestToolProposal, RegressionToolProposal, pytest_tool_args
from .workflow import WorkflowPhase, WorkflowStatus

_REPORT_FLAGS = ("--qa-report", "--qa-persist-report", "--qa-failure-evidence")
_RUNTIME_ENVIRONMENT = frozenset(
    {
        "PATH", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATHEXT",
        "TEMP", "TMP", "TMPDIR", "HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA",
        "LANG", "LC_ALL", "LC_CTYPE", "XDG_CACHE_HOME", "PLAYWRIGHT_BROWSERS_PATH",
    }
)
_DOCKER_SELECTION = frozenset({"DOCKER_HOST", "DOCKER_CONTEXT"})
_DOCKER_ENVIRONMENT = _DOCKER_SELECTION | {"DOCKER_CONFIG"}
_TOOL_PROPOSAL = TypeAdapter(Annotated[PytestToolProposal, Field(discriminator="operation")])


class PytestExecutionLimits(_Contract):
    """Application-owned limits for one sequential execution session."""

    max_attempts: Annotated[int, Field(ge=0)]
    timeout_seconds: Annotated[float, Field(gt=0, allow_inf_nan=False)]


class PytestExecutionAuthorization(_Contract):
    """A decision for one invocation, issued by the trusted application."""

    authorization_id: UUID4
    workflow_id: UUID4
    source_revision: Annotated[int, Field(ge=0)]
    proposal: Annotated[PytestToolProposal, Field(discriminator="operation")]
    approved: bool


class PytestAuthorizationSource(Protocol):
    """Look up a pytest authorization independently of workflow transition approvals."""

    def lookup(self, authorization_id: UUID) -> PytestExecutionAuthorization | None:
        ...


class PytestRejectionKind(StrEnum):
    INVALID_PROPOSAL = "invalid_proposal"
    WORKFLOW_UNAVAILABLE = "workflow_unavailable"
    WORKFLOW_NOT_EXECUTING = "workflow_not_executing"
    EXECUTION_SCOPE_MISMATCH = "execution_scope_mismatch"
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
    GAD_INSPECTOR_REQUIRED = "gad_inspector_required"
    GAD_INSPECTION_FAILED = "gad_inspection_failed"
    GAD_RESOURCES_UNRESOLVED = "gad_resources_unresolved"
    REPORT_RUN_COLLISION = "report_run_collision"
    REPORT_IDENTITY_UNVERIFIED = "report_identity_unverified"


class PytestExecutionRejected(ValueError):
    """A sanitized rejection before an execution attempt was reserved."""

    def __init__(self, kind: PytestRejectionKind) -> None:
        self.kind = kind
        super().__init__(f"Pytest execution rejected ({kind.value}).")


class PytestExecutionResult(_Contract):
    """Native process status and separately assessed evidence for one attempt."""

    attempt: Annotated[int, Field(gt=0)]
    status: ProcessStatus
    native_exit_code: int | None
    reconciliation_required: bool
    run_id: UUID4 | None = None
    report_evidence: ReportEvidence = ReportEvidence(status=EvidenceStatus.UNAVAILABLE)

    @model_validator(mode="after")
    def _validate_completion(self) -> Self:
        _validate_native_exit_code(self.status, self.native_exit_code)
        evidence = self.report_evidence
        if evidence.available:
            if self.run_id is None or self.status is not ProcessStatus.COMPLETED or self.native_exit_code is None:
                raise ValueError("Available report evidence requires a run ID and completed process.")
            if evidence.diagnostics is not None and evidence.diagnostics.run_id != self.run_id:
                raise ValueError("Diagnostic observations do not match the execution run identity.")
            if evidence.status in (EvidenceStatus.COMPLETE, EvidenceStatus.INCONSISTENT):
                matches = native_exit_matches_report(self.native_exit_code, evidence.outcome)
                if matches != (evidence.status is EvidenceStatus.COMPLETE):
                    raise ValueError("Report evidence status disagrees with the native exit-code comparison.")
        return self


class ExecutionScope(_Contract):
    workflow_id: UUID4
    source_revision: Annotated[int, Field(ge=0)]


class ExecutionReceipt(_Contract):
    """Application-owned session receipt, not a persistent authorization."""

    scope: ExecutionScope
    proposal: Annotated[PytestToolProposal, Field(discriminator="operation")]
    result: PytestExecutionResult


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
        gad_inspector: GadResourceInspector | None = None,
    ) -> None:
        if not python_executable.is_absolute() or not repository_root.is_absolute():
            raise ValueError("Pytest execution requires absolute application-owned paths.")
        self._workflow = workflow
        self._authorizations = authorizations
        self._runner = runner
        self._limits = limits
        self._python = python_executable
        self._root = repository_root
        self._gad_inspector = gad_inspector
        source = os.environ if environment is None else environment
        self._environment = MappingProxyType(
            {name: value for name, value in source.items() if name.upper() in _RUNTIME_ENVIRONMENT}
        )
        self._gad_environment = MappingProxyType(
            dict(self._environment)
            | {name.upper(): value for name, value in source.items() if name.upper() in _DOCKER_ENVIRONMENT}
        )
        self._attempts_used = 0
        self._used_authorizations: set[UUID] = set()
        self._in_progress = False
        self._reconciliation_required = False
        self._last_execution: ExecutionReceipt | None = None

    @property
    def attempts_used(self) -> int:
        return self._attempts_used

    @property
    def attempts_remaining(self) -> int:
        return max(0, self._limits.max_attempts - self._attempts_used)

    @property
    def reconciliation_required(self) -> bool:
        return self._reconciliation_required

    def uses_workflow(self, workflow: WorkflowTransitionController) -> bool:
        return self._workflow is workflow

    @property
    def last_execution(self) -> ExecutionReceipt | None:
        return self._last_execution

    def execute(
        self,
        proposal: PytestToolProposal | Mapping[str, object],
        *,
        authorization_id: UUID | None = None,
        expected_scope: ExecutionScope | None = None,
    ) -> PytestExecutionResult:
        if self._in_progress:
            raise PytestExecutionRejected(PytestRejectionKind.EXECUTION_IN_PROGRESS)
        if self._reconciliation_required:
            raise PytestExecutionRejected(PytestRejectionKind.RECONCILIATION_REQUIRED)

        self._in_progress = True
        try:
            return self._execute(_validate_proposal(proposal), authorization_id, expected_scope)
        finally:
            self._in_progress = False

    def _execute(
        self, proposal: PytestToolProposal, authorization_id: UUID | None,
        expected_scope: ExecutionScope | None,
    ) -> PytestExecutionResult:
        authorization = self._authorize(proposal, authorization_id, expected_scope)
        if self._attempts_used >= self._limits.max_attempts:
            raise PytestExecutionRejected(PytestRejectionKind.ATTEMPT_LIMIT)

        run_id = new_identity()
        if self._last_execution is not None and run_id == self._last_execution.result.run_id:
            raise PytestExecutionRejected(PytestRejectionKind.REPORT_RUN_COLLISION)
        _check_report_identity(self._root, run_id)
        environment = self._environment
        gad_before = None
        if isinstance(proposal, GadToolProposal):
            gad_before, environment = self._prepare_gad()

        invocation = ProcessInvocation(
            argv=(str(self._python), *pytest_tool_args(proposal), *_REPORT_FLAGS, RUN_ID_OPTION, run_id.hex),
            cwd=self._root,
            environment=environment,
            timeout_seconds=self._limits.timeout_seconds,
        )
        self._attempts_used += 1
        self._used_authorizations.add(authorization.authorization_id)

        # An interrupted or malformed runner response cannot establish cleanup.
        self._reconciliation_required = True
        try:
            outcome = self._run(invocation)
        finally:
            gad_after = self._inspect_gad(environment) if gad_before is not None else None
        self._reconciliation_required = not outcome.cleanup_confirmed or (
            gad_before is not None and gad_before != gad_after
        )
        result = PytestExecutionResult(
            attempt=self._attempts_used,
            status=outcome.status,
            native_exit_code=outcome.native_exit_code,
            reconciliation_required=self._reconciliation_required,
            run_id=run_id,
            report_evidence=_assess_result_evidence(self._root, run_id, outcome),
        )
        self._last_execution = ExecutionReceipt(
            scope=ExecutionScope(
                workflow_id=authorization.workflow_id, source_revision=authorization.source_revision,
            ),
            proposal=authorization.proposal,
            result=result,
        )
        return result

    def _prepare_gad(self) -> tuple[GadResourceInventory, Mapping[str, str]]:
        if self._gad_inspector is None:
            raise PytestExecutionRejected(PytestRejectionKind.GAD_INSPECTOR_REQUIRED)
        inventory = self._inspect_gad(self._gad_environment)
        if inventory is None:
            self._reconciliation_required = True
            raise PytestExecutionRejected(PytestRejectionKind.GAD_INSPECTION_FAILED)
        if inventory.has_containers or inventory.has_recovery_records:
            self._reconciliation_required = True
            raise PytestExecutionRejected(PytestRejectionKind.GAD_RESOURCES_UNRESOLVED)

        environment = {
            name: value for name, value in self._gad_environment.items()
            if name not in _DOCKER_SELECTION
        }
        environment.update(
            {
                "DOCKER_HOST": inventory.endpoint,
                EXPECTED_DOCKER_HOST_ENV: inventory.endpoint,
                EXPECTED_DAEMON_ID_ENV: inventory.daemon_id,
            }
        )
        return inventory, MappingProxyType(environment)

    def _inspect_gad(self, environment: Mapping[str, str]) -> GadResourceInventory | None:
        if self._gad_inspector is None:
            return None
        try:
            inventory = self._gad_inspector.inspect(self._root, environment)
            if type(inventory) is GadResourceInventory:
                return GadResourceInventory.model_validate(dict(inventory))
        except Exception:
            pass
        return None

    def _authorize(
        self, proposal: PytestToolProposal, authorization_id: UUID | None,
        expected_scope: ExecutionScope | None,
    ) -> PytestExecutionAuthorization:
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
            if expected_scope is not None and (
                type(expected_scope) is not ExecutionScope
                or expected_scope.workflow_id != checkpoint.workflow_id
                or expected_scope.source_revision != checkpoint.revision
            ):
                raise PytestExecutionRejected(PytestRejectionKind.EXECUTION_SCOPE_MISMATCH)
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
            return authorization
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


def _validate_proposal(proposal: PytestToolProposal | Mapping[str, object]) -> PytestToolProposal:
    if isinstance(proposal, (RegressionToolProposal, GadToolProposal, Mapping)):
        try:
            return _TOOL_PROPOSAL.validate_python(dict(proposal), strict=True)
        except ValidationError:
            pass
    raise PytestExecutionRejected(PytestRejectionKind.INVALID_PROPOSAL)


def _check_report_identity(checkout: Path, run_id: UUID) -> None:
    try:
        require_unused_run_identity(checkout, run_id)
    except PublicationCollision:
        kind = PytestRejectionKind.REPORT_RUN_COLLISION
    except PublicationValidationError:
        kind = PytestRejectionKind.REPORT_IDENTITY_UNVERIFIED
    else:
        return
    raise PytestExecutionRejected(kind)


def _assess_result_evidence(checkout: Path, run_id: UUID, outcome: ProcessOutcome) -> ReportEvidence:
    if outcome.status is not ProcessStatus.COMPLETED or outcome.native_exit_code is None:
        return ReportEvidence(status=EvidenceStatus.UNAVAILABLE)
    if outcome.native_exit_code == RUN_ID_COLLISION_EXIT_CODE:
        return ReportEvidence(status=EvidenceStatus.INVALID)
    return assess_publication(checkout, run_id, outcome.native_exit_code)
