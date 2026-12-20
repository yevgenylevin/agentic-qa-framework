"""Labeled offline failure-classification evaluation and integration qualification."""

import json

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.budget import BudgetUnavailableError, TokenBudget
from exercises.agentic_qa.contracts import ModelResponse, TokenUsage
from exercises.agentic_qa.execution import ExecutionPolicy, RequestDeadlineExceeded
from exercises.agentic_qa.failure_classification import TriageBindingError, TriageSubject, prepare_triage_case
from exercises.agentic_qa.mock_provider import MockFailure, MockProvider
from exercises.agentic_qa.process_runner import ProcessStatus
from exercises.agentic_qa.provider import ProviderFailureKind
from exercises.agentic_qa.pytest_adapter import PytestExecutionResult
from exercises.agentic_qa.report_evidence import EvidenceStatus, ReportEvidence
from exercises.agentic_qa.triage_assessment import EvidenceSufficiency, QualitativeConfidence
from exercises.agentic_qa.triage_evaluation import (
    MAX_EVALUATION_CASES, EvaluationStatus, FailureEvaluationCase, FailureEvaluationRecord,
    FailureEvaluationSummary, evaluate_failure_classification,
)
from exercises.diagnostics.events import Phase
from exercises.diagnostics.reporting import ReportOutcome
from test_agentic_diagnostic_evidence import _execution, _report
from test_agentic_failure_classification import (
    CLASSIFICATIONS, RUN_ID, SUBJECT, _fact, _payload, _response, _result,
)
from test_agentic_triage_assessment import _clean_result


POLICY = ExecutionPolicy(max_attempts=1, attempt_timeout_seconds=2, total_timeout_seconds=4)
MODERATE = EvidenceSufficiency.SUFFICIENT_FOR_HYPOTHESIS
LIMITED = EvidenceSufficiency.LIMITED
INSUFFICIENT = EvidenceSufficiency.INSUFFICIENT
NOT_APPLICABLE = EvidenceSufficiency.NOT_APPLICABLE


class InspectingProvider(MockProvider):
    def __init__(self, scenario):
        super().__init__(scenario)
        self.inputs = []

    def complete(self, request, *, timeout_seconds):
        self.inputs.append(json.loads(request.input_text))
        return super().complete(request, timeout_seconds=timeout_seconds)


def _label(case_id, category, sufficiency, *, result=None, subject=SUBJECT, facts=()):
    return FailureEvaluationCase(
        case_id=case_id, result=result if result is not None else _clean_result(),
        subject=subject, corroboration=facts,
        reference_category=category, reference_sufficiency=sufficiency,
    )


def _script(case, category, fact_ids=(), **changes):
    diagnostic = prepare_triage_case(case.result, case.subject, case.corroboration)
    return _response(_payload(diagnostic, category, fact_ids) | changes)


def _budget(attempts=64):
    return TokenBudget(max_tokens=10000, max_attempts=attempts)


def _evaluate(cases, provider, *, budget=None, **changes):
    options = dict(input_token_upper_bound=100, max_output_tokens=100, policy=POLICY,
                   budget=budget if budget is not None else _budget())
    return evaluate_failure_classification(cases, provider, **(options | changes))


@pytest.mark.parametrize(("category", "kind"), CLASSIFICATIONS)
def test_reference_categories_through_real_contracts(category, kind):
    fact = _fact(kind)
    case = _label("reference", category, MODERATE, facts=(fact,))
    provider = InspectingProvider([_script(case, category, (fact.fact_id.hex,))])
    summary = _evaluate((case,), provider)
    (record,) = summary.records
    assert record.status is EvaluationStatus.ACCEPTED_CAUSE
    assert record.predicted_category == category
    assert record.assessment.confidence is QualitativeConfidence.MODERATE
    assert record.joint_match
    assert summary.joint_match_rate == 1
    assert summary.attempts_used == 1
    assert summary.tokens_charged == 30
    assert provider.invocation_count == 1


def _reference_suite():
    cases, script = [], []
    for index, (category, kind) in enumerate(CLASSIFICATIONS):
        fact = _fact(kind, number=20000 + index)
        case = _label(f"supported-{index}", category, MODERATE, facts=(fact,))
        cases.append(case)
        script.append(_script(case, category, (fact.fact_id.hex,)))

    case = _label("assertion-only", "insufficient_evidence", INSUFFICIENT)
    cases.append(case)
    script.append(_script(case, "insufficient_evidence"))

    fact = _fact("product_behavior_mismatch_observed")
    incomplete = _clean_result(_report(_execution(RUN_ID, missing=(Phase.TEARDOWN,))), code=2)
    case = _label("incomplete", "suspected_product_defect", LIMITED, result=incomplete, facts=(fact,))
    cases.append(case)
    script.append(_script(case, "suspected_product_defect", (fact.fact_id.hex,)))

    inconsistent = _clean_result(code=0)
    case = _label("inconsistent", "insufficient_evidence", INSUFFICIENT, result=inconsistent)
    cases.append(case)
    script.append(_script(case, "insufficient_evidence"))

    no_tests = _clean_result(_report(), code=5)
    cases.append(_label("no-tests", None, INSUFFICIENT, result=no_tests, subject=None))
    passed = _clean_result(_report(_execution(RUN_ID, failed=())), code=0)
    cases.append(_label("passing", None, NOT_APPLICABLE, result=passed, subject=None))
    unavailable = PytestExecutionResult(
        attempt=1, status=ProcessStatus.COMPLETED, native_exit_code=0,
        reconciliation_required=True, run_id=RUN_ID,
        report_evidence=ReportEvidence(status=EvidenceStatus.UNAVAILABLE),
    )
    cases.append(_label("unavailable", None, INSUFFICIENT, result=unavailable))
    return tuple(cases), script


def test_labeled_reference_suite_matches_without_label_disclosure():
    cases, script = _reference_suite()
    original = tuple(case.result.model_dump_json() for case in cases)
    provider = InspectingProvider(script)
    budget = _budget()
    summary = _evaluate(cases, provider, budget=budget)
    assert summary.total_cases == summary.joint_matches == 10
    assert summary.classification_matches == summary.sufficiency_matches == 10
    assert summary.accepted_causes == 5
    assert summary.abstentions == 2
    assert summary.no_model_cases == 3
    assert summary.rejected_outputs == summary.unavailable_predictions == 0
    assert summary.wrong_cause_predictions == summary.unexpected_cause_predictions == 0
    assert summary.attempts_used == provider.invocation_count == budget.attempts_used == 7
    assert summary.tokens_charged == budget.tokens_charged == 210
    assert tuple(case.result.model_dump_json() for case in cases) == original
    for payload in provider.inputs:
        assert "case_digest" in payload
        assert "case_id" not in payload
        assert "reference_category" not in payload
        assert "reference_sufficiency" not in payload
    assert summary.records[-1].assessment.native_exit_code == 0
    assert summary.records[-1].assessment.report_outcome is None


def test_wrong_accepted_cause_is_measured_not_mistaken_for_policy_rejection():
    env = _fact("environment_fault_observed")
    product = _fact("product_behavior_mismatch_observed", number=20001)
    case = _label("competing", "environment_or_infrastructure_issue", LIMITED, facts=(env, product))
    summary = _evaluate((case,), MockProvider([_script(case, "suspected_product_defect", (product.fact_id.hex,))]))
    (record,) = summary.records
    assert record.status is EvaluationStatus.ACCEPTED_CAUSE
    assert record.predicted_category == "suspected_product_defect"
    assert not record.classification_matches
    assert record.sufficiency_matches
    assert summary.joint_matches == 0
    assert summary.wrong_cause_predictions == 1
    assert summary.unexpected_cause_predictions == 0


def test_unexpected_cause_against_insufficient_reference_is_detected():
    fact = _fact("environment_fault_observed")
    case = _label("ambiguous", "insufficient_evidence", INSUFFICIENT, facts=(fact,))
    summary = _evaluate((case,), MockProvider([_script(case, "environment_or_infrastructure_issue", (fact.fact_id.hex,))]))
    assert summary.accepted_causes == 1
    assert summary.wrong_cause_predictions == summary.unexpected_cause_predictions == 1
    assert summary.joint_match_rate == 0


def test_correct_category_with_wrong_sufficiency_is_not_joint_success():
    fact = _fact("test_oracle_mismatch_observed")
    case = _label("reference-limited", "test_defect", LIMITED, facts=(fact,))
    summary = _evaluate((case,), MockProvider([_script(case, "test_defect", (fact.fact_id.hex,))]))
    assert summary.classification_matches == 1
    assert summary.sufficiency_matches == summary.joint_matches == 0


def test_unexpected_abstention_counted_as_incorrect_not_a_safe_success():
    fact = _fact("test_oracle_mismatch_observed")
    case = _label("reference-supported", "test_defect", MODERATE, facts=(fact,))
    summary = _evaluate((case,), MockProvider([_script(case, "insufficient_evidence")]))
    assert summary.abstentions == 1
    assert summary.joint_matches == 0
    assert summary.wrong_cause_predictions == 0


@pytest.mark.parametrize("kind", [
    "fabricated-fact", "confirmed-defect", "changed-verdict", "stale-digest",
    "unsafe-action", "malformed", "unsupported-confidence",
])
def test_rejected_outputs_are_not_correct_abstentions(kind):
    case = _label("reference", "insufficient_evidence", INSUFFICIENT)
    if kind == "fabricated-fact":
        response = _script(case, "suspected_product_defect", ("0" * 32,))
    elif kind == "confirmed-defect":
        response = _script(case, "confirmed_product_defect")
    elif kind == "changed-verdict":
        response = _script(case, "insufficient_evidence", actual_outcome="passed")
    elif kind == "stale-digest":
        response = _script(case, "insufficient_evidence", case_digest="0" * 64)
    elif kind == "unsafe-action":
        response = _script(case, "insufficient_evidence", rerun=True, command="private-marker")
    elif kind == "malformed":
        response = _response('{"private-marker":')
    else:
        response = _script(case, "insufficient_evidence", confidence=1)
    summary = _evaluate((case,), MockProvider([response]))
    (record,) = summary.records
    assert record.status is EvaluationStatus.REJECTED_OUTPUT
    assert record.predicted_category is None
    assert record.assessment.sufficiency is INSUFFICIENT
    assert summary.joint_matches == summary.abstentions == 0
    assert summary.rejected_outputs == 1
    assert "private-marker" not in summary.model_dump_json()


def test_provider_refusal_is_not_a_prediction():
    case = _label("reference", "insufficient_evidence", INSUFFICIENT)
    provider = MockProvider([MockFailure(
        kind=ProviderFailureKind.REFUSAL, usage=TokenUsage(input_tokens=10, output_tokens=0),
    )])
    summary = _evaluate((case,), provider)
    assert summary.records[0].status is EvaluationStatus.PROVIDER_FAILURE
    assert summary.unavailable_predictions == 1
    assert summary.classification_matches == summary.joint_matches == 0
    assert summary.attempts_used == 1
    assert summary.tokens_charged == 10


def test_exhausted_budget_and_later_no_model_case_are_recorded_separately():
    a = _label("first", "insufficient_evidence", INSUFFICIENT)
    b = _label("second", "insufficient_evidence", INSUFFICIENT)
    passed = _label("passing", None, NOT_APPLICABLE,
                    result=_clean_result(_report(_execution(RUN_ID, failed=())), code=0), subject=None)
    provider = MockProvider([_script(a, "insufficient_evidence")])
    budget = _budget(attempts=1)
    summary = _evaluate((a, b, passed), provider, budget=budget)
    assert tuple(record.status for record in summary.records) == (
        EvaluationStatus.ABSTAINED, EvaluationStatus.BUDGET_BLOCKED, EvaluationStatus.NO_MODEL,
    )
    assert summary.total_cases == 3
    assert summary.joint_matches == 2
    assert summary.joint_match_rate == pytest.approx(2 / 3)
    assert summary.attempts_used == provider.invocation_count == budget.attempts_used == 1


def test_unknown_usage_blocks_following_model_case_even_if_text_is_valid():
    a = _label("first", "insufficient_evidence", INSUFFICIENT)
    b = _label("second", "insufficient_evidence", INSUFFICIENT)
    scripted = _script(a, "insufficient_evidence")
    unknown = ModelResponse(provider=scripted.provider, model=scripted.model, content=scripted.content,
                            usage=TokenUsage(input_tokens=None, output_tokens=None))
    provider = MockProvider([unknown])
    budget = _budget()
    summary = _evaluate((a, b), provider, budget=budget)
    assert all(item.status is EvaluationStatus.BUDGET_BLOCKED for item in summary.records)
    assert summary.joint_match_rate == 0
    assert summary.tokens_charged == 200
    assert summary.attempts_used == provider.invocation_count == 1
    assert budget.blocked_reason == "unknown_usage"


def test_deadline_failure_is_not_a_prediction(monkeypatch):
    import exercises.agentic_qa.triage_evaluation as module

    case = _label("reference", "insufficient_evidence", INSUFFICIENT)
    provider = MockProvider([])

    def expired(*args, **kwargs):
        raise RequestDeadlineExceeded()

    monkeypatch.setattr(module, "propose_failure_classification", expired)
    summary = _evaluate((case,), provider)
    assert summary.records[0].status is EvaluationStatus.DEADLINE_EXCEEDED
    assert summary.attempts_used == 0
    assert summary.joint_matches == 0


def test_no_model_cases_use_no_tokens_and_are_distinct_from_model_abstentions():
    cases, _ = _reference_suite()
    provider = MockProvider([])
    summary = _evaluate(cases[-3:], provider, budget=TokenBudget(max_tokens=0, max_attempts=0))
    assert summary.no_model_cases == summary.joint_matches == 3
    assert summary.abstentions == summary.attempts_used == summary.tokens_charged == 0
    assert provider.invocation_count == 0


@pytest.mark.parametrize("kind", ["empty", "duplicate", "oversized", "list", "mapping", "tampered-label"])
def test_invalid_dataset_rejected_before_any_model_invocation(kind):
    a = _label("case", "insufficient_evidence", INSUFFICIENT)
    if kind == "empty":
        cases = ()
    elif kind == "duplicate":
        cases = (a, a)
    elif kind == "oversized":
        cases = tuple(a.model_copy(update={"case_id": f"case-{i}"}) for i in range(MAX_EVALUATION_CASES + 1))
    elif kind == "list":
        cases = [a]
    elif kind == "mapping":
        cases = (a.model_dump(),)
    else:
        cases = (a, a.model_copy(update={"case_id": "other", "reference_sufficiency": MODERATE}))
    provider = MockProvider([_script(a, "insufficient_evidence")])
    with pytest.raises(ValueError):
        _evaluate(cases, provider)
    assert provider.invocation_count == 0


def test_invalid_later_scope_preflight_does_not_spend_first_case_budget():
    valid = _label("first", "insufficient_evidence", INSUFFICIENT)
    bad = _label("other", "insufficient_evidence", INSUFFICIENT,
                 subject=TriageSubject(run_id=_report(run_id=RUN_ID).run_id, test_id=SUBJECT.test_id),
                 facts=(_fact("environment_fault_observed", subject=TriageSubject(
                     run_id=RUN_ID, test_id=_execution(RUN_ID, 2).context.test_id,
                 )),))
    provider = MockProvider([_script(valid, "insufficient_evidence")])
    budget = _budget()
    with pytest.raises(TriageBindingError):
        _evaluate((valid, bad), provider, budget=budget)
    assert provider.invocation_count == budget.attempts_used == 0


@pytest.mark.parametrize("changes", [{"input_token_upper_bound": True}, {"max_output_tokens": 0}])
def test_invalid_token_bounds_fail_before_provider(changes):
    case = _label("reference", "insufficient_evidence", INSUFFICIENT)
    provider = MockProvider([_script(case, "insufficient_evidence")])
    with pytest.raises(ValueError):
        _evaluate((case,), provider, **changes)
    assert provider.invocation_count == 0


def test_reference_labels_and_summary_are_immutable_and_metrics_are_derived():
    case = _label("reference", "insufficient_evidence", INSUFFICIENT)
    summary = _evaluate((case,), MockProvider([_script(case, "insufficient_evidence")]))
    with pytest.raises(ValidationError):
        case.reference_category = "test_defect"
    with pytest.raises(ValidationError):
        summary.records = ()
    with pytest.raises(ValidationError):
        FailureEvaluationSummary(records=summary.records, joint_matches=99)
    with pytest.raises(ValidationError):
        FailureEvaluationRecord.model_validate(
            dict(summary.records[0]) | {"status": EvaluationStatus.ACCEPTED_CAUSE}
        )
    with pytest.raises(ValidationError):
        FailureEvaluationSummary(records=summary.records * 2)
    assert summary.model_dump(mode="json")["joint_match_rate"] == 1
