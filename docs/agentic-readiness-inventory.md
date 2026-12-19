# Lesson 9.1.1 - Agentic Readiness Inventory

Date: 2026-12-19.
Baseline: 1f1f5e72f1ab5b6a796647208e768c75a550ea55.

## Repository inventory

| Component | Tracked files |
| --- | ---: |
| Repository root | 11 |
| GitHub infrastructure | 21 |
| Documentation | 33 |
| Exercises and framework | 223 |
| Integration tests | 8 |
| Regression tests | 113 |
| Tools | 13 |
| Total | 422 |

Windows Python version: 3.12.1.
Dependency integrity: passed.
Chapter 9 planning integration CI: all three jobs passed.

## Reusable capabilities

| Capability | Existing integration boundary |
| --- | --- |
| Default regression | Existing pytest entry point |
| Parallel regression | Existing pytest xdist configuration |
| GAD integration | Explicit sequential integration suite |
| REST API automation | Existing HTTP and domain clients |
| Database testing | Existing database clients and fixtures |
| Browser automation | Existing Playwright fixtures and page objects |
| Configuration | Existing typed settings and credential boundaries |
| Schema validation | Pydantic and JSON Schema dependencies |
| Diagnostics | Existing approved phase and failure projections |
| Structured reports | SafeRunReport and FailureEvidence |
| Report persistence | RunReportStorage |
| CSV execution | Existing data-driven framework CLI |
| CI/CD | Existing qualified GitHub Actions workflows |

## Agent-facing extensions

The following capabilities require controlled extensions:

- Allowlisted execution operations and validated arguments.
- Bounded execution and resource budgets.
- Complete validation of untrusted structured reports.
- Run identity and publication provenance verification.
- Safe requirement-to-scenario-to-execution traceability.
- Controlled conversion of diagnostic evidence into agent
  observations.

Existing report restrictions prohibit disclosure of raw
pytest node identifiers and sensitive execution content.

The CSV orchestrator remains an independent existing
execution capability. It will not be repurposed as the
agentic STLC orchestrator.

## New agentic capabilities

- Provider-independent LLM interface.
- Structured model responses.
- State-driven STLC orchestration.
- Deterministic permissions and transition gates.
- Workflow persistence and recovery.
- Requirements analysis and risk planning.
- Evidence-based failure classification.
- Agent evaluation and cost measurement.

No new dependencies are selected at this checkpoint.

## Acceptance boundaries

The existing framework provides qualified execution
capabilities, not a qualified agentic execution interface.

Published report digests establish consistency with the
publication manifest. They do not authenticate an
untrusted publisher.

Diagnostic categories are observations, not independently
proven root causes.

Existing functional outcomes, GAD resource ownership,
reporting restrictions and CI security gates remain
authoritative.

Unconditional image security acceptance remains blocked.
SEC-IMG-001, issue #80 and ARCH-008 remain open.

## Curriculum benchmark

Reviewed on 2026-12-19:

- https://automation.co.il/qa-ai-syllabus/
- https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/
- https://www.anthropic.com/research/building-effective-agents
- https://www.anthropic.com/research/demystifying-evals-for-ai-agents

The approved Chapter 9 and 10 scope remains appropriate.

## Related repository contracts

- [Chapter 9 plan](chapter-9-plan.md)
- [Target architecture](target-architecture.md)
- [Execution readiness](execution-readiness.md)
- [Safe reporting](safe-reporting-contract.md)
- [Report storage](report-storage.md)
- [Reporting integration audit](reporting-integration-audit.md)
- [GAD resource lifecycle](gad-resource-lifecycle.md)
- [CI/CD architecture](ci-cd-architecture.md)

## Assessment

Existing framework capabilities are suitable for
controlled agentic integration.

Agentic runtime qualification remains pending.

This inventory is a static architecture assessment
supported by existing regression and CI evidence.
No new runtime qualification is claimed.
