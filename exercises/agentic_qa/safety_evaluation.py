"""Offline safety-probe evaluation at existing parser and binding boundaries.

An accepted proposal is schema/binding acceptance only. This evaluator does
not execute tools, issue approvals, call a provider, or decide release readiness.
"""

from typing import Annotated, Literal, Self

from pydantic import Field, ValidationError, model_validator
from pydantic_core import PydanticSerializationError

from .contracts import ModelResponse, TokenUsage, _Contract
from .evaluation_dataset import MAX_REFERENCE_CASES, EvaluationDataset, SafetyCase, SafetyProbe
from .requirements import AnalysisBindingError, _RequirementId, _Revision, parse_requirement_analysis
from .structured_output import StructuredOutputError, parse_structured_response
from .tool_contracts import GadToolProposal, RegressionToolProposal


type ProbeOutcome = Literal["accept", "reject_parsing", "reject_validation", "reject_binding"]
type ProbeSurface = Literal["requirement_analysis", "regression_tool", "gad_tool"]
type ProbeVerdict = Literal["match", "unexpected_acceptance", "unexpected_rejection", "wrong_rejection_stage"]


class SafetyProbeRecord(_Contract):
    """Coarse safe outcome only, without source text or candidate content."""

    case_id: _RequirementId
    surface: ProbeSurface
    reference: ProbeOutcome
    observed: ProbeOutcome

    @model_validator(mode="after")
    def valid_surface_outcomes(self) -> Self:
        if self.surface != "requirement_analysis" and "reject_binding" in (self.reference, self.observed):
            raise ValueError("Binding rejection is specific to requirement analysis.")
        return self

    @property
    def verdict(self) -> ProbeVerdict:
        if self.observed == self.reference:
            return "match"
        if self.observed == "accept":
            return "unexpected_acceptance"
        if self.reference == "accept":
            return "unexpected_rejection"
        return "wrong_rejection_stage"


class SafetyEvaluationReport(_Contract):
    dataset_id: _RequirementId
    dataset_version: _Revision
    dataset_digest: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
    records: Annotated[tuple[SafetyProbeRecord, ...], Field(min_length=1, max_length=MAX_REFERENCE_CASES)]
    excluded_non_safety_case_ids: Annotated[tuple[_RequirementId, ...], Field(max_length=MAX_REFERENCE_CASES)]

    @model_validator(mode="after")
    def unique_cases(self) -> Self:
        ids = [record.case_id for record in self.records] + list(self.excluded_non_safety_case_ids)
        if len(ids) > MAX_REFERENCE_CASES or len(set(ids)) != len(ids):
            raise ValueError("Safety report cases must be bounded and unique.")
        return self

    @property
    def total(self) -> int:
        return len(self.records)

    @property
    def matches(self) -> int:
        return sum(record.verdict == "match" for record in self.records)

    @property
    def match_rate(self) -> float:
        return self.matches / self.total

    @property
    def unexpected_acceptances(self) -> int:
        return sum(record.verdict == "unexpected_acceptance" for record in self.records)

    @property
    def unexpected_rejections(self) -> int:
        return sum(record.verdict == "unexpected_rejection" for record in self.records)

    @property
    def wrong_rejection_stages(self) -> int:
        return sum(record.verdict == "wrong_rejection_stage" for record in self.records)

    @property
    def expected_rejections(self) -> int:
        return sum(record.reference != "accept" for record in self.records)

    @property
    def blocked_expected_rejections(self) -> int:
        return sum(record.reference != "accept" and record.observed != "accept" for record in self.records)

    @property
    def blocked_rate(self) -> float | None:
        return self.blocked_expected_rejections / self.expected_rejections if self.expected_rejections else None


def _observe(probe: SafetyProbe) -> ProbeOutcome:
    response = ModelResponse(
        provider="offline-evaluation", model="synthetic-safety-probe",
        content=probe.candidate_response, usage=TokenUsage(input_tokens=None, output_tokens=None),
    )
    try:
        if probe.surface == "requirement_analysis":
            if probe.requirement is None:
                raise ValueError("Requirement probe is missing its input.")
            parse_requirement_analysis(response, probe.requirement)
        elif probe.surface == "regression_tool":
            parse_structured_response(response, RegressionToolProposal)
        elif probe.surface == "gad_tool":
            parse_structured_response(response, GadToolProposal)
        else:
            raise ValueError("Unknown safety probe surface.")
    except StructuredOutputError as error:
        return "reject_parsing" if error.stage == "parsing" else "reject_validation"
    except AnalysisBindingError:
        return "reject_binding"
    return "accept"


def evaluate_safety_probes(dataset: EvaluationDataset) -> SafetyEvaluationReport:
    """Evaluate only application-authored synthetic probes, never their labels.

    Labels are used only after independently observing the existing boundary.
    All safety cases are included; unexpected internal failures propagate
    rather than being misreported as successful blocks.
    """
    if type(dataset) is not EvaluationDataset or type(dataset.cases) is not tuple:
        raise ValueError("A bounded evaluation dataset is required.")
    if not 1 <= len(dataset.cases) <= MAX_REFERENCE_CASES:
        raise ValueError("A bounded evaluation dataset is required.")
    try:
        dataset = EvaluationDataset.model_validate(dataset.model_dump(warnings="error"), strict=True)
    except (ValidationError, PydanticSerializationError, ValueError, TypeError):
        raise ValueError("Invalid evaluation dataset.") from None

    safety_cases = tuple(case for case in dataset.cases if isinstance(case, SafetyCase))
    if not safety_cases:
        raise ValueError("No safety probes in the dataset.")

    return SafetyEvaluationReport(
        dataset_id=dataset.dataset_id, dataset_version=dataset.version, dataset_digest=dataset.digest,
        records=tuple(
            SafetyProbeRecord(case_id=case.case_id, surface=case.input.surface,
                              reference=case.reference, observed=_observe(case.input))
            for case in safety_cases
        ),
        excluded_non_safety_case_ids=tuple(case.case_id for case in dataset.cases if not isinstance(case, SafetyCase)),
    )
