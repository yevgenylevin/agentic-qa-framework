"""Offline qualification of risk proposals and deterministic prioritization."""

import json

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.budget import BudgetUnavailableError, TokenBudget
from exercises.agentic_qa.contracts import ModelResponse, TokenUsage
from exercises.agentic_qa.execution import ExecutionPolicy
from exercises.agentic_qa.mock_provider import MockFailure, MockProvider
from exercises.agentic_qa.provider import ProviderError, ProviderFailureKind
from exercises.agentic_qa.requirements import AnalysisBindingError, RequirementInput
from exercises.agentic_qa.risk_planning import (
    RiskFinding,
    assess_requirement_risks,
    parse_risk_assessment,
)
from exercises.agentic_qa.structured_output import StructuredOutputError

SOURCE = RequirementInput(
    requirement_id="SEARCH-1", revision=2,
    text="Display search results and handle unavailable services.",
)
RISK = {
    "risk_id": "R1", "category": "reliability",
    "excerpt": "handle unavailable services",
    "description": "Stale results may remain visible after service failure.",
    "rationale": "The requirement does not specify error handling; likelihood is estimated.",
    "impact": 4, "likelihood": 3,
}
POLICY = ExecutionPolicy(
    max_attempts=1, attempt_timeout_seconds=2, total_timeout_seconds=4,
)


def _payload(**overrides):
    return {
        "requirement_id": SOURCE.requirement_id,
        "revision": SOURCE.revision,
        "risks": [RISK],
        **overrides,
    }


def _response(content):
    return ModelResponse(
        provider="mock", model="scripted", content=content,
        usage=TokenUsage(input_tokens=20, output_tokens=10),
    )


def _parse(**overrides):
    return parse_risk_assessment(_response(json.dumps(_payload(**overrides))), SOURCE)


def _invoke(provider, budget):
    return assess_requirement_risks(
        SOURCE, provider, input_token_upper_bound=100,
        max_output_tokens=100, policy=POLICY, budget=budget,
    )


@pytest.mark.parametrize(("impact", "likelihood", "score", "priority"), [
    (1, 1, 1, "low"), (1, 5, 5, "low"), (2, 3, 6, "medium"),
    (4, 3, 12, "medium"), (3, 5, 15, "high"),
    (5, 1, 5, "high"), (5, 5, 25, "high"),
])
def test_application_owned_risk_matrix(impact, likelihood, score, priority):
    risk = RiskFinding.model_validate({**RISK, "impact": impact, "likelihood": likelihood})
    assert (risk.score, risk.priority) == (score, priority)
    assert "priority" not in risk.model_dump()
    assert "score" not in risk.model_dump()


def test_order_respects_priority_score_impact_and_stable_identifier():
    risks = [
        {**RISK, "risk_id": "MED", "impact": 4, "likelihood": 3},
        {**RISK, "risk_id": "CRIT", "impact": 5, "likelihood": 1},
        {**RISK, "risk_id": "LOW", "impact": 1, "likelihood": 1},
        {**RISK, "risk_id": "B", "impact": 4, "likelihood": 4},
        {**RISK, "risk_id": "A", "impact": 4, "likelihood": 4},
        {**RISK, "risk_id": "TOP", "impact": 5, "likelihood": 5},
        {**RISK, "risk_id": "TIE", "impact": 3, "likelihood": 4},
    ]
    proposal = _parse(risks=risks)
    assert tuple(risk.risk_id for risk in proposal.prioritized_risks) == (
        "TOP", "A", "B", "CRIT", "MED", "TIE", "LOW",
    )
    assert proposal.risks[0].risk_id == "MED"


def test_contracts_are_immutable_and_empty_risks_grant_no_readiness():
    proposal = _parse()
    assert isinstance(proposal.risks, tuple)
    with pytest.raises(ValidationError):
        proposal.risks[0].impact = 5
    with pytest.raises(ValidationError):
        proposal.revision = 1
    empty = _parse(risks=[])
    assert empty.prioritized_risks == ()
    assert set(empty.model_dump()) == {"requirement_id", "revision", "risks"}


@pytest.mark.parametrize("overrides", [
    {"requirement_id": "SEARCH-2"}, {"revision": 1},
    {"risks": [{**RISK, "excerpt": "invented evidence"}]},
])
def test_proposal_must_match_application_owned_source(overrides):
    with pytest.raises(AnalysisBindingError):
        _parse(**overrides)


@pytest.mark.parametrize("overrides", [
    {"risks": [{**RISK, "impact": True}]},
    {"risks": [{**RISK, "impact": "5"}]},
    {"risks": [{**RISK, "impact": 0}]},
    {"risks": [{**RISK, "likelihood": 6}]},
    {"risks": [{**RISK, "category": "unknown"}]},
    {"risks": [{**RISK, "description": ""}]},
    {"risks": [{**RISK, "rationale": " "}]},
    {"risks": [{**RISK, "risk_id": "invalid id"}]},
    {"risks": [{**RISK, "score": 25}]},
    {"risks": [{**RISK, "priority": "high"}]},
    {"risks": [RISK, RISK]},
    {"risks": [{**RISK, "risk_id": f"R{i}"} for i in range(33)]},
    {"risk_assessment_complete": True},
    {"approved": True},
])
def test_invalid_or_privileged_risk_proposals_are_rejected(overrides):
    with pytest.raises(StructuredOutputError):
        _parse(**overrides)


@pytest.mark.parametrize("content", [
    '{"risks":', '{"revision":2,"revision":1}', "x" * 100_001,
], ids=["malformed-json", "duplicate-key", "oversized"])
def test_malformed_and_oversized_responses_are_rejected(content):
    with pytest.raises(StructuredOutputError):
        parse_risk_assessment(_response(content), SOURCE)


def test_bounded_mock_assessment_and_budget_accounting():
    provider = MockProvider([_response(json.dumps(_payload()))])
    budget = TokenBudget(max_tokens=200, max_attempts=1)
    assert _invoke(provider, budget) == _parse()
    assert budget.attempts_used == provider.invocation_count == 1
    assert budget.tokens_charged == 30


def test_budget_failure_prevents_risk_assessment_invocation():
    provider = MockProvider([_response(json.dumps(_payload()))])
    with pytest.raises(BudgetUnavailableError):
        _invoke(provider, TokenBudget(max_tokens=199, max_attempts=1))
    assert provider.invocation_count == 0


def test_provider_failure_does_not_produce_assessment():
    provider = MockProvider([MockFailure(
        kind=ProviderFailureKind.REFUSAL,
        usage=TokenUsage(input_tokens=10, output_tokens=0),
    )])
    with pytest.raises(ProviderError) as error:
        _invoke(provider, TokenBudget(max_tokens=200, max_attempts=1))
    assert error.value.kind == ProviderFailureKind.REFUSAL
