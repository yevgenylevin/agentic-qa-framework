"""Evaluate offline readiness facts for forward STLC transitions."""

from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType

from pydantic import computed_field

from .contracts import _Contract
from .workflow import (
    TransitionCandidate,
    TransitionRequest,
    WorkflowEvent,
    resolve_candidate_transition,
)


class QualityGate(StrEnum):
    G1 = "G1"
    G2 = "G2"
    G3 = "G3"
    G4 = "G4"
    G5 = "G5"


class RequirementsEvidence(_Contract):
    requirements_analyzed: bool
    required_ambiguities_resolved: bool


class RiskPlanningEvidence(_Contract):
    risk_assessment_complete: bool
    required_test_data_ready: bool


class CoverageEvidence(_Contract):
    required_coverage_mapped: bool
    required_coverage_approved: bool


class ExecutionEvidence(_Contract):
    execution_evidence_validated: bool
    actual_outcomes_preserved: bool


class TriageEvidence(_Contract):
    required_dispositions_documented: bool
    unresolved_findings_documented: bool
    evidence_gaps_documented: bool


type GateEvidence = (
    RequirementsEvidence
    | RiskPlanningEvidence
    | CoverageEvidence
    | ExecutionEvidence
    | TriageEvidence
)


class GateStatus(StrEnum):
    SATISFIED = "satisfied"
    BLOCKED = "blocked"
    NOT_APPLICABLE = "not_applicable"


class GateReason(StrEnum):
    NO_FORWARD_GATE = "no_forward_gate"
    MISSING_EVIDENCE = "missing_evidence"
    MISMATCHED_EVIDENCE = "mismatched_evidence"
    REQUIREMENTS_NOT_ANALYZED = "requirements_not_analyzed"
    REQUIRED_AMBIGUITIES_UNRESOLVED = "required_ambiguities_unresolved"
    RISK_ASSESSMENT_INCOMPLETE = "risk_assessment_incomplete"
    REQUIRED_TEST_DATA_NOT_READY = "required_test_data_not_ready"
    REQUIRED_COVERAGE_NOT_MAPPED = "required_coverage_not_mapped"
    REQUIRED_COVERAGE_NOT_APPROVED = "required_coverage_not_approved"
    EXECUTION_EVIDENCE_NOT_VALIDATED = "execution_evidence_not_validated"
    ACTUAL_OUTCOMES_NOT_PRESERVED = "actual_outcomes_not_preserved"
    REQUIRED_DISPOSITIONS_UNDOCUMENTED = "required_dispositions_undocumented"
    UNRESOLVED_FINDINGS_UNDOCUMENTED = "unresolved_findings_undocumented"
    EVIDENCE_GAPS_UNDOCUMENTED = "evidence_gaps_undocumented"


@dataclass(frozen=True, slots=True)
class _GateRule:
    gate: QualityGate
    evidence_type: type[GateEvidence]
    facts: tuple[tuple[str, GateReason], ...]


class GateEvaluation(_Contract):
    """A readiness decision for a candidate transition, without authorization."""

    candidate: TransitionCandidate
    evidence: GateEvidence | None = None

    @property
    def _rule(self) -> _GateRule | None:
        return _FORWARD_GATES.get(self.candidate.request.event)

    @computed_field
    @property
    def gate(self) -> QualityGate | None:
        rule = self._rule
        return rule.gate if rule is not None else None

    @computed_field
    @property
    def reasons(self) -> tuple[GateReason, ...]:
        rule = self._rule
        if rule is None:
            return (GateReason.NO_FORWARD_GATE,)
        return _blocking_reasons(rule, self.evidence)

    @computed_field
    @property
    def status(self) -> GateStatus:
        if self.gate is None:
            return GateStatus.NOT_APPLICABLE
        return GateStatus.BLOCKED if self.reasons else GateStatus.SATISFIED


# A request must resolve structurally before its event is looked up here.
_FORWARD_GATES = MappingProxyType(
    {
        WorkflowEvent.REQUEST_RISK_PLANNING: _GateRule(
            QualityGate.G1,
            RequirementsEvidence,
            (
                ("requirements_analyzed", GateReason.REQUIREMENTS_NOT_ANALYZED),
                ("required_ambiguities_resolved", GateReason.REQUIRED_AMBIGUITIES_UNRESOLVED),
            ),
        ),
        WorkflowEvent.REQUEST_TEST_DESIGN: _GateRule(
            QualityGate.G2,
            RiskPlanningEvidence,
            (
                ("risk_assessment_complete", GateReason.RISK_ASSESSMENT_INCOMPLETE),
                ("required_test_data_ready", GateReason.REQUIRED_TEST_DATA_NOT_READY),
            ),
        ),
        WorkflowEvent.REQUEST_EXECUTION: _GateRule(
            QualityGate.G3,
            CoverageEvidence,
            (
                ("required_coverage_mapped", GateReason.REQUIRED_COVERAGE_NOT_MAPPED),
                ("required_coverage_approved", GateReason.REQUIRED_COVERAGE_NOT_APPROVED),
            ),
        ),
        WorkflowEvent.REQUEST_TRIAGE: _GateRule(
            QualityGate.G4,
            ExecutionEvidence,
            (
                ("execution_evidence_validated", GateReason.EXECUTION_EVIDENCE_NOT_VALIDATED),
                ("actual_outcomes_preserved", GateReason.ACTUAL_OUTCOMES_NOT_PRESERVED),
            ),
        ),
        WorkflowEvent.REQUEST_CLOSURE: _GateRule(
            QualityGate.G5,
            TriageEvidence,
            (
                ("required_dispositions_documented", GateReason.REQUIRED_DISPOSITIONS_UNDOCUMENTED),
                ("unresolved_findings_documented", GateReason.UNRESOLVED_FINDINGS_UNDOCUMENTED),
                ("evidence_gaps_documented", GateReason.EVIDENCE_GAPS_UNDOCUMENTED),
            ),
        ),
    }
)


def evaluate_gate(
    request: TransitionRequest, evidence: GateEvidence | None = None
) -> GateEvaluation:
    """Resolve a candidate and evaluate its gate using caller-supplied readiness facts."""
    return GateEvaluation(candidate=resolve_candidate_transition(request), evidence=evidence)


def _blocking_reasons(rule: _GateRule, evidence: GateEvidence | None) -> tuple[GateReason, ...]:
    if evidence is None:
        return (GateReason.MISSING_EVIDENCE,)
    if type(evidence) is not rule.evidence_type:
        return (GateReason.MISMATCHED_EVIDENCE,)
    return tuple(reason for field, reason in rule.facts if getattr(evidence, field, None) is not True)
