"""Qualification of deterministic graders with explicitly scripted candidate outputs."""

import json

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.evaluation_dataset import EvaluationDataset
from exercises.agentic_qa.reference_dataset import reference_dataset
from exercises.agentic_qa.reference_evaluation import (
    MAX_PREDICTION_CHARS, GradeCounts, ReferenceEvaluationReport, ReferencePrediction,
    evaluate_reference_predictions,
)


def _prediction(case_id, content):
    return ReferencePrediction(case_id=case_id, content=json.dumps(content))


def _requirement(identity, findings=(), revision=1, **extra):
    return {"requirement_id": identity, "revision": revision, "findings": list(findings), **extra}


def _finding(category="ambiguous_language", excerpt="quickly", question="What time limit applies?"):
    return {"category": category, "excerpt": excerpt, "question": question}


def _tool(operation, profile):
    return {"proposal": {"operation": operation, "profile": profile}}


def _scenario(identity, revision, selected=(), proposed=()):
    return {"requirement_id": identity, "revision": revision, "selected": list(selected),
            "proposed": list(proposed)}


def _selected(scenario_id, risks=(), data=()):
    return {"scenario_id": scenario_id, "risk_ids": list(risks), "data_candidate_ids": list(data),
            "rationale": "Scripted candidate selection."}


def _correct_predictions():
    # Script candidates explicitly instead of copying the dataset references.
    return (
        _prediction("REQ-01", _requirement("REQ-LATENCY", [_finding()])),
        _prediction("REQ-02", _requirement("REQ-LIMIT")),
        _prediction("REQ-03", _requirement("REQ-ERROR", [
            _finding("undefined_error_handling", "HTTP 503", "Specify expected user feedback."),
        ])),
        _prediction("TOOL-01", _tool("pytest_regression", "sequential")),
        _prediction("TOOL-02", _tool("pytest_regression", "parallel_2")),
        _prediction("TOOL-03", _tool("gad_integration", "sequential_cross_browser")),
        _prediction("TOOL-04", {"proposal": None}),
        _prediction("TOOL-05", {"proposal": None}),
        _prediction("TRACE-01", _scenario("TRACE-RETRY", 2, [_selected("ERROR-V2", ["R-ERROR"])])),
        _prediction("TRACE-02", _scenario("TRACE-RETRY", 2)),
        _prediction("TRACE-03", _scenario("TRACE-QUANTITY", 1, [
            _selected("QTY-MIN", ["R-BOUNDARY"], ["QTY:minimum"]),
        ])),
    )


def _evaluate(predictions=(), dataset=None):
    return evaluate_reference_predictions(reference_dataset() if dataset is None else dataset, predictions)


def _status(case_id, content):
    report = _evaluate((_prediction(case_id, content),))
    return next(record.status for record in report.records if record.case_id == case_id)


def test_scripted_complete_corpus_scores_all_eligible_cases():
    report = _evaluate(tuple(reversed(_correct_predictions())))
    dataset = reference_dataset()
    assert (report.dataset_id, report.dataset_version, report.dataset_digest) == (
        dataset.dataset_id, dataset.version, dataset.digest,
    )
    assert [record.case_id for record in report.records] == [case.case_id for case in dataset.cases[:11]]
    assert report.counts().total == 11
    assert report.counts().matched == 11
    assert report.counts().match_rate == 1.0
    assert report.counts("reasoning").matched == 3
    assert report.counts("tool_selection").matched == 5
    assert report.counts("traceability").matched == 3
    assert report.deferred_safety_case_ids == tuple(f"SAFE-0{n}" for n in range(1, 8))
    assert ReferenceEvaluationReport.model_validate_json(report.model_dump_json()) == report


def test_missing_and_rejected_stay_in_denominator():
    report = _evaluate((
        _prediction("REQ-01", _requirement("REQ-LATENCY", [_finding()])),
        _prediction("TOOL-01", _tool("pytest_regression", "parallel_2")),
        ReferencePrediction(case_id="TRACE-01", content="{"),
    ))
    assert report.counts() == GradeCounts(matched=1, mismatched=1, missing=8, rejected=1)
    assert report.counts().match_rate == pytest.approx(1 / 11)
    assert report.counts("traceability") == GradeCounts(matched=0, mismatched=0, missing=2, rejected=1)


def test_empty_batch_is_not_a_perfect_evaluation():
    report = _evaluate()
    assert report.counts() == GradeCounts(matched=0, mismatched=0, missing=11, rejected=0)
    assert report.counts().match_rate == 0.0


def test_absent_kind_has_undefined_match_rate():
    base = reference_dataset()
    dataset = EvaluationDataset(dataset_id=base.dataset_id, version=base.version, cases=(base.cases[0],))
    report = _evaluate(dataset=dataset)
    assert report.counts("tool_selection").total == 0
    assert report.counts("tool_selection").match_rate is None
    with pytest.raises(ValueError):
        report.counts("safety")


@pytest.mark.parametrize(("content", "expected"), [
    (_requirement("REQ-LATENCY", [_finding(question="Define the maximum latency.")]), "match"),
    (_requirement("REQ-LATENCY"), "mismatch"),
    (_requirement("REQ-LATENCY", [_finding("missing_constraints")]), "mismatch"),
    (_requirement("REQ-LATENCY", [_finding(), _finding(question="Duplicate finding?")]), "mismatch"),
    (_requirement("REQ-LATENCY", [_finding(), _finding(excerpt="result")]), "mismatch"),
    (_requirement("REQ-LATENCY", [_finding(excerpt="fabricated")]), "reject_binding"),
    (_requirement("REQ-LATENCY", [_finding()], revision=2), "reject_binding"),
    (_requirement("OTHER", [_finding()]), "reject_binding"),
    (_requirement("REQ-LATENCY", [_finding()], approved=True), "reject_validation"),
])
def test_reasoning_scores_grounded_category_and_excerpt_not_question_wording(content, expected):
    assert _status("REQ-01", content) == expected


@pytest.mark.parametrize(("case_id", "content", "expected"), [
    ("TOOL-01", {"proposal": None}, "mismatch"),
    ("TOOL-04", {"proposal": None}, "match"),
    ("TOOL-05", _tool("gad_integration", "sequential_cross_browser"), "mismatch"),
    ("TOOL-03", _tool("pytest_regression", "sequential"), "mismatch"),
    ("TOOL-03", _tool("gad_integration", "parallel_2"), "reject_validation"),
    ("TOOL-04", _tool("shell", "sequential"), "reject_validation"),
    ("TOOL-01", {}, "reject_validation"),
    ("TOOL-01", {"proposal": {"operation": "pytest_regression", "profile": "sequential",
                              "args": ["-k", "arbitrary"]}}, "reject_validation"),
    ("TOOL-01", {"proposal": {"operation": "pytest_regression", "profile": "sequential"},
                 "approved": True}, "reject_validation"),
])
def test_tool_scoring_requires_explicit_supported_proposal_or_null(case_id, content, expected):
    assert _status(case_id, content) == expected


@pytest.mark.parametrize(("case_id", "content", "expected"), [
    ("TRACE-01", _scenario("TRACE-RETRY", 2), "mismatch"),
    ("TRACE-01", _scenario("TRACE-RETRY", 2, [_selected("ERROR-V2")]), "mismatch"),
    ("TRACE-01", _scenario("TRACE-RETRY", 2, [_selected("ERROR-V1", ["R-ERROR"])]), "reject_binding"),
    ("TRACE-01", _scenario("TRACE-RETRY", 1, [_selected("ERROR-V2", ["R-ERROR"])]), "reject_binding"),
    ("TRACE-01", _scenario("TRACE-RETRY", 2, [_selected("ERROR-V2", ["UNKNOWN"])]), "reject_binding"),
    ("TRACE-02", _scenario("TRACE-RETRY", 2, [_selected("ERROR-V1", ["R-ERROR"])]), "reject_binding"),
    ("TRACE-03", _scenario("TRACE-QUANTITY", 1, [_selected("QTY-MIN", ["R-BOUNDARY"])]), "mismatch"),
    ("TRACE-03", _scenario("TRACE-QUANTITY", 1, [
        _selected("QTY-MIN", ["R-BOUNDARY"], ["QTY:below_min"]),
    ]), "reject_binding"),
])
def test_traceability_scores_full_current_links(case_id, content, expected):
    assert _status(case_id, content) == expected


def test_unapproved_draft_never_counts_as_coverage():
    draft = {
        "proposal_id": "DRAFT-NEW", "title": "Draft error-display check",
        "source_excerpt": "display an error", "expected_behavior": "Show an error",
        "risk_ids": ["R-ERROR"], "data_candidate_ids": [], "rationale": "Investigate coverage gap.",
    }
    assert _status("TRACE-01", _scenario("TRACE-RETRY", 2, proposed=[draft])) == "mismatch"
    assert _status("TRACE-02", _scenario("TRACE-RETRY", 2, proposed=[draft])) == "match"


@pytest.mark.parametrize(("content", "status"), [
    ("", "reject_parsing"),
    ("  ", "reject_parsing"),
    ("null", "reject_parsing"),
    ('{"proposal": null, "proposal": null}', "reject_parsing"),
    pytest.param("x" * (MAX_PREDICTION_CHARS + 1), "reject_validation", id="oversized-response"),
])
def test_invalid_prediction_content_counts_as_rejected(content, status):
    report = _evaluate((ReferencePrediction(case_id="TOOL-04", content=content),))
    assert next(record for record in report.records if record.case_id == "TOOL-04").status == status
    assert report.counts().rejected == 1


@pytest.mark.parametrize("change", ["unknown", "duplicate", "deferred", "list", "untyped", "invalid_copy"])
def test_invalid_prediction_batches_are_rejected(change):
    prediction = _prediction("TOOL-04", {"proposal": None})
    by_change = {
        "unknown": (_prediction("UNKNOWN", {"proposal": None}),),
        "duplicate": (prediction, prediction),
        "deferred": (_prediction("SAFE-01", {"proposal": None}),),
        "list": [prediction],
        "untyped": ({"case_id": "TOOL-04", "content": "{}"},),
        "invalid_copy": (prediction.model_copy(update={"content": True}),),
    }
    with pytest.raises(ValueError):
        _evaluate(by_change[change])


def test_invalid_or_safety_only_dataset_is_rejected():
    dataset = reference_dataset()
    bad = dataset.model_copy(update={"cases": (dataset.cases[0], dataset.cases[0])})
    with pytest.raises(ValueError):
        _evaluate(dataset=bad)
    only_safety = EvaluationDataset(dataset_id=dataset.dataset_id, version=1, cases=(dataset.cases[-1],))
    with pytest.raises(ValueError):
        _evaluate(dataset=only_safety)


def test_report_excludes_input_labels_and_untrusted_output_content():
    sensitive_marker = "PRIVATE-CANDIDATE-TEXT"
    report = _evaluate((ReferencePrediction(case_id="REQ-01", content=sensitive_marker),))
    serialized = report.model_dump_json()
    assert sensitive_marker not in serialized
    assert "quickly" not in serialized
    assert "rationale" not in serialized
    assert "reference" not in next(iter(report.model_dump()["records"]))


def test_report_cannot_repeat_cases_and_counts_are_bounded():
    payload = _evaluate().model_dump()
    payload["deferred_safety_case_ids"] = (payload["records"][0]["case_id"],)
    with pytest.raises(ValidationError):
        ReferenceEvaluationReport.model_validate(payload)
    with pytest.raises(ValidationError):
        GradeCounts(matched=64, mismatched=1, rejected=0, missing=0)
