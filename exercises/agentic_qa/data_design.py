"""Deterministic synthetic data candidates from explicit requirement constraints."""

from typing import Annotated, Literal

from pydantic import Field, model_validator

from .contracts import _Contract
from .requirements import (
    AnalysisBindingError, RequirementInput, _FindingText, _RequirementId, _Revision,
)

_IntegerLimit = Annotated[int, Field(ge=-1_000_000_000, le=1_000_000_000)]
_LengthLimit = Annotated[int, Field(ge=0, le=256)]
type DataValue = int | str | bool | float | None
type CaseKind = Literal[
    "below_min", "minimum", "above_min", "below_max", "maximum", "above_max",
    "wrong_type_null", "wrong_type_bool", "wrong_type_integer",
    "wrong_type_string", "wrong_type_fraction",
]


class _Constraint(_Contract):
    """Application-owned source binding; not an approval or resolution record."""

    constraint_id: _RequirementId
    requirement_id: _RequirementId
    revision: _Revision
    excerpt: _FindingText


class IntegerRangeConstraint(_Constraint):
    """A strict integer with explicit inclusive limits."""

    kind: Literal["integer_range"] = "integer_range"
    minimum: _IntegerLimit
    maximum: _IntegerLimit

    @model_validator(mode="after")
    def ordered_bounds(self) -> "IntegerRangeConstraint":
        if self.minimum > self.maximum:
            raise ValueError("Minimum cannot exceed maximum.")
        return self


class StringLengthConstraint(_Constraint):
    """A strict string measured by character count, with inclusive limits."""

    kind: Literal["string_length"] = "string_length"
    minimum: _LengthLimit
    maximum: _LengthLimit

    @model_validator(mode="after")
    def ordered_bounds(self) -> "StringLengthConstraint":
        if self.minimum > self.maximum:
            raise ValueError("Minimum cannot exceed maximum.")
        return self


type DataConstraint = Annotated[
    IntegerRangeConstraint | StringLengthConstraint, Field(discriminator="kind")
]


def _canonical_values(constraint: DataConstraint) -> dict[CaseKind, DataValue]:
    minimum, maximum = constraint.minimum, constraint.maximum
    positions: tuple[tuple[CaseKind, int], ...] = (
        ("below_min", minimum - 1),
        ("minimum", minimum),
        ("above_min", minimum + 1),
        ("below_max", maximum - 1),
        ("maximum", maximum),
        ("above_max", maximum + 1),
    )
    values: dict[CaseKind, DataValue] = {}
    seen: set[int] = set()
    is_string = isinstance(constraint, StringLengthConstraint)
    for kind, position in positions:
        if kind in ("above_min", "below_max") and not minimum <= position <= maximum:
            continue
        if (is_string and position < 0) or position in seen:
            continue
        seen.add(position)
        values[kind] = "a" * position if is_string else position
    values["wrong_type_null"] = None
    values["wrong_type_bool"] = True
    values["wrong_type_fraction"] = 1.5
    if is_string:
        values["wrong_type_integer"] = 1
    else:
        values["wrong_type_string"] = "1"
    return values


class DataCandidate(_Contract):
    """Canonical candidate; value and expectation derive from the constraint."""

    constraint: DataConstraint
    case_kind: CaseKind

    @model_validator(mode="after")
    def valid_case(self) -> "DataCandidate":
        if self.case_kind not in _canonical_values(self.constraint):
            raise ValueError("Case does not exist for this constraint.")
        return self

    @property
    def candidate_id(self) -> str:
        """Local candidate identifier, not an approved executable scenario ID."""
        return f"{self.constraint.constraint_id}:{self.case_kind}"

    @property
    def value(self) -> DataValue:
        return _canonical_values(self.constraint)[self.case_kind]

    @property
    def technique(self) -> Literal["boundary", "negative_type"]:
        return "negative_type" if self.case_kind.startswith("wrong_type") else "boundary"

    @property
    def expected_acceptance(self) -> Literal["accept", "reject"]:
        value = self.value
        constraint = self.constraint
        if isinstance(constraint, IntegerRangeConstraint):
            accepted = type(value) is int and constraint.minimum <= value <= constraint.maximum
        else:
            accepted = type(value) is str and constraint.minimum <= len(value) <= constraint.maximum
        return "accept" if accepted else "reject"


def generate_data_candidates(
    requirement: RequirementInput, constraint: DataConstraint
) -> tuple[DataCandidate, ...]:
    """Generate data only from explicit, reviewed specification constraints.

    The trusted caller supplies the constraint; source matching alone does not
    prove its semantic correctness, approval, or the application's actual outcome.
    """
    if (
        constraint.requirement_id != requirement.requirement_id
        or constraint.revision != requirement.revision
    ):
        raise AnalysisBindingError("Data constraint requirement identity or revision mismatch.")
    if constraint.excerpt not in requirement.text:
        raise AnalysisBindingError("Data constraint excerpt is not present in the source requirement.")
    return tuple(
        DataCandidate(constraint=constraint, case_kind=kind)
        for kind in _canonical_values(constraint)
    )
