"""Offline STLC case study grounded in the existing GAD characterization tests."""

import json

import pytest

from exercises.agentic_qa.closure import (
    OpenFinding, ReleaseReason, ReleaseRecommendation,
)
from exercises.agentic_qa.pytest_adapter import PytestExecutionRejected, PytestRejectionKind
from exercises.agentic_qa.requirements import RequirementAnalysisProposal, RequirementInput
from exercises.agentic_qa.risk_planning import RiskAssessmentProposal, RiskFinding
from exercises.agentic_qa.scenario_design import CatalogScenario, ScenarioSelectionProposal, SelectedScenario
from exercises.agentic_qa.tool_contracts import pytest_tool_args
from exercises.agentic_qa.triage_assessment import EvidenceSufficiency
from exercises.agentic_qa.workflow import WorkflowPhase, WorkflowStatus
from exercises.diagnostics.reporting import ReportOutcome
from exercises.gad.environment import EXPECTED_DAEMON_ID_ENV, EXPECTED_DOCKER_HOST_ENV
from test_agentic_closure import _disposition, _finalize_approval, _input, _review, _security_blocked
from test_agentic_gad_adapter import CLEAN, GAD, RecordingInspector
from test_agentic_orchestration import Boundary
from test_agentic_pytest_adapter import _grant


# Proposed case-study acceptance criterion, not an assertion that the pinned
# application meets it. The catalog tests characterize its known behavior.
REQUIREMENT = RequirementInput(
    requirement_id="GAD-ARTICLE-FAILURE", revision=1,
    text="On HTTP 503 or a search transport abort, show error feedback, "
         "distinguish stale article results, and allow explicit same-page recovery.",
)
ANALYSIS = RequirementAnalysisProposal(
    requirement_id=REQUIREMENT.requirement_id, revision=1, findings=(),
)
RISK = RiskFinding(
    risk_id="STALE-RESULTS", category="functional",
    excerpt="show error feedback, distinguish stale article results",
    description="Previous results may appear to be the new query results.",
    rationale="Historical characterization showed missing error feedback.",
    impact=4, likelihood=4,
)
RISKS = RiskAssessmentProposal(
    requirement_id=REQUIREMENT.requirement_id, revision=1, risks=(RISK,),
)
CATALOG = tuple(
    CatalogScenario(
        scenario_id=identifier, requirement_id=REQUIREMENT.requirement_id,
        revision=1, description=description,
    )
    for identifier, description in (
        ("GAD-ARTICLE-503-CHAR", "Characterize HTTP 503, stale results and explicit recovery."),
        ("GAD-ARTICLE-ABORT-CHAR", "Characterize transport abort, stale results and explicit recovery."),
    )
)
SELECTION = ScenarioSelectionProposal(
    requirement_id=REQUIREMENT.requirement_id, revision=1,
    selected=tuple(
        SelectedScenario(
            scenario_id=scenario.scenario_id, risk_ids=(RISK.risk_id,), data_candidate_ids=(),
            rationale="Review the documented failure and same-page recovery behavior.",
        )
        for scenario in CATALOG
    ),
    proposed=(),
)


def _prepare(root, inspector):
    b = Boundary(
        root, script=(ANALYSIS, RISKS, SELECTION), requirement=REQUIREMENT, gad_inspector=inspector,
    )
    assert b.session.analyze() == ANALYSIS
    b.session.confirm_requirements(requirements_reviewed=True)
    assert b.session.assess_risks() == RISKS
    b.session.prepare_design(
        constraints=(), catalog=CATALOG,
        risk_assessment_complete=True, required_test_data_ready=True,
    )
    plan = b.session.select_scenarios(
        required_scenario_ids=tuple(item.scenario_id for item in CATALOG),
        required_risk_ids=(RISK.risk_id,), required_data_candidate_ids=(),
    )
    assert not plan.gaps
    checkpoint = b.session.enter_execution(
        review_id=b.grant_review(plan), approval_id=b.grant_transition(),
    )
    return b, plan, checkpoint


@pytest.mark.parametrize(("case", "code", "outcome"), [
    ("passed", 0, ReportOutcome.PASSED), ("failed", 1, ReportOutcome.FAILED),
])
def test_gad_characterization_to_closure_retains_product_and_security_findings(tmp_path, case, code, outcome):
    inspector = RecordingInspector()
    b, plan, checkpoint = _prepare(tmp_path, inspector)
    b.runner.case = case
    trace = b.session.execute(GAD, authorization_id=_grant(b.authorizations, checkpoint, proposal=GAD))
    assert trace.execution.proposal == GAD
    invocation, = b.runner.calls
    assert invocation.argv[1:1 + len(pytest_tool_args(GAD))] == pytest_tool_args(GAD)
    assert invocation.environment[EXPECTED_DAEMON_ID_ENV] == CLEAN.daemon_id
    assert invocation.environment[EXPECTED_DOCKER_HOST_ENV] == CLEAN.endpoint
    assert "QA_SECRET" not in invocation.environment
    assert len(inspector.calls) == 2 and not trace.execution.result.reconciliation_required
    assert trace.execution.result.native_exit_code == code
    assert trace.execution.result.report_evidence.outcome is outcome

    b.session.enter_triage()
    dispositions = () if code == 0 else (_disposition(trace, supported=False),)
    report = b.session.prepare_closure(_input(
        b, dispositions=dispositions, security=_security_blocked(),
        open_findings=(
            OpenFinding(finding_id="GAD-SEARCH-STALE", release_blocking=True),
            OpenFinding(finding_id="SEC-IMG-001", release_blocking=True),
        ),
    ))
    assert report.recommendation is ReleaseRecommendation.NO_GO
    assert ReleaseReason.SECURITY_BLOCKED in report.reasons
    assert ReleaseReason.OPEN_BLOCKING_FINDING in report.reasons
    assert ReleaseReason.SCENARIO_EXECUTION_UNQUALIFIED in report.reasons
    assert report.source.runs[0].review.plan_digest == plan.digest
    assert report.source.runs[0].execution.result.report_evidence.outcome is outcome
    assert {link.scenario_id for link in report.source.runs[0].links} == {
        item.scenario_id for item in CATALOG
    }
    if code == 1:
        assert report.dispositions[0].assessment.sufficiency is EvidenceSufficiency.INSUFFICIENT
        assert report.dispositions[0].assessment.proposal is None
    else:
        assert not report.dispositions
    assert REQUIREMENT.text not in json.dumps(report.safe_projection())
    b.session.enter_closure(report)
    finalized = b.session.finalize_closure(review_id=_review(b), approval_id=_finalize_approval(b))
    assert finalized.state.status is WorkflowStatus.FINALIZED
    assert report.recommendation is ReleaseRecommendation.NO_GO
    assert b.provider.invocation_count == 3 and len(b.runner.calls) == 1


def test_gad_case_study_refuses_unresolved_resource_inventory(tmp_path):
    inspector = RecordingInspector()
    inspector.snapshots = [CLEAN.model_copy(update={"has_recovery_records": True})]
    b, _, checkpoint = _prepare(tmp_path, inspector)
    with pytest.raises(PytestExecutionRejected) as error:
        b.session.execute(GAD, authorization_id=_grant(b.authorizations, checkpoint, proposal=GAD))
    assert error.value.kind is PytestRejectionKind.GAD_RESOURCES_UNRESOLVED
    assert not b.runner.calls and b.adapter.attempts_used == 0
    assert b.workflow.recover().state.phase is WorkflowPhase.EXECUTION
