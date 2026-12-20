"""Offline classification proposals against bounded application-owned evidence."""

import json

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.budget import BudgetUnavailableError, TokenBudget
from exercises.agentic_qa.contracts import ModelResponse, TokenUsage
from exercises.agentic_qa.diagnostic_evidence import MAX_DIAGNOSTIC_EXECUTIONS, project_diagnostic_evidence
from exercises.agentic_qa.execution import ExecutionPolicy
from exercises.agentic_qa.failure_classification import (
    MAX_CORROBORATING_FACTS, CorroboratingFact, FailureClassificationProposal,
    TriageBindingError, TriageSubject, parse_failure_classification,
    prepare_triage_case, propose_failure_classification,
)
from exercises.agentic_qa.mock_provider import MockFailure, MockProvider
from exercises.agentic_qa.process_runner import ProcessStatus
from exercises.agentic_qa.provider import ProviderError, ProviderFailureKind
from exercises.agentic_qa.pytest_adapter import PytestExecutionResult
from exercises.agentic_qa.report_evidence import EvidenceStatus, ReportEvidence, assess_publication
from exercises.agentic_qa.structured_output import StructuredOutputError
from exercises.diagnostics.events import Phase
from exercises.diagnostics.reporting import ReportIssue
from test_agentic_diagnostic_evidence import _execution, _id, _publish, _report


RUN_ID = _id(10000)
SUBJECT = TriageSubject(run_id=RUN_ID, test_id=_id(2))
POLICY = ExecutionPolicy(max_attempts=1, attempt_timeout_seconds=2, total_timeout_seconds=4)

CLASSIFICATIONS = (
    ("specification_gap", "requirement_ambiguity_observed"),
    ("test_defect", "test_oracle_mismatch_observed"),
    ("environment_or_infrastructure_issue", "environment_fault_observed"),
    ("suspected_product_defect", "product_behavior_mismatch_observed"),
)


def _fact(kind, *, number=20000, subject=SUBJECT):
    return CorroboratingFact(fact_id=_id(number), subject=subject, kind=kind)


def _result(report=None, *, code=1):
    if report is None:
        report = _report(_execution(RUN_ID))
    if not report.complete:
        status = EvidenceStatus.INCOMPLETE
    elif (code, report.outcome.value) in ((0, "passed"), (1, "failed"), (5, "no_tests")):
        status = EvidenceStatus.COMPLETE
    else:
        status = EvidenceStatus.INCONSISTENT
    evidence = ReportEvidence(
        status=status, outcome=report.outcome, session_status=report.session_status,
        coverage_verified=report.coverage_verified, execution_count=len(report.executions),
        issues=report.issues, diagnostics=project_diagnostic_evidence(report),
    )
    return PytestExecutionResult(
        attempt=1, status=ProcessStatus.COMPLETED, native_exit_code=code,
        reconciliation_required=True, run_id=report.run_id, report_evidence=evidence,
    )


def _case(facts=(), *, result=None, subject=SUBJECT):
    return prepare_triage_case(result if result is not None else _result(), subject, facts)


def _payload(case, category="insufficient_evidence", ids=(), **overrides):
    return {"case_digest": case.digest, "category": category,
            "supporting_fact_ids": list(ids), **overrides}


def _response(content):
    return ModelResponse(
        provider="mock", model="scripted",
        content=content if isinstance(content, str) else json.dumps(content),
        usage=TokenUsage(input_tokens=20, output_tokens=10),
    )


def _parse(case, category="insufficient_evidence", ids=(), **overrides):
    return parse_failure_classification(
        _response(_payload(case, category, ids, **overrides)), case,
    )


@pytest.mark.parametrize(("category", "fact_kind"), CLASSIFICATIONS)
def test_matching_corroboration_supports_only_a_proposal(category, fact_kind):
    fact = _fact(fact_kind)
    case = _case((fact,))
    proposal = _parse(case, category, (fact.fact_id.hex,))
    assert proposal.category == category
    assert proposal.case_digest == case.digest
    assert proposal.supporting_fact_ids == (fact.fact_id.hex,)
    assert set(proposal.model_dump()) == {"case_digest", "category", "supporting_fact_ids"}
    with pytest.raises(ValidationError):
        proposal.category = "insufficient_evidence"


@pytest.mark.parametrize(("category", "fact_kind"), CLASSIFICATIONS)
def test_diagnostic_assertion_alone_never_establishes_cause(category, fact_kind):
    case = _case()
    with pytest.raises(StructuredOutputError):
        _parse(case, category)
    with pytest.raises(TriageBindingError, match="corroboration"):
        _parse(case, category, (_fact(fact_kind).fact_id.hex,))
    assert _parse(case).category == "insufficient_evidence"


def test_mismatched_and_mixed_corroboration_rejected():
    env = _fact("environment_fault_observed")
    product = _fact("product_behavior_mismatch_observed", number=20001)
    case = _case((env, product))
    with pytest.raises(TriageBindingError):
        _parse(case, "test_defect", (env.fact_id.hex,))
    with pytest.raises(TriageBindingError):
        _parse(case, "suspected_product_defect", (product.fact_id.hex, env.fact_id.hex))
    assert _parse(case, "suspected_product_defect", (product.fact_id.hex,)).category == "suspected_product_defect"


def test_insufficient_evidence_is_allowed_even_with_corroboration():
    fact = _fact("product_behavior_mismatch_observed")
    case = _case((fact,))
    assert _parse(case).supporting_fact_ids == ()
    with pytest.raises(StructuredOutputError):
        _parse(case, "insufficient_evidence", (fact.fact_id.hex,))


def test_model_receives_only_selected_execution_and_safe_context():
    result = _result(_report(_execution(RUN_ID, 1), _execution(RUN_ID, 2)))
    fact = _fact("test_oracle_mismatch_observed")
    case = _case((fact,), result=result)
    data = json.loads(case.model_input())
    assert data["subject"]["test_id"] == str(SUBJECT.test_id)
    assert data["execution"]["test_id"] == str(SUBJECT.test_id)
    assert str(_id(3)) not in case.model_input()
    assert data["corroboration"] == [{"fact_id": fact.fact_id.hex, "kind": fact.kind}]
    assert data["case_digest"] == case.digest
    for key in ("native_output", "raw_exception", "traceback", "has_notes", "authorization_id", "command"):
        assert key not in data
    assert result.report_evidence.diagnostics.executions[1].test_id == _id(3)


def test_digest_is_stable_but_changes_with_scope_and_facts():
    a = _fact("test_oracle_mismatch_observed")
    b = _fact("environment_fault_observed", number=20001)
    original = _case((a, b))
    assert original.digest == _case((b, a)).digest
    assert original.digest != _case((a,)).digest
    result = _result(_report(_execution(RUN_ID, 1), _execution(RUN_ID, 2)))
    sibling = TriageSubject(run_id=RUN_ID, test_id=_id(3))
    assert original.digest != _case(result=result, subject=sibling).digest
    with pytest.raises(TriageBindingError, match="different diagnostic case"):
        parse_failure_classification(_response(_payload(original)), _case((a,)))


def test_actual_publication_and_native_result_are_unchanged(tmp_path):
    _publish(tmp_path, _report(_execution(RUN_ID)))
    evidence = assess_publication(tmp_path, RUN_ID, 1)
    result = PytestExecutionResult(
        attempt=1, status=ProcessStatus.COMPLETED, native_exit_code=1,
        reconciliation_required=True, run_id=RUN_ID, report_evidence=evidence,
    )
    before = result.model_dump_json()
    fact = _fact("requirement_ambiguity_observed")
    case = _case((fact,), result=result)
    _parse(case, "specification_gap", (fact.fact_id.hex,))
    assert result.model_dump_json() == before
    assert result.native_exit_code == 1
    assert result.reconciliation_required


@pytest.mark.parametrize("kind", ["other-run", "other-execution", "unknown-issue", "passed", "omitted"])
def test_unobserved_targets_rejected(kind):
    result = _result()
    if kind == "other-run":
        subject = TriageSubject(run_id=_id(10001), test_id=SUBJECT.test_id)
    elif kind == "other-execution":
        subject = TriageSubject(run_id=RUN_ID, test_id=_id(999))
    elif kind == "unknown-issue":
        subject = TriageSubject(run_id=RUN_ID, issue=ReportIssue.WORKER_LOST)
    elif kind == "passed":
        result = _result(_report(_execution(RUN_ID, failed=())), code=0)
        subject = SUBJECT
    else:
        report = _report(*(_execution(RUN_ID, i) for i in range(1, MAX_DIAGNOSTIC_EXECUTIONS + 2)))
        result = _result(report)
        subject = TriageSubject(run_id=RUN_ID, test_id=_id(MAX_DIAGNOSTIC_EXECUTIONS + 2))
    with pytest.raises(TriageBindingError):
        prepare_triage_case(result, subject)


@pytest.mark.parametrize("status", [EvidenceStatus.UNAVAILABLE, EvidenceStatus.INVALID])
def test_no_snapshot_cannot_be_analyzed(status):
    result = PytestExecutionResult(
        attempt=1, status=ProcessStatus.COMPLETED, native_exit_code=1,
        reconciliation_required=True, run_id=RUN_ID, report_evidence=ReportEvidence(status=status),
    )
    with pytest.raises(TriageBindingError):
        _case(result=result)


def test_summary_only_report_cannot_establish_diagnostic_case():
    result = _result()
    facts = result.report_evidence.model_dump()
    facts["diagnostics"] = None
    result = PytestExecutionResult.model_validate(
        result.model_dump() | {"report_evidence": ReportEvidence.model_validate(facts)}
    )
    with pytest.raises(TriageBindingError):
        _case(result=result)


def test_run_issue_supports_environment_hypothesis_not_product_attribution():
    subject = TriageSubject(run_id=RUN_ID, issue=ReportIssue.WORKER_LOST)
    result = _result(_report(issues=(ReportIssue.WORKER_LOST,)), code=2)
    env = _fact("environment_fault_observed", subject=subject)
    product = _fact("product_behavior_mismatch_observed", number=20001, subject=subject)
    case = _case((env, product), result=result, subject=subject)
    assert case.execution is None
    assert _parse(case, "environment_or_infrastructure_issue", (env.fact_id.hex,)).category == "environment_or_infrastructure_issue"
    with pytest.raises(TriageBindingError, match="observed failed execution"):
        _parse(case, "suspected_product_defect", (product.fact_id.hex,))


def test_incomplete_unknown_execution_does_not_prove_test_defect():
    result = _result(_report(_execution(RUN_ID, failed=(), missing=(Phase.CALL,))), code=2)
    fact = _fact("test_oracle_mismatch_observed")
    case = _case((fact,), result=result)
    assert _parse(case).category == "insufficient_evidence"
    with pytest.raises(TriageBindingError, match="observed failed execution"):
        _parse(case, "test_defect", (fact.fact_id.hex,))


def test_incomplete_report_with_known_failure_remains_a_hypothesis():
    result = _result(_report(_execution(RUN_ID, missing=(Phase.TEARDOWN,))), code=2)
    fact = _fact("product_behavior_mismatch_observed")
    case = _case((fact,), result=result)
    assert case.report_status is EvidenceStatus.INCOMPLETE
    assert case.execution.missing_phases == (Phase.TEARDOWN,)
    assert _parse(case, "suspected_product_defect", (fact.fact_id.hex,)).category == "suspected_product_defect"


def test_inconsistent_report_requires_insufficient_evidence():
    result = _result(code=0)
    fact = _fact("environment_fault_observed")
    case = _case((fact,), result=result)
    assert _parse(case).category == "insufficient_evidence"
    with pytest.raises(TriageBindingError, match="Inconsistent"):
        _parse(case, "environment_or_infrastructure_issue", (fact.fact_id.hex,))


@pytest.mark.parametrize("kind", ["wrong-run", "wrong-target", "duplicate", "oversized", "raw-mapping", "list"])
def test_unbound_or_invalid_corroboration_rejected(kind):
    fact = _fact("environment_fault_observed")
    if kind == "wrong-run":
        subject = TriageSubject(run_id=_id(10001), test_id=_id(2))
        facts = (_fact(fact.kind, subject=subject),)
    elif kind == "wrong-target":
        subject = TriageSubject(run_id=RUN_ID, test_id=_id(3))
        facts = (_fact(fact.kind, subject=subject),)
    elif kind == "duplicate":
        facts = (fact, fact)
    elif kind == "oversized":
        facts = tuple(_fact(fact.kind, number=20000 + i) for i in range(MAX_CORROBORATING_FACTS + 1))
    elif kind == "raw-mapping":
        facts = (fact.model_dump(),)
    else:
        facts = [fact]
    with pytest.raises(TriageBindingError):
        _case(facts)


@pytest.mark.parametrize("overrides", [
    {"category": "confirmed_product_defect"}, {"approved": True},
    {"confidence": 0.99}, {"actual_outcome": "passed"}, {"rerun": True},
    {"case_digest": "X" * 64}, {"supporting_fact_ids": None},
    {"supporting_fact_ids": [True]}, {"supporting_fact_ids": ["0" * 32] * 2},
    {"supporting_fact_ids": ["0" * 32] * (MAX_CORROBORATING_FACTS + 1)},
], ids=["confirmation", "approval", "confidence", "outcome", "rerun", "digest",
        "null-refs", "bool-ref", "duplicate-refs", "oversized-refs"])
def test_rejects_unsupported_or_privileged_model_claims(overrides):
    case = _case()
    payload = _payload(case) | overrides
    with pytest.raises(StructuredOutputError):
        parse_failure_classification(_response(payload), case)


@pytest.mark.parametrize("content", ["[]", '{"category":', '{"category":"test_defect","category":"specification_gap"}', "z" * 100001],
                         ids=["non-object", "malformed", "duplicate-key", "oversized"])
def test_rejects_bad_model_json(content):
    with pytest.raises(StructuredOutputError):
        parse_failure_classification(_response(content), _case())


@pytest.mark.parametrize("kind", ["no-target", "two-targets", "run-is-test"])
def test_target_contract_is_strict(kind):
    data = {"run_id": RUN_ID}
    if kind == "two-targets":
        data.update(test_id=_id(2), issue=ReportIssue.WORKER_LOST)
    elif kind == "run-is-test":
        data["test_id"] = RUN_ID
    with pytest.raises(ValidationError):
        TriageSubject(**data)


def _invoke(provider, budget, *, facts=(), subject=SUBJECT, result=None):
    return propose_failure_classification(
        result if result is not None else _result(), subject, facts, provider,
        input_token_upper_bound=100, max_output_tokens=100, policy=POLICY, budget=budget,
    )


def test_mock_provider_reuses_bounded_execution_and_does_not_modify_result():
    fact = _fact("test_oracle_mismatch_observed")
    case = _case((fact,))
    result = _result()
    original = result.model_dump_json()
    provider = MockProvider([_response(_payload(case, "test_defect", (fact.fact_id.hex,)))])
    budget = TokenBudget(max_tokens=200, max_attempts=1)
    decision = _invoke(provider, budget, facts=(fact,), result=result)
    assert decision == _parse(case, "test_defect", (fact.fact_id.hex,))
    assert provider.invocation_count == budget.attempts_used == 1
    assert budget.tokens_charged == 30
    assert result.model_dump_json() == original


def test_exhausted_budget_prevents_provider_invocation():
    provider = MockProvider([_response(_payload(_case()))])
    with pytest.raises(BudgetUnavailableError):
        _invoke(provider, TokenBudget(max_tokens=199, max_attempts=1))
    assert provider.invocation_count == 0


def test_invalid_subject_prevents_provider_invocation():
    provider = MockProvider([_response(_payload(_case()))])
    with pytest.raises(TriageBindingError):
        _invoke(provider, TokenBudget(max_tokens=200, max_attempts=1),
                subject=TriageSubject(run_id=RUN_ID, test_id=_id(999)))
    assert provider.invocation_count == 0


def test_provider_failure_does_not_create_a_classification():
    provider = MockProvider([MockFailure(
        kind=ProviderFailureKind.REFUSAL,
        usage=TokenUsage(input_tokens=10, output_tokens=0),
    )])
    with pytest.raises(ProviderError) as error:
        _invoke(provider, TokenBudget(max_tokens=200, max_attempts=1))
    assert error.value.kind is ProviderFailureKind.REFUSAL


def test_proposal_contract_cannot_be_extended_with_corroboration_claims():
    case = _case()
    with pytest.raises(ValidationError):
        FailureClassificationProposal.model_validate(
            _payload(case) | {"corroboration": [{"kind": "product_behavior_mismatch_observed"}]}
        )
