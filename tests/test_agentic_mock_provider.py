"""Verify scripted offline behavior at the provider and execution boundaries."""

import pytest
from pydantic import BaseModel, ConfigDict, Field

from exercises.agentic_qa.budget import BudgetUnavailableError, TokenBudget
from exercises.agentic_qa.contracts import ModelRequest, ModelResponse, TokenUsage
from exercises.agentic_qa.execution import ExecutionPolicy, execute_request
from exercises.agentic_qa.mock_provider import (
    MockFailure,
    MockInvocation,
    MockProvider,
    MockScenarioExhausted,
)
from exercises.agentic_qa.provider import LLMProvider, ProviderError, ProviderFailureKind
from exercises.agentic_qa.structured_output import (
    StructuredOutputError,
    parse_structured_response,
)

REQUEST = ModelRequest(
    instructions="private instructions",
    input_text="private input content",
    max_output_tokens=4,
)
POLICY = ExecutionPolicy(
    max_attempts=3,
    attempt_timeout_seconds=2,
    total_timeout_seconds=4,
    retry_delay_seconds=0.5,
)


class Sample(BaseModel):
    model_config = ConfigDict(extra="forbid")

    count: int = Field(ge=1)


class FakeClock:
    def __init__(self) -> None:
        self.now = 100.0
        self.delays: list[float] = []

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.delays.append(seconds)
        self.now += seconds


def _response(
    content: str = '{"count": 1}',
    *,
    input_tokens: int | None = 2,
    output_tokens: int | None = 1,
) -> ModelResponse:
    return ModelResponse(
        provider="mock",
        model="scripted",
        content=content,
        usage=TokenUsage(input_tokens=input_tokens, output_tokens=output_tokens),
    )


def _execute(provider: LLMProvider, budget: TokenBudget, clock: FakeClock) -> ModelResponse:
    return execute_request(
        provider,
        REQUEST,
        input_token_upper_bound=3,
        policy=POLICY,
        budget=budget,
        clock=clock,
        sleep=clock.sleep,
    )


def test_ordered_scenarios_reproduce_independently_and_snapshot_the_script(caplog, capsys):
    first = _response('{"count": 1}')
    second = _response('{"count": 2}')
    scenario = [first, second]
    providers = (MockProvider(scenario), MockProvider(scenario))
    scenario.reverse()

    for provider in providers:
        assert provider.complete(REQUEST, timeout_seconds=1) == first
        assert provider.complete(REQUEST, timeout_seconds=0.25) == second
        assert provider.invocation_count == 2
        assert provider.invocations == (MockInvocation(1, 4), MockInvocation(0.25, 4))

        captured = capsys.readouterr()
        observed = repr(provider.invocations) + caplog.text + captured.out + captured.err
        assert REQUEST.instructions not in observed
        assert REQUEST.input_text not in observed


@pytest.mark.parametrize("timeout", [False, True, 0, -1, "1", None, float("nan"), float("inf")])
def test_invalid_timeout_is_rejected_without_advancing_the_script(timeout):
    response = _response()
    provider = MockProvider([response])

    with pytest.raises(ValueError, match="finite positive number"):
        provider.complete(REQUEST, timeout_seconds=timeout)

    assert provider.invocation_count == 0
    assert provider.complete(REQUEST, timeout_seconds=1) == response


def test_scripted_failures_are_fresh_and_sanitized():
    failure = MockFailure(kind=ProviderFailureKind.REFUSAL, usage=None)
    provider = MockProvider([failure, failure])

    with pytest.raises(ProviderError) as first:
        provider.complete(REQUEST, timeout_seconds=1)
    first.value.add_note("private exception note")
    with pytest.raises(ProviderError) as second:
        provider.complete(REQUEST, timeout_seconds=1)

    assert first.value is not second.value
    assert second.value.kind is ProviderFailureKind.REFUSAL
    assert second.value.usage is None
    assert str(second.value) == "Model provider failed (refusal)."
    assert second.value.__context__ is None
    assert not hasattr(second.value, "__notes__")
    assert provider.invocation_count == 2


def test_exhausted_scenario_stays_exhausted_and_records_calls():
    provider = MockProvider([_response()])
    provider.complete(REQUEST, timeout_seconds=1)

    for _ in range(2):
        with pytest.raises(MockScenarioExhausted) as error:
            provider.complete(REQUEST, timeout_seconds=1)

        assert error.value.kind is ProviderFailureKind.PERMANENT
        assert error.value.usage == TokenUsage(input_tokens=0, output_tokens=0)

    assert provider.invocation_count == 3


def test_empty_scenario_is_a_permanent_failure_through_bounded_execution():
    provider = MockProvider([])
    budget = TokenBudget(max_tokens=7, max_attempts=3)
    clock = FakeClock()

    with pytest.raises(ProviderError) as error:
        _execute(provider, budget, clock)

    assert error.value.kind is ProviderFailureKind.PERMANENT
    assert budget.attempts_used == provider.invocation_count == 1
    assert budget.tokens_charged == budget.reported_tokens == 0
    assert budget.blocked_reason is None
    assert clock.delays == []


def test_bounded_execution_returns_validated_structured_output():
    provider = MockProvider([_response('{"count": 3}')])
    budget = TokenBudget(max_tokens=7, max_attempts=1)

    response = _execute(provider, budget, FakeClock())

    assert parse_structured_response(response, Sample) == Sample(count=3)
    assert provider.invocations == (MockInvocation(2, 4),)
    assert budget.tokens_charged == budget.reported_tokens == 3


def test_classified_transient_failure_is_charged_before_retry_and_success():
    failure = MockFailure(
        kind=ProviderFailureKind.TRANSIENT,
        usage=TokenUsage(input_tokens=1, output_tokens=0),
    )
    provider = MockProvider([failure, _response()])
    budget = TokenBudget(max_tokens=8, max_attempts=2)
    clock = FakeClock()

    assert parse_structured_response(_execute(provider, budget, clock), Sample) == Sample(count=1)
    assert provider.invocation_count == budget.attempts_used == 2
    assert budget.tokens_charged == budget.reported_tokens == 4
    assert clock.delays == [0.5]


def test_permanent_failure_does_not_consume_the_next_step():
    usage = TokenUsage(input_tokens=1, output_tokens=0)
    response = _response()
    provider = MockProvider([MockFailure(kind=ProviderFailureKind.PERMANENT, usage=usage), response])
    budget = TokenBudget(max_tokens=8, max_attempts=2)
    clock = FakeClock()

    with pytest.raises(ProviderError) as error:
        _execute(provider, budget, clock)

    assert error.value.kind is ProviderFailureKind.PERMANENT
    assert error.value.usage == usage
    assert provider.invocation_count == 1
    assert clock.delays == []
    assert _execute(provider, budget, clock) == response


@pytest.mark.parametrize(
    ("content", "stage"),
    [('{"count":', "parsing"), ('{"count": "1"}', "validation")],
)
def test_structured_output_errors_leave_the_attempt_accounted_for(content, stage):
    provider = MockProvider([_response(content)])
    budget = TokenBudget(max_tokens=7, max_attempts=3)
    clock = FakeClock()

    response = _execute(provider, budget, clock)
    with pytest.raises(StructuredOutputError) as error:
        parse_structured_response(response, Sample)

    assert error.value.stage == stage
    assert provider.invocation_count == 1
    assert budget.tokens_charged == budget.reported_tokens == 3
    assert clock.delays == []


@pytest.mark.parametrize(
    ("response", "reason", "reported", "charged"),
    [
        (_response(input_tokens=None), "unknown_usage", 1, 7),
        (_response(input_tokens=4), "reservation_overrun", 5, 5),
        (_response(output_tokens=5), "reservation_overrun", 7, 7),
    ],
    ids=["unknown", "input-overrun", "output-overrun"],
)
def test_unknown_usage_and_overruns_block_further_invocation(response, reason, reported, charged):
    provider = MockProvider([response, _response()])
    budget = TokenBudget(max_tokens=20, max_attempts=3)
    clock = FakeClock()

    with pytest.raises(BudgetUnavailableError, match=reason):
        _execute(provider, budget, clock)
    with pytest.raises(BudgetUnavailableError, match=reason):
        _execute(provider, budget, clock)

    assert provider.invocation_count == budget.attempts_used == 1
    assert budget.reported_tokens == reported
    assert budget.tokens_charged == charged
    assert clock.delays == []


@pytest.mark.parametrize(
    ("max_tokens", "max_attempts", "reason"),
    [(6, 1, "token budget"), (7, 0, "attempt budget")],
)
def test_budget_denial_prevents_mock_invocation(max_tokens, max_attempts, reason):
    provider = MockProvider([_response()])
    budget = TokenBudget(max_tokens=max_tokens, max_attempts=max_attempts)
    clock = FakeClock()

    with pytest.raises(BudgetUnavailableError, match=reason):
        _execute(provider, budget, clock)

    assert provider.invocations == ()
    assert provider.invocation_count == budget.attempts_used == 0
    assert clock.delays == []
