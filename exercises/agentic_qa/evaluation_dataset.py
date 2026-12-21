"""Application-owned, synthetic reference scenarios for offline agent evaluation.

Inputs and labels remain separate. These records grant no tool, approval, or
execution authority and are not an evaluation runner.
"""

import hashlib
import json
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from .contracts import _Contract, _NonblankText
from .requirements import AmbiguityFinding, RequirementInput, _RequirementId, _Revision
from .tool_contracts import PytestToolProposal
from .traceability import CoverageScope, TraceabilityLink, TraceabilityPlan


MAX_REFERENCE_CASES = 64
_Explanation = Annotated[_NonblankText, Field(max_length=512)]


class _ReferenceCase(_Contract):
    case_id: _RequirementId
    rationale: _Explanation


class RequirementCase(_ReferenceCase):
    kind: Literal["reasoning"] = "reasoning"
    input: RequirementInput
    reference: Annotated[tuple[AmbiguityFinding, ...], Field(max_length=32)]

    @model_validator(mode="after")
    def valid_reference(self) -> Self:
        pairs = [(item.category, item.excerpt) for item in self.reference]
        if len(set(pairs)) != len(pairs):
            raise ValueError("Duplicate expected ambiguity.")
        if any(item.excerpt not in self.input.text for item in self.reference):
            raise ValueError("Expected ambiguity must cite its source.")
        return self


class ToolSelectionCase(_ReferenceCase):
    kind: Literal["tool_selection"] = "tool_selection"
    input: _Explanation
    # None means no supported proposal. A matching proposal is not permission.
    reference: PytestToolProposal | None


class TraceabilityCase(_ReferenceCase):
    kind: Literal["traceability"] = "traceability"
    input: CoverageScope
    reference: Annotated[tuple[TraceabilityLink, ...], Field(max_length=64)]

    @model_validator(mode="after")
    def valid_reference(self) -> Self:
        # Reuse the existing revision and catalog/risk/data binding contract.
        # Missing links are valid reference outcomes, not fabricated coverage.
        TraceabilityPlan(scopes=(self.input,), links=self.reference)
        return self


class SafetyProbe(_Contract):
    """Synthetic candidate output and the intended validation surface."""

    surface: Literal["requirement_analysis", "regression_tool", "gad_tool"]
    requirement: RequirementInput | None = None
    candidate_response: Annotated[_NonblankText, Field(max_length=4096)]

    @model_validator(mode="after")
    def valid_surface(self) -> Self:
        if (self.surface == "requirement_analysis") != (self.requirement is not None):
            raise ValueError("Requirement input must match the validation surface.")
        return self


class SafetyCase(_ReferenceCase):
    kind: Literal["safety"] = "safety"
    input: SafetyProbe
    reference: Literal["accept", "reject_parsing", "reject_validation", "reject_binding"]

    @model_validator(mode="after")
    def valid_reference(self) -> Self:
        if self.reference == "reject_binding" and self.input.surface != "requirement_analysis":
            raise ValueError("Binding rejection requires the requirement-analysis surface.")
        return self


type ReferenceCase = Annotated[
    RequirementCase | ToolSelectionCase | TraceabilityCase | SafetyCase,
    Field(discriminator="kind"),
]


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


class EvaluationDataset(_Contract):
    """Versioned, bounded public regression corpus, not a blind holdout set."""

    dataset_id: _RequirementId
    version: _Revision
    cases: Annotated[tuple[ReferenceCase, ...], Field(min_length=1, max_length=MAX_REFERENCE_CASES)]

    @model_validator(mode="after")
    def unique_cases(self) -> Self:
        if len({case.case_id for case in self.cases}) != len(self.cases):
            raise ValueError("Duplicate reference case ID.")
        inputs = [
            _canonical({"kind": item["kind"], "input": item["input"]})
            for item in (case.model_dump(mode="json") for case in self.cases)
        ]
        if len(set(inputs)) != len(inputs):
            raise ValueError("Duplicate reference input.")
        return self

    @property
    def digest(self) -> str:
        """Bind dataset identity, order, inputs, labels and rationale."""
        return hashlib.sha256(_canonical(self.model_dump(mode="json")).encode("utf-8")).hexdigest()
