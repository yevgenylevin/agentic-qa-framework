"""Shared token and attempt accounting for sequential provider execution."""

from typing import Literal

from .contracts import TokenUsage


class BudgetUnavailableError(RuntimeError):
    """The shared budget cannot authorize another provider invocation."""


class TokenBudget:
    """Reserve tokens per attempt and retain accounting across logical requests."""

    def __init__(self, *, max_tokens: int, max_attempts: int) -> None:
        _require_integer_at_least("max_tokens", max_tokens, 0)
        _require_integer_at_least("max_attempts", max_attempts, 0)
        self._max_tokens = max_tokens
        self._max_attempts = max_attempts
        self._tokens_charged = 0
        self._reported_tokens = 0
        self._attempts_used = 0
        self._blocked_reason: Literal["unknown_usage", "reservation_overrun"] | None = None
        self._reservation: tuple[int, int] | None = None

    @property
    def tokens_charged(self) -> int:
        """Tokens charged to the budget, including retained reservations."""
        return self._tokens_charged

    @property
    def reported_tokens(self) -> int:
        """Sum of all known input and output counts reported so far."""
        return self._reported_tokens

    @property
    def attempts_used(self) -> int:
        return self._attempts_used

    @property
    def blocked_reason(self) -> Literal["unknown_usage", "reservation_overrun"] | None:
        return self._blocked_reason

    def check_available(self, input_token_upper_bound: int, max_output_tokens: int) -> None:
        """Check eligibility without charging a reservation."""
        _require_integer_at_least("input_token_upper_bound", input_token_upper_bound, 0)
        _require_integer_at_least("max_output_tokens", max_output_tokens, 1)
        if self._blocked_reason is not None:
            raise BudgetUnavailableError(f"Model budget is blocked ({self._blocked_reason}).")
        if self._reservation is not None:
            raise BudgetUnavailableError("Model budget already has an unsettled attempt.")
        if self._attempts_used >= self._max_attempts:
            raise BudgetUnavailableError("Model attempt budget is exhausted.")
        if self._tokens_charged + input_token_upper_bound + max_output_tokens > self._max_tokens:
            raise BudgetUnavailableError("Model token budget cannot cover the next reservation.")

    def reserve(self, input_token_upper_bound: int, max_output_tokens: int) -> None:
        """Charge one attempt and reserve both token bounds before invoking a provider."""
        self.check_available(input_token_upper_bound, max_output_tokens)
        self._reservation = (input_token_upper_bound, max_output_tokens)
        self._tokens_charged += input_token_upper_bound + max_output_tokens
        self._attempts_used += 1

    def release_unstarted(self) -> None:
        """Release a reservation only when the provider was never invoked."""
        if self._reservation is None:
            raise RuntimeError("Model budget has no unstarted reservation to release.")
        self._tokens_charged -= sum(self._reservation)
        self._attempts_used -= 1
        self._reservation = None

    def reconcile(self, usage: TokenUsage | None) -> None:
        """Settle one attempt. Partial usage retains its reservation and any known overage."""
        if self._reservation is None:
            raise RuntimeError("Model budget has no reservation to reconcile.")

        reserved_input, reserved_output = self._reservation
        input_tokens = usage.input_tokens if usage is not None else None
        output_tokens = usage.output_tokens if usage is not None else None
        known_input = input_tokens if input_tokens is not None else 0
        known_output = output_tokens if output_tokens is not None else 0
        self._reported_tokens += known_input + known_output
        overage = max(0, known_input - reserved_input) + max(0, known_output - reserved_output)

        if input_tokens is None or output_tokens is None:
            self._tokens_charged += overage
            self._blocked_reason = "unknown_usage"
        else:
            self._tokens_charged += input_tokens + output_tokens - reserved_input - reserved_output

        if overage:
            self._blocked_reason = "reservation_overrun"
        self._reservation = None


def _require_integer_at_least(name: str, value: int, minimum: int) -> None:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer greater than or equal to {minimum}.")
