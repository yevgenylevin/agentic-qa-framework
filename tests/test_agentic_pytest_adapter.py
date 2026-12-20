"""Exercise the pytest integration with offline approvals and process doubles."""

import subprocess
import sys
from pathlib import Path
from traceback import format_exception
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.controller import (
    ApprovalBinding,
    ScopedReadiness,
    TransitionProposal,
    TrustedApproval,
    WorkflowTransitionController,
)
from exercises.agentic_qa.persistence import WorkflowLimits
from exercises.agentic_qa.process_runner import (
    DirectChildRunner,
    ProcessInvocation,
    ProcessOutcome,
    ProcessStatus,
)
from exercises.agentic_qa.pytest_adapter import (
    PytestExecutionAdapter,
    PytestExecutionAuthorization,
    PytestExecutionLimits,
    PytestExecutionRejected,
    PytestExecutionResult,
    PytestRejectionKind,
)
from exercises.agentic_qa.quality_gates import CoverageEvidence, RequirementsEvidence, RiskPlanningEvidence
from exercises.agentic_qa.tool_contracts import RegressionToolProposal
from exercises.agentic_qa.workflow import WorkflowEvent, WorkflowPhase, WorkflowState

SEQUENTIAL = RegressionToolProposal(operation="pytest_regression", profile="sequential")
PARALLEL = RegressionToolProposal(operation="pytest_regression", profile="parallel_2")
LIMITS = PytestExecutionLimits(max_attempts=2, timeout_seconds=30)


class ApprovalLookup[Decision]:
    def __init__(self) -> None:
        self.records: dict[UUID, Decision] = {}

    def lookup(self, reference: UUID) -> Decision | None:
        return self.records.get(reference)


class RecordingRunner:
    def __init__(self) -> None:
        self.invocations: list[ProcessInvocation] = []
        self.outcome = ProcessOutcome(
            status=ProcessStatus.COMPLETED, native_exit_code=0, cleanup_confirmed=True
        )

    def run(self, invocation: ProcessInvocation) -> ProcessOutcome:
        self.invocations.append(invocation)
        return self.outcome


@pytest.fixture
def workflow_fixture(tmp_path):
    approvals = ApprovalLookup[TrustedApproval]()
    path = tmp_path / "workflow.json"
    workflow = WorkflowTransitionController(
        path, limits=WorkflowLimits(max_rollbacks=0, max_reexecutions=0), approvals=approvals
    )
    initial = workflow.initialize()
    return workflow, approvals, initial, path


def _enter_execution(workflow, approvals, checkpoint):
    for event, evidence in (
        (
            WorkflowEvent.REQUEST_RISK_PLANNING,
            RequirementsEvidence(requirements_analyzed=True, required_ambiguities_resolved=True),
        ),
        (
            WorkflowEvent.REQUEST_TEST_DESIGN,
            RiskPlanningEvidence(risk_assessment_complete=True, required_test_data_ready=True),
        ),
        (
            WorkflowEvent.REQUEST_EXECUTION,
            CoverageEvidence(required_coverage_mapped=True, required_coverage_approved=True),
        ),
    ):
        approval_id = None
        if event is WorkflowEvent.REQUEST_EXECUTION:
            approval_id = uuid4()
            approvals.records[approval_id] = TrustedApproval(
                approval_id=approval_id,
                binding=ApprovalBinding(
                    workflow_id=checkpoint.workflow_id,
                    source_revision=checkpoint.revision,
                    event=event,
                    target=WorkflowState(phase=WorkflowPhase.EXECUTION),
                    evidence=evidence,
                ),
                approved=True,
            )
        checkpoint = workflow.advance(
            TransitionProposal(
                workflow_id=checkpoint.workflow_id, source_revision=checkpoint.revision, event=event
            ),
            readiness=ScopedReadiness(
                workflow_id=checkpoint.workflow_id,
                source_revision=checkpoint.revision,
                evidence=evidence,
            ),
            approval_id=approval_id,
        )
    return checkpoint


@pytest.fixture
def executing(workflow_fixture):
    workflow, approvals, initial, path = workflow_fixture
    checkpoint = _enter_execution(workflow, approvals, initial)
    return workflow, checkpoint, path


@pytest.fixture
def boundary(tmp_path, executing):
    workflow, _, _ = executing
    authorizations = ApprovalLookup[PytestExecutionAuthorization]()
    runner = RecordingRunner()

    def build(*, limits=LIMITS, environment=None):
        return PytestExecutionAdapter(
            workflow,
            authorizations=authorizations,
            runner=runner,
            limits=limits,
            python_executable=Path(sys.executable),
            repository_root=tmp_path,
            environment=environment,
        )

    return build, authorizations, runner


def _grant(authorizations, checkpoint, **changes):
    reference = uuid4()
    data = {
        "authorization_id": reference,
        "workflow_id": checkpoint.workflow_id,
        "source_revision": checkpoint.revision,
        "proposal": SEQUENTIAL,
        "approved": True,
    }
    authorizations.records[reference] = PytestExecutionAuthorization.model_validate(data | changes)
    return reference


@pytest.mark.parametrize(
    ("proposal", "arguments"),
    [
        (SEQUENTIAL, ("-m", "pytest", "-q", "-n", "0")),
        (PARALLEL, ("-m", "pytest", "-q", "-n", "2", "--dist", "load")),
    ],
    ids=["sequential", "parallel"],
)
def test_exact_authorized_invocation_is_reserved_before_running(boundary, executing, proposal, arguments):
    build, authorizations, runner = boundary
    workflow, checkpoint, path = executing
    adapter = build(environment={"PATH": "trusted", "PYTEST_ADDOPTS": "-x", "QA_API_TOKEN": "private"})
    reference = _grant(authorizations, checkpoint, proposal=proposal)
    original = path.read_bytes()
    original_run = runner.run

    def assert_reserved(invocation):
        assert adapter.attempts_used == 1
        return original_run(invocation)

    runner.run = assert_reserved
    result = adapter.execute(proposal, authorization_id=reference)

    assert len(runner.invocations) == 1
    (invocation,) = runner.invocations
    assert invocation.argv == (
        sys.executable, *arguments, "--qa-report", "--qa-persist-report", "--qa-failure-evidence",
        "--qa-run-id", result.run_id.hex,
    )
    assert invocation.cwd == path.parent
    assert invocation.environment == {"PATH": "trusted"}
    assert invocation.timeout_seconds == 30
    assert result.model_dump(exclude={"run_id", "report_evidence"}) == {
        "attempt": 1,
        "status": ProcessStatus.COMPLETED,
        "native_exit_code": 0,
        "reconciliation_required": False,
    }
    assert result.report_evidence.status == "unavailable"
    assert workflow.recover() == checkpoint
    assert path.read_bytes() == original


def test_ambient_runtime_overrides_and_credentials_are_not_inherited(boundary, executing, monkeypatch):
    build, authorizations, runner = boundary
    _, checkpoint, _ = executing
    for name in (
        "PYTEST_ADDOPTS", "PYTEST_PLUGINS", "PYTEST_DISABLE_PLUGIN_AUTOLOAD",
        "PYTEST_XDIST_WORKER_COUNT", "PYTHONPATH", "PYTHONHOME", "QA_API_TOKEN", "HTTP_PROXY",
    ):
        monkeypatch.setenv(name, "ambient-override")
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", "provisioned-browser-cache")

    adapter = build()
    adapter.execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))

    environment = runner.invocations[0].environment
    assert environment["PLAYWRIGHT_BROWSERS_PATH"] == "provisioned-browser-cache"
    assert "ambient-override" not in environment.values()


@pytest.mark.parametrize(
    "proposal",
    [
        {"operation": "pytest_regression", "profile": "sequential", "args": ["-x"]},
        SEQUENTIAL.model_copy(update={"profile": "unapproved"}),
        SEQUENTIAL.model_copy(update={"args": ["-x"]}),
    ],
)
def test_adapter_revalidates_proposals_before_invocation(boundary, executing, proposal):
    build, authorizations, runner = boundary
    _, checkpoint, _ = executing
    adapter = build()
    reference = _grant(authorizations, checkpoint)

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(proposal, authorization_id=reference)

    assert error.value.kind is PytestRejectionKind.INVALID_PROPOSAL
    assert adapter.attempts_used == 0
    assert runner.invocations == []
    assert adapter.execute(SEQUENTIAL, authorization_id=reference).attempt == 1


def test_adapter_requires_execution_state(workflow_fixture, tmp_path):
    workflow, _, initial, _ = workflow_fixture
    authorizations = ApprovalLookup[PytestExecutionAuthorization]()
    runner = RecordingRunner()
    adapter = PytestExecutionAdapter(
        workflow, authorizations=authorizations, runner=runner, limits=LIMITS,
        python_executable=Path(sys.executable), repository_root=tmp_path,
    )

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(SEQUENTIAL, authorization_id=_grant(authorizations, initial))

    assert error.value.kind is PytestRejectionKind.WORKFLOW_NOT_EXECUTING
    assert adapter.attempts_used == 0
    assert runner.invocations == []


def test_adapter_requires_verified_workflow_history(boundary, executing):
    build, authorizations, runner = boundary
    _, checkpoint, path = executing
    path.write_text("{private-corrupt-checkpoint", encoding="utf-8")
    adapter = build()

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))

    assert error.value.kind is PytestRejectionKind.WORKFLOW_UNAVAILABLE
    assert error.value.__context__ is None
    assert adapter.attempts_used == 0
    assert runner.invocations == []


@pytest.mark.parametrize(
    ("case", "kind"),
    [
        ("absent", PytestRejectionKind.AUTHORIZATION_REQUIRED),
        ("transition-approval", PytestRejectionKind.AUTHORIZATION_NOT_FOUND),
        ("unknown", PytestRejectionKind.AUTHORIZATION_NOT_FOUND),
        ("denied", PytestRejectionKind.AUTHORIZATION_DENIED),
        ("wrong-profile", PytestRejectionKind.AUTHORIZATION_MISMATCH),
        ("wrong-workflow", PytestRejectionKind.AUTHORIZATION_MISMATCH),
        ("stale", PytestRejectionKind.AUTHORIZATION_STALE),
        ("malformed", PytestRejectionKind.AUTHORIZATION_MISMATCH),
    ],
)
def test_rejected_authorizations_start_no_process_and_consume_no_attempt(
    boundary, executing, case, kind
):
    build, authorizations, runner = boundary
    _, checkpoint, path = executing
    adapter = build()
    rejected = {
        "absent": None,
        "transition-approval": checkpoint.history[-1].approval_id,
        "unknown": uuid4(),
        "denied": _grant(authorizations, checkpoint, approved=False),
        "wrong-profile": _grant(authorizations, checkpoint, proposal=PARALLEL),
        "wrong-workflow": _grant(authorizations, checkpoint, workflow_id=uuid4()),
        "stale": _grant(authorizations, checkpoint, source_revision=checkpoint.revision - 1),
        "malformed": _grant(authorizations, checkpoint),
    }[case]
    if case == "malformed":
        grant = authorizations.records[rejected]
        authorizations.records[rejected] = grant.model_copy(update={"proposal": None})
    original = path.read_bytes()

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(SEQUENTIAL, authorization_id=rejected)

    assert error.value.kind is kind
    assert adapter.attempts_used == 0
    assert runner.invocations == []
    assert path.read_bytes() == original


def test_authorization_lookup_failure_is_sanitized_before_any_attempt(boundary, executing, monkeypatch):
    build, authorizations, runner = boundary
    _, checkpoint, _ = executing
    reference = _grant(authorizations, checkpoint)
    adapter = build()

    def unavailable(_):
        raise RuntimeError("private authorization diagnostic")

    monkeypatch.setattr(authorizations, "lookup", unavailable)
    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(SEQUENTIAL, authorization_id=reference)

    assert error.value.kind is PytestRejectionKind.AUTHORIZATION_LOOKUP_FAILED
    assert error.value.__context__ is None
    assert "private authorization diagnostic" not in "".join(format_exception(error.value))
    assert adapter.attempts_used == 0
    assert runner.invocations == []


def test_session_budget_and_grant_reuse_are_enforced_independently(boundary, executing):
    build, authorizations, runner = boundary
    _, checkpoint, _ = executing
    adapter = build()
    first = _grant(authorizations, checkpoint)
    assert adapter.execute(SEQUENTIAL, authorization_id=first).attempt == 1

    with pytest.raises(PytestExecutionRejected) as reused:
        adapter.execute(SEQUENTIAL, authorization_id=first)
    assert reused.value.kind is PytestRejectionKind.AUTHORIZATION_REUSED
    assert adapter.execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint)).attempt == 2

    with pytest.raises(PytestExecutionRejected) as exhausted:
        adapter.execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))
    assert exhausted.value.kind is PytestRejectionKind.ATTEMPT_LIMIT
    assert adapter.attempts_used == len(runner.invocations) == 2


@pytest.mark.parametrize("code", [1, 5, -9])
def test_adapter_preserves_nonzero_native_exit_codes(boundary, executing, code):
    build, authorizations, runner = boundary
    workflow, checkpoint, _ = executing
    runner.outcome = ProcessOutcome(
        status=ProcessStatus.COMPLETED, native_exit_code=code, cleanup_confirmed=True
    )

    result = build().execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))

    assert result.status is ProcessStatus.COMPLETED
    assert result.native_exit_code == code
    assert workflow.recover() == checkpoint


@pytest.mark.parametrize(
    ("status", "clean"),
    [(ProcessStatus.LAUNCH_FAILED, True), (ProcessStatus.TIMED_OUT, True), (ProcessStatus.TIMED_OUT, False)],
)
def test_launch_and_timeout_outcomes_spend_an_attempt_and_track_cleanup(boundary, executing, status, clean):
    build, authorizations, runner = boundary
    _, checkpoint, _ = executing
    runner.outcome = ProcessOutcome(status=status, cleanup_confirmed=clean)
    adapter = build()
    result = adapter.execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))

    assert result.status is status
    assert result.native_exit_code is None
    assert result.reconciliation_required is not clean
    assert adapter.attempts_used == 1
    next_reference = _grant(authorizations, checkpoint)
    if clean:
        assert adapter.execute(SEQUENTIAL, authorization_id=next_reference).attempt == 2
    else:
        with pytest.raises(PytestExecutionRejected) as error:
            adapter.execute(SEQUENTIAL, authorization_id=next_reference)
        assert error.value.kind is PytestRejectionKind.RECONCILIATION_REQUIRED
        assert adapter.attempts_used == len(runner.invocations) == 1


def test_unexpected_runner_error_is_sanitized_and_requires_reconciliation(boundary, executing, monkeypatch):
    build, authorizations, runner = boundary
    _, checkpoint, path = executing
    original = path.read_bytes()
    adapter = build()

    def broken(invocation):
        raise RuntimeError("private process diagnostic")

    monkeypatch.setattr(runner, "run", broken)
    result = adapter.execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))

    assert result.status is ProcessStatus.SUPERVISION_FAILED
    assert result.reconciliation_required is True
    assert "private" not in result.model_dump_json()
    assert path.read_bytes() == original
    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))
    assert error.value.kind is PytestRejectionKind.RECONCILIATION_REQUIRED
    assert adapter.attempts_used == 1


def test_even_exit_zero_blocks_further_execution_when_cleanup_is_unverified(boundary, executing):
    build, authorizations, runner = boundary
    _, checkpoint, _ = executing
    runner.outcome = ProcessOutcome(
        status=ProcessStatus.COMPLETED, native_exit_code=0, cleanup_confirmed=False
    )
    adapter = build()

    result = adapter.execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))

    assert result.native_exit_code == 0
    assert result.reconciliation_required
    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(SEQUENTIAL, authorization_id=_grant(authorizations, checkpoint))
    assert error.value.kind is PytestRejectionKind.RECONCILIATION_REQUIRED
    assert adapter.attempts_used == len(runner.invocations) == 1


def test_direct_child_runner_discards_native_streams_and_cannot_confirm_tree_cleanup(tmp_path, monkeypatch):
    invocation = ProcessInvocation((sys.executable, "-m", "pytest"), tmp_path, {}, 20)

    class Child:
        def wait(self, *, timeout):
            assert timeout == 20
            return 1

    def launch(argv, **options):
        assert argv == invocation.argv
        assert options == {
            "cwd": tmp_path,
            "env": {},
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "shell": False,
        }
        return Child()

    monkeypatch.setattr(subprocess, "Popen", launch)

    assert DirectChildRunner().run(invocation) == ProcessOutcome(
        status=ProcessStatus.COMPLETED, native_exit_code=1, cleanup_confirmed=False
    )


def test_direct_child_runner_kills_and_waits_boundedly_without_claiming_tree_cleanup(tmp_path, monkeypatch):
    invocation = ProcessInvocation((sys.executable, "-m", "pytest"), tmp_path, {}, 20)
    waits = []
    killed = []

    class Child:
        def wait(self, *, timeout):
            waits.append(timeout)
            raise subprocess.TimeoutExpired(invocation.argv, timeout, output=b"private output")

        def kill(self):
            killed.append(True)

    monkeypatch.setattr(subprocess, "Popen", lambda *args, **kwargs: Child())

    outcome = DirectChildRunner().run(invocation)

    assert waits == [20, 5]
    assert killed == [True]
    assert outcome == ProcessOutcome(status=ProcessStatus.TIMED_OUT, cleanup_confirmed=False)
    assert "private output" not in outcome.model_dump_json()


def test_direct_child_runner_sanitizes_launch_failure(tmp_path, monkeypatch):
    invocation = ProcessInvocation((sys.executable, "-m", "pytest"), tmp_path, {}, 20)

    def fail(*args, **kwargs):
        raise FileNotFoundError("private path")

    monkeypatch.setattr(subprocess, "Popen", fail)

    outcome = DirectChildRunner().run(invocation)

    assert outcome == ProcessOutcome(status=ProcessStatus.LAUNCH_FAILED, cleanup_confirmed=True)
    assert "private path" not in outcome.model_dump_json()


@pytest.mark.parametrize(("attempts", "timeout"), [(-1, 1), (True, 1), (1, False), (1, 0), (1, float("inf"))])
def test_limits_are_strict_and_bounded(attempts, timeout):
    with pytest.raises(ValidationError):
        PytestExecutionLimits(max_attempts=attempts, timeout_seconds=timeout)


@pytest.mark.parametrize(
    ("status", "code"),
    [
        (ProcessStatus.COMPLETED, None),
        (ProcessStatus.TIMED_OUT, 0),
        (ProcessStatus.LAUNCH_FAILED, 1),
        (ProcessStatus.SUPERVISION_FAILED, -9),
    ],
)
def test_direct_execution_result_rejects_inconsistent_exit_codes(status, code):
    with pytest.raises(ValidationError, match="A native exit code is required only for completed processes"):
        PytestExecutionResult(
            attempt=1, status=status, native_exit_code=code, reconciliation_required=False
        )


@pytest.mark.parametrize("code", [0, 1, -9])
def test_direct_completed_result_preserves_native_exit_code(code):
    result = PytestExecutionResult(
        attempt=1, status=ProcessStatus.COMPLETED, native_exit_code=code, reconciliation_required=False
    )

    assert result.native_exit_code == code
