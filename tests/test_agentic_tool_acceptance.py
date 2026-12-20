"""Offline acceptance of the model proposal, execution and evidence boundaries."""

import json
import sys
from pathlib import Path

import pytest

from exercises.agentic_qa.contracts import ModelRequest, ModelResponse, TokenUsage
from exercises.agentic_qa.mock_provider import MockProvider
from exercises.agentic_qa.process_runner import DirectChildRunner, ProcessStatus
from exercises.agentic_qa.pytest_adapter import (
    PytestExecutionAdapter,
    PytestExecutionAuthorization,
    PytestExecutionLimits,
    PytestExecutionRejected,
    PytestRejectionKind,
)
from exercises.agentic_qa.report_evidence import EvidenceStatus
from exercises.agentic_qa.structured_output import StructuredOutputError, parse_structured_response
from exercises.agentic_qa.tool_contracts import GadToolProposal, RegressionToolProposal
from exercises.diagnostics.context import RUN_ID_OPTION, restore_identity
from exercises.diagnostics.publication_validation import read_publication
from exercises.diagnostics.reporting import ReportOutcome
from test_agentic_gad_adapter import GAD, RecordingInspector, gad_boundary
from test_agentic_pytest_adapter import (
    PARALLEL,
    SEQUENTIAL,
    ApprovalLookup,
    RecordingRunner,
    _enter_execution,
    _grant,
    boundary,
    executing,
    workflow_fixture,
)
from test_agentic_report_evidence import _publish, _report


def _model_proposal(proposal: RegressionToolProposal | GadToolProposal, **changes):
    provider = MockProvider(
        [
            ModelResponse(
                provider="mock",
                model="scripted",
                content=json.dumps(proposal.model_dump() | changes),
                usage=TokenUsage(input_tokens=2, output_tokens=4),
            )
        ]
    )
    response = provider.complete(
        ModelRequest(
            instructions="Propose an approved QA operation.",
            input_text="Use the test workflow.",
            max_output_tokens=16,
        ),
        timeout_seconds=1,
    )
    return parse_structured_response(response, type(proposal))


def _assert_no_attempt(adapter, checkpoint_path, original, runner, inspector):
    assert checkpoint_path.read_bytes() == original
    assert not (checkpoint_path.parent / ".qa-reports").exists()
    assert adapter.attempts_used == 0
    assert runner.invocations == inspector.calls == []


@pytest.mark.parametrize(
    "changes",
    [{"operation": "shell_command"}, {"command": "untrusted command text"}],
    ids=["unsupported-operation", "arbitrary-command-field"],
)
def test_mock_output_rejects_unsupported_tool_proposals(gad_boundary, executing, changes):
    build, _, runner, inspector = gad_boundary
    _, _, path = executing
    adapter = build()
    original = path.read_bytes()

    with pytest.raises(StructuredOutputError) as error:
        adapter.execute(_model_proposal(SEQUENTIAL, **changes))

    assert error.value.stage == "validation"
    assert "untrusted command text" not in str(error.value)
    _assert_no_attempt(adapter, path, original, runner, inspector)


def test_valid_model_proposal_requires_separate_matching_execution_authorization(gad_boundary, executing):
    build, authorizations, runner, inspector = gad_boundary
    _, checkpoint, path = executing
    adapter = build()
    original = path.read_bytes()
    regression = _model_proposal(SEQUENTIAL)
    gad = _model_proposal(GAD)
    wrong_grant = _grant(authorizations, checkpoint, proposal=regression)

    for proposal, reference, reason in (
        (regression, None, PytestRejectionKind.AUTHORIZATION_REQUIRED),
        (regression, checkpoint.history[-1].approval_id, PytestRejectionKind.AUTHORIZATION_NOT_FOUND),
        (gad, wrong_grant, PytestRejectionKind.AUTHORIZATION_MISMATCH),
    ):
        with pytest.raises(PytestExecutionRejected) as error:
            adapter.execute(proposal, authorization_id=reference)

        assert error.value.kind is reason
        _assert_no_attempt(adapter, path, original, runner, inspector)


def test_model_proposal_cannot_use_an_execution_grant_from_an_earlier_checkpoint(workflow_fixture):
    workflow, transition_approvals, initial, path = workflow_fixture
    authorizations = ApprovalLookup[PytestExecutionAuthorization]()
    proposal = _model_proposal(SEQUENTIAL)
    stale = _grant(authorizations, initial, proposal=proposal)
    checkpoint = _enter_execution(workflow, transition_approvals, initial)
    runner, inspector = RecordingRunner(), RecordingInspector()
    adapter = _adapter(workflow, authorizations, runner, inspector, path.parent)
    original = path.read_bytes()

    with pytest.raises(PytestExecutionRejected) as error:
        adapter.execute(proposal, authorization_id=stale)

    assert error.value.kind is PytestRejectionKind.AUTHORIZATION_STALE
    assert workflow.recover() == checkpoint
    _assert_no_attempt(adapter, path, original, runner, inspector)


@pytest.mark.parametrize(
    ("case", "expected_status"),
    [
        ("missing", EvidenceStatus.UNAVAILABLE),
        ("inconsistent", EvidenceStatus.INCONSISTENT),
        ("invalid", EvidenceStatus.INVALID),
    ],
)
def test_native_zero_does_not_establish_success_without_consistent_publication(
    boundary, executing, monkeypatch, case, expected_status
):
    build, authorizations, runner = boundary
    workflow, checkpoint, path = executing
    adapter = build()
    proposal = _model_proposal(SEQUENTIAL)
    original = path.read_bytes()
    original_run = runner.run

    def run(invocation):
        outcome = original_run(invocation)
        if case != "missing":
            run_id = restore_identity(invocation.argv[-1])
            directory = _publish(invocation.cwd, _report(run_id, failed=case == "inconsistent"))
            if case == "invalid":
                (directory / "report.json").write_bytes(b'{"private diagnostic":true}')
        return outcome

    monkeypatch.setattr(runner, "run", run)
    result = adapter.execute(proposal, authorization_id=_grant(authorizations, checkpoint))

    assert result.native_exit_code == 0
    assert result.status is ProcessStatus.COMPLETED
    assert result.report_evidence.status is expected_status
    assert result.report_evidence.outcome is (
        ReportOutcome.FAILED if case == "inconsistent" else None
    )
    assert "private diagnostic" not in result.model_dump_json()
    assert adapter.attempts_used == len(runner.invocations) == 1
    assert workflow.recover() == checkpoint
    assert path.read_bytes() == original


def _adapter(workflow, authorizations, runner, inspector, root):
    return PytestExecutionAdapter(
        workflow,
        authorizations=authorizations,
        runner=runner,
        limits=PytestExecutionLimits(max_attempts=3, timeout_seconds=30),
        python_executable=Path(sys.executable),
        repository_root=root,
        gad_inspector=inspector,
    )


class IsolatedPytestRunner(DirectChildRunner):
    """Guard the exact isolated invocation before delegating to the real runner."""

    def __init__(self, root, arguments):
        self.root = root
        self.arguments = arguments
        self.invocations = []

    def run(self, invocation):
        assert invocation.cwd == self.root
        assert invocation.argv[:-1] == (
            sys.executable, *self.arguments, "--qa-report", "--qa-persist-report",
            "--qa-failure-evidence", RUN_ID_OPTION,
        )
        restore_identity(invocation.argv[-1])
        self.invocations.append(invocation)
        return super().run(invocation)


@pytest.mark.parametrize(
    ("profile", "args", "code", "outcome"),
    [
        (SEQUENTIAL, ("-m", "pytest", "-q", "-n", "0"), 0, ReportOutcome.PASSED),
        (PARALLEL, ("-m", "pytest", "-q", "-n", "2", "--dist", "load"), 1, ReportOutcome.FAILED),
    ],
    ids=["isolated-sequential-pass", "isolated-parallel-failure"],
)
def test_real_child_publishes_complete_evidence_and_requires_reconciliation(
    executing, tmp_path, profile, args, code, outcome
):
    workflow, checkpoint, path = executing
    root = tmp_path / "isolated-pytest"
    root.mkdir()
    repository = Path(__file__).resolve().parents[1]
    (root / "pytest.ini").write_text("[pytest]\ntestpaths = tests\n", encoding="utf-8")
    (root / "conftest.py").write_text(
        f"import sys\nsys.path.insert(0, {str(repository)!r})\n"
        "pytest_plugins = ('exercises.diagnostics.pytest_diagnostics',)\n",
        encoding="utf-8",
    )
    (root / "tests").mkdir()
    (root / "tests" / "test_probe.py").write_text(
        f"def test_controlled_probe():\n    assert {code == 0!r}, 'private probe diagnostic'\n",
        encoding="utf-8",
    )
    runner, inspector = IsolatedPytestRunner(root, args), RecordingInspector()
    authorizations = ApprovalLookup[PytestExecutionAuthorization]()
    adapter = _adapter(workflow, authorizations, runner, inspector, root)
    proposal = _model_proposal(profile)
    original = path.read_bytes()

    result = adapter.execute(proposal, authorization_id=_grant(authorizations, checkpoint, proposal=profile))

    assert result.status is ProcessStatus.COMPLETED
    assert result.native_exit_code == code
    assert result.report_evidence.status is EvidenceStatus.COMPLETE
    assert result.report_evidence.outcome is outcome
    assert result.report_evidence.execution_count == 1
    diagnostics = result.report_evidence.diagnostics
    assert diagnostics.run_id == result.run_id
    assert diagnostics.omitted_execution_count == 0
    assert len(diagnostics.executions) == (1 if code == 1 else 0)
    if code == 1:
        assert diagnostics.executions[0].outcome is ReportOutcome.FAILED
        assert diagnostics.executions[0].failed_phases[0].phase.value == "call"
    assert result.reconciliation_required
    assert "private probe diagnostic" not in result.model_dump_json()
    (invocation,) = runner.invocations
    assert result.run_id == restore_identity(invocation.argv[-1])
    snapshot = read_publication(root, result.run_id)
    assert snapshot.run_id == result.run_id
    assert all(b"private probe diagnostic" not in blob for blob in snapshot.files().values())

    for blocked_proposal in (_model_proposal(SEQUENTIAL), _model_proposal(GAD)):
        reference = _grant(authorizations, checkpoint, proposal=blocked_proposal)
        with pytest.raises(PytestExecutionRejected) as error:
            adapter.execute(blocked_proposal, authorization_id=reference)

        assert error.value.kind is PytestRejectionKind.RECONCILIATION_REQUIRED

    assert inspector.calls == []
    assert adapter.attempts_used == len(runner.invocations) == 1
    assert workflow.recover() == checkpoint
    assert path.read_bytes() == original
