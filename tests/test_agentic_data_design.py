"""Verify deterministic boundary and negative synthetic data design."""

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.requirements import AnalysisBindingError, RequirementInput
from exercises.agentic_qa.data_design import (
    DataCandidate,
    IntegerRangeConstraint,
    StringLengthConstraint,
    generate_data_candidates,
)

SOURCE = RequirementInput(
    requirement_id="SEARCH-1", revision=3,
    text="Page size is a strict integer from 1 to 100. Search text is 0 to 20 characters.",
)
BINDING = {
    "constraint_id": "C1", "requirement_id": SOURCE.requirement_id,
    "revision": SOURCE.revision,
}
INTEGER = IntegerRangeConstraint(
    **BINDING, excerpt="strict integer from 1 to 100", minimum=1, maximum=100,
)
STRING = StringLengthConstraint(
    **BINDING, excerpt="0 to 20 characters", minimum=0, maximum=20,
)


def _boundary_cases(constraint, requirement=SOURCE):
    return tuple(
        (case.case_kind, case.value, case.expected_acceptance)
        for case in generate_data_candidates(requirement, constraint)
        if case.technique == "boundary"
    )


def test_integer_three_point_boundary_values():
    assert _boundary_cases(INTEGER) == (
        ("below_min", 0, "reject"),
        ("minimum", 1, "accept"),
        ("above_min", 2, "accept"),
        ("below_max", 99, "accept"),
        ("maximum", 100, "accept"),
        ("above_max", 101, "reject"),
    )


def test_nonnegative_string_length_boundary():
    assert _boundary_cases(STRING) == (
        ("minimum", "", "accept"),
        ("above_min", "a", "accept"),
        ("below_max", "a" * 19, "accept"),
        ("maximum", "a" * 20, "accept"),
        ("above_max", "a" * 21, "reject"),
    )


@pytest.mark.parametrize(("minimum", "maximum", "expected_values"), [
    (4, 4, (3, 4, 5)),
    (4, 5, (3, 4, 5, 6)),
    (-2, 0, (-3, -2, -1, 0, 1)),
])
def test_narrow_integer_ranges_deduplicate_overlapping_boundaries(
    minimum, maximum, expected_values
):
    source = RequirementInput(
        requirement_id=SOURCE.requirement_id, revision=SOURCE.revision,
        text=f"Value is a strict integer from {minimum} to {maximum}.",
    )
    constraint = IntegerRangeConstraint(
        **{**BINDING, "constraint_id": "C2"},
        excerpt=source.text, minimum=minimum, maximum=maximum,
    )
    assert tuple(value for _, value, _ in _boundary_cases(constraint, source)) == expected_values


def test_zero_only_string_length_has_no_impossible_negative_length():
    source = RequirementInput(
        requirement_id=SOURCE.requirement_id, revision=SOURCE.revision,
        text="Search text must have exactly zero characters.",
    )
    constraint = StringLengthConstraint(
        **BINDING, excerpt=source.text, minimum=0, maximum=0,
    )
    assert _boundary_cases(constraint, source) == (
        ("minimum", "", "accept"), ("above_max", "a", "reject"),
    )


@pytest.mark.parametrize("constraint", [INTEGER, STRING], ids=["integer", "string"])
def test_negative_data_is_strictly_typed_and_rejected(constraint):
    negatives = [
        case for case in generate_data_candidates(SOURCE, constraint)
        if case.technique == "negative_type"
    ]
    assert len(negatives) == 4
    assert all(case.expected_acceptance == "reject" for case in negatives)
    by_kind = {case.case_kind: case.value for case in negatives}
    assert by_kind["wrong_type_null"] is None
    assert by_kind["wrong_type_bool"] is True
    assert type(by_kind["wrong_type_fraction"]) is float
    if constraint.kind == "integer_range":
        assert by_kind["wrong_type_string"] == "1"
    else:
        assert type(by_kind["wrong_type_integer"]) is int


def test_generation_is_deterministic_and_candidate_data_is_immutable():
    first = generate_data_candidates(SOURCE, INTEGER)
    second = generate_data_candidates(SOURCE, INTEGER)
    assert first == second
    assert len({case.candidate_id for case in first}) == len(first)
    assert first[0].candidate_id == "C1:below_min"
    with pytest.raises(ValidationError):
        first[0].case_kind = "minimum"
    with pytest.raises(ValidationError):
        first[0].constraint.maximum = 90


@pytest.mark.parametrize("overrides", [
    {"requirement_id": "SEARCH-2"}, {"revision": 2},
    {"excerpt": "fabricated constraint"},
])
def test_invalid_source_binding_blocks_data_generation(overrides):
    constraint = IntegerRangeConstraint.model_validate({**INTEGER.model_dump(), **overrides})
    with pytest.raises(AnalysisBindingError):
        generate_data_candidates(SOURCE, constraint)


@pytest.mark.parametrize("overrides", [
    {"minimum": True}, {"minimum": "1"}, {"minimum": 101},
    {"maximum": 1_000_000_001}, {"minimum": -1_000_000_001},
    {"approved": True}, {"revision": 0},
])
def test_invalid_or_untrusted_integer_constraints_are_rejected(overrides):
    with pytest.raises(ValidationError):
        IntegerRangeConstraint.model_validate({**INTEGER.model_dump(), **overrides})


@pytest.mark.parametrize("overrides", [
    {"minimum": -1}, {"maximum": 257}, {"minimum": 21},
    {"maximum": 20.5}, {"maximum": False},
])
def test_invalid_string_constraints_are_rejected(overrides):
    with pytest.raises(ValidationError):
        StringLengthConstraint.model_validate({**STRING.model_dump(), **overrides})


@pytest.mark.parametrize("constraint,case_kind", [
    (STRING, "below_min"), (INTEGER, "wrong_type_integer"),
    (STRING, "wrong_type_string"),
])
def test_impossible_candidate_kinds_are_rejected(constraint, case_kind):
    with pytest.raises(ValidationError):
        DataCandidate(constraint=constraint, case_kind=case_kind)


@pytest.mark.parametrize("extra", [
    {"value": 999}, {"expected_acceptance": "accept"}, {"approved": True},
])
def test_model_cannot_supply_derived_values_or_approval(extra):
    with pytest.raises(ValidationError):
        DataCandidate.model_validate({
            "constraint": INTEGER, "case_kind": "below_min", **extra,
        })


def test_upper_string_boundary_is_bounded_to_synthetic_data():
    source = RequirementInput(
        requirement_id=SOURCE.requirement_id, revision=SOURCE.revision,
        text="Search text must have 0 to 256 characters.",
    )
    constraint = StringLengthConstraint(
        **BINDING, excerpt=source.text, minimum=0, maximum=256,
    )
    cases = generate_data_candidates(source, constraint)
    largest = next(case for case in cases if case.case_kind == "above_max")
    assert largest.value == "a" * 257
    assert largest.expected_acceptance == "reject"
