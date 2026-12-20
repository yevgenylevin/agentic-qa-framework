"""Offline requirements traceability, coverage review and G3 integration."""

import json
from uuid import uuid4

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.controller import (
    ApprovalBinding, ControlErrorKind, ScopedReadiness, TransitionProposal,
    TrustedApproval, WorkflowControlError, WorkflowTransitionController,
)
from exercises.agentic_qa.data_design import IntegerRangeConstraint, generate_data_candidates
from exercises.agentic_qa.persistence import WorkflowLimits
from exercises.agentic_qa.quality_gates import (
    CoverageEvidence, GateReason, GateStatus, RequirementsEvidence, RiskPlanningEvidence,
    evaluate_gate,
)
from exercises.agentic_qa.requirements import AnalysisBindingError, RequirementInput
from exercises.agentic_qa.risk_planning import RiskAssessmentProposal, RiskFinding
from exercises.agentic_qa.scenario_design import (
    CatalogScenario, ProposedScenario, ScenarioDesignContext, ScenarioSelectionProposal,
    SelectedScenario,
)
from exercises.agentic_qa.traceability import (
    CoverageReviewBinding, CoverageScope, ReviewStatus, TraceabilityLink, TraceabilityPlan,
    TrustedCoverageReview, assess_coverage, build_traceability_plan,
)
from exercises.agentic_qa.workflow import TransitionRequest, WorkflowEvent, WorkflowPhase, WorkflowState


def _scope(requirement_id="SEARCH-1", revision=3):
    requirement = RequirementInput(
        requirement_id=requirement_id, revision=revision,
        text="Private specification: page size is a strict integer from 1 to 100.",
    )
    constraint = IntegerRangeConstraint(
        constraint_id="C1", requirement_id=requirement_id, revision=revision,
        excerpt="strict integer from 1 to 100", minimum=1, maximum=100,
    )
    risk = RiskFinding(
        risk_id="R1", category="functional", excerpt=constraint.excerpt,
        description="Invalid page size could be accepted.", rationale="Estimated risk.",
        impact=4, likelihood=3,
    )
    catalog = CatalogScenario(
        scenario_id=f"SCN-{requirement_id}", requirement_id=requirement_id,
        revision=revision, description="Reviewed boundary test.",
    )
    context = ScenarioDesignContext(
        requirement=requirement,
        risks=RiskAssessmentProposal(requirement_id=requirement_id, revision=revision, risks=(risk,)),
        data_candidates=generate_data_candidates(requirement, constraint),
        catalog=(catalog,),
    )
    return CoverageScope(
        context=context, required_scenario_ids=(catalog.scenario_id,),
        required_risk_ids=("R1",), required_data_candidate_ids=("C1:minimum", "C1:below_min"),
    )


SCOPE = _scope()
OTHER = _scope("SEARCH-2")


def _selection(scope=SCOPE, *, risk_ids=("R1",), data_ids=("C1:minimum", "C1:below_min")):
    return SelectedScenario(
        scenario_id=scope.required_scenario_ids[0], risk_ids=risk_ids,
        data_candidate_ids=data_ids, rationale="Proposed boundary coverage.",
    )


def _proposal(scope=SCOPE, *, selected=None, proposed=()):
    req = scope.context.requirement
    return ScenarioSelectionProposal(
        requirement_id=req.requirement_id, revision=req.revision,
        selected=(_selection(scope),) if selected is None else selected,
        proposed=proposed,
    )


def _plan(scope=SCOPE, *, proposal=None):
    return build_traceability_plan((scope,), (_proposal(scope) if proposal is None else proposal,))


def _gate(assessment):
    return evaluate_gate(
        TransitionRequest(state=WorkflowState(phase=WorkflowPhase.TEST_DESIGN),
                          event=WorkflowEvent.REQUEST_EXECUTION),
        assessment.readiness.evidence,
    )


class Reviews:
    def __init__(self, record=None, *, fails=False):
        self.record = record
        self.fails = fails
        self.calls = 0

    def lookup(self, review_id):
        self.calls += 1
        if self.fails:
            raise RuntimeError("private review failure")
        return self.record


WORKFLOW = uuid4()
REVIEW_ID = uuid4()


def _review(plan, *, approved=True, workflow_id=WORKFLOW, revision=2):
    return TrustedCoverageReview(
        review_id=REVIEW_ID,
        binding=CoverageReviewBinding(
            workflow_id=workflow_id, source_revision=revision, plan_digest=plan.digest,
        ),
        approved=approved,
    )


def _assess(plan, record=None, *, review_id=REVIEW_ID, fails=False):
    return assess_coverage(
        plan, workflow_id=WORKFLOW, source_revision=2,
        reviews=Reviews(record, fails=fails), review_id=review_id,
    )


def test_complete_multi_requirement_mapping_and_safe_traceability():
    plan = build_traceability_plan((SCOPE, OTHER), (_proposal(), _proposal(OTHER)))
    assert plan.gaps == ()
    assert len(plan.links) == 2
    assert {link.requirement_id for link in plan.links} == {"SEARCH-1", "SEARCH-2"}
    safe = json.dumps(plan.safe_projection())
    assert "Private specification" not in safe
    assert "Reviewed boundary test" not in safe
    assert "Proposed boundary coverage" not in safe
    assert "SCN-SEARCH-1" in safe
    assert "C1:below_min" in safe


def test_missing_risk_and_data_mapping_prevents_complete_coverage():
    plan = _plan(proposal=_proposal(selected=(_selection(risk_ids=(), data_ids=("C1:minimum",)),)))
    assert len(plan.gaps) == 1
    gap = plan.gaps[0]
    assert not gap.missing_scenario_mapping
    assert gap.missing_risk_ids == ("R1",)
    assert gap.missing_data_candidate_ids == ("C1:below_min",)


def test_missing_requirement_cannot_disappear_from_coverage():
    plan = build_traceability_plan((SCOPE, OTHER), (_proposal(),))
    assert len(plan.gaps) == 1
    assert plan.gaps[0].requirement_id == "SEARCH-2"
    assert plan.gaps[0].missing_scenario_mapping


def test_draft_scenario_does_not_count_as_approved_catalog_coverage():
    draft = ProposedScenario(
        proposal_id="DRAFT-1", title="Proposed test", source_excerpt=SCOPE.context.requirement.text,
        expected_behavior="Reject invalid input.", rationale="Draft scenario.",
        risk_ids=("R1",), data_candidate_ids=("C1:minimum", "C1:below_min"),
    )
    plan = _plan(proposal=_proposal(selected=(), proposed=(draft,)))
    assert plan.links == ()
    assert plan.gaps[0].missing_scenario_ids == SCOPE.required_scenario_ids


def test_empty_required_sets_still_require_a_scenario_mapping():
    scope = CoverageScope(
        context=SCOPE.context, required_scenario_ids=(), required_risk_ids=(),
        required_data_candidate_ids=(),
    )
    plan = build_traceability_plan((scope,), ())
    assert plan.gaps[0].missing_scenario_mapping


@pytest.mark.parametrize("overrides", [
    {"required_scenario_ids": ("UNKNOWN",)},
    {"required_risk_ids": ("UNKNOWN",)},
    {"required_data_candidate_ids": ("C9:minimum",)},
    {"required_risk_ids": ("R1", "R1")},
    {"approved": True},
])
def test_invalid_required_coverage_is_rejected(overrides):
    with pytest.raises(ValidationError):
        CoverageScope.model_validate({
            "context": SCOPE.context, "required_scenario_ids": SCOPE.required_scenario_ids,
            "required_risk_ids": SCOPE.required_risk_ids,
            "required_data_candidate_ids": SCOPE.required_data_candidate_ids, **overrides,
        })


@pytest.mark.parametrize(("scopes", "proposals"), [
    ((SCOPE,), (_proposal(OTHER),)),
    ((SCOPE,), (_proposal(_scope(revision=2)),)),
    ((SCOPE,), (_proposal(), _proposal())),
], ids=["unknown-requirement", "stale-revision", "duplicate-proposal"])
def test_unbound_proposals_are_rejected(scopes, proposals):
    with pytest.raises(AnalysisBindingError):
        build_traceability_plan(scopes, proposals)


@pytest.mark.parametrize("bad", [
    {"revision": 2}, {"scenario_id": "UNKNOWN"},
    {"risk_ids": ("R9",)}, {"data_candidate_ids": ("C9:minimum",)},
])
def test_direct_plan_cannot_bypass_reference_validation(bad):
    link = TraceabilityLink.model_validate({**_plan().links[0].model_dump(), **bad})
    with pytest.raises(ValidationError):
        TraceabilityPlan(scopes=(SCOPE,), links=(link,))


def test_duplicate_links_and_duplicate_requirement_scopes_are_rejected():
    link = _plan().links[0]
    with pytest.raises(ValidationError):
        TraceabilityPlan(scopes=(SCOPE,), links=(link, link))
    with pytest.raises(ValidationError):
        TraceabilityPlan(scopes=(SCOPE, _scope(revision=2)), links=())
    with pytest.raises(ValidationError):
        TraceabilityPlan(scopes=(), links=())


def test_digest_is_stable_and_changes_when_plan_changes():
    complete = _plan()
    changed = _plan(proposal=_proposal(selected=(_selection(data_ids=("C1:minimum",)),)))
    assert complete.digest == _plan().digest
    assert complete.digest != changed.digest
    assert len(complete.digest) == 64


def test_complete_mapping_does_not_mean_approved_coverage():
    plan = _plan()
    reviews = Reviews()
    assessment = assess_coverage(plan, workflow_id=WORKFLOW, source_revision=2, reviews=reviews)
    assert reviews.calls == 0
    assert assessment.review_status is ReviewStatus.NOT_REQUESTED
    assert assessment.readiness.evidence == CoverageEvidence(
        required_coverage_mapped=True, required_coverage_approved=False,
    )
    assert _gate(assessment).reasons == (GateReason.REQUIRED_COVERAGE_NOT_APPROVED,)


def test_matching_review_satisfies_g3_without_authorizing_execution():
    plan = _plan()
    assessment = _assess(plan, _review(plan))
    assert assessment.review_status is ReviewStatus.APPROVED
    assert _gate(assessment).status is GateStatus.SATISFIED
    assert assessment.readiness.workflow_id == WORKFLOW
    assert assessment.readiness.source_revision == 2


def test_review_cannot_override_missing_coverage():
    plan = TraceabilityPlan(scopes=(SCOPE,), links=())
    assessment = _assess(plan, _review(plan))
    assert assessment.review_status is ReviewStatus.APPROVED
    assert _gate(assessment).reasons == (GateReason.REQUIRED_COVERAGE_NOT_MAPPED,)


@pytest.mark.parametrize("mode,expected", [
    ("missing", ReviewStatus.NOT_FOUND),
    ("denied", ReviewStatus.DENIED),
    ("stale", ReviewStatus.MISMATCH),
    ("workflow", ReviewStatus.MISMATCH),
    ("digest", ReviewStatus.MISMATCH),
    ("id", ReviewStatus.MISMATCH),
    ("invalid", ReviewStatus.INVALID),
    ("malformed-model", ReviewStatus.INVALID),
    ("outage", ReviewStatus.LOOKUP_FAILED),
])
def test_review_fails_closed(mode, expected):
    plan = _plan()
    review = _review(plan)
    if mode == "missing":
        review = None
    elif mode == "denied":
        review = _review(plan, approved=False)
    elif mode == "stale":
        review = _review(plan, revision=1)
    elif mode == "workflow":
        review = _review(plan, workflow_id=uuid4())
    elif mode == "digest":
        review = _review(TraceabilityPlan(scopes=(SCOPE,), links=()))
    elif mode == "id":
        review = TrustedCoverageReview(
            review_id=uuid4(), binding=review.binding, approved=True,
        )
    elif mode == "invalid":
        review = {"approved": True}
    elif mode == "malformed-model":
        review = TrustedCoverageReview.model_construct(
            review_id=REVIEW_ID, binding=review.binding, approved="true",
        )
    assessment = _assess(plan, review, fails=mode == "outage")
    assert assessment.review_status is expected
    assert _gate(assessment).status is GateStatus.BLOCKED
    assert "private review failure" not in repr(assessment)


def test_real_controller_preserves_separate_execution_approval(tmp_path):
    approvals = Reviews()
    controller = WorkflowTransitionController(
        tmp_path / "workflow.json",
        limits=WorkflowLimits(max_rollbacks=1, max_reexecutions=1),
        approvals=approvals,
    )
    state = controller.initialize()
    for event, evidence in (
        (WorkflowEvent.REQUEST_RISK_PLANNING, RequirementsEvidence(
            requirements_analyzed=True, required_ambiguities_resolved=True,
        )),
        (WorkflowEvent.REQUEST_TEST_DESIGN, RiskPlanningEvidence(
            risk_assessment_complete=True, required_test_data_ready=True,
        )),
    ):
        state = controller.advance(
            TransitionProposal(workflow_id=state.workflow_id, source_revision=state.revision, event=event),
            readiness=ScopedReadiness(
                workflow_id=state.workflow_id, source_revision=state.revision, evidence=evidence,
            ),
        )
    plan = _plan()
    review = _review(plan, workflow_id=state.workflow_id, revision=state.revision)
    assessment = assess_coverage(
        plan, workflow_id=state.workflow_id, source_revision=state.revision,
        reviews=Reviews(review), review_id=REVIEW_ID,
    )
    proposal = TransitionProposal(
        workflow_id=state.workflow_id, source_revision=state.revision,
        event=WorkflowEvent.REQUEST_EXECUTION,
    )
    with pytest.raises(WorkflowControlError) as error:
        controller.advance(proposal, readiness=assessment.readiness)
    assert error.value.kind is ControlErrorKind.APPROVAL_REQUIRED
    assert controller.recover() == state
    approval_id = uuid4()
    approvals.record = TrustedApproval(
        approval_id=approval_id,
        binding=ApprovalBinding(
            workflow_id=state.workflow_id, source_revision=state.revision,
            event=proposal.event, target=WorkflowState(phase=WorkflowPhase.EXECUTION),
            evidence=assessment.readiness.evidence,
        ),
        approved=True,
    )
    advanced = controller.advance(proposal, readiness=assessment.readiness, approval_id=approval_id)
    assert advanced.state.phase is WorkflowPhase.EXECUTION
    assert advanced.history[-1].approval_id == approval_id
