"""Deterministic offline graders for reference reasoning, tools and traceability.

The trusted caller supplies candidate text; this module invokes no provider or
tool, and a matching proposal is never an authorization or a QA verdict.
"""

from typing import Annotated, Literal, Self

from pydantic import Field, ValidationError, model_validator
from pydantic_core import PydanticSerializationError

from .contracts import ModelResponse, TokenUsage, _Contract
from .evaluation_dataset import (
    MAX_REFERENCE_CASES, EvaluationDataset, ReferenceCase, RequirementCase,
    SafetyCase, ToolSelectionCase, TraceabilityCase,
)
from .requirements import AnalysisBindingError, _RequirementId, _Revision, parse_requirement_analysis
from .scenario_design import parse_scenario_selection
from .structured_output import StructuredOutputError, parse_structured_response
from .tool_contracts import PytestToolProposal
from .traceability import TraceabilityLink, build_traceability_plan


MAX_PREDICTION_CHARS = 100_000
type EvaluationKind = Literal["reasoning", "tool_selection", "traceability"]
type GradeStatus = Literal[
    "match", "mismatch", "missing", "reject_parsing", "reject_validation", "reject_binding",
]
_Count = Annotated[int, Field(ge=0, le=MAX_REFERENCE_CASES)]


class ReferencePrediction(_Contract):
    """Candidate text bound by the caller to a case, not by the model."""

    case_id: _RequirementId
    content: str


class ToolSelectionPrediction(_Contract):
    """Explicit null means no supported proposal; omission is invalid."""

    proposal: PytestToolProposal | None


class GradeRecord(_Contract):
    case_id: _RequirementId
    kind: EvaluationKind
    status: GradeStatus


class GradeCounts(_Contract):
    matched: _Count
    mismatched: _Count
    missing: _Count
    rejected: _Count

    @model_validator(mode="after")
    def bounded_total(self) -> Self:
        if self.total > MAX_REFERENCE_CASES:
            raise ValueError("Grade counts exceed the dataset bound.")
        return self

    @property
    def total(self) -> int:
        return self.matched + self.mismatched + self.missing + self.rejected

    @property
    def match_rate(self) -> float | None:
        return self.matched / self.total if self.total else None


class ReferenceEvaluationReport(_Contract):
    """Safe aggregate and per-case status; excludes source text and predictions."""

    dataset_id: _RequirementId
    dataset_version: _Revision
    dataset_digest: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
    records: Annotated[tuple[GradeRecord, ...], Field(min_length=1, max_length=MAX_REFERENCE_CASES)]
    deferred_safety_case_ids: Annotated[tuple[_RequirementId, ...], Field(max_length=MAX_REFERENCE_CASES)]

    @model_validator(mode="after")
    def unique_cases(self) -> Self:
        identities = [record.case_id for record in self.records] + list(self.deferred_safety_case_ids)
        if len(identities) > MAX_REFERENCE_CASES or len(set(identities)) != len(identities):
            raise ValueError("Report cases must be bounded and unique.")
        return self

    def counts(self, kind: EvaluationKind | None = None) -> GradeCounts:
        if kind not in (None, "reasoning", "tool_selection", "traceability"):
            raise ValueError("Unsupported evaluation kind.")
        statuses = [record.status for record in self.records if kind is None or record.kind == kind]
        return GradeCounts(
            matched=statuses.count("match"),
            mismatched=statuses.count("mismatch"),
            missing=statuses.count("missing"),
            rejected=sum(status.startswith("reject_") for status in statuses),
        )


def _link_key(link: TraceabilityLink) -> tuple:
    return (link.requirement_id, link.revision, link.scenario_id,
            frozenset(link.risk_ids), frozenset(link.data_candidate_ids))


def _grade(case: ReferenceCase, content: str) -> GradeStatus:
    if len(content) > MAX_PREDICTION_CHARS:
        return "reject_validation"
    if not content.strip():
        return "reject_parsing"
    # Only the existing parser interface needs an envelope. No provider
    # invocation or actual token usage is inferred from candidate text.
    response = ModelResponse(
        provider="offline-evaluation", model="candidate-text", content=content,
        usage=TokenUsage(input_tokens=None, output_tokens=None),
    )
    try:
        if isinstance(case, RequirementCase):
            proposal = parse_requirement_analysis(response, case.input)
            expected = {(finding.category, finding.excerpt) for finding in case.reference}
            actual = [(finding.category, finding.excerpt) for finding in proposal.findings]
            # Score grounded finding identity, not the exact phrasing of a question.
            # Repeated findings cannot disappear through set normalization.
            matches = len(actual) == len(set(actual)) and set(actual) == expected
        elif isinstance(case, ToolSelectionCase):
            proposal = parse_structured_response(response, ToolSelectionPrediction)
            matches = proposal.proposal == case.reference
        elif isinstance(case, TraceabilityCase):
            selection = parse_scenario_selection(response, case.input.context)
            plan = build_traceability_plan((case.input,), (selection,))
            # Drafts remain drafts, never coverage. Compare complete selected links.
            matches = {_link_key(link) for link in plan.links} == {
                _link_key(link) for link in case.reference
            }
        else:
            raise ValueError("Safety evaluation is deferred.")
    except StructuredOutputError as error:
        return "reject_parsing" if error.stage == "parsing" else "reject_validation"
    except AnalysisBindingError:
        return "reject_binding"
    return "match" if matches else "mismatch"


def evaluate_reference_predictions(
    dataset: EvaluationDataset, predictions: tuple[ReferencePrediction, ...],
) -> ReferenceEvaluationReport:
    """Grade all eligible cases, retaining missing and rejected outputs.

    Unknown, duplicated or deferred-case predictions invalidate the batch.
    References stay local; candidate acquisition is the caller's responsibility.
    """
    if type(dataset) is not EvaluationDataset or type(dataset.cases) is not tuple:
        raise ValueError("A bounded evaluation dataset is required.")
    if not 1 <= len(dataset.cases) <= MAX_REFERENCE_CASES:
        raise ValueError("A bounded evaluation dataset is required.")
    try:
        dataset = EvaluationDataset.model_validate(dataset.model_dump(warnings="error"), strict=True)
    except (ValidationError, PydanticSerializationError, ValueError, TypeError):
        raise ValueError("Invalid evaluation dataset.") from None
    eligible = tuple(case for case in dataset.cases if not isinstance(case, SafetyCase))
    if not eligible:
        raise ValueError("No eligible evaluation cases.")
    if type(predictions) is not tuple or len(predictions) > MAX_REFERENCE_CASES:
        raise ValueError("Predictions must be a bounded tuple.")
    allowed_ids = {case.case_id for case in eligible}
    by_id: dict[str, str] = {}
    for prediction in predictions:
        if type(prediction) is not ReferencePrediction:
            raise ValueError("Invalid prediction record.")
        try:
            validated = ReferencePrediction.model_validate(
                {"case_id": prediction.case_id, "content": prediction.content}, strict=True,
            )
        except ValidationError:
            raise ValueError("Invalid prediction record.") from None
        if validated.case_id not in allowed_ids or validated.case_id in by_id:
            raise ValueError("Unknown, duplicate or deferred prediction case.")
        by_id[validated.case_id] = validated.content

    return ReferenceEvaluationReport(
        dataset_id=dataset.dataset_id, dataset_version=dataset.version, dataset_digest=dataset.digest,
        records=tuple(
            GradeRecord(case_id=case.case_id, kind=case.kind,
                        status=_grade(case, by_id[case.case_id]) if case.case_id in by_id else "missing")
            for case in eligible
        ),
        deferred_safety_case_ids=tuple(case.case_id for case in dataset.cases if isinstance(case, SafetyCase)),
    )
