"""Verify provider execution and shared accounting with an offline clock."""

from traceback import format_exception

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.budget import BudgetUnavailableError, TokenBudget
from exercises.agentic_qa.contracts import ModelRequest, ModelResponse, TokenUsage
from exercises.agentic_qa.execution import (
    ExecutionPolicy,
    RequestDeadlineExceeded,
    execute_request,
)
from exercises.agentic_qa.provider import ProviderError, ProviderFailureKind

REQUEST = ModelRequest(instructions="Summarize.", input_text="Evidence", max_output_tokens=4)
POLICY_SETTINGS = {
    "max_attempts": 3,
    "attempt_timeout_seconds": 2,
    "total_timeout_seconds": 5,
    "retry_delay_seconds": 0.5,
}


class FakeClock:
    def __init__(self) -> None:
        self.now = 100.0
        self.delays: list[float] = []

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.delays.append(seconds)
        self.now += seconds


class ScriptedProvider:
    def __init__(
        self, clock: FakeClock, *steps: tuple[float, ModelResponse | Exception]
    ) -> None:
        self.clock = clock
        self.steps = iter(steps)
        self.timeouts: list[float] = []

    def complete(self, request: ModelRequest, *, timeout_seconds: float) -> ModelResponse:
        self.timeouts.append(timeout_seconds)
        elapsed, outcome = next(self.steps)
        self.clock.now += elapsed
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def _usage(input_tokens: int | None = 2, output_tokens: int | None = 1) -> TokenUsage:
    return TokenUsage(input_tokens=input_tokens, output_tokens=output_tokens)


def _response(input_tokens: int | None = 2, output_tokens: int | None = 1) -> ModelResponse:
    return ModelResponse(
        provider="offline",
        model="test-model",
        content="Result",
        usage=_usage(input_tokens, output_tokens),
    )


def _execute(
    provider: ScriptedProvider,
    budget: TokenBudget,
    *,
    input_bound: int = 6,
    **policy_overrides,
) -> ModelResponse:
    return execute_request(
        provider,
        REQUEST,
        input_token_upper_bound=input_bound,
        policy=ExecutionPolicy.model_validate({**POLICY_SETTINGS, **policy_overrides}),
        budget=budget,
        clock=provider.clock,
        sleep=provider.clock.sleep,
    )


def test_exact_budget_is_reserved_before_provider_invocation():
    clock = FakeClock()
    budget = TokenBudget(max_tokens=10, max_attempts=1)
    expected = _response(6, 4)

    class InspectingProvider:
        def complete(self, request: ModelRequest, *, timeout_seconds: float) -> ModelResponse:
            assert request is REQUEST
            assert timeout_seconds == 2
            assert budget.attempts_used == 1
            assert budget.tokens_charged == 10
            return expected

    result = execute_request(
        InspectingProvider(),
        REQUEST,
        input_token_upper_bound=6,
        policy=ExecutionPolicy.model_validate(POLICY_SETTINGS),
        budget=budget,
        clock=clock,
        sleep=clock.sleep,
    )

    assert result is expected
    assert budget.tokens_charged == budget.reported_tokens == 10
    assert budget.attempts_used == 1


def test_reconciliation_refunds_unused_tokens_and_preserves_cumulative_accounting():
    provider = ScriptedProvider(FakeClock(), (0, _response()), (0, _response(4, 2)))
    budget = TokenBudget(max_tokens=13, max_attempts=5)

    _execute(provider, budget)
    assert budget.tokens_charged == 3
    _execute(provider, budget)
    assert budget.tokens_charged == budget.reported_tokens == 9

    with pytest.raises(BudgetUnavailableError, match="token budget"):
        _execute(provider, budget)
    assert budget.attempts_used == 2
    assert provider.timeouts == [2, 2]


def test_attempt_budget_is_independent_of_known_zero_usage():
    provider = ScriptedProvider(FakeClock(), (0, _response(0, 0)))
    budget = TokenBudget(max_tokens=10, max_attempts=1)

    _execute(provider, budget)
    with pytest.raises(BudgetUnavailableError, match="attempt budget"):
        _execute(provider, budget)

    assert budget.tokens_charged == budget.reported_tokens == 0
    assert budget.blocked_reason is None
    assert provider.timeouts == [2]


@pytest.mark.parametrize(
    "kind",
    [ProviderFailureKind.TRANSIENT, ProviderFailureKind.TIMEOUT, ProviderFailureKind.RATE_LIMITED],
)
def test_retryable_failures_charge_usage_and_share_the_deadline(kind):
    clock = FakeClock()
    failure = ProviderError(kind, usage=_usage(3, 1))
    provider = ScriptedProvider(clock, (1.5, failure), (0.5, _response()))
    budget = TokenBudget(max_tokens=14, max_attempts=2)

    assert _execute(provider, budget, total_timeout_seconds=3).content == "Result"

    assert provider.timeouts == [2, 1]
    assert clock.delays == [0.5]
    assert budget.tokens_charged == budget.reported_tokens == 7
    assert budget.attempts_used == 2


def test_retry_exhaustion_surfaces_last_failure_without_another_delay():
    clock = FakeClock()
    first = ProviderError(ProviderFailureKind.TRANSIENT, usage=_usage())
    last = ProviderError(ProviderFailureKind.RATE_LIMITED, usage=_usage(0, 0))
    provider = ScriptedProvider(clock, (0, first), (0, last))
    budget = TokenBudget(max_tokens=30, max_attempts=5)

    with pytest.raises(ProviderError) as error:
        _execute(provider, budget, max_attempts=2)

    assert error.value.kind is last.kind
    assert error.value.usage == last.usage
    assert clock.delays == [0.5]
    assert budget.attempts_used == 2
    assert budget.tokens_charged == 3


@pytest.mark.parametrize(
    ("tokens", "attempts", "message"),
    [(12, 5, "token budget"), (30, 1, "attempt budget")],
)
def test_retry_cannot_reserve_again_when_shared_budget_is_exhausted(tokens, attempts, message):
    clock = FakeClock()
    failure = ProviderError(ProviderFailureKind.TRANSIENT, usage=_usage())
    provider = ScriptedProvider(clock, (0, failure))
    budget = TokenBudget(max_tokens=tokens, max_attempts=attempts)

    with pytest.raises(BudgetUnavailableError, match=message):
        _execute(provider, budget)

    assert provider.timeouts == [2]
    assert clock.delays == []
    assert budget.tokens_charged == 3


@pytest.mark.parametrize(
    ("usage", "reported", "charged", "reason"),
    [
        (None, 0, 10, "unknown_usage"),
        (_usage(None, 1), 1, 10, "unknown_usage"),
        (_usage(7, None), 7, 11, "reservation_overrun"),
        (_usage(7, 0), 7, 7, "reservation_overrun"),
        (_usage(6, 5), 11, 11, "reservation_overrun"),
    ],
)
def test_uncertain_usage_and_overruns_retain_accounting_and_block_future_calls(
    usage, reported, charged, reason
):
    clock = FakeClock()
    failure = ProviderError(ProviderFailureKind.TRANSIENT, usage=usage)
    provider = ScriptedProvider(clock, (0, failure))
    budget = TokenBudget(max_tokens=10, max_attempts=5)

    with pytest.raises(ProviderError):
        _execute(provider, budget)
    with pytest.raises(BudgetUnavailableError, match=reason):
        _execute(provider, budget)

    assert provider.timeouts == [2]
    assert clock.delays == []
    assert budget.reported_tokens == reported
    assert budget.tokens_charged == charged
    assert budget.blocked_reason == reason


@pytest.mark.parametrize(
    ("counts", "reported", "charged", "reason"),
    [
        pytest.param((None, None), 0, 10, "unknown_usage", id="unknown"),
        pytest.param((None, 1), 1, 10, "unknown_usage", id="partially-known"),
        pytest.param((7, 0), 7, 7, "reservation_overrun", id="input-overrun"),
        pytest.param((6, 5), 11, 11, "reservation_overrun", id="output-overrun"),
    ],
)
def test_timely_success_that_blocks_budget_is_rejected_without_retry(
    counts, reported, charged, reason
):
    clock = FakeClock()
    provider = ScriptedProvider(clock, (0, _response(*counts)))
    budget = TokenBudget(max_tokens=20, max_attempts=3)

    with pytest.raises(BudgetUnavailableError) as error:
        _execute(provider, budget)
    assert str(error.value) == f"Model budget is blocked ({reason})."
    with pytest.raises(BudgetUnavailableError, match=reason):
        _execute(provider, budget)

    assert budget.reported_tokens == reported
    assert budget.tokens_charged == charged
    assert budget.blocked_reason == reason
    assert budget.attempts_used == 1
    assert provider.timeouts == [2]
    assert clock.delays == []


@pytest.mark.parametrize("elapsed", [1, 1.25])
@pytest.mark.parametrize(
    ("counts", "reported", "charged", "reason"),
    [
        ((2, 1), 3, 3, None),
        ((None, 1), 1, 10, "unknown_usage"),
        ((7, 1), 8, 8, "reservation_overrun"),
    ],
)
def test_response_at_or_after_deadline_is_rejected_after_accounting(
    elapsed, counts, reported, charged, reason
):
    provider = ScriptedProvider(FakeClock(), (elapsed, _response(*counts)))
    budget = TokenBudget(max_tokens=20, max_attempts=3)

    with pytest.raises(RequestDeadlineExceeded):
        _execute(provider, budget, total_timeout_seconds=1)

    assert provider.timeouts == [1]
    assert budget.reported_tokens == reported
    assert budget.tokens_charged == charged
    assert budget.blocked_reason == reason
    assert budget.attempts_used == 1


def test_failure_after_deadline_is_accounted_for_and_cannot_retry():
    failure = ProviderError(ProviderFailureKind.TIMEOUT, usage=_usage(5, 1))
    provider = ScriptedProvider(FakeClock(), (1.25, failure))
    budget = TokenBudget(max_tokens=20, max_attempts=3)

    with pytest.raises(RequestDeadlineExceeded):
        _execute(provider, budget, total_timeout_seconds=1)

    assert provider.timeouts == [1]
    assert budget.tokens_charged == budget.reported_tokens == 6


def test_deadline_expired_during_reservation_releases_the_unstarted_attempt():
    clock = FakeClock()
    provider = ScriptedProvider(clock)

    class DelayedBudget(TokenBudget):
        def reserve(self, input_token_upper_bound: int, max_output_tokens: int) -> None:
            super().reserve(input_token_upper_bound, max_output_tokens)
            clock.now += 1

    budget = DelayedBudget(max_tokens=10, max_attempts=1)

    with pytest.raises(RequestDeadlineExceeded):
        _execute(provider, budget, total_timeout_seconds=1)

    assert provider.timeouts == []
    assert budget.tokens_charged == budget.attempts_used == 0
    budget.check_available(6, 4)


def test_response_at_attempt_timeout_can_retry_with_known_usage():
    provider = ScriptedProvider(FakeClock(), (2, _response()), (0, _response()))
    budget = TokenBudget(max_tokens=20, max_attempts=3)

    assert _execute(provider, budget, retry_delay_seconds=0).content == "Result"

    assert provider.timeouts == [2, 2]
    assert provider.clock.delays == []
    assert budget.tokens_charged == budget.reported_tokens == 6


def test_delay_that_consumes_remaining_time_does_not_start_a_retry():
    clock = FakeClock()
    failure = ProviderError(ProviderFailureKind.RATE_LIMITED, usage=_usage())
    provider = ScriptedProvider(clock, (1.5, failure))
    budget = TokenBudget(max_tokens=20, max_attempts=3)

    with pytest.raises(RequestDeadlineExceeded):
        _execute(provider, budget, total_timeout_seconds=2)

    assert provider.timeouts == [2]
    assert clock.delays == []
    assert budget.tokens_charged == 3


def test_deadline_expired_after_sleep_does_not_authorize_a_retry():
    clock = FakeClock()
    failure = ProviderError(ProviderFailureKind.TRANSIENT, usage=_usage())
    provider = ScriptedProvider(clock, (0, failure))
    budget = TokenBudget(max_tokens=20, max_attempts=3)

    def oversleep(seconds: float) -> None:
        clock.sleep(seconds)
        clock.now += 5

    with pytest.raises(RequestDeadlineExceeded):
        execute_request(
            provider,
            REQUEST,
            input_token_upper_bound=6,
            policy=ExecutionPolicy.model_validate(POLICY_SETTINGS),
            budget=budget,
            clock=clock,
            sleep=oversleep,
        )

    assert clock.delays == [0.5]
    assert provider.timeouts == [2]
    assert budget.attempts_used == 1


@pytest.mark.parametrize(
    "kind",
    [ProviderFailureKind.PERMANENT, ProviderFailureKind.REFUSAL, ProviderFailureKind.TRUNCATED],
)
def test_nonretryable_failures_are_sanitized_and_settle_usage(kind):
    clock = FakeClock()
    failure = ProviderError(kind, usage=_usage(1, 2))
    failure.__cause__ = RuntimeError("raw-provider-secret")
    failure.add_note("raw-provider-secret")
    provider = ScriptedProvider(clock, (0, failure))
    budget = TokenBudget(max_tokens=30, max_attempts=3)

    with pytest.raises(ProviderError) as error:
        _execute(provider, budget)

    assert error.value.kind is kind
    assert error.value.usage == _usage(1, 2)
    assert error.value.__cause__ is error.value.__context__ is None
    assert "raw-provider-secret" not in "".join(format_exception(error.value))
    assert budget.tokens_charged == 3
    assert provider.timeouts == [2]
    assert clock.delays == []


def test_unclassified_exception_is_sanitized_never_retried_and_blocks_budget():
    clock = FakeClock()
    provider = ScriptedProvider(clock, (0, TimeoutError("raw-provider-secret")))
    budget = TokenBudget(max_tokens=20, max_attempts=3)

    with pytest.raises(ProviderError) as error:
        _execute(provider, budget)

    assert error.value.kind is ProviderFailureKind.UNEXPECTED
    assert error.value.__cause__ is error.value.__context__ is None
    assert "raw-provider-secret" not in "".join(format_exception(error.value))
    assert budget.tokens_charged == 10
    assert budget.blocked_reason == "unknown_usage"
    assert provider.timeouts == [2]
    assert clock.delays == []


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("max_attempts", 0),
        ("max_attempts", True),
        ("max_attempts", 2.0),
        ("attempt_timeout_seconds", 0),
        ("attempt_timeout_seconds", "1"),
        ("attempt_timeout_seconds", False),
        ("attempt_timeout_seconds", float("inf")),
        ("total_timeout_seconds", -1),
        ("total_timeout_seconds", True),
        ("total_timeout_seconds", float("nan")),
        ("retry_delay_seconds", -1),
        ("retry_delay_seconds", True),
        ("retry_delay_seconds", float("inf")),
        ("unexpected", 1),
    ],
)
def test_malformed_policy_is_rejected(field, value):
    with pytest.raises(ValidationError) as error:
        ExecutionPolicy.model_validate({**POLICY_SETTINGS, field: value})

    assert error.value.errors()[0]["loc"] == (field,)


@pytest.mark.parametrize(("tokens", "attempts"), [(-1, 1), (True, 1), (10, False), (10, -1)])
def test_malformed_budget_limits_are_rejected(tokens, attempts):
    with pytest.raises(ValueError):
        TokenBudget(max_tokens=tokens, max_attempts=attempts)


@pytest.mark.parametrize("bound", [-1, True, 1.5])
def test_invalid_input_bound_prevents_any_provider_invocation(bound):
    provider = ScriptedProvider(FakeClock())
    budget = TokenBudget(max_tokens=20, max_attempts=3)

    with pytest.raises(ValueError, match="input_token_upper_bound"):
        _execute(provider, budget, input_bound=bound)

    assert provider.timeouts == []
    assert budget.tokens_charged == budget.attempts_used == 0
