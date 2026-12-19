# State-Driven Agentic STLC Methodology

Lesson: 9.1.3.
Date: 2026-12-19.
Baseline: a027f6bdfbd0ffc173dcde1c88e9ffd691957c75.

## Scope

This methodology incorporates independently implemented
concepts from the user-supplied TESPECT reference diagram.

The state-driven workflow controls the QA life cycle.
The existing QA framework remains responsible for actual
test execution and authoritative execution outcomes.

## Workflow phases and gates

| State | Responsibility | Forward progression gate |
| --- | --- | --- |
| REQUIREMENTS | Requirement analysis and clarification | G1: Required ambiguities resolved |
| RISK_PLANNING | Risk assessment, priorities and test data | G2: Risks and data ready |
| TEST_DESIGN | Scenario design and requirements mapping | G3: Required coverage mapped |
| EXECUTION | Controlled execution of approved tests | G4: Execution evidence validated |
| TRIAGE | Evidence-based failure investigation | G5: Dispositions documented |
| CLOSURE | Traceable QA closure report | Terminal after finalization |

Gate evaluation must be deterministic and based on
validated evidence and applicable approvals.

An LLM may propose an action or provide an assessment.
It cannot directly authorize a state transition.

## Feedback loops

- Risk planning may identify a specification ambiguity
  requiring a return to requirements analysis.
- Test design may expose missing requirements or risks.
- Failure triage may identify specification, planning,
  test design or execution issues.
- Recoverable environment problems may require bounded
  and authorized re-execution.
- Product defects must be represented in closure evidence.
- Insufficient evidence requires explicit disposition,
  additional investigation or human review.

Feedback transitions must satisfy their own authorization,
revision and budget conditions.

Returning to an earlier phase invalidates affected
downstream approvals and derived artifacts.

Historical execution evidence must remain attributable
to the original requirement and scenario revisions.

Previous execution evidence must not automatically
establish coverage of a revised specification.

## Independent outcome dimensions

Workflow status, test outcome and QA recommendation
are independent.

Workflow status describes orchestration progress.

Test outcomes are determined by the existing QA framework.

QA recommendations include:

- GO.
- CONDITIONAL GO.
- NO GO.

Workflow completion does not establish test success.

A recommendation does not authorize deployment or override
functional failures, security findings or policy restrictions.

Missing, invalid or incomplete evidence must not be
interpreted as successful execution.

## Coverage dimensions

Distinguish:

- Requirement coverage.
- Test design coverage.
- Execution coverage.
- Test outcomes.

Complete scenario mapping does not establish successful
execution or adequate test results.

All required scenarios may be mapped and executed while
one or more tests fail.

## Failure triage

The workflow must distinguish:

- Specification gap.
- Test defect.
- Environment or infrastructure issue.
- Suspected or confirmed product defect.
- Insufficient evidence.

Diagnostic categories are observations rather than
automatically proven root causes.

Closure must retain unresolved findings and evidence gaps.

## Conceptual verification

A temporary Python experiment implemented a simplified
transition table and simulated Boolean gates.

Eight scenarios passed:

1. Valid requirements progression.
2. Unresolved ambiguity blocks progression.
3. Risk planning returns to requirements.
4. Unapproved coverage blocks execution.
5. Triage returns to requirements.
6. Illegal direct transition to closure rejected.
7. Valid closure transition accepted.
8. Restart of closed workflow rejected.

Result: 8/8 passed.

The experiment demonstrates the proposed methodology.
Production transition contracts, validated gates,
revision invalidation, persistence, recovery and budget
enforcement remain subject to Lesson 9.3 implementation
and verification.

No permanent runtime changes or dependencies introduced.
