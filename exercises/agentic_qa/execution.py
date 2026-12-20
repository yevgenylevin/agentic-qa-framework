"""Bound one logical text request by time, retry and shared resource budgets."""

from collections.abc import Callable
from time import monotonic, sleep as system_sleep
from typing import Annotated

from pydantic import Field

from .budget import BudgetUnavailableError, TokenBudget
from .contracts import ModelRequest, ModelResponse, _Contract
from .provider import LLMProvider, ProviderError, ProviderFailureKind


class ExecutionPolicy(_Contract):
    """Strict settings for the timeout and fixed retry delay of a logical request."""

    max_attempts: Annotated[int, Field(gt=0)]
    attempt_timeout_seconds: Annotated[float, Field(gt=0, allow_inf_nan=False)]
    total_timeout_seconds: Annotated[float, Field(gt=0, allow_inf_nan=False)]
    retry_delay_seconds: Annotated[float, Field(ge=0, allow_inf_nan=False)] = 0.0


class RequestDeadlineExceeded(TimeoutError):
    """The logical request ran out of time or cannot fit its next retry delay."""

    def __init__(self) -> None:
        super().__init__("Model request cannot complete within its deadline.")


def execute_request(
    provider: LLMProvider,
    request: ModelRequest,
    *,
    input_token_upper_bound: int,
    policy: ExecutionPolicy,
    budget: TokenBudget,
    clock: Callable[[], float] = monotonic,
    sleep: Callable[[float], None] = system_sleep,
) -> ModelResponse:
    """Execute sequentially. Providers must honor their timeout to return promptly."""
    deadline = clock() + policy.total_timeout_seconds
    attempts_remaining = policy.max_attempts
    while True:
        if clock() >= deadline:
            raise RequestDeadlineExceeded()

        budget.reserve(input_token_upper_bound, request.max_output_tokens)
        invoked = False
        outcome = None
        try:
            started_at = clock()
            timeout = min(deadline - started_at, policy.attempt_timeout_seconds)
            if timeout <= 0:
                raise RequestDeadlineExceeded()
            attempts_remaining -= 1
            invoked = True
            outcome = _complete(provider, request, timeout)
            finished_at = clock()
        finally:
            if invoked:
                budget.reconcile(outcome.usage if outcome is not None else None)
            else:
                budget.release_unstarted()

        if finished_at >= deadline:
            raise RequestDeadlineExceeded()
        if isinstance(outcome, ModelResponse):
            if budget.blocked_reason is not None:
                raise BudgetUnavailableError(f"Model budget is blocked ({budget.blocked_reason}).")
            if finished_at - started_at < timeout:
                return outcome
            outcome = ProviderError(ProviderFailureKind.TIMEOUT, usage=outcome.usage)

        if not outcome.retryable or attempts_remaining == 0 or budget.blocked_reason is not None:
            raise outcome

        budget.check_available(input_token_upper_bound, request.max_output_tokens)
        if policy.retry_delay_seconds >= deadline - clock():
            raise RequestDeadlineExceeded()
        if policy.retry_delay_seconds:
            sleep(policy.retry_delay_seconds)


def _complete(
    provider: LLMProvider, request: ModelRequest, timeout: float
) -> ModelResponse | ProviderError:
    try:
        response = provider.complete(request, timeout_seconds=timeout)
    except ProviderError as error:
        return ProviderError(error.kind, usage=error.usage)
    except Exception:
        return ProviderError(ProviderFailureKind.UNEXPECTED)

    if isinstance(response, ModelResponse):
        return response
    return ProviderError(ProviderFailureKind.UNEXPECTED)
