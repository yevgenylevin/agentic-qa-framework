"""Offline operational measurement qualification with a deterministic clock."""

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.budget import TokenBudget
from exercises.agentic_qa.contracts import ModelRequest, ModelResponse, TokenUsage
from exercises.agentic_qa.execution import ExecutionPolicy
from exercises.agentic_qa.provider import ProviderError, ProviderFailureKind
from exercises.agentic_qa.provider_measurements import (
    MAX_MEASUREMENT_CASES, MeasurementCase, PriceSchedule, ProviderMeasurementReport,
    RequestMeasurement, measure_provider_requests,
)
from test_agentic_execution import FakeClock, ScriptedProvider, _response, _usage


RATE = PriceSchedule(input_microusd_per_million=2_000_000, output_microusd_per_million=5_000_000)
POLICY = ExecutionPolicy(max_attempts=3, attempt_timeout_seconds=2.0, total_timeout_seconds=5.0,
                         retry_delay_seconds=0.5)


def _cases(count=1):
    return tuple(
        MeasurementCase(
            case_id=f"CASE-{n}", input_token_upper_bound=6,
            request=ModelRequest(instructions="PRIVATE-INSTRUCTIONS", input_text="PRIVATE-INPUT",
                                 max_output_tokens=4),
        )
        for n in range(count)
    )


def _measure(steps, count=1, *, budget=None, rate=RATE, policy=POLICY, cases=None):
    clock = FakeClock()
    provider = ScriptedProvider(clock, *steps)
    budget = budget if budget is not None else TokenBudget(max_tokens=100, max_attempts=10)
    report = measure_provider_requests(
        _cases(count) if cases is None else cases, provider, policy=policy, budget=budget,
        price_schedule=rate, clock=clock, sleep=clock.sleep,
    )
    assert report.total_attempts == len(provider.timeouts)
    return report, provider, budget


def test_successful_requests_measure_split_tokens_cost_and_logical_latency():
    report, _, budget = _measure([(0.25, _response(3, 2)), (0.75, _response(4, 1))], count=2)
    assert report.count("success") == report.total_requests == 2
    assert report.success_rate == 1.0
    assert report.total_attempts == 2
    assert report.total_retries == report.requests_with_retries == 0
    assert report.reported_input_tokens == 7
    assert report.reported_output_tokens == 3
    assert report.budget_tokens_charged == budget.reported_tokens == 10
    assert report.unknown_usage_attempts == 0
    assert report.estimated_cost_picousd == report.known_usage_estimate_picousd == 29_000_000
    assert report.mean_latency_seconds == 0.5
    assert report.max_latency_seconds == report.p95_latency_seconds == 0.75
    assert ProviderMeasurementReport.model_validate_json(report.model_dump_json()) == report


def test_retry_latency_and_cost_include_failed_attempt_and_delay():
    failure = ProviderError(ProviderFailureKind.TRANSIENT, usage=_usage(3, 1))
    report, provider, _ = _measure([(0.5, failure), (0.75, _response(2, 2))])
    (record,) = report.records
    assert record.outcome == "success"
    assert record.attempts == 2
    assert record.retries == report.total_retries == report.requests_with_retries == 1
    assert record.latency_seconds == 1.75
    assert provider.clock.delays == [0.5]
    assert record.reported_input_tokens == 5
    assert record.reported_output_tokens == 3
    assert report.budget_tokens_charged == 8
    assert report.estimated_cost_picousd == 25_000_000


def test_preexisting_budget_usage_is_not_charged_to_the_measurement_batch():
    budget = TokenBudget(max_tokens=100, max_attempts=10)
    budget.reserve(6, 4)
    budget.reconcile(_usage(4, 1))
    report, _, _ = _measure([(0, _response(2, 1))], budget=budget)
    assert report.total_attempts == 1
    assert report.budget_tokens_charged == 3
    assert budget.tokens_charged == budget.reported_tokens == 8


def test_non_retryable_failure_is_measured_and_later_case_can_succeed():
    refusal = ProviderError(ProviderFailureKind.REFUSAL, usage=_usage(1, 2))
    report, _, _ = _measure([(0.5, refusal), (1.0, _response())], count=2)
    assert report.records[0].provider_failure_kind is ProviderFailureKind.REFUSAL
    assert report.count("provider_failure") == report.count("success") == 1
    assert report.success_rate == 0.5
    assert report.budget_tokens_charged == 6
    assert report.estimated_cost_picousd == 21_000_000


def test_retry_exhaustion_preserves_last_failure_and_all_usage():
    failure = ProviderError(ProviderFailureKind.RATE_LIMITED, usage=_usage(1, 0))
    report, _, _ = _measure([(0.25, failure)] * 3)
    (record,) = report.records
    assert record.provider_failure_kind is ProviderFailureKind.RATE_LIMITED
    assert record.attempts == 3
    assert record.retries == 2
    assert record.latency_seconds == 1.75
    assert report.count("provider_failure") == 1
    assert report.estimated_cost_picousd == 6_000_000


@pytest.mark.parametrize("usage", [
    pytest.param(None, id="unreported"),
    pytest.param(_usage(3, None), id="partial"),
])
def test_unknown_usage_retains_budget_and_prevents_later_invocation(usage):
    failure = ProviderError(ProviderFailureKind.TRANSIENT, usage=usage)
    report, provider, budget = _measure([(0.25, failure)], count=2)
    first, second = report.records
    assert first.outcome == "provider_failure"
    assert first.unknown_usage_attempts == 1
    assert first.budget_blocked_after == second.budget_blocked_after == "unknown_usage"
    assert second.outcome == "budget_blocked"
    assert second.attempts == second.budget_tokens_charged == 0
    assert report.unknown_usage_attempts == 1
    assert budget.tokens_charged == report.budget_tokens_charged == 10
    assert len(provider.timeouts) == 1
    assert report.estimated_cost_picousd is None
    assert report.known_usage_estimate_picousd == (6_000_000 if usage is not None else 0)


def test_successful_response_with_partial_usage_is_not_reliable_completion():
    report, _, _ = _measure([(0.0, _response(2, None))])
    (record,) = report.records
    assert record.outcome == "budget_blocked"
    assert record.reported_input_tokens == 2
    assert record.unknown_usage_attempts == 1
    assert record.budget_tokens_charged == 10
    assert report.estimated_cost_picousd is None


def test_reported_overrun_is_priced_but_not_accepted():
    report, _, _ = _measure([(0.0, _response(7, 4))], count=2)
    first, second = report.records
    assert first.outcome == second.outcome == "budget_blocked"
    assert first.budget_blocked_after == "reservation_overrun"
    assert first.budget_tokens_charged == 11 and second.attempts == 0
    assert first.usage_complete
    assert report.estimated_cost_picousd == 34_000_000
    assert report.success_rate == 0


def test_unknown_usage_with_known_overage_preserves_both_charge_and_block():
    report, _, _ = _measure([(0.0, _response(8, None))])
    (record,) = report.records
    assert record.budget_blocked_after == "reservation_overrun"
    assert record.budget_tokens_charged == 12
    assert record.reported_input_tokens == 8
    assert report.estimated_cost_picousd is None


def test_unexpected_provider_error_is_sanitized_and_unknown_usage_is_retained():
    report, _, _ = _measure([(0.0, RuntimeError("PRIVATE-ERROR"))])
    (record,) = report.records
    assert record.provider_failure_kind is ProviderFailureKind.UNEXPECTED
    assert record.unknown_usage_attempts == 1
    assert record.budget_tokens_charged == 10
    assert "PRIVATE-ERROR" not in report.model_dump_json()


def test_late_response_charges_usage_and_fails_logical_deadline():
    policy = POLICY.model_copy(update={"total_timeout_seconds": 1.0})
    report, _, _ = _measure([(1.25, _response())], policy=policy)
    (record,) = report.records
    assert record.outcome == "deadline_exceeded"
    assert record.latency_seconds == 1.25
    assert record.attempts == 1
    assert report.estimated_cost_picousd == 9_000_000


def test_attempt_timeout_is_a_provider_failure_with_known_usage():
    policy = POLICY.model_copy(update={"max_attempts": 1})
    report, _, _ = _measure([(2.0, _response())], policy=policy)
    (record,) = report.records
    assert record.provider_failure_kind is ProviderFailureKind.TIMEOUT
    assert record.latency_seconds == 2.0
    assert record.reported_tokens == 3


def test_retry_budget_exhaustion_counts_attempted_and_blocked_requests():
    failure = ProviderError(ProviderFailureKind.TRANSIENT, usage=_usage(1, 1))
    report, _, _ = _measure([(0.5, failure)], count=2, budget=TokenBudget(max_tokens=100, max_attempts=1))
    first, second = report.records
    assert first.outcome == second.outcome == "budget_blocked"
    assert first.attempts == 1 and second.attempts == 0
    assert report.total_retries == 0
    assert report.estimated_cost_picousd == 7_000_000


@pytest.mark.parametrize("rate", [None, RATE], ids=["no-price", "illustrative-price"])
def test_no_allowed_attempts_measures_no_consumption(rate):
    report, _, _ = _measure([], count=2, budget=TokenBudget(max_tokens=100, max_attempts=0), rate=rate)
    assert report.count("budget_blocked") == 2
    assert report.total_attempts == report.budget_tokens_charged == 0
    assert report.success_rate == 0
    assert report.mean_latency_seconds == report.p95_latency_seconds == 0.0
    assert report.estimated_cost_picousd == (0 if rate is not None else None)


def test_no_price_is_not_zero_estimated_cost():
    report, _, _ = _measure([(0.0, _response())], rate=None)
    assert report.known_usage_estimate_picousd is report.estimated_cost_picousd is None


def test_nearest_rank_p95_includes_all_logical_requests():
    report, _, _ = _measure([(n / 100, _response(0, 0)) for n in range(1, 21)], count=20,
                            budget=TokenBudget(max_tokens=100, max_attempts=20))
    assert report.p95_latency_seconds == pytest.approx(0.19)
    assert report.max_latency_seconds == pytest.approx(0.20)
    assert report.mean_latency_seconds == pytest.approx(0.105)


@pytest.mark.parametrize("change", ["empty", "oversized", "duplicate", "list", "untyped", "invalid_copy", "policy", "price"])
def test_invalid_inputs_fail_before_any_provider_call(change):
    case = _cases()[0]
    cases, policy, rate = (case,), POLICY, RATE
    if change == "empty":
        cases = ()
    elif change == "oversized":
        cases = (case,) * (MAX_MEASUREMENT_CASES + 1)
    elif change == "duplicate":
        cases = (case, case)
    elif change == "list":
        cases = [case]
    elif change == "untyped":
        cases = (case.model_dump(),)
    elif change == "invalid_copy":
        cases = (case.model_copy(update={"input_token_upper_bound": -1}),)
    elif change == "policy":
        policy = policy.model_copy(update={"max_attempts": 0})
    else:
        rate = rate.model_copy(update={"input_microusd_per_million": -1})
    clock = FakeClock()
    provider = ScriptedProvider(clock)
    budget = TokenBudget(max_tokens=100, max_attempts=10)
    with pytest.raises(ValueError):
        measure_provider_requests(cases, provider, policy=policy, budget=budget,
                                  price_schedule=rate, clock=clock, sleep=clock.sleep)
    assert provider.timeouts == []
    assert budget.attempts_used == 0


def test_safe_report_excludes_request_and_response_text():
    response = ModelResponse(provider="offline", model="scripted", content="PRIVATE-RESPONSE",
                             usage=TokenUsage(input_tokens=1, output_tokens=1))
    report, _, _ = _measure([(0, response)])
    assert "PRIVATE-" not in report.model_dump_json()


@pytest.mark.parametrize("changes", [
    {"attempts": 0},
    {"unknown_usage_attempts": 2},
    {"budget_tokens_charged": 0},
    {"budget_tokens_charged": 11},
    {"outcome": "provider_failure"},
    {"latency_seconds": -1.0},
    {"budget_blocked_after": "unknown_usage"},
    {"outcome": "budget_blocked", "unknown_usage_attempts": 1},
    {"outcome": "provider_failure", "provider_failure_kind": ProviderFailureKind.PERMANENT,
     "budget_blocked_after": "unknown_usage"},
])
def test_inconsistent_measurement_record_is_rejected(changes):
    report, _, _ = _measure([(0, _response())])
    with pytest.raises(ValidationError):
        RequestMeasurement.model_validate(report.records[0].model_dump() | changes)


def test_price_requires_nonnegative_integer_counts_and_rates():
    with pytest.raises(ValueError):
        RATE.estimate_picousd(-1, 1)
    with pytest.raises(ValidationError):
        PriceSchedule(input_microusd_per_million=True, output_microusd_per_million=1)


def test_duplicate_report_records_are_rejected():
    report, _, _ = _measure([(0, _response())])
    with pytest.raises(ValidationError):
        ProviderMeasurementReport(records=report.records * 2, price_schedule=RATE)
