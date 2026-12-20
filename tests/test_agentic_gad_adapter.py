"""Exercise controlled GAD execution without connecting to Docker or browsers."""

import json
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

from exercises.agentic_qa import gad_resources
from exercises.agentic_qa.contracts import ModelResponse, TokenUsage
from exercises.agentic_qa.gad_resources import GadResourceInventory, LocalGadResourceInspector
from exercises.agentic_qa.process_runner import ProcessOutcome, ProcessStatus
from exercises.agentic_qa.pytest_adapter import (
    PytestExecutionAdapter,
    PytestExecutionAuthorization,
    PytestExecutionLimits,
    PytestExecutionRejected,
    PytestRejectionKind,
)
from exercises.agentic_qa.structured_output import parse_structured_response
from exercises.agentic_qa.tool_contracts import GadToolProposal
from exercises.gad.environment import (
    EXPECTED_DAEMON_ID_ENV,
    EXPECTED_DOCKER_HOST_ENV,
    DisposableGad,
    GadError,
)
from test_agentic_pytest_adapter import (
    SEQUENTIAL,
    ApprovalLookup,
    RecordingRunner,
    _grant,
    executing,
    workflow_fixture,
)


GAD = GadToolProposal(operation="gad_integration", profile="sequential_cross_browser")
CLEAN = GadResourceInventory(
    endpoint="unix:///run/test-gad.sock",
    daemon_id="test-daemon",
    has_containers=False,
    has_recovery_records=False,
)


class RecordingInspector:
    def __init__(self):
        self.calls = []
        self.snapshots = [CLEAN, CLEAN]

    def inspect(self, root, environment):
        self.calls.append((root, environment))
        snapshot = self.snapshots.pop(0)
        if isinstance(snapshot, Exception):
            raise snapshot
        return snapshot


@pytest.fixture
def gad_boundary(tmp_path, executing):
    workflow, _, _ = executing
    authorizations = ApprovalLookup[PytestExecutionAuthorization]()
    runner = RecordingRunner()
    inspector = RecordingInspector()

    def build(*, max_attempts=3, inspect=True):
        return PytestExecutionAdapter(
            workflow,
            authorizations=authorizations,
            runner=runner,
            limits=PytestExecutionLimits(max_attempts=max_attempts, timeout_seconds=30),
            python_executable=Path(sys.executable),
            repository_root=tmp_path,
            gad_inspector=inspector if inspect else None,
            environment={
                "PATH": "trusted",
                "DOCKER_CONTEXT": "trusted-local",
                "DOCKER_CONFIG": "/application/docker",
                "DOCKER_TLS_VERIFY": "untrusted",
                "PYTEST_ADDOPTS": "-n 8",
                EXPECTED_DAEMON_ID_ENV: "untrusted",
            },
        )

    return build, authorizations, runner, inspector


def test_gad_proposal_integrates_with_strict_json_validation_and_is_frozen():
    response = ModelResponse(
        provider="offline",
        model="test",
        content=json.dumps(GAD.model_dump()),
        usage=TokenUsage(input_tokens=None, output_tokens=None),
    )
    proposal = parse_structured_response(response, GadToolProposal)

    assert proposal == GAD
    with pytest.raises(ValidationError, match="frozen_instance"):
        proposal.profile = "parallel_2"


@pytest.mark.parametrize(
    "change",
    [
        {"profile": "parallel_2"},
        {"workers": 2},
        {"url": "https://example.invalid"},
        {"test_path": "tests"},
        {"args": ["--tracing", "on"]},
        {"command": "untrusted"},
        {"browser": "chromium"},
    ],
)
def test_unsupported_gad_arguments_fail_at_the_boundary(gad_boundary, executing, change):
    build, approvals, runner, inspector = gad_boundary
    _, checkpoint, _ = executing
    adapter = build()

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(GAD.model_dump() | change, authorization_id=_grant(approvals, checkpoint, proposal=GAD))

    assert error.value.kind is PytestRejectionKind.INVALID_PROPOSAL
    assert adapter.attempts_used == 0
    assert runner.invocations == inspector.calls == []


def test_fixed_sequential_invocation_uses_the_inspected_binding(gad_boundary, executing):
    build, approvals, runner, inspector = gad_boundary
    _, checkpoint, path = executing
    adapter = build()
    original = path.read_bytes()

    result = adapter.execute(GAD, authorization_id=_grant(approvals, checkpoint, proposal=GAD))

    (invocation,) = runner.invocations
    assert invocation.argv == (
        sys.executable, "-m", "pytest", "integration_tests/gad", "-q", "-n", "0",
        "--browser", "chromium", "--browser", "firefox", "--browser", "webkit",
        "--tracing", "off", "--video", "off", "--screenshot", "off", "--color=no",
        "--qa-report", "--qa-persist-report", "--qa-failure-evidence",
        "--qa-run-id", result.run_id.hex,
    )
    assert invocation.cwd == path.parent
    assert invocation.timeout_seconds == 30
    assert invocation.environment == {
        "PATH": "trusted", "DOCKER_CONFIG": "/application/docker", "DOCKER_HOST": CLEAN.endpoint,
        EXPECTED_DOCKER_HOST_ENV: CLEAN.endpoint, EXPECTED_DAEMON_ID_ENV: CLEAN.daemon_id,
    }
    assert inspector.calls == [
        (path.parent, {"PATH": "trusted", "DOCKER_CONFIG": "/application/docker", "DOCKER_CONTEXT": "trusted-local"}),
        (path.parent, invocation.environment),
    ]
    assert result.native_exit_code == 0
    assert not result.reconciliation_required
    assert path.read_bytes() == original


@pytest.mark.parametrize(("proposed", "authorized"), [(GAD, SEQUENTIAL), (SEQUENTIAL, GAD)])
def test_authorization_is_bound_to_the_exact_operation_and_profile(
    gad_boundary, executing, proposed, authorized
):
    build, approvals, runner, inspector = gad_boundary
    _, checkpoint, _ = executing
    adapter = build()

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(proposed, authorization_id=_grant(approvals, checkpoint, proposal=authorized))

    assert error.value.kind is PytestRejectionKind.AUTHORIZATION_MISMATCH
    assert adapter.attempts_used == 0
    assert runner.invocations == inspector.calls == []


@pytest.mark.parametrize(("first", "second"), [(GAD, SEQUENTIAL), (SEQUENTIAL, GAD)])
def test_regression_and_gad_share_the_same_attempt_limit(gad_boundary, executing, first, second):
    build, approvals, runner, inspector = gad_boundary
    _, checkpoint, _ = executing
    adapter = build(max_attempts=1)
    adapter.execute(first, authorization_id=_grant(approvals, checkpoint, proposal=first))

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(second, authorization_id=_grant(approvals, checkpoint, proposal=second))

    assert error.value.kind is PytestRejectionKind.ATTEMPT_LIMIT
    assert adapter.attempts_used == len(runner.invocations) == 1
    assert len(inspector.calls) == (2 if first is GAD else 0)


def test_gad_in_progress_rejects_reentrant_regression(gad_boundary, executing, monkeypatch):
    build, approvals, runner, _ = gad_boundary
    _, checkpoint, _ = executing
    adapter = build()
    regression_grant = _grant(approvals, checkpoint)
    original = runner.run

    def invoke(invocation):
        with pytest.raises(PytestExecutionRejected) as error:
            adapter.execute(SEQUENTIAL, authorization_id=regression_grant)
        assert error.value.kind is PytestRejectionKind.EXECUTION_IN_PROGRESS
        return original(invocation)

    with monkeypatch.context() as patch:
        patch.setattr(runner, "run", invoke)
        result = adapter.execute(GAD, authorization_id=_grant(approvals, checkpoint, proposal=GAD))

    assert result.attempt == 1
    assert adapter.execute(SEQUENTIAL, authorization_id=regression_grant).attempt == 2


@pytest.mark.parametrize(
    ("snapshot", "reason"),
    [
        (CLEAN.model_copy(update={"has_containers": True}), PytestRejectionKind.GAD_RESOURCES_UNRESOLVED),
        (CLEAN.model_copy(update={"has_recovery_records": True}), PytestRejectionKind.GAD_RESOURCES_UNRESOLVED),
        (
            CLEAN.model_copy(update={"endpoint": "tcp://example.invalid:2375"}),
            PytestRejectionKind.GAD_INSPECTION_FAILED,
        ),
        (RuntimeError("private inspection output"), PytestRejectionKind.GAD_INSPECTION_FAILED),
    ],
)
def test_preflight_fails_closed_and_preserves_attempt_allowance(gad_boundary, executing, snapshot, reason):
    build, approvals, runner, inspector = gad_boundary
    _, checkpoint, path = executing
    adapter = build()
    inspector.snapshots = [snapshot]
    original = path.read_bytes()

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(GAD, authorization_id=_grant(approvals, checkpoint, proposal=GAD))

    assert error.value.kind is reason
    assert error.value.__context__ is None
    assert "private inspection output" not in str(error.value)
    assert adapter.attempts_used == 0
    assert runner.invocations == []
    assert path.read_bytes() == original
    with pytest.raises(PytestExecutionRejected) as blocked:
        adapter.execute(SEQUENTIAL, authorization_id=_grant(approvals, checkpoint))
    assert blocked.value.kind is PytestRejectionKind.RECONCILIATION_REQUIRED


def test_gad_requires_explicit_trusted_inspector_configuration(gad_boundary, executing):
    build, approvals, runner, inspector = gad_boundary
    _, checkpoint, _ = executing
    adapter = build(inspect=False)

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(GAD, authorization_id=_grant(approvals, checkpoint, proposal=GAD))

    assert error.value.kind is PytestRejectionKind.GAD_INSPECTOR_REQUIRED
    assert adapter.attempts_used == 0
    assert inspector.calls == runner.invocations == []


@pytest.mark.parametrize(
    "postflight",
    [
        CLEAN.model_copy(update={"has_containers": True}),
        CLEAN.model_copy(update={"has_recovery_records": True}),
        CLEAN.model_copy(update={"daemon_id": "replacement-daemon"}),
        CLEAN.model_copy(update={"endpoint": "unix:///run/different.sock"}),
        RuntimeError("private inspection output"),
    ],
    ids=["container", "recovery-record", "daemon-changed", "endpoint-changed", "inspection-failed"],
)
def test_uncertain_postflight_preserves_native_exit_and_blocks_both_tools(gad_boundary, executing, postflight):
    build, approvals, runner, inspector = gad_boundary
    _, checkpoint, _ = executing
    adapter = build()
    inspector.snapshots = [CLEAN, postflight]
    runner.outcome = ProcessOutcome(status=ProcessStatus.COMPLETED, native_exit_code=1, cleanup_confirmed=True)

    result = adapter.execute(GAD, authorization_id=_grant(approvals, checkpoint, proposal=GAD))

    assert result.status is ProcessStatus.COMPLETED
    assert result.native_exit_code == 1
    assert result.reconciliation_required
    assert "private inspection output" not in result.model_dump_json()
    for proposal in (SEQUENTIAL, GAD):
        with pytest.raises(PytestExecutionRejected) as error:
            adapter.execute(proposal, authorization_id=_grant(approvals, checkpoint, proposal=proposal))
        assert error.value.kind is PytestRejectionKind.RECONCILIATION_REQUIRED
    assert adapter.attempts_used == len(runner.invocations) == 1


@pytest.mark.parametrize(
    ("status", "code"),
    [(ProcessStatus.TIMED_OUT, None), (ProcessStatus.COMPLETED, -9)],
)
def test_empty_gad_inventory_does_not_confirm_process_cleanup(gad_boundary, executing, status, code):
    build, approvals, runner, inspector = gad_boundary
    _, checkpoint, _ = executing
    adapter = build()
    runner.outcome = ProcessOutcome(status=status, native_exit_code=code, cleanup_confirmed=False)

    result = adapter.execute(GAD, authorization_id=_grant(approvals, checkpoint, proposal=GAD))

    assert len(inspector.calls) == 2
    assert result.status is status
    assert result.native_exit_code == code
    assert result.reconciliation_required
    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(SEQUENTIAL, authorization_id=_grant(approvals, checkpoint))
    assert error.value.kind is PytestRejectionKind.RECONCILIATION_REQUIRED
    assert adapter.attempts_used == 1


def test_local_inspector_uses_only_read_only_commands_and_preserves_recovery_record(tmp_path, monkeypatch):
    calls = []
    directory = tmp_path / ".gad-recovery"
    directory.mkdir()
    record = directory / "existing.json"
    record.write_bytes(b"unchanged recovery evidence")
    monkeypatch.setattr(gad_resources, "RECOVERY_DIRECTORY", directory)

    def docker(*args, **kwargs):
        calls.append((args, kwargs))
        if args[:2] == ("context", "inspect"):
            return CLEAN.endpoint
        if args[0] == "info":
            return CLEAN.daemon_id
        if args[5].startswith("name="):
            return "a" * 64
        return ""

    monkeypatch.setattr(DisposableGad, "_run_docker", staticmethod(docker))
    inventory = LocalGadResourceInspector().inspect(tmp_path, {"DOCKER_CONTEXT": "trusted-local"})

    assert (inventory.endpoint, inventory.daemon_id) == (CLEAN.endpoint, CLEAN.daemon_id)
    assert inventory.has_recovery_records and inventory.has_containers
    assert [(args[0], args[1]) for args, _ in calls] == [
        ("context", "inspect"), ("info", "--format"), ("container", "ls"),
        ("container", "ls"), ("info", "--format"),
    ]
    assert all(kwargs.get("host") == CLEAN.endpoint for _, kwargs in calls[1:])
    assert all("DOCKER_CONTEXT" not in kwargs["env"] for _, kwargs in calls[1:])
    assert record.read_bytes() == b"unchanged recovery evidence"


def test_child_rejects_a_different_daemon_before_provisioning(monkeypatch):
    monkeypatch.setenv(EXPECTED_DOCKER_HOST_ENV, CLEAN.endpoint)
    monkeypatch.setenv(EXPECTED_DAEMON_ID_ENV, CLEAN.daemon_id)
    calls = []

    def docker(*args, **kwargs):
        calls.append(args[0])
        if args[:2] == ("context", "inspect"):
            return CLEAN.endpoint
        if args[0] == "info":
            return "replacement-daemon"
        pytest.fail("Unexpected Docker command before verifying the binding")

    monkeypatch.setattr(DisposableGad, "_run_docker", staticmethod(docker))
    with pytest.raises(GadError, match="does not match the verified Docker binding"):
        with DisposableGad():
            pytest.fail("GAD provisioning must not start on a different daemon")
    assert calls == ["context", "info"]


def test_child_rechecks_daemon_identity_before_writing_recovery_evidence(monkeypatch):
    monkeypatch.setenv(EXPECTED_DOCKER_HOST_ENV, CLEAN.endpoint)
    monkeypatch.setenv(EXPECTED_DAEMON_ID_ENV, CLEAN.daemon_id)
    daemon_ids = iter((CLEAN.daemon_id, "replacement-daemon"))
    environment = DisposableGad()

    def docker(*args, **kwargs):
        if args[:2] == ("context", "inspect"):
            return CLEAN.endpoint
        if args[0] == "info":
            return next(daemon_ids)
        if args[:3] == ("inspect", "--type", "image"):
            return json.dumps([{"Os": "linux", "Architecture": "amd64", "Id": "sha256:" + "a" * 64}])
        pytest.fail("Unexpected Docker mutation after daemon identity changed")

    def write_recovery_record():
        pytest.fail("Recovery evidence must not be written for a changed daemon")

    monkeypatch.setattr(DisposableGad, "_run_docker", staticmethod(docker))
    monkeypatch.setattr(environment, "_write_recovery_record", write_recovery_record)
    with pytest.raises(GadError, match="daemon changed before provisioning"), environment:
        pytest.fail("GAD provisioning must not start after daemon identity changed")
