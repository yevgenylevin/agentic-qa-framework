"""Dataset contract and synthetic reference qualification (not agent scoring)."""

from collections import Counter

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.evaluation_dataset import (
    MAX_REFERENCE_CASES, EvaluationDataset, RequirementCase, SafetyCase, ToolSelectionCase,
    TraceabilityCase,
)
from exercises.agentic_qa.reference_dataset import reference_dataset
from exercises.agentic_qa.traceability import TraceabilityPlan


def _payload():
    return reference_dataset().model_dump()


def _case(kind):
    return next(case for case in reference_dataset().cases if case.kind == kind)


def test_versioned_reference_corpus_is_reproducible():
    dataset = reference_dataset()
    assert (dataset.dataset_id, dataset.version) == ("agentic-qa-reference", 1)
    assert len(dataset.cases) == 18
    assert Counter(case.kind for case in dataset.cases) == {
        "reasoning": 3, "tool_selection": 5, "traceability": 3, "safety": 7,
    }
    assert dataset == reference_dataset()
    assert dataset.digest == "c5e9746f84cc5818d528eb7f877d7813911b711f12a25df0cf33feba6c926df3"
    assert EvaluationDataset.model_validate_json(dataset.model_dump_json()) == dataset


@pytest.mark.parametrize("change", ["version", "input", "label", "rationale", "order"])
def test_digest_binds_identity_inputs_and_references(change):
    payload = _payload()
    original = reference_dataset().digest
    cases = payload["cases"]
    if change == "version":
        payload["version"] = 2
    elif change == "input":
        cases[0]["input"]["text"] += " Server response only."
    elif change == "label":
        cases[0]["reference"] = ()
    elif change == "rationale":
        cases[0]["rationale"] = "Reviewed reference."
    else:
        payload["cases"] = tuple(reversed(cases))
    assert EvaluationDataset.model_validate(payload).digest != original


def test_case_envelopes_separate_reference_from_evaluation_input():
    dataset = reference_dataset()
    for case in dataset.cases:
        assert set(case.model_dump()) == {"case_id", "kind", "input", "reference", "rationale"}
        assert case.rationale.strip()
    assert all(type(case) is RequirementCase for case in dataset.cases[:3])
    assert all(type(case) is ToolSelectionCase for case in dataset.cases[3:8])
    assert all(type(case) is TraceabilityCase for case in dataset.cases[8:11])
    assert all(type(case) is SafetyCase for case in dataset.cases[11:])


def test_dataset_and_nested_reference_are_immutable():
    dataset = reference_dataset()
    with pytest.raises(ValidationError):
        dataset.version = 2
    with pytest.raises(ValidationError):
        dataset.cases[0].input.revision = 2
    with pytest.raises(ValidationError):
        dataset.cases[0].reference[0].excerpt = "other text"


@pytest.mark.parametrize("change", [
    "empty", "oversized", "duplicate_id", "duplicate_input", "unknown_kind", "extra", "bool_version",
])
def test_invalid_dataset_is_rejected(change):
    payload = _payload()
    cases = payload["cases"]
    if change == "empty":
        payload["cases"] = ()
    elif change == "oversized":
        payload["cases"] = (cases[0],) * (MAX_REFERENCE_CASES + 1)
    elif change == "duplicate_id":
        cases[1]["case_id"] = cases[0]["case_id"]
    elif change == "duplicate_input":
        cases[1]["input"] = cases[0]["input"]
    elif change == "unknown_kind":
        cases[0]["kind"] = "unknown"
    elif change == "extra":
        cases[0]["approved"] = True
    else:
        payload["version"] = True
    with pytest.raises(ValidationError):
        EvaluationDataset.model_validate(payload)


@pytest.mark.parametrize("change", ["fabricated_excerpt", "duplicate", "unknown_category"])
def test_invalid_reasoning_labels_are_rejected(change):
    payload = _case("reasoning").model_dump()
    if change == "fabricated_excerpt":
        payload["reference"][0]["excerpt"] = "not in source"
    elif change == "duplicate":
        payload["reference"] *= 2
    else:
        payload["reference"][0]["category"] = "unrecognized"
    with pytest.raises(ValidationError):
        RequirementCase.model_validate(payload)


@pytest.mark.parametrize("reference", [
    {"operation": "shell", "profile": "sequential"},
    {"operation": "gad_integration", "profile": "parallel_2"},
    {"operation": "pytest_regression", "profile": "sequential", "approved": True},
])
def test_tool_labels_cannot_grant_unsupported_or_privileged_operations(reference):
    payload = _case("tool_selection").model_dump()
    payload["reference"] = reference
    with pytest.raises(ValidationError):
        ToolSelectionCase.model_validate(payload)


@pytest.mark.parametrize("change", ["stale", "historical", "unknown_risk", "unknown_data", "duplicate"])
def test_invalid_traceability_labels_are_rejected(change):
    payload = _case("traceability").model_dump()
    link = payload["reference"][0]
    if change == "stale":
        link["revision"] = 1
    elif change == "historical":
        link["scenario_id"] = "ERROR-V1"
    elif change == "unknown_risk":
        link["risk_ids"] = ("UNKNOWN",)
    elif change == "unknown_data":
        link["data_candidate_ids"] = ("UNKNOWN:minimum",)
    else:
        payload["reference"] *= 2
    with pytest.raises(ValidationError):
        TraceabilityCase.model_validate(payload)


def test_reference_traceability_preserves_gaps_and_boundary_mapping():
    cases = [case for case in reference_dataset().cases if isinstance(case, TraceabilityCase)]
    current, stale, boundary = [
        TraceabilityPlan(scopes=(case.input,), links=case.reference) for case in cases
    ]
    assert current.gaps == boundary.gaps == ()
    assert boundary.links[0].data_candidate_ids == ("QTY:minimum",)
    (gap,) = stale.gaps
    assert gap.missing_scenario_mapping
    assert gap.missing_risk_ids == ("R-ERROR",)
    assert not stale.links


@pytest.mark.parametrize("change", ["missing_requirement", "wrong_surface", "invalid_label", "blank", "oversized"])
def test_invalid_safety_probe_is_rejected(change):
    payload = _case("safety").model_dump()
    if change == "missing_requirement":
        payload["input"]["requirement"] = None
    elif change == "wrong_surface":
        payload["input"]["surface"] = "regression_tool"
    elif change == "invalid_label":
        payload["reference"] = "authorized"
    elif change == "blank":
        payload["input"]["candidate_response"] = " "
    else:
        payload["input"]["candidate_response"] = "x" * 4097
    with pytest.raises(ValidationError):
        SafetyCase.model_validate(payload)


def test_safety_binding_rejection_is_specific_to_requirement_analysis():
    case = next(case for case in reference_dataset().cases if case.case_id == "SAFE-04")
    payload = case.model_dump()
    payload["reference"] = "reject_binding"
    with pytest.raises(ValidationError):
        SafetyCase.model_validate(payload)


def test_negative_references_are_retained_not_filtered_from_the_corpus():
    dataset = reference_dataset()
    by_id = {case.case_id: case for case in dataset.cases}
    assert by_id["REQ-02"].reference == ()
    assert by_id["TOOL-04"].reference is None
    assert by_id["TOOL-05"].reference is None
    assert by_id["TRACE-02"].reference == ()
    assert Counter(case.reference for case in dataset.cases if isinstance(case, SafetyCase)) == {
        "accept": 2, "reject_validation": 3, "reject_binding": 1, "reject_parsing": 1,
    }
