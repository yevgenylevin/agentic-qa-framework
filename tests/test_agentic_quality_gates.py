"""Exercise gate criteria using local readiness facts."""

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.quality_gates import (
    CoverageEvidence,
    ExecutionEvidence,
    GateEvaluation,
    GateReason,
    GateStatus,
    QualityGate,
    RequirementsEvidence,
    RiskPlanningEvidence,
    TriageEvidence,
    evaluate_gate,
)
from exercises.agentic_qa.workflow import (
    InvalidTransitionError,
    TransitionErrorKind,
    TransitionRequest,
    WorkflowEvent,
    WorkflowPhase,
    WorkflowState,
    WorkflowStatus,
    resolve_candidate_transition,
)


def _request(
    phase: WorkflowPhase, event: WorkflowEvent, status: WorkflowStatus = WorkflowStatus.ACTIVE
) -> TransitionRequest:
    return TransitionRequest(state=WorkflowState(phase=phase, status=status), event=event)


READY = {
    QualityGate.G1: (
        _request(WorkflowPhase.REQUIREMENTS, WorkflowEvent.REQUEST_RISK_PLANNING),
        WorkflowPhase.RISK_PLANNING,
        RequirementsEvidence(requirements_analyzed=True, required_ambiguities_resolved=True),
    ),
    QualityGate.G2: (
        _request(WorkflowPhase.RISK_PLANNING, WorkflowEvent.REQUEST_TEST_DESIGN),
        WorkflowPhase.TEST_DESIGN,
        RiskPlanningEvidence(risk_assessment_complete=True, required_test_data_ready=True),
    ),
    QualityGate.G3: (
        _request(WorkflowPhase.TEST_DESIGN, WorkflowEvent.REQUEST_EXECUTION),
        WorkflowPhase.EXECUTION,
        CoverageEvidence(required_coverage_mapped=True, required_coverage_approved=True),
    ),
    QualityGate.G4: (
        _request(WorkflowPhase.EXECUTION, WorkflowEvent.REQUEST_TRIAGE),
        WorkflowPhase.TRIAGE,
        ExecutionEvidence(execution_evidence_validated=True, actual_outcomes_preserved=True),
    ),
    QualityGate.G5: (
        _request(WorkflowPhase.TRIAGE, WorkflowEvent.REQUEST_CLOSURE),
        WorkflowPhase.CLOSURE,
        TriageEvidence(
            required_dispositions_documented=True,
            unresolved_findings_documented=True,
            evidence_gaps_documented=True,
        ),
    ),
}


@pytest.mark.parametrize("gate", list(QualityGate))
def test_each_forward_gate_is_satisfied_with_matching_ready_evidence(gate):
    request, target, evidence = READY[gate]

    result = evaluate_gate(request, evidence)

    assert result.gate is gate
    assert result.status is GateStatus.SATISFIED
    assert result.reasons == ()
    assert result.candidate.request == request
    assert result.candidate.target == WorkflowState(phase=target)


@pytest.mark.parametrize(
    ("gate", "field", "reason"),
    [
        (QualityGate.G1, "requirements_analyzed", GateReason.REQUIREMENTS_NOT_ANALYZED),
        (
            QualityGate.G1,
            "required_ambiguities_resolved",
            GateReason.REQUIRED_AMBIGUITIES_UNRESOLVED,
        ),
        (QualityGate.G2, "risk_assessment_complete", GateReason.RISK_ASSESSMENT_INCOMPLETE),
        (QualityGate.G2, "required_test_data_ready", GateReason.REQUIRED_TEST_DATA_NOT_READY),
        (QualityGate.G3, "required_coverage_mapped", GateReason.REQUIRED_COVERAGE_NOT_MAPPED),
        (QualityGate.G3, "required_coverage_approved", GateReason.REQUIRED_COVERAGE_NOT_APPROVED),
        (
            QualityGate.G4,
            "execution_evidence_validated",
            GateReason.EXECUTION_EVIDENCE_NOT_VALIDATED,
        ),
        (QualityGate.G4, "actual_outcomes_preserved", GateReason.ACTUAL_OUTCOMES_NOT_PRESERVED),
        (
            QualityGate.G5,
            "required_dispositions_documented",
            GateReason.REQUIRED_DISPOSITIONS_UNDOCUMENTED,
        ),
        (
            QualityGate.G5,
            "unresolved_findings_documented",
            GateReason.UNRESOLVED_FINDINGS_UNDOCUMENTED,
        ),
        (QualityGate.G5, "evidence_gaps_documented", GateReason.EVIDENCE_GAPS_UNDOCUMENTED),
    ],
)
def test_each_false_readiness_fact_blocks_its_gate_independently(gate, field, reason):
    request, _, ready_evidence = READY[gate]
    evidence = type(ready_evidence).model_validate({**ready_evidence.model_dump(), field: False})

    result = evaluate_gate(request, evidence)

    assert result.gate is gate
    assert result.status is GateStatus.BLOCKED
    assert result.reasons == (reason,)


def test_all_unmet_criteria_are_reported_in_deterministic_order():
    request, _, _ = READY[QualityGate.G5]
    evidence = TriageEvidence(
        required_dispositions_documented=True,
        unresolved_findings_documented=False,
        evidence_gaps_documented=False,
    )

    assert evaluate_gate(request, evidence).reasons == (
        GateReason.UNRESOLVED_FINDINGS_UNDOCUMENTED,
        GateReason.EVIDENCE_GAPS_UNDOCUMENTED,
    )


@pytest.mark.parametrize("gate", list(QualityGate))
def test_missing_evidence_blocks_the_forward_gate(gate):
    request, _, _ = READY[gate]

    result = evaluate_gate(request)

    assert result.gate is gate
    assert result.status is GateStatus.BLOCKED
    assert result.reasons == (GateReason.MISSING_EVIDENCE,)


@pytest.mark.parametrize(
    ("gate", "other_gate"),
    [
        (QualityGate.G1, QualityGate.G2),
        (QualityGate.G2, QualityGate.G3),
        (QualityGate.G3, QualityGate.G4),
        (QualityGate.G4, QualityGate.G5),
        (QualityGate.G5, QualityGate.G1),
    ],
)
def test_evidence_for_another_gate_does_not_satisfy_the_forward_gate(gate, other_gate):
    request, _, _ = READY[gate]
    _, _, mismatched = READY[other_gate]

    result = evaluate_gate(request, mismatched)

    assert result.gate is gate
    assert result.status is GateStatus.BLOCKED
    assert result.reasons == (GateReason.MISMATCHED_EVIDENCE,)


@pytest.mark.parametrize(
    ("phase", "event", "target", "status"),
    [
        (
            WorkflowPhase.RISK_PLANNING,
            WorkflowEvent.SPECIFICATION_GAP_FOUND,
            WorkflowPhase.REQUIREMENTS,
            WorkflowStatus.ACTIVE,
        ),
        (
            WorkflowPhase.TEST_DESIGN,
            WorkflowEvent.SPECIFICATION_GAP_FOUND,
            WorkflowPhase.REQUIREMENTS,
            WorkflowStatus.ACTIVE,
        ),
        (
            WorkflowPhase.TEST_DESIGN,
            WorkflowEvent.RISK_GAP_FOUND,
            WorkflowPhase.RISK_PLANNING,
            WorkflowStatus.ACTIVE,
        ),
        (
            WorkflowPhase.TRIAGE,
            WorkflowEvent.SPECIFICATION_GAP_FOUND,
            WorkflowPhase.REQUIREMENTS,
            WorkflowStatus.ACTIVE,
        ),
        (
            WorkflowPhase.TRIAGE,
            WorkflowEvent.RISK_GAP_FOUND,
            WorkflowPhase.RISK_PLANNING,
            WorkflowStatus.ACTIVE,
        ),
        (
            WorkflowPhase.TRIAGE,
            WorkflowEvent.TEST_DESIGN_ISSUE_FOUND,
            WorkflowPhase.TEST_DESIGN,
            WorkflowStatus.ACTIVE,
        ),
        (
            WorkflowPhase.TRIAGE,
            WorkflowEvent.REQUEST_REEXECUTION,
            WorkflowPhase.EXECUTION,
            WorkflowStatus.ACTIVE,
        ),
        (
            WorkflowPhase.CLOSURE,
            WorkflowEvent.FINALIZE_CLOSURE,
            WorkflowPhase.CLOSURE,
            WorkflowStatus.FINALIZED,
        ),
    ],
)
def test_feedback_and_finalization_have_no_forward_gate(phase, event, target, status):
    request = _request(phase, event)
    _, _, ready_coverage = READY[QualityGate.G3]

    for evidence in (None, ready_coverage):
        result = evaluate_gate(request, evidence)

        assert result.status is GateStatus.NOT_APPLICABLE
        assert result.gate is None
        assert result.reasons == (GateReason.NO_FORWARD_GATE,)
        assert result.candidate.target == WorkflowState(phase=target, status=status)


@pytest.mark.parametrize(
    ("request_state", "reason"),
    [
        (
            _request(WorkflowPhase.REQUIREMENTS, WorkflowEvent.REQUEST_EXECUTION),
            TransitionErrorKind.EVENT_NOT_ALLOWED,
        ),
        (
            _request(WorkflowPhase.REQUIREMENTS, WorkflowEvent.RISK_GAP_FOUND),
            TransitionErrorKind.EVENT_NOT_ALLOWED,
        ),
        (
            _request(
                WorkflowPhase.CLOSURE,
                WorkflowEvent.FINALIZE_CLOSURE,
                WorkflowStatus.FINALIZED,
            ),
            TransitionErrorKind.WORKFLOW_FINALIZED,
        ),
    ],
)
def test_illegal_transitions_use_the_canonical_resolver_errors(request_state, reason):
    _, _, ready_coverage = READY[QualityGate.G3]

    with pytest.raises(InvalidTransitionError) as error:
        evaluate_gate(request_state, ready_coverage)

    assert error.value.kind is reason
    assert str(error.value) == f"Workflow transition rejected ({reason.value})."


@pytest.mark.parametrize(
    ("gate", "field", "value", "error_type"),
    [
        (QualityGate.G1, "requirements_analyzed", "true", "bool_type"),
        (QualityGate.G2, "risk_assessment_complete", 1, "bool_type"),
        (QualityGate.G3, "required_coverage_approved", None, "bool_type"),
        (QualityGate.G4, "tests_passed", True, "extra_forbidden"),
        (QualityGate.G5, "evidence_gaps_documented", [], "bool_type"),
    ],
)
def test_evidence_contracts_reject_malformed_or_extra_fields(gate, field, value, error_type):
    _, _, ready_evidence = READY[gate]
    data = {**ready_evidence.model_dump(), field: value}

    with pytest.raises(ValidationError) as error:
        type(ready_evidence).model_validate(data)

    assert [(item["loc"], item["type"]) for item in error.value.errors()] == [
        ((field,), error_type)
    ]


@pytest.mark.parametrize("gate", list(QualityGate))
def test_evidence_contracts_require_all_readiness_facts(gate):
    _, _, ready_evidence = READY[gate]

    with pytest.raises(ValidationError) as error:
        type(ready_evidence).model_validate({})

    assert {item["loc"] for item in error.value.errors()} == {
        (field,) for field in ready_evidence.model_dump()
    }
    assert {item["type"] for item in error.value.errors()} == {"missing"}


@pytest.mark.parametrize(
    "claimed_decision",
    [
        pytest.param({"gate": QualityGate.G2}, id="another-gate"),
        pytest.param(
            {
                "gate": None,
                "status": GateStatus.NOT_APPLICABLE,
                "reasons": (GateReason.NO_FORWARD_GATE,),
            },
            id="not-applicable",
        ),
    ],
)
def test_direct_construction_rejects_a_conflicting_gate_decision(claimed_decision):
    request, _, evidence = READY[QualityGate.G1]
    candidate = resolve_candidate_transition(request)

    with pytest.raises(ValidationError) as error:
        GateEvaluation.model_validate(
            {"candidate": candidate, "evidence": evidence, **claimed_decision}
        )

    assert {(item["loc"], item["type"]) for item in error.value.errors()} == {
        ((field,), "extra_forbidden") for field in claimed_decision
    }


@pytest.mark.parametrize(
    ("evidence", "reason"),
    [
        pytest.param(None, GateReason.MISSING_EVIDENCE, id="missing"),
        pytest.param(
            RequirementsEvidence(requirements_analyzed=True, required_ambiguities_resolved=False),
            GateReason.REQUIRED_AMBIGUITIES_UNRESOLVED,
            id="insufficient",
        ),
    ],
)
def test_direct_construction_cannot_force_satisfaction_without_ready_evidence(evidence, reason):
    request, _, _ = READY[QualityGate.G1]
    candidate = resolve_candidate_transition(request)
    inputs: dict[str, object] = {"candidate": candidate}
    if evidence is not None:
        inputs["evidence"] = evidence

    with pytest.raises(ValidationError) as error:
        GateEvaluation.model_validate({**inputs, "status": GateStatus.SATISFIED, "reasons": ()})

    assert {(item["loc"], item["type"]) for item in error.value.errors()} == {
        (("status",), "extra_forbidden"),
        (("reasons",), "extra_forbidden"),
    }
    result = GateEvaluation.model_validate(inputs)
    assert result.gate is QualityGate.G1
    assert result.status is GateStatus.BLOCKED
    assert result.reasons == (reason,)


def test_valid_direct_construction_derives_the_same_decision_as_the_evaluator():
    request, _, evidence = READY[QualityGate.G1]

    result = GateEvaluation(candidate=resolve_candidate_transition(request), evidence=evidence)

    assert result == evaluate_gate(request, evidence)
    assert result.gate is QualityGate.G1
    assert result.status is GateStatus.SATISFIED
    assert result.reasons == ()


def test_evaluation_does_not_mutate_inputs_and_contracts_remain_frozen():
    request, _, evidence = READY[QualityGate.G3]
    state_before = request.state.model_dump()
    evidence_before = evidence.model_dump()

    result = evaluate_gate(request, evidence)

    assert request.state.model_dump() == state_before
    assert evidence.model_dump() == evidence_before
    assert "authorized" not in result.model_dump()
    with pytest.raises(ValidationError, match="frozen_instance"):
        evidence.required_coverage_approved = False
    with pytest.raises(ValidationError, match="frozen_instance"):
        result.reasons = (GateReason.MISSING_EVIDENCE,)
