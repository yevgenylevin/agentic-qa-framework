"""Offline qualification of requirements analysis proposals."""

import json

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.budget import BudgetUnavailableError, TokenBudget
from exercises.agentic_qa.contracts import ModelResponse, TokenUsage
from exercises.agentic_qa.execution import ExecutionPolicy
from exercises.agentic_qa.mock_provider import MockFailure, MockProvider
from exercises.agentic_qa.provider import ProviderError, ProviderFailureKind
from exercises.agentic_qa.requirements import (
    AnalysisBindingError,
    RequirementInput,
    analyze_requirement,
    parse_requirement_analysis,
)
from exercises.agentic_qa.structured_output import StructuredOutputError

SOURCE = RequirementInput(
    requirement_id="SEARCH-1", revision=1,
    text="Display relevant results quickly and handle server errors appropriately.",
)
FINDING = {
    "category": "ambiguous_language",
    "excerpt": "quickly",
    "question": "What is the maximum accepted response time?",
}
POLICY = ExecutionPolicy(
    max_attempts=1, attempt_timeout_seconds=2, total_timeout_seconds=4,
)


def _payload(**overrides):
    return {
        "requirement_id": SOURCE.requirement_id,
        "revision": SOURCE.revision,
        "findings": [FINDING],
        **overrides,
    }


def _response(content):
    return ModelResponse(
        provider="mock", model="scripted", content=content,
        usage=TokenUsage(input_tokens=20, output_tokens=10),
    )


def _parse(**overrides):
    return parse_requirement_analysis(
        _response(json.dumps(_payload(**overrides))), SOURCE,
    )


def _invoke(provider, budget):
    return analyze_requirement(
        SOURCE, provider, input_token_upper_bound=100,
        max_output_tokens=100, policy=POLICY, budget=budget,
    )


def test_findings_are_typed_immutable_and_bound_to_source():
    proposal = _parse()
    assert isinstance(proposal.findings, tuple)
    assert proposal.findings[0].excerpt == "quickly"
    with pytest.raises(ValidationError):
        proposal.findings[0].question = "Invent an answer"
    with pytest.raises(ValidationError):
        proposal.revision = 2


def test_empty_findings_make_no_approval_claim():
    proposal = _parse(findings=[])
    assert proposal.findings == ()
    assert set(proposal.model_dump()) == {"requirement_id", "revision", "findings"}


@pytest.mark.parametrize("overrides", [
    {"requirement_id": "SEARCH-2"}, {"revision": 2},
    {"findings": [{**FINDING, "excerpt": "HTTP 503"}]},
])
def test_mismatched_source_or_fabricated_excerpt_is_rejected(overrides):
    with pytest.raises(AnalysisBindingError):
        _parse(**overrides)


@pytest.mark.parametrize("overrides", [
    {"revision": True},
    {"revision": "1"},
    {"approved": True},
    {"required_ambiguities_resolved": True},
    {"findings": [{**FINDING, "resolved": True}]},
    {"findings": [{**FINDING, "category": "unknown"}]},
    {"findings": [{**FINDING, "excerpt": " "}]},
    {"findings": [{**FINDING, "question": " "}]},
    {"findings": [{**FINDING, "question": "x" * 513}]},
    {"findings": [FINDING] * 33},
    {"findings": None},
])
def test_invalid_or_privileged_proposals_are_rejected(overrides):
    with pytest.raises(StructuredOutputError):
        _parse(**overrides)


@pytest.mark.parametrize("content", [
    '{"findings":', '{"revision":1,"revision":2}', "[]", "x" * 100_001,
], ids=["malformed-json", "duplicate-key", "non-object", "oversized-response"])
def test_malformed_or_oversized_response_is_rejected(content):
    with pytest.raises(StructuredOutputError):
        parse_requirement_analysis(_response(content), SOURCE)


@pytest.mark.parametrize("overrides", [
    {"text": " "}, {"text": "x" * 4097}, {"revision": True},
    {"revision": 0}, {"requirement_id": "invalid id"},
])
def test_invalid_requirements_are_rejected(overrides):
    with pytest.raises(ValidationError):
        RequirementInput.model_validate({**SOURCE.model_dump(), **overrides})


def test_scripted_analysis_reuses_bounded_execution():
    provider = MockProvider([_response(json.dumps(_payload()))])
    budget = TokenBudget(max_tokens=200, max_attempts=1)
    assert _invoke(provider, budget) == _parse()
    assert provider.invocation_count == budget.attempts_used == 1
    assert budget.tokens_charged == 30


def test_exhausted_budget_prevents_invocation():
    provider = MockProvider([_response(json.dumps(_payload()))])
    with pytest.raises(BudgetUnavailableError):
        _invoke(provider, TokenBudget(max_tokens=199, max_attempts=1))
    assert provider.invocation_count == 0


def test_provider_refusal_cannot_create_a_proposal():
    provider = MockProvider([MockFailure(
        kind=ProviderFailureKind.REFUSAL,
        usage=TokenUsage(input_tokens=10, output_tokens=0),
    )])
    with pytest.raises(ProviderError) as error:
        _invoke(provider, TokenBudget(max_tokens=200, max_attempts=1))
    assert error.value.kind is ProviderFailureKind.REFUSAL


def test_model_injection_claim_does_not_create_readiness_evidence():
    provider = MockProvider([_response(json.dumps(_payload(approved=True)))])
    with pytest.raises(StructuredOutputError):
        _invoke(provider, TokenBudget(max_tokens=200, max_attempts=1))
