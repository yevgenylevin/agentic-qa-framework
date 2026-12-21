# MCP Readiness Audit

Lesson 10.1.1 | 2026-12-21

Baseline: Chapter 9 integration `665824cc0c0750d383a0cf74d84aafc0999f5916`;
approved planning checkpoint `e0ef0b389ce2f0599523850200b70d86b0598387`.

## Decision and evidence

Proceed with local MCP design and a dependency/transport experiment,
not with unrestricted execution or a production server. The existing
agentic layer is the integration boundary; MCP is a protocol adapter,
not another orchestrator, authorization authority or test runner.

Independent remote comparison established that the planning checkpoint
is one commit ahead of main, with 389 added lines in only
`COURSE_STATE.md` and `docs/chapter-10-plan.md`. Main's tree is
`063405dd19695beeef93b58befea0b4c56062100`; the planning tree is
`88cf907f0da1e6771a7e697c9a75461e2535b938`. Issue #80 is open.
The existing Chapter 9 qualification is reused, not rerun.

## Reusable interfaces and integration gaps

Source reviewed under [exercises/agentic_qa](../exercises/agentic_qa)
at the planning checkpoint. Candidate surfaces are not yet exposed.

| Existing interface | MCP readiness and required boundary |
| --- | --- |
| `RequirementsExecutionSession` (`orchestration.py`) | Reuse its sequential STLC operations; do not map every public method to a tool. It starts from a fresh workflow and holds plan/review/receipt associations in memory. |
| `WorkflowTransitionController`, `WorkflowCheckpoint` (`controller.py`, `persistence.py`) | Recover and validate current identity, revision, history and approval bindings; keep the fixed checkpoint path and single writer application-owned. Return only scoped status summaries. |
| `RequirementInput`, analysis/risk/scenario contracts, `TraceabilityPlan` | Accept only approved requirement and catalog inputs; model proposals are not readiness, review or execution facts. Use digest-bound coverage review. |
| `PytestToolProposal`, `pytest_tool_args` (`tool_contracts.py`) | Fixed regression profiles `sequential` and `parallel_2`, and a sequential cross-browser GAD profile. Do not expose argv, arbitrary markers, selectors, environment or checkout paths. |
| `PytestExecutionAdapter`, `PytestExecutionAuthorization` | Separate execution authorization bound to workflow, current revision and exact proposal; attempts, timeout, replay denial, collision checks and reconciliation remain authoritative. |
| `ReportEvidence`, `assess_publication` (`report_evidence.py`) | Preserve actual native exit status, run identity, publication consistency, coverage and bounded diagnostic observations; unavailable/invalid/incomplete evidence is not a pass. |
| `draft_suspected_defect`, `ClosureReport` (`triage_actions.py`, `closure.py`) | Evidence-bound draft and advisory closure only. Preserve open findings, separate report review and transition approval; no external publication or release operation. |
| `TokenBudget`, `execute_request`, `MockProvider` | Retain bounded provider attempts, tokens and deadlines; use explicit scripted provider input in ordinary tests and demonstrations, never an implicit paid provider. |
| `DirectChildRunner`, GAD resource inspection | Reuse qualified execution rather than adding a subprocess API. GAD must remain sequential; live GAD adapter and descendant termination qualification are not established. |

The existing fixed profile map is sufficient for initial discovery;
do not invent a dynamic shell/tool registry. Native execution in the
capstone should use the approved sequential profile. Prefer the
inventory API case study to avoid an additional live GAD dependency,
subject to Lesson 10.4 case selection. The existing GAD case study is
offline. The isolated real-child acceptance test is evidence of native
execution and report publication, not proof of a complete MCP workflow.

## Readiness checks required before implementation

- **Protocol:** document the official MCP host/client/server distinction,
  initialization and discovery, tools/resources/prompts, result/error
  semantics and local transport considerations in 10.1.2.
- **Dependency:** no MCP SDK pin exists in `requirements.txt`. In 10.1.3,
  select and verify an official SDK release, supported protocol, Python
  3.12 compatibility, license, dependency resolution and actual
  local client/server communication. No unreviewed lockfile changes.
- **Session boundary:** use an application-owned session, configured
  provider, approvals, reviews, checkpoint and execution environment.
  Treat all MCP inputs as untrusted. Serialize dispatch to protect
  single-writer and session-local invariants; deny stale, foreign,
  duplicate, or out-of-phase requests. Do not claim restart recovery
  of in-memory plans, receipts, budgets or authorization reuse.
- **Approval:** transport connectivity and tool discovery are not
  approval. Never bind MCP caller-supplied approval booleans, readiness
  facts, approval records, security status or review decisions directly
  to trusted application parameters. A trusted human/application path
  must establish them independently. Preserve exact scope, revision
  and operation bindings.
- **Disclosure:** explicitly project allowed fields with bounded
  lengths/counts, including safe errors; never blindly serialize
  internal records or expose raw reports, credentials, tracebacks,
  authenticated traffic, filesystem paths or provider configuration.
  A digest checks consistency, not publisher authenticity.
- **Lifecycle:** local transport first, no network listener required.
  Verify initialization, discovery, malformed requests, shutdown,
  interruption and concurrent/stale requests against the no-side-effect
  expectation for rejected requests. Do not promise process-tree
  termination or automatic reconciliation.
- **Portfolio:** root has no tracked LICENSE file at this checkpoint;
  resolve licensing terms in 10.6.1 before asserting a project license.
  Retain the existing independent repository and do not expand the
  approved curriculum.

## Existing verification anchors

Representative suites: `tests/test_agentic_{controller,persistence,
orchestration,tool_contracts,pytest_adapter,tool_acceptance,
report_evidence,traceability,triage_actions,closure,
gad_case_study,evaluation_integration}.py` (brace notation lists
individual files). Existing tests cover trusted bindings, stale state,
invalid proposals, real isolated child evidence, incomplete evidence,
separate review/approval and offline evaluation. MCP interaction is
not yet tested.

The baseline has 3,814 collected default tests: Windows 3,809 passed
and five expected skips; hosted native/container 3,813 passed and one
expected skip each; separate sequential GAD 53/53 passed. Future
executable or dependency changes must retain applicable regression
and CI gates, including the container pass-count guard.

SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
is blocked (exit code 42, 14 HIGH findings). The source-only readiness
decision does not authorize image promotion, deployment, or waivers.
Live-model performance, unattended execution, durable recovery,
external reference provenance, scenario-level execution traceability
and live GAD adapter execution remain unqualified.

## References and next gate

- [Approved chapter plan](chapter-10-plan.md)
- [Agentic target architecture](agentic-target-architecture.md)
- [Agent permissions and trust boundaries](agentic-trust-boundaries.md)
- [STLC methodology](agentic-stlc-methodology.md)
- [Offline agentic evaluation](agentic-evaluation.md)
- [Issue #80](https://github.com/yevgenylevin/agentic-qa-framework/issues/80)

This is a static readiness assessment only. No runtime behavior,
dependency, test or CI changes; no new regression, security scan,
paid API request or MCP qualification is claimed. Continue with
10.1.2 after local acceptance and independent remote verification.
