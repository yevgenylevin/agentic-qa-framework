"""Offline qualification of scoped test selection and scenario proposals."""

import json

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.budget import BudgetUnavailableError, TokenBudget
from exercises.agentic_qa.contracts import ModelResponse, TokenUsage
from exercises.agentic_qa.data_design import IntegerRangeConstraint, generate_data_candidates
from exercises.agentic_qa.execution import ExecutionPolicy
from exercises.agentic_qa.mock_provider import MockFailure, MockProvider
from exercises.agentic_qa.provider import ProviderError, ProviderFailureKind
from exercises.agentic_qa.requirements import AnalysisBindingError, RequirementInput
from exercises.agentic_qa.risk_planning import RiskAssessmentProposal, RiskFinding
from exercises.agentic_qa.scenario_design import (
    CatalogScenario, ScenarioDesignContext, parse_scenario_selection,
    propose_scenario_selection,
)
from exercises.agentic_qa.structured_output import StructuredOutputError

SOURCE = RequirementInput(
    requirement_id="SEARCH-1", revision=3,
    text="Page size is a strict integer from 1 to 100.",
)
CONSTRAINT = IntegerRangeConstraint(
    constraint_id="C1", requirement_id="SEARCH-1", revision=3,
    excerpt="strict integer from 1 to 100", minimum=1, maximum=100,
)
DATA = generate_data_candidates(SOURCE, CONSTRAINT)
RISK = RiskFinding(
    risk_id="R1", category="functional", excerpt=SOURCE.text,
    description="Out-of-range page size may not be rejected.",
    rationale="Risk estimate based on strict range.", impact=4, likelihood=3,
)
RISKS = RiskAssessmentProposal(requirement_id="SEARCH-1", revision=3, risks=(RISK,))
CURRENT = CatalogScenario(
    scenario_id="SCN-RANGE", requirement_id="SEARCH-1", revision=3,
    description="Reviewed page range validation scenario.",
)
STALE = CatalogScenario(
    scenario_id="SCN-STALE", requirement_id="SEARCH-1", revision=2,
    description="Unrelated stale revision scenario.",
)
OTHER = CatalogScenario(
    scenario_id="SCN-OTHER", requirement_id="OTHER", revision=3,
    description="Unrelated requirement scenario.",
)
CONTEXT = ScenarioDesignContext(
    requirement=SOURCE, risks=RISKS, data_candidates=DATA, catalog=(CURRENT, STALE, OTHER),
)
SELECTED = {
    "scenario_id": CURRENT.scenario_id, "risk_ids": ["R1"],
    "data_candidate_ids": ["C1:minimum"], "rationale": "Exercise the lower limit.",
}
PROPOSED = {
    "proposal_id": "DRAFT-1", "title": "Reject below minimum",
    "source_excerpt": "strict integer from 1 to 100",
    "expected_behavior": "Reject a value below the minimum.",
    "risk_ids": ["R1"], "data_candidate_ids": ["C1:below_min"],
    "rationale": "Exercise the negative boundary.",
}
POLICY = ExecutionPolicy(
    max_attempts=1, attempt_timeout_seconds=2, total_timeout_seconds=4,
)


def _payload(**overrides):
    return {
        "requirement_id": SOURCE.requirement_id, "revision": SOURCE.revision,
        "selected": [SELECTED], "proposed": [PROPOSED], **overrides,
    }


def _response(content):
    return ModelResponse(
        provider="mock", model="scripted", content=content,
        usage=TokenUsage(input_tokens=20, output_tokens=10),
    )


def _parse(**overrides):
    return parse_scenario_selection(_response(json.dumps(_payload(**overrides))), CONTEXT)


def _invoke(provider, budget):
    return propose_scenario_selection(
        CONTEXT, provider, input_token_upper_bound=500,
        max_output_tokens=100, policy=POLICY, budget=budget,
    )


def test_scoped_catalog_and_immutable_proposals():
    assert CONTEXT.available_scenarios == (CURRENT,)
    proposal = _parse()
    assert proposal.selected[0].scenario_id == CURRENT.scenario_id
    assert proposal.proposed[0].proposal_id == "DRAFT-1"
    assert isinstance(proposal.selected[0].risk_ids, tuple)
    with pytest.raises(ValidationError):
        proposal.proposed[0].expected_behavior = "Run an arbitrary command"
    with pytest.raises(ValidationError):
        proposal.revision = 4


def test_empty_proposals_grant_no_coverage_or_approval():
    proposal = _parse(selected=[], proposed=[])
    assert proposal.selected == proposal.proposed == ()
    assert set(proposal.model_dump()) == {"requirement_id", "revision", "selected", "proposed"}


@pytest.mark.parametrize("overrides", [
    {"selected": [{**SELECTED, "scenario_id": "UNKNOWN"}]},
    {"selected": [{**SELECTED, "scenario_id": "SCN-STALE"}]},
    {"selected": [{**SELECTED, "scenario_id": "SCN-OTHER"}]},
    {"proposed": [{**PROPOSED, "proposal_id": "SCN-STALE"}]},
    {"selected": [{**SELECTED, "risk_ids": ["R9"]}]},
    {"proposed": [{**PROPOSED, "data_candidate_ids": ["C9:minimum"]}]},
    {"proposed": [{**PROPOSED, "source_excerpt": "fabricated criterion"}]},
    {"requirement_id": "OTHER"}, {"revision": 2},
])
def test_unknown_stale_and_unrelated_references_are_rejected(overrides):
    with pytest.raises(AnalysisBindingError):
        _parse(**overrides)


@pytest.mark.parametrize("overrides", [
    {"selected": [{**SELECTED, "scenario_id": "tests/test_secret.py::test"}]},
    {"selected": [{**SELECTED, "command": "pytest -k test"}]},
    {"selected": [{**SELECTED, "risk_ids": ["R1", "R1"]}]},
    {"proposed": [{**PROPOSED, "data_candidate_ids": ["C1:below_min", "C1:below_min"]}]},
    {"selected": [SELECTED, SELECTED]},
    {"proposed": [PROPOSED, PROPOSED]},
    {"proposed": [{**PROPOSED, "proposal_id": CURRENT.scenario_id}]},
    {"proposed": [{**PROPOSED, "approved": True}]},
    {"required_coverage_approved": True},
    {"selected": [SELECTED] * 33},
])
def test_privileged_or_unstructured_proposals_are_rejected(overrides):
    with pytest.raises(StructuredOutputError):
        _parse(**overrides)


@pytest.mark.parametrize("overrides", [
    {"catalog": (CURRENT, CURRENT)},
    {"data_candidates": (DATA[0], DATA[0])},
    {"risks": RiskAssessmentProposal(requirement_id="SEARCH-1", revision=2, risks=(RISK,))},
    {"requirement": RequirementInput(requirement_id="SEARCH-1", revision=3, text="Different source.")},
    {"data_candidates": generate_data_candidates(
        RequirementInput(requirement_id="SEARCH-1", revision=2, text=SOURCE.text),
        IntegerRangeConstraint(
            constraint_id="C1", requirement_id="SEARCH-1", revision=2,
            excerpt=CONSTRAINT.excerpt, minimum=1, maximum=100,
        ),
    )},
])
def test_context_rejects_ambiguous_or_mismatched_sources(overrides):
    with pytest.raises(ValidationError):
        ScenarioDesignContext.model_validate({
            "requirement": SOURCE, "risks": RISKS,
            "catalog": CONTEXT.catalog, "data_candidates": DATA, **overrides,
        })


@pytest.mark.parametrize("content", [
    '{"selected":', '{"revision":3,"revision":2}', "x" * 100_001,
], ids=["malformed-json", "duplicate-key", "oversized"])
def test_malformed_and_oversized_responses_are_rejected(content):
    with pytest.raises(StructuredOutputError):
        parse_scenario_selection(_response(content), CONTEXT)


def test_bounded_model_receives_only_scoped_safe_metadata():
    class InspectingProvider(MockProvider):
        def complete(self, request, *, timeout_seconds):
            payload = json.loads(request.input_text)
            assert [s["scenario_id"] for s in payload["catalog"]] == ["SCN-RANGE"]
            assert payload["risks"][0]["priority"] == "medium"
            assert all("value" not in candidate for candidate in payload["data_candidates"])
            assert "nodeid" not in request.input_text
            return super().complete(request, timeout_seconds=timeout_seconds)

    provider = InspectingProvider([_response(json.dumps(_payload()))])
    budget = TokenBudget(max_tokens=600, max_attempts=1)
    assert _invoke(provider, budget) == _parse()
    assert provider.invocation_count == budget.attempts_used == 1
    assert budget.tokens_charged == 30


def test_budget_blocks_model_invocation():
    provider = MockProvider([_response(json.dumps(_payload()))])
    with pytest.raises(BudgetUnavailableError):
        _invoke(provider, TokenBudget(max_tokens=599, max_attempts=1))
    assert provider.invocation_count == 0


def test_provider_failure_cannot_generate_scenario_selection():
    provider = MockProvider([MockFailure(
        kind=ProviderFailureKind.REFUSAL,
        usage=TokenUsage(input_tokens=10, output_tokens=0),
    )])
    with pytest.raises(ProviderError) as error:
        _invoke(provider, TokenBudget(max_tokens=600, max_attempts=1))
    assert error.value.kind == ProviderFailureKind.REFUSAL
