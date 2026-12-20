"""Application-owned requirements traceability and revision-bound coverage review."""

import hashlib
import json
from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, Protocol
from uuid import UUID

from pydantic import BeforeValidator, Field, UUID4, ValidationError, model_validator
from pydantic_core import PydanticSerializationError

from .contracts import _Contract
from .controller import ScopedReadiness
from .quality_gates import CoverageEvidence
from .requirements import AnalysisBindingError, _RequirementId, _Revision, _freeze_array
from .scenario_design import (
    CatalogScenario, ScenarioDesignContext, ScenarioSelectionProposal,
    _DataRefs, _RiskRefs, validate_scenario_selection,
)

_WorkflowRevision = Annotated[int, Field(ge=0)]
_Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class CoverageScope(_Contract):
    """Required coverage is chosen by the trusted application, not the agent."""

    context: ScenarioDesignContext
    required_scenario_ids: _RiskRefs
    required_risk_ids: _RiskRefs
    required_data_candidate_ids: _DataRefs

    @model_validator(mode="after")
    def valid_scope(self) -> "CoverageScope":
        pairs = (
            (self.required_scenario_ids, {s.scenario_id for s in self.context.available_scenarios}),
            (self.required_risk_ids, {r.risk_id for r in self.context.risks.risks}),
            (self.required_data_candidate_ids, {c.candidate_id for c in self.context.data_candidates}),
        )
        for required, known in pairs:
            if len(set(required)) != len(required) or not set(required) <= known:
                raise ValueError("Required coverage references are duplicate or unknown.")
        return self


class TraceabilityLink(_Contract):
    """Safe links use catalog scenario IDs, never native test locators."""

    requirement_id: _RequirementId
    revision: _Revision
    scenario_id: _RequirementId
    risk_ids: _RiskRefs
    data_candidate_ids: _DataRefs

    @model_validator(mode="after")
    def unique_references(self) -> "TraceabilityLink":
        if (
            len(set(self.risk_ids)) != len(self.risk_ids)
            or len(set(self.data_candidate_ids)) != len(self.data_candidate_ids)
        ):
            raise ValueError("Duplicate traceability reference.")
        return self


class CoverageGap(_Contract):
    requirement_id: _RequirementId
    revision: _Revision
    missing_scenario_mapping: bool
    missing_scenario_ids: tuple[str, ...]
    missing_risk_ids: tuple[str, ...]
    missing_data_candidate_ids: tuple[str, ...]


class TraceabilityPlan(_Contract):
    """Immutable internal plan; its digest binds the exact review subject."""

    scopes: Annotated[
        tuple[CoverageScope, ...], BeforeValidator(_freeze_array), Field(min_length=1, max_length=32)
    ]
    links: Annotated[
        tuple[TraceabilityLink, ...], BeforeValidator(_freeze_array), Field(max_length=1024)
    ]

    @model_validator(mode="after")
    def valid_links(self) -> "TraceabilityPlan":
        scopes = {s.context.requirement.requirement_id: s for s in self.scopes}
        if len(scopes) != len(self.scopes):
            raise ValueError("A plan must contain one current revision per requirement.")
        catalog: dict[str, CatalogScenario] = {}
        for scope in self.scopes:
            for scenario in scope.context.catalog:
                prior = catalog.setdefault(scenario.scenario_id, scenario)
                if prior != scenario:
                    raise ValueError("Conflicting catalog scenario identity.")
        seen: set[tuple[str, str]] = set()
        for link in self.links:
            scope = scopes.get(link.requirement_id)
            if scope is None or link.revision != scope.context.requirement.revision:
                raise ValueError("Unknown or stale traceability requirement.")
            ctx = scope.context
            key = (link.requirement_id, link.scenario_id)
            if key in seen:
                raise ValueError("Duplicate requirement-to-scenario mapping.")
            seen.add(key)
            if (
                link.scenario_id not in {s.scenario_id for s in ctx.available_scenarios}
                or not set(link.risk_ids) <= {r.risk_id for r in ctx.risks.risks}
                or not set(link.data_candidate_ids) <= {c.candidate_id for c in ctx.data_candidates}
            ):
                raise ValueError("Traceability link references unknown or unscoped metadata.")
        return self

    @property
    def digest(self) -> str:
        encoded = json.dumps(
            self.model_dump(mode="json"), sort_keys=True, separators=(",", ":"), ensure_ascii=True
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    @property
    def gaps(self) -> tuple[CoverageGap, ...]:
        gaps = []
        for scope in self.scopes:
            req = scope.context.requirement
            links = [link for link in self.links if link.requirement_id == req.requirement_id]
            missing_scenarios = set(scope.required_scenario_ids) - {link.scenario_id for link in links}
            missing_risks = set(scope.required_risk_ids) - {r for link in links for r in link.risk_ids}
            missing_data = set(scope.required_data_candidate_ids) - {
                d for link in links for d in link.data_candidate_ids
            }
            if not links or missing_scenarios or missing_risks or missing_data:
                gaps.append(CoverageGap(
                    requirement_id=req.requirement_id, revision=req.revision,
                    missing_scenario_mapping=not links,
                    missing_scenario_ids=tuple(sorted(missing_scenarios)),
                    missing_risk_ids=tuple(sorted(missing_risks)),
                    missing_data_candidate_ids=tuple(sorted(missing_data)),
                ))
        return tuple(gaps)

    def safe_projection(self) -> dict:
        """Expose identifiers and coverage gaps, without source text or raw test data."""
        return {
            "plan_digest": self.digest,
            "links": [link.model_dump(mode="json") for link in self.links],
            "gaps": [gap.model_dump(mode="json") for gap in self.gaps],
        }


def build_traceability_plan(
    scopes: tuple[CoverageScope, ...], proposals: tuple[ScenarioSelectionProposal, ...]
) -> TraceabilityPlan:
    """Revalidate selections; new drafts never become approved catalog scenarios."""
    by_requirement = {scope.context.requirement.requirement_id: scope for scope in scopes}
    links: list[TraceabilityLink] = []
    seen: set[str] = set()
    for proposal in proposals:
        scope = by_requirement.get(proposal.requirement_id)
        if scope is None or proposal.requirement_id in seen:
            raise AnalysisBindingError("Unknown or repeated proposal requirement.")
        seen.add(proposal.requirement_id)
        validate_scenario_selection(proposal, scope.context)
        links.extend(
            TraceabilityLink(
                requirement_id=proposal.requirement_id, revision=proposal.revision,
                scenario_id=selection.scenario_id, risk_ids=selection.risk_ids,
                data_candidate_ids=selection.data_candidate_ids,
            )
            for selection in proposal.selected
        )
    return TraceabilityPlan(scopes=scopes, links=tuple(links))


class CoverageReviewBinding(_Contract):
    workflow_id: UUID4
    source_revision: _WorkflowRevision
    plan_digest: _Digest


class TrustedCoverageReview(_Contract):
    """A decision returned only by the application-owned review source."""

    review_id: UUID4
    binding: CoverageReviewBinding
    approved: bool


class CoverageReviewSource(Protocol):
    def lookup(self, review_id: UUID) -> TrustedCoverageReview | None:
        ...


class ReviewStatus(StrEnum):
    NOT_REQUESTED = "not_requested"
    NOT_FOUND = "not_found"
    INVALID = "invalid"
    MISMATCH = "mismatch"
    DENIED = "denied"
    LOOKUP_FAILED = "lookup_failed"
    APPROVED = "approved"


@dataclass(frozen=True, slots=True)
class CoverageAssessment:
    binding: CoverageReviewBinding
    gaps: tuple[CoverageGap, ...]
    review_status: ReviewStatus

    @property
    def readiness(self) -> ScopedReadiness:
        return ScopedReadiness(
            workflow_id=self.binding.workflow_id,
            source_revision=self.binding.source_revision,
            evidence=CoverageEvidence(
                required_coverage_mapped=not self.gaps,
                required_coverage_approved=self.review_status is ReviewStatus.APPROVED,
            ),
        )


def _review_status(
    source: CoverageReviewSource, review_id: UUID | None, binding: CoverageReviewBinding
) -> ReviewStatus:
    if review_id is None:
        return ReviewStatus.NOT_REQUESTED
    if type(review_id) is not UUID or review_id.version != 4:
        return ReviewStatus.INVALID
    try:
        review = source.lookup(review_id)
    except Exception:
        return ReviewStatus.LOOKUP_FAILED
    if review is None:
        return ReviewStatus.NOT_FOUND
    if type(review) is not TrustedCoverageReview:
        return ReviewStatus.INVALID
    try:
        verified = TrustedCoverageReview.model_validate(review.model_dump(warnings="error"))
    except (ValidationError, PydanticSerializationError):
        return ReviewStatus.INVALID
    if verified.review_id != review_id or verified.binding != binding:
        return ReviewStatus.MISMATCH
    return ReviewStatus.APPROVED if verified.approved else ReviewStatus.DENIED


def assess_coverage(
    plan: TraceabilityPlan, *, workflow_id: UUID, source_revision: int,
    reviews: CoverageReviewSource, review_id: UUID | None = None,
) -> CoverageAssessment:
    """Derive G3 facts for the trusted caller; execution approval remains separate."""
    binding = CoverageReviewBinding(
        workflow_id=workflow_id, source_revision=source_revision, plan_digest=plan.digest,
    )
    return CoverageAssessment(binding, plan.gaps, _review_status(reviews, review_id, binding))
