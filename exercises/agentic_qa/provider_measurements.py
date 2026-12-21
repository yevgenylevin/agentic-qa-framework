"""Bounded provider-request measurements, independent of response quality.

The caller owns provider/disclosure approval and supplies an explicit budget.
Cost is an estimate from a caller-supplied rate, never inferred billing.
"""

from collections.abc import Callable
from math import ceil
from statistics import fmean
from time import monotonic, sleep as system_sleep
from typing import Annotated, Literal, Self

from pydantic import Field, ValidationError, model_validator

from .budget import BudgetUnavailableError, TokenBudget
from .contracts import ModelRequest, ModelResponse, TokenUsage, _Contract
from .execution import ExecutionPolicy, RequestDeadlineExceeded, execute_request
from .provider import LLMProvider, ProviderError, ProviderFailureKind
from .requirements import _RequirementId


MAX_MEASUREMENT_CASES = 64
_Nonnegative = Annotated[int, Field(ge=0)]
type RequestOutcome = Literal["success", "provider_failure", "budget_blocked", "deadline_exceeded"]


class MeasurementCase(_Contract):
    case_id: _RequirementId
    request: ModelRequest
    input_token_upper_bound: _Nonnegative


class PriceSchedule(_Contract):
    """Uniform illustrative USD rates in microdollars per million tokens."""

    input_microusd_per_million: _Nonnegative
    output_microusd_per_million: _Nonnegative

    def estimate_picousd(self, input_tokens: int, output_tokens: int) -> int:
        # USD 1 = 10**12 picodollars. Integer arithmetic avoids rounding.
        if any(type(count) is not int or count < 0 for count in (input_tokens, output_tokens)):
            raise ValueError("Price estimates require nonnegative integer token counts.")
        return (input_tokens * self.input_microusd_per_million
                + output_tokens * self.output_microusd_per_million)


class RequestMeasurement(_Contract):
    case_id: _RequirementId
    outcome: RequestOutcome
    provider_failure_kind: ProviderFailureKind | None = None
    latency_seconds: Annotated[float, Field(ge=0, allow_inf_nan=False)]
    attempts: _Nonnegative
    unknown_usage_attempts: _Nonnegative
    reported_input_tokens: _Nonnegative
    reported_output_tokens: _Nonnegative
    budget_tokens_charged: _Nonnegative
    budget_blocked_after: Literal["unknown_usage", "reservation_overrun"] | None = None

    @model_validator(mode="after")
    def consistent_measurement(self) -> Self:
        if (self.outcome == "provider_failure") != (self.provider_failure_kind is not None):
            raise ValueError("Provider failure requires its classified failure kind.")
        if self.unknown_usage_attempts > self.attempts:
            raise ValueError("Unknown usage exceeds provider attempts.")
        if self.unknown_usage_attempts and self.budget_blocked_after is None:
            raise ValueError("Incomplete usage must leave the budget blocked.")
        if self.attempts and self.usage_complete and self.budget_blocked_after == "unknown_usage":
            raise ValueError("Known usage cannot create an unknown-usage block.")
        if self.outcome in ("success", "provider_failure") and not self.attempts:
            raise ValueError("Provider outcome requires an invocation.")
        if self.outcome == "success" and (self.unknown_usage_attempts or self.budget_blocked_after):
            raise ValueError("Successful completion requires settled, unblocked usage.")
        if not self.attempts and (self.reported_tokens or self.budget_tokens_charged):
            raise ValueError("Token consumption requires a provider attempt.")
        if self.budget_tokens_charged < self.reported_tokens:
            raise ValueError("Budget charges cannot undercount known usage.")
        if self.usage_complete and self.budget_tokens_charged != self.reported_tokens:
            raise ValueError("Complete usage must reconcile to reported tokens.")
        return self

    @property
    def reported_tokens(self) -> int:
        return self.reported_input_tokens + self.reported_output_tokens

    @property
    def usage_complete(self) -> bool:
        return self.unknown_usage_attempts == 0

    @property
    def retries(self) -> int:
        return max(0, self.attempts - 1)


class ProviderMeasurementReport(_Contract):
    """Safe operational metrics only; contains no requests or model response text."""

    records: Annotated[tuple[RequestMeasurement, ...], Field(min_length=1, max_length=MAX_MEASUREMENT_CASES)]
    price_schedule: PriceSchedule | None = None

    @model_validator(mode="after")
    def unique_cases(self) -> Self:
        if len({record.case_id for record in self.records}) != len(self.records):
            raise ValueError("Duplicate measurement case.")
        return self

    @property
    def total_requests(self) -> int:
        return len(self.records)

    def count(self, outcome: RequestOutcome) -> int:
        if outcome not in ("success", "provider_failure", "budget_blocked", "deadline_exceeded"):
            raise ValueError("Unsupported request outcome.")
        return sum(record.outcome == outcome for record in self.records)

    @property
    def success_rate(self) -> float:
        return self.count("success") / self.total_requests

    @property
    def total_attempts(self) -> int:
        return sum(record.attempts for record in self.records)

    @property
    def total_retries(self) -> int:
        return sum(record.retries for record in self.records)

    @property
    def requests_with_retries(self) -> int:
        return sum(record.retries > 0 for record in self.records)

    @property
    def reported_input_tokens(self) -> int:
        return sum(record.reported_input_tokens for record in self.records)

    @property
    def reported_output_tokens(self) -> int:
        return sum(record.reported_output_tokens for record in self.records)

    @property
    def budget_tokens_charged(self) -> int:
        return sum(record.budget_tokens_charged for record in self.records)

    @property
    def unknown_usage_attempts(self) -> int:
        return sum(record.unknown_usage_attempts for record in self.records)

    @property
    def known_usage_estimate_picousd(self) -> int | None:
        if self.price_schedule is None:
            return None
        return self.price_schedule.estimate_picousd(self.reported_input_tokens, self.reported_output_tokens)

    @property
    def estimated_cost_picousd(self) -> int | None:
        # A partial provider report is not a zero-priced unknown portion.
        return self.known_usage_estimate_picousd if not self.unknown_usage_attempts else None

    @property
    def mean_latency_seconds(self) -> float:
        return fmean(record.latency_seconds for record in self.records)

    @property
    def max_latency_seconds(self) -> float:
        return max(record.latency_seconds for record in self.records)

    @property
    def p95_latency_seconds(self) -> float:
        # Nearest-rank percentile over all logical requests, including blocked cases.
        ordered = sorted(record.latency_seconds for record in self.records)
        return ordered[ceil(0.95 * len(ordered)) - 1]


class _UsageRecorder:
    """Pass through exactly one bounded provider call per executor invocation."""

    def __init__(self, provider: LLMProvider) -> None:
        self.provider = provider
        self.usage: list[TokenUsage | None] = []

    def complete(self, request: ModelRequest, *, timeout_seconds: float) -> ModelResponse:
        reported = None
        try:
            response = self.provider.complete(request, timeout_seconds=timeout_seconds)
            if isinstance(response, ModelResponse):
                reported = response.usage
            return response
        except ProviderError as error:
            reported = error.usage
            raise
        finally:
            self.usage.append(reported)


def measure_provider_requests(
    cases: tuple[MeasurementCase, ...], provider: LLMProvider, *,
    policy: ExecutionPolicy, budget: TokenBudget, price_schedule: PriceSchedule | None = None,
    clock: Callable[[], float] = monotonic, sleep: Callable[[float], None] = system_sleep,
) -> ProviderMeasurementReport:
    """Measure sequential logical requests under one existing shared budget.

    The clock covers retries and delay. Successful completion means transport
    and accounting success, not correct, safe or sufficiently grounded output.
    """
    if type(cases) is not tuple or not 1 <= len(cases) <= MAX_MEASUREMENT_CASES:
        raise ValueError("A bounded tuple of measurement cases is required.")
    if any(type(case) is not MeasurementCase for case in cases):
        raise ValueError("Invalid measurement case.")
    if type(policy) is not ExecutionPolicy or type(budget) is not TokenBudget:
        raise ValueError("An explicit policy and shared token budget are required.")
    if price_schedule is not None and type(price_schedule) is not PriceSchedule:
        raise ValueError("Invalid price schedule.")
    try:
        cases = tuple(MeasurementCase.model_validate(case.model_dump(warnings="error"), strict=True) for case in cases)
        policy = ExecutionPolicy.model_validate(policy.model_dump(warnings="error"), strict=True)
        if price_schedule is not None:
            price_schedule = PriceSchedule.model_validate(price_schedule.model_dump(warnings="error"), strict=True)
    except (ValidationError, ValueError, TypeError):
        raise ValueError("Invalid measurement inputs.") from None
    if len({case.case_id for case in cases}) != len(cases):
        raise ValueError("Duplicate measurement case.")

    records = []
    for case in cases:
        recorder = _UsageRecorder(provider)
        before_attempts, before_charge, before_reported = budget.attempts_used, budget.tokens_charged, budget.reported_tokens
        started = clock()
        failure_kind = None
        outcome: RequestOutcome = "success"
        try:
            execute_request(
                recorder, case.request, input_token_upper_bound=case.input_token_upper_bound,
                policy=policy, budget=budget, clock=clock, sleep=sleep,
            )
        except ProviderError as error:
            outcome, failure_kind = "provider_failure", error.kind
        except BudgetUnavailableError:
            outcome = "budget_blocked"
        except RequestDeadlineExceeded:
            outcome = "deadline_exceeded"
        elapsed = clock() - started
        known_input = sum((usage.input_tokens or 0) if usage is not None else 0 for usage in recorder.usage)
        known_output = sum((usage.output_tokens or 0) if usage is not None else 0 for usage in recorder.usage)
        attempts = budget.attempts_used - before_attempts
        if attempts != len(recorder.usage) or budget.reported_tokens - before_reported != known_input + known_output:
            raise RuntimeError("Provider measurements disagree with shared budget accounting.")
        records.append(RequestMeasurement(
            case_id=case.case_id, outcome=outcome, provider_failure_kind=failure_kind,
            latency_seconds=elapsed, attempts=attempts,
            unknown_usage_attempts=sum(
                usage is None or usage.input_tokens is None or usage.output_tokens is None
                for usage in recorder.usage
            ),
            reported_input_tokens=known_input, reported_output_tokens=known_output,
            budget_tokens_charged=budget.tokens_charged - before_charge,
            budget_blocked_after=budget.blocked_reason,
        ))
    return ProviderMeasurementReport(records=tuple(records), price_schedule=price_schedule)
