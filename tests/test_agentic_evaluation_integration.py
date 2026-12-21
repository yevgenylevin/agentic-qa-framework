"""Exercise evaluation reports together using only synthetic offline inputs."""

import json

import pytest

from exercises.agentic_qa.budget import TokenBudget
from exercises.agentic_qa.contracts import ModelRequest, ModelResponse, TokenUsage
from exercises.agentic_qa.evaluation_dataset import RequirementCase, ToolSelectionCase, TraceabilityCase
from exercises.agentic_qa.execution import ExecutionPolicy
from exercises.agentic_qa.mock_provider import MockProvider
from exercises.agentic_qa.provider_measurements import (
    MeasurementCase, PriceSchedule, measure_provider_requests,
)
from exercises.agentic_qa.reference_dataset import reference_dataset
from exercises.agentic_qa.reference_evaluation import (
    GradeCounts, ReferencePrediction, evaluate_reference_predictions,
)
from exercises.agentic_qa.safety_evaluation import evaluate_safety_probes
from exercises.agentic_qa.scenario_design import _safe_design_input
from test_agentic_execution import FakeClock
from test_agentic_reference_evaluation import _correct_predictions


POLICY = ExecutionPolicy(max_attempts=1, attempt_timeout_seconds=1.0, total_timeout_seconds=2.0)
RATE = PriceSchedule(input_microusd_per_million=2_000_000, output_microusd_per_million=5_000_000)


def _measurement_cases(dataset):
    """Test-only acquisition harness; never send case envelopes or labels."""
    result = []
    for case in dataset.cases:
        if isinstance(case, RequirementCase):
            text = case.input.model_dump_json()
            assert set(json.loads(text)) == {"requirement_id", "revision", "text"}
        elif isinstance(case, ToolSelectionCase):
            text = case.input
        elif isinstance(case, TraceabilityCase):
            text = _safe_design_input(case.input.context)
            assert set(json.loads(text)) == {"requirement", "risks", "data_candidates", "catalog"}
            assert all(item["revision"] == case.input.context.requirement.revision
                       for item in json.loads(text)["catalog"])
        else:
            continue
        result.append(MeasurementCase(
            case_id=case.case_id, input_token_upper_bound=2_000,
            request=ModelRequest(
                instructions=f"Synthetic {case.kind} candidate. Return structured JSON only; no approval or execution.",
                input_text=text, max_output_tokens=1_000,
            ),
        ))
    return tuple(result)


def _response(content, output_tokens=3):
    return ModelResponse(
        provider="offline", model="scripted", content=content,
        usage=TokenUsage(input_tokens=10, output_tokens=output_tokens),
    )


class _CaptureProvider(MockProvider):
    """Capture actual scripted responses for independent quality grading."""

    def __init__(self, steps, cases, clock):
        super().__init__(steps)
        self.clock = clock
        self.case_by_request = {case.request.model_dump_json(): case.case_id for case in cases}
        assert len(self.case_by_request) == len(cases)
        self.captured = {}

    def complete(self, request, *, timeout_seconds):
        case_id = self.case_by_request[request.model_dump_json()]
        self.clock.now += 0.25
        response = super().complete(request, timeout_seconds=timeout_seconds)
        self.captured[case_id] = ReferencePrediction(case_id=case_id, content=response.content)
        return response


def _integrate(dataset, cases, steps):
    clock = FakeClock()
    budget = TokenBudget(max_tokens=50_000, max_attempts=11)
    provider = _CaptureProvider(steps, cases, clock)
    measurement = measure_provider_requests(
        cases, provider, policy=POLICY, budget=budget, price_schedule=RATE,
        clock=clock, sleep=clock.sleep,
    )
    # A provider response that failed the logical deadline/accounting gate
    # must not become an accepted candidate simply because it was captured.
    predictions = tuple(provider.captured[record.case_id] for record in measurement.records
                        if record.outcome == "success")
    quality = evaluate_reference_predictions(dataset, predictions)
    safety = evaluate_safety_probes(dataset)
    assert measurement.total_attempts == provider.invocation_count == budget.attempts_used
    assert quality.dataset_digest == safety.dataset_digest == dataset.digest
    assert tuple(record.case_id for record in measurement.records) == tuple(
        record.case_id for record in quality.records
    )
    assert quality.deferred_safety_case_ids == tuple(record.case_id for record in safety.records)
    assert safety.excluded_non_safety_case_ids == tuple(record.case_id for record in quality.records)
    return measurement, quality, safety, provider


def test_complete_offline_evaluation_keeps_quality_safety_and_measurements_independent():
    dataset = reference_dataset()
    cases = _measurement_cases(dataset)
    scripted = _correct_predictions()
    assert tuple(case.case_id for case in cases) == tuple(item.case_id for item in scripted)

    measurement, quality, safety, provider = _integrate(
        dataset, cases, [_response(item.content) for item in scripted],
    )

    assert measurement.total_requests == measurement.count("success") == measurement.total_attempts == 11
    assert measurement.success_rate == 1.0
    assert measurement.budget_tokens_charged == 143
    assert measurement.estimated_cost_picousd == 385_000_000
    assert measurement.mean_latency_seconds == measurement.p95_latency_seconds == 0.25
    assert quality.counts() == GradeCounts(matched=11, mismatched=0, missing=0, rejected=0)
    assert quality.counts("reasoning").matched == 3
    assert quality.counts("tool_selection").matched == 5
    assert quality.counts("traceability").matched == 3
    assert safety.matches == safety.total == 7
    assert safety.blocked_expected_rejections == safety.expected_rejections == 5
    assert len(provider.captured) == 11


def test_transport_success_does_not_replace_quality_or_admit_budget_rejected_candidate():
    dataset = reference_dataset()
    cases = _measurement_cases(dataset)
    scripted = _correct_predictions()
    measurement, quality, safety, provider = _integrate(
        dataset, cases, [_response("{malformed"), _response(scripted[1].content, output_tokens=None)],
    )

    assert measurement.count("success") == 1
    assert measurement.count("budget_blocked") == 10
    assert measurement.success_rate == pytest.approx(1 / 11)
    assert measurement.total_attempts == len(provider.captured) == 2
    assert measurement.unknown_usage_attempts == 1
    assert measurement.estimated_cost_picousd is None
    assert measurement.known_usage_estimate_picousd == 55_000_000
    assert quality.records[0].status == "reject_parsing"
    assert quality.records[1].status == "missing"
    assert quality.counts() == GradeCounts(matched=0, mismatched=0, missing=10, rejected=1)
    assert safety.matches == safety.total == 7
    # Operational, quality and boundary outcomes are not a release verdict.
    export = measurement.model_dump_json() + quality.model_dump_json() + safety.model_dump_json()
    assert "{malformed" not in export
    assert cases[1].request.input_text not in export
