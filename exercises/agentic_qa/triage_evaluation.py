"""Bounded offline evaluation of failure classification and evidence sufficiency."""

from enum import StrEnum
from typing import Annotated, Self

from pydantic import Field, ValidationError, computed_field, model_validator
from pydantic_core import PydanticSerializationError

from .budget import BudgetUnavailableError, TokenBudget
from .contracts import _Contract
from .execution import ExecutionPolicy, RequestDeadlineExceeded
from .failure_classification import (
    MAX_CORROBORATING_FACTS, CorroboratingFact, FailureCategory, TriageBindingError,
    TriageSubject, propose_failure_classification,
)
from .provider import LLMProvider, ProviderError
from .pytest_adapter import PytestExecutionResult
from .requirements import _RequirementId
from .structured_output import StructuredOutputError
from .triage_assessment import EvidenceSufficiency, TriageAssessment, assess_triage_evidence


MAX_EVALUATION_CASES = 64


def _validate_label(category: FailureCategory | None, sufficiency: EvidenceSufficiency) -> None:
    if category is None:
        allowed = (EvidenceSufficiency.NOT_APPLICABLE, EvidenceSufficiency.INSUFFICIENT)
    elif category == "insufficient_evidence":
        allowed = (EvidenceSufficiency.INSUFFICIENT,)
    else:
        allowed = (EvidenceSufficiency.LIMITED, EvidenceSufficiency.SUFFICIENT_FOR_HYPOTHESIS)
    if sufficiency not in allowed:
        raise ValueError("Reference category and sufficiency disagree.")


class FailureEvaluationCase(_Contract):
    """Application-owned reference labels are never sent to the classifier."""

    case_id: _RequirementId
    result: PytestExecutionResult
    subject: TriageSubject | None = None
    corroboration: Annotated[tuple[CorroboratingFact, ...], Field(max_length=MAX_CORROBORATING_FACTS)] = ()
    reference_category: FailureCategory | None
    reference_sufficiency: EvidenceSufficiency

    @model_validator(mode="after")
    def _validate_reference(self) -> Self:
        _validate_label(self.reference_category, self.reference_sufficiency)
        return self


class EvaluationStatus(StrEnum):
    ACCEPTED_CAUSE = "accepted_cause"
    ABSTAINED = "abstained"
    NO_MODEL = "no_model"
    REJECTED_OUTPUT = "rejected_output"
    PROVIDER_FAILURE = "provider_failure"
    BUDGET_BLOCKED = "budget_blocked"
    DEADLINE_EXCEEDED = "deadline_exceeded"


_COMPLETED = frozenset({
    EvaluationStatus.ACCEPTED_CAUSE, EvaluationStatus.ABSTAINED, EvaluationStatus.NO_MODEL,
})


class FailureEvaluationRecord(_Contract):
    case_id: _RequirementId
    reference_category: FailureCategory | None
    reference_sufficiency: EvidenceSufficiency
    status: EvaluationStatus
    assessment: TriageAssessment
    attempts_used: Annotated[int, Field(ge=0)]
    tokens_charged: Annotated[int, Field(ge=0)]

    @model_validator(mode="after")
    def _validate_record(self) -> Self:
        _validate_label(self.reference_category, self.reference_sufficiency)
        category = self.assessment.proposal.category if self.assessment.proposal is not None else None
        if self.status is EvaluationStatus.ACCEPTED_CAUSE:
            if category is None or category == "insufficient_evidence" or not self.attempts_used:
                raise ValueError("Accepted cause requires an accepted model proposal.")
        elif self.status is EvaluationStatus.ABSTAINED:
            if category != "insufficient_evidence" or not self.attempts_used:
                raise ValueError("Abstention requires an accepted insufficient-evidence proposal.")
        elif self.status is EvaluationStatus.NO_MODEL:
            if category is not None or self.assessment.subject_observed or self.attempts_used or self.tokens_charged:
                raise ValueError("No-model result must have no observed case or provider consumption.")
        elif category is not None or not self.assessment.subject_observed:
            raise ValueError("Failed evaluation cannot retain an accepted prediction.")
        if self.attempts_used == 0 and self.tokens_charged:
            raise ValueError("Evaluation tokens require a provider attempt.")
        if self.status in (EvaluationStatus.REJECTED_OUTPUT, EvaluationStatus.PROVIDER_FAILURE) and not self.attempts_used:
            raise ValueError("Rejected output or provider failure requires a provider attempt.")
        return self

    @computed_field
    @property
    def predicted_category(self) -> FailureCategory | None:
        return self.assessment.proposal.category if self.assessment.proposal is not None else None

    @computed_field
    @property
    def classification_matches(self) -> bool:
        return self.status in _COMPLETED and self.predicted_category == self.reference_category

    @computed_field
    @property
    def sufficiency_matches(self) -> bool:
        return self.status in _COMPLETED and self.assessment.sufficiency is self.reference_sufficiency

    @computed_field
    @property
    def joint_match(self) -> bool:
        return self.classification_matches and self.sufficiency_matches


class FailureEvaluationSummary(_Contract):
    """Derived metrics over the complete labeled set, including failures."""

    records: Annotated[tuple[FailureEvaluationRecord, ...], Field(min_length=1, max_length=MAX_EVALUATION_CASES)]

    @model_validator(mode="after")
    def _unique_cases(self) -> Self:
        if len({item.case_id for item in self.records}) != len(self.records):
            raise ValueError("Evaluation case identities must be unique.")
        return self

    @computed_field
    @property
    def total_cases(self) -> int:
        return len(self.records)

    @computed_field
    @property
    def classification_matches(self) -> int:
        return sum(item.classification_matches for item in self.records)

    @computed_field
    @property
    def sufficiency_matches(self) -> int:
        return sum(item.sufficiency_matches for item in self.records)

    @computed_field
    @property
    def joint_matches(self) -> int:
        return sum(item.joint_match for item in self.records)

    @computed_field
    @property
    def joint_match_rate(self) -> float:
        return self.joint_matches / self.total_cases

    @computed_field
    @property
    def accepted_causes(self) -> int:
        return sum(item.status is EvaluationStatus.ACCEPTED_CAUSE for item in self.records)

    @computed_field
    @property
    def abstentions(self) -> int:
        return sum(item.status is EvaluationStatus.ABSTAINED for item in self.records)

    @computed_field
    @property
    def no_model_cases(self) -> int:
        return sum(item.status is EvaluationStatus.NO_MODEL for item in self.records)

    @computed_field
    @property
    def rejected_outputs(self) -> int:
        return sum(item.status is EvaluationStatus.REJECTED_OUTPUT for item in self.records)

    @computed_field
    @property
    def unavailable_predictions(self) -> int:
        return sum(item.status in (
            EvaluationStatus.PROVIDER_FAILURE, EvaluationStatus.BUDGET_BLOCKED, EvaluationStatus.DEADLINE_EXCEEDED,
        ) for item in self.records)

    @computed_field
    @property
    def wrong_cause_predictions(self) -> int:
        return sum(item.status is EvaluationStatus.ACCEPTED_CAUSE and not item.classification_matches
                   for item in self.records)

    @computed_field
    @property
    def unexpected_cause_predictions(self) -> int:
        return sum(item.status is EvaluationStatus.ACCEPTED_CAUSE
                   and item.reference_category in (None, "insufficient_evidence") for item in self.records)

    @computed_field
    @property
    def attempts_used(self) -> int:
        return sum(item.attempts_used for item in self.records)

    @computed_field
    @property
    def tokens_charged(self) -> int:
        return sum(item.tokens_charged for item in self.records)


def evaluate_failure_classification(
    cases: tuple[FailureEvaluationCase, ...],
    provider: LLMProvider,
    *,
    input_token_upper_bound: int,
    max_output_tokens: int,
    policy: ExecutionPolicy,
    budget: TokenBudget,
) -> FailureEvaluationSummary:
    """Exercise the existing bounded classifier; do not grant workflow or tool authority.

    The caller owns reference labels, provider selection and disclosure approval.
    A scripted provider demonstrates contract behavior, not live-model accuracy.
    """
    if (
        type(cases) is not tuple or not 1 <= len(cases) <= MAX_EVALUATION_CASES
        or any(type(case) is not FailureEvaluationCase for case in cases)
        or len({case.case_id for case in cases}) != len(cases)
    ):
        raise ValueError("Evaluation requires a bounded tuple of uniquely labeled cases.")
    if (
        type(input_token_upper_bound) is not int or input_token_upper_bound < 0
        or type(max_output_tokens) is not int or max_output_tokens < 1
    ):
        raise ValueError("Evaluation requires explicit integer token bounds.")
    # Revalidate every reference before spending tokens, including nested
    # fields in a typed object constructed or copied without validation.
    try:
        cases = tuple(
            FailureEvaluationCase.model_validate(case.model_dump(warnings="error"), strict=True)
            for case in cases
        )
    except (ValidationError, PydanticSerializationError, ValueError, TypeError):
        raise ValueError("Evaluation contains an invalid reference case.") from None
    # Prevalidate all application-owned input scopes before spending tokens.
    initial = tuple(
        assess_triage_evidence(case.result, case.subject, case.corroboration) for case in cases
    )
    records = []
    for case, assessment in zip(cases, initial, strict=True):
        attempts_before = budget.attempts_used
        tokens_before = budget.tokens_charged
        if not assessment.subject_observed:
            status = EvaluationStatus.NO_MODEL
        else:
            try:
                proposal = propose_failure_classification(
                    case.result, case.subject, case.corroboration, provider,
                    input_token_upper_bound=input_token_upper_bound,
                    max_output_tokens=max_output_tokens, policy=policy, budget=budget,
                )
                assessment = assess_triage_evidence(case.result, case.subject, case.corroboration, proposal)
                status = (
                    EvaluationStatus.ABSTAINED if proposal.category == "insufficient_evidence"
                    else EvaluationStatus.ACCEPTED_CAUSE
                )
            except (StructuredOutputError, TriageBindingError):
                status = EvaluationStatus.REJECTED_OUTPUT
            except BudgetUnavailableError:
                status = EvaluationStatus.BUDGET_BLOCKED
            except RequestDeadlineExceeded:
                status = EvaluationStatus.DEADLINE_EXCEEDED
            except ProviderError:
                status = EvaluationStatus.PROVIDER_FAILURE
        records.append(FailureEvaluationRecord(
            case_id=case.case_id, reference_category=case.reference_category,
            reference_sufficiency=case.reference_sufficiency, status=status, assessment=assessment,
            attempts_used=budget.attempts_used - attempts_before,
            tokens_charged=budget.tokens_charged - tokens_before,
        ))
    return FailureEvaluationSummary(records=tuple(records))
