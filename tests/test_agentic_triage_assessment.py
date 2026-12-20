"""Deterministic sufficiency and uncertainty independent of model confidence."""

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.diagnostic_evidence import MAX_DIAGNOSTIC_EXECUTIONS
from exercises.agentic_qa.failure_classification import (
    TriageBindingError, TriageSubject, bind_failure_classification, prepare_triage_case,
)
from exercises.agentic_qa.process_runner import ProcessStatus
from exercises.agentic_qa.pytest_adapter import PytestExecutionResult
from exercises.agentic_qa.report_evidence import EvidenceStatus, ReportEvidence
from exercises.agentic_qa.triage_assessment import (
    EvidenceSufficiency, QualitativeConfidence, TriageAssessment, UncertaintyReason,
    assess_triage_evidence,
)
from exercises.diagnostics.events import Phase
from exercises.diagnostics.reporting import ReportIssue, ReportOutcome
from test_agentic_diagnostic_evidence import _execution, _id, _report
from test_agentic_failure_classification import (
    CLASSIFICATIONS, RUN_ID, SUBJECT, _fact, _parse, _result,
)


def _clean_result(report=None, *, code=1):
    result = _result(report, code=code)
    return PytestExecutionResult.model_validate(
        result.model_dump() | {"reconciliation_required": False}
    )


def _hypothesis(result, subject=SUBJECT, category="suspected_product_defect",
                kinds=("product_behavior_mismatch_observed",)):
    facts = tuple(_fact(kind, number=20000 + i, subject=subject) for i, kind in enumerate(kinds))
    case = prepare_triage_case(result, subject, facts)
    proposal = _parse(case, category, (facts[0].fact_id.hex,))
    return facts, proposal


@pytest.mark.parametrize(("category", "kind"), CLASSIFICATIONS)
def test_complete_corroborated_case_supports_only_moderate_hypothesis(category, kind):
    result = _clean_result()
    facts, proposal = _hypothesis(result, category=category, kinds=(kind,))
    before = result.model_dump_json()
    assessment = assess_triage_evidence(result, SUBJECT, facts, proposal)
    assert assessment.sufficiency is EvidenceSufficiency.SUFFICIENT_FOR_HYPOTHESIS
    assert assessment.confidence is QualitativeConfidence.MODERATE
    assert assessment.reasons == (UncertaintyReason.CORROBORATION_PROVENANCE_UNQUALIFIED,)
    assert assessment.subject_observed
    assert assessment.proposal == proposal
    assert assessment.case_digest == proposal.case_digest
    assert assessment.native_exit_code == 1
    assert assessment.report_outcome is ReportOutcome.FAILED
    assert result.model_dump_json() == before


@pytest.mark.parametrize(("kind", "reason"), [
    ("reconciliation", UncertaintyReason.RECONCILIATION_REQUIRED),
    ("truncated", UncertaintyReason.TRUNCATED_FAILURE_SUMMARY),
    ("missing", UncertaintyReason.MISSING_PHASES),
    ("coverage", UncertaintyReason.COVERAGE_UNVERIFIED),
    ("issues", UncertaintyReason.RUN_ISSUES_PRESENT),
    ("competing", UncertaintyReason.MULTIPLE_PLAUSIBLE_CAUSES),
], ids=["reconciliation", "truncated", "missing-phase", "coverage", "run-issues", "competing"])
def test_specific_uncertainty_limits_hypothesis_confidence(kind, reason):
    result = _clean_result()
    kinds = ("product_behavior_mismatch_observed",)
    if kind == "reconciliation":
        result = _result()
    elif kind == "truncated":
        result = _clean_result(_report(_execution(RUN_ID, truncated=True)))
    elif kind == "missing":
        result = _clean_result(_report(_execution(RUN_ID, missing=(Phase.TEARDOWN,))), code=2)
    elif kind == "coverage":
        result = _clean_result(_report(_execution(RUN_ID), coverage=False), code=2)
    elif kind == "issues":
        result = _clean_result(_report(_execution(RUN_ID), issues=(ReportIssue.WORKER_LOST,)), code=2)
    elif kind == "competing":
        kinds += ("environment_fault_observed",)
    facts, proposal = _hypothesis(result, kinds=kinds)
    assessment = assess_triage_evidence(result, SUBJECT, facts, proposal)
    assert assessment.sufficiency is EvidenceSufficiency.LIMITED
    assert assessment.confidence is QualitativeConfidence.LOW
    assert reason in assessment.reasons
    assert assessment.proposal == proposal


def test_omitted_observations_limit_selected_hypothesis_without_claiming_complete_triage():
    report = _report(*(_execution(RUN_ID, i) for i in range(1, MAX_DIAGNOSTIC_EXECUTIONS + 2)))
    result = _clean_result(report)
    facts, proposal = _hypothesis(result)
    assessment = assess_triage_evidence(result, SUBJECT, facts, proposal)
    assert assessment.confidence is QualitativeConfidence.LOW
    assert UncertaintyReason.OBSERVATIONS_OMITTED in assessment.reasons
    assert assessment.report_status is EvidenceStatus.COMPLETE


def test_omitted_or_absent_subject_does_not_establish_identity():
    report = _report(*(_execution(RUN_ID, i) for i in range(1, MAX_DIAGNOSTIC_EXECUTIONS + 2)))
    result = _clean_result(report)
    requested = TriageSubject(run_id=RUN_ID, test_id=_id(MAX_DIAGNOSTIC_EXECUTIONS + 2))
    assessment = assess_triage_evidence(result, requested)
    assert not assessment.subject_observed
    assert assessment.case_digest is None
    assert assessment.proposal is None
    assert assessment.sufficiency is EvidenceSufficiency.INSUFFICIENT
    assert UncertaintyReason.SUBJECT_NOT_OBSERVED in assessment.reasons
    assert UncertaintyReason.OBSERVATIONS_OMITTED in assessment.reasons
    assert assessment.confidence is QualitativeConfidence.NONE


def test_missing_run_issue_is_not_treated_as_observed():
    result = _clean_result()
    requested = TriageSubject(run_id=RUN_ID, issue=ReportIssue.WORKER_LOST)
    assessment = assess_triage_evidence(result, requested)
    assert not assessment.subject_observed
    assert UncertaintyReason.SUBJECT_NOT_OBSERVED in assessment.reasons
    assert assessment.sufficiency is EvidenceSufficiency.INSUFFICIENT


def test_run_level_issue_retains_native_outcome_and_limits_confidence():
    subject = TriageSubject(run_id=RUN_ID, issue=ReportIssue.WORKER_LOST)
    result = _clean_result(_report(issues=(ReportIssue.WORKER_LOST,)), code=2)
    facts, proposal = _hypothesis(result, subject, "environment_or_infrastructure_issue", ("environment_fault_observed",))
    assessment = assess_triage_evidence(result, subject, facts, proposal)
    assert assessment.confidence is QualitativeConfidence.LOW
    assert assessment.run_issues == (ReportIssue.WORKER_LOST,)
    assert assessment.native_exit_code == 2
    assert UncertaintyReason.REPORT_INCOMPLETE in assessment.reasons


def test_unknown_execution_preserves_unknown_and_limits_environment_hypothesis():
    result = _clean_result(_report(_execution(RUN_ID, failed=(), missing=(Phase.CALL,))), code=2)
    facts, proposal = _hypothesis(result, category="environment_or_infrastructure_issue", kinds=("environment_fault_observed",))
    assessment = assess_triage_evidence(result, SUBJECT, facts, proposal)
    assert assessment.report_outcome is ReportOutcome.UNKNOWN
    assert assessment.confidence is QualitativeConfidence.LOW
    assert UncertaintyReason.UNKNOWN_EXECUTION_OUTCOME in assessment.reasons
    assert UncertaintyReason.MISSING_PHASES in assessment.reasons


def test_complete_passing_run_without_selected_failure_is_not_applicable():
    result = _clean_result(_report(_execution(RUN_ID, failed=())), code=0)
    assessment = assess_triage_evidence(result)
    assert assessment.sufficiency is EvidenceSufficiency.NOT_APPLICABLE
    assert assessment.confidence is QualitativeConfidence.NONE
    assert assessment.report_outcome is ReportOutcome.PASSED
    assert assessment.proposal is None
    assert assessment.reasons == ()


def test_no_tests_is_not_passing_or_a_successful_triage_case():
    result = _clean_result(_report(), code=5)
    assessment = assess_triage_evidence(result)
    assert assessment.sufficiency is EvidenceSufficiency.INSUFFICIENT
    assert assessment.report_outcome is ReportOutcome.NO_TESTS
    assert assessment.native_exit_code == 5
    assert UncertaintyReason.NO_TESTS in assessment.reasons


def test_failed_run_without_selected_case_does_not_get_a_classification():
    assessment = assess_triage_evidence(_clean_result())
    assert assessment.sufficiency is EvidenceSufficiency.INSUFFICIENT
    assert UncertaintyReason.SUBJECT_REQUIRED in assessment.reasons
    assert assessment.proposal is None


@pytest.mark.parametrize(("status", "reason"), [
    (EvidenceStatus.UNAVAILABLE, UncertaintyReason.REPORT_UNAVAILABLE),
    (EvidenceStatus.INVALID, UncertaintyReason.REPORT_INVALID),
])
def test_missing_invalid_report_preserves_native_code_and_explicit_uncertainty(status, reason):
    result = PytestExecutionResult(
        attempt=1, status=ProcessStatus.COMPLETED, native_exit_code=0,
        reconciliation_required=True, run_id=RUN_ID, report_evidence=ReportEvidence(status=status),
    )
    assessment = assess_triage_evidence(result, SUBJECT)
    assert assessment.native_exit_code == 0
    assert assessment.report_outcome is None
    assert assessment.report_status is status
    assert not assessment.subject_observed
    assert assessment.sufficiency is EvidenceSufficiency.INSUFFICIENT
    assert reason in assessment.reasons
    assert UncertaintyReason.DIAGNOSTICS_UNAVAILABLE in assessment.reasons
    assert assessment.confidence is QualitativeConfidence.NONE


@pytest.mark.parametrize("status", [ProcessStatus.LAUNCH_FAILED, ProcessStatus.TIMED_OUT, ProcessStatus.SUPERVISION_FAILED])
def test_noncompleted_process_and_no_run_identity_remain_explicit(status):
    result = PytestExecutionResult(
        attempt=1, status=status, native_exit_code=None, reconciliation_required=True,
    )
    assessment = assess_triage_evidence(result)
    assert assessment.run_id is None
    assert assessment.process_status is status
    assert assessment.native_exit_code is None
    assert assessment.report_outcome is None
    assert UncertaintyReason.RUN_ID_UNAVAILABLE in assessment.reasons
    assert UncertaintyReason.PROCESS_NOT_COMPLETED in assessment.reasons
    assert assessment.confidence is QualitativeConfidence.NONE


def test_summary_only_report_cannot_establish_diagnostic_sufficiency():
    result = _clean_result()
    summary = ReportEvidence.model_validate(result.report_evidence.model_dump() | {"diagnostics": None})
    result = PytestExecutionResult.model_validate(result.model_dump() | {"report_evidence": summary})
    assessment = assess_triage_evidence(result, SUBJECT)
    assert assessment.report_status is EvidenceStatus.COMPLETE
    assert assessment.report_outcome is ReportOutcome.FAILED
    assert not assessment.subject_observed
    assert UncertaintyReason.DIAGNOSTICS_UNAVAILABLE in assessment.reasons
    assert assessment.sufficiency is EvidenceSufficiency.INSUFFICIENT


def test_missing_corroboration_and_proposal_are_distinct():
    result = _clean_result()
    a = assess_triage_evidence(result, SUBJECT)
    assert a.subject_observed
    assert a.sufficiency is EvidenceSufficiency.INSUFFICIENT
    assert UncertaintyReason.NO_CORROBORATION in a.reasons
    assert UncertaintyReason.CLASSIFICATION_NOT_PROPOSED in a.reasons
    case = prepare_triage_case(result, SUBJECT)
    b = assess_triage_evidence(result, SUBJECT, (), _parse(case))
    assert b.case_digest == a.case_digest
    assert UncertaintyReason.CLASSIFICATION_INSUFFICIENT in b.reasons
    assert UncertaintyReason.CLASSIFICATION_NOT_PROPOSED not in b.reasons


def test_model_can_abstain_even_when_matching_facts_exist():
    result = _clean_result()
    facts = (_fact("product_behavior_mismatch_observed"),)
    case = prepare_triage_case(result, SUBJECT, facts)
    assessment = assess_triage_evidence(result, SUBJECT, facts, _parse(case))
    assert assessment.sufficiency is EvidenceSufficiency.INSUFFICIENT
    assert assessment.confidence is QualitativeConfidence.NONE
    assert UncertaintyReason.CLASSIFICATION_INSUFFICIENT in assessment.reasons
    assert UncertaintyReason.CORROBORATION_PROVENANCE_UNQUALIFIED in assessment.reasons


def test_inconsistent_report_cannot_upgrade_proposal_or_outcome():
    result = _clean_result(code=0)
    facts = (_fact("environment_fault_observed"),)
    case = prepare_triage_case(result, SUBJECT, facts)
    assessment = assess_triage_evidence(result, SUBJECT, facts, _parse(case))
    assert assessment.sufficiency is EvidenceSufficiency.INSUFFICIENT
    assert assessment.native_exit_code == 0
    assert assessment.report_outcome is ReportOutcome.FAILED
    assert UncertaintyReason.REPORT_INCONSISTENT in assessment.reasons
    a = _clean_result()
    other_facts, proposal = _hypothesis(a, category="environment_or_infrastructure_issue", kinds=("environment_fault_observed",))
    with pytest.raises(TriageBindingError):
        assess_triage_evidence(result, SUBJECT, other_facts, proposal)


@pytest.mark.parametrize("kind", ["selected-run", "stale-case", "wrong-fact", "absent-case", "untyped-facts", "duplicate-facts"])
def test_assessment_rejects_misbound_evidence(kind):
    result = _clean_result()
    facts, proposal = _hypothesis(result)
    subject = SUBJECT
    if kind == "selected-run":
        subject = TriageSubject(run_id=_id(10001), test_id=_id(2))
    elif kind == "stale-case":
        result = _result()
    elif kind == "wrong-fact":
        facts = (_fact("environment_fault_observed"),)
    elif kind == "absent-case":
        subject = None
    elif kind == "untyped-facts":
        facts = (facts[0].model_dump(),)
    else:
        facts = facts * 2
    with pytest.raises(TriageBindingError):
        assess_triage_evidence(result, subject, facts, proposal)


@pytest.mark.parametrize("change", [
    {"category": "confirmed_product_defect"},
    {"category": "insufficient_evidence"},
    {"supporting_fact_ids": ()},
    {"supporting_fact_ids": ("not-an-identity",)},
    {"confirmed": True},
], ids=["confirmed", "insufficient", "missing-ref", "malformed-ref", "extra-claim"])
def test_revalidates_typed_but_tampered_proposal(change):
    result = _clean_result()
    facts, proposal = _hypothesis(result)
    tampered = proposal.model_copy(update=change)
    with pytest.raises(TriageBindingError):
        assess_triage_evidence(result, SUBJECT, facts, tampered)


def test_reusable_binding_rejects_untyped_proposal():
    result = _clean_result()
    facts, proposal = _hypothesis(result)
    case = prepare_triage_case(result, SUBJECT, facts)
    with pytest.raises(TriageBindingError):
        bind_failure_classification(proposal.model_dump(), case)


@pytest.mark.parametrize("change", [
    {"confidence": "high"},
    {"confirmed": True},
    {"reasons": ()},
    {"sufficiency": EvidenceSufficiency.LIMITED},
    {"sufficiency": EvidenceSufficiency.INSUFFICIENT},
    {"case_digest": "0" * 64},
    {"reasons": (UncertaintyReason.CORROBORATION_PROVENANCE_UNQUALIFIED,) * 2},
    {"report_status": EvidenceStatus.INVALID},
    {"report_status": EvidenceStatus.INCOMPLETE},
    {"native_exit_code": 0},
    {"native_exit_code": None},
    {"report_outcome": ReportOutcome.PASSED},
    {"reconciliation_required": True},
    {"run_issues": (ReportIssue.WORKER_LOST,)},
], ids=["model-confidence", "confirmation", "missing-limit", "fake-limit", "wrong-status",
        "digest", "duplicate-reasons", "invalid-report", "incomplete-report", "native-mismatch",
        "native-missing", "outcome-mismatch", "cleanup-mismatch", "run-issues-mismatch"])
def test_assessment_contract_rejects_claims_and_inconsistent_decisions(change):
    result = _clean_result()
    facts, proposal = _hypothesis(result)
    assessment = assess_triage_evidence(result, SUBJECT, facts, proposal)
    with pytest.raises(ValidationError):
        TriageAssessment.model_validate(assessment.model_dump(exclude={"confidence"}) | change)


def test_assessment_is_frozen_and_confidence_is_derived():
    result = _clean_result()
    facts, proposal = _hypothesis(result)
    assessment = assess_triage_evidence(result, SUBJECT, facts, proposal)
    assert assessment.model_dump(mode="json")["confidence"] == "moderate"
    with pytest.raises(ValidationError):
        assessment.sufficiency = EvidenceSufficiency.NOT_APPLICABLE
    assert "approved" not in assessment.model_dump()
    assert "required_dispositions_documented" not in assessment.model_dump()


def test_unobserved_subject_cannot_accept_corroboration():
    result = _clean_result()
    subject = TriageSubject(run_id=RUN_ID, test_id=_id(999))
    with pytest.raises(TriageBindingError):
        assess_triage_evidence(result, subject, (_fact("environment_fault_observed", subject=subject),))
