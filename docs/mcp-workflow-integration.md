# Controlled MCP Workflow Integration

Lessons 10.3.1–10.3.4 | 2026-12-21

The separate fixture CLI and server from Lesson 10.2 remain available.
The new application-owned bridge can register a real
RequirementsExecutionSession behind the same strict MCP boundary.
It does not introduce another orchestrator or test runner.

- The trusted application constructs the session, provider, review
  sources, checkpoint and required coverage selection. The bridge
  accepts this existing session; it does not create one from MCP input.
- A nonblocking session lock protects status, planning and trusted
  local operator access. The application must use operator_session
  for local actions sharing the live session; no generic operator
  method is registered through MCP.
- Scope/revision and required active phase are checked inside the lock.
  The existing session revalidates its checkpoint, phase, model input,
  budgets and duplicate artifacts. The bridge projects only workflow
  identifiers, phase/status, proposal kind, counts and plan digest.
  No raw requirements, model text, review records or raw execution evidence.
- The registered planning tools map to the existing analyze, assess_risks
  and select_scenarios methods. Requirement review, design preparation
  and transition/coverage approvals remain application-owned.
- qa_request_execution maps only the fixed sequential profile to the
  existing RegressionToolProposal. The trusted host may bind a reference
  to an independently issued execution grant for the exact workflow,
  revision and profile. No reference or approval is accepted from MCP.
  With no host binding, the tool remains execution-disabled.
- The only resources remain qa://capabilities and qa://workflow/status.
  Tool responses share the fixture's strict validation and bounded
  projection boundary; known rejections are safe fixed codes.

## Separate authorization and budgets

The local host first reviews requirements and design and passes the
existing coverage and transition gates. At the active execution revision,
it can select an authorization ID through bind_execution_reference.
This selects an existing grant, not an approval decision. The source
must contain a current, approved PytestExecutionAuthorization for the
exact scope and proposal. The existing session and adapter recheck the
coverage review and grant on every invocation, enforce single-attempt
session semantics and attempt limits, and reserve the run identity.
No MCP tool sets limits, paths, commands, environment or approvals.

The execution call returns an attempt-recorded receipt and run ID,
not a QA verdict. A separate read-only tool consumes validated facts
for that exact run. A failed or missing report cannot be represented
as a passing run.
The capabilities resource describes the authorization requirement;
it does not announce that a grant exists. The fixture still denies
all execution. The host and its grant sources remain trusted local
components, and authorization state is not recovered across restarts.

Stable denials distinguish stale/foreign requests, disabled execution,
authorization rejection, duplicate attempts, exhausted planning or
execution budgets, and reconciliation required. Rejection details and
authorization IDs are never echoed.

## Read-only execution evidence

After an accepted execution attempt, qa_get_execution_evidence requires
the same workflow ID, active execution revision and exact run ID returned
by qa_request_execution. Only the run invoked through this live bridge
is eligible. The session rechecks its current receipt against the
existing adapter and history (the same receipt check used by the G4
handoff). The tool never reads paths, lists past runs, opens a
client-selected report, invokes a runner or advances the workflow.
After the phase or revision changes, the old run is not readable
through this interface.

The adapter already qualified the publication against its run identity,
artifact manifest, safe report, failure evidence and native exit code.
MCP projects the retained facts, not the publication itself:

- Native process status and exit code, separate from the report outcome.
- Evidence status, report collection coverage flag, execution count,
  and bounded diagnostic observation and omission counts.
- QA verdict: passed/failed only when evidence is complete and cleanup
  confirmed; no_tests explicitly denotes zero tests; otherwise unqualified.

A native zero alone is not a pass. An inconsistent or incomplete report
may preserve its observed outcome but cannot establish a verdict. Missing,
invalid or timed-out evidence contains no report facts. Reconciliation
required blocks qualification even with a complete report. Report
coverage is diagnostic collection completeness, not requirement coverage,
release approval, or scenario-level execution proof. Raw reports,
worker/test identifiers, private paths, approvals and diagnostic content
are not exposed. The fixture CLI remains unchanged.

## Adversarial qualification and limits

The explicit tool and resource allowlists are the only public MCP surface.
Unknown tools and invalid arguments are rejected before dispatch.
Tests exercise hostile fields, alternate profiles, unauthorized resource
URIs and injected requirement/model text. A schema-invalid model
proposal is rejected with MODEL_PROPOSAL_REJECTED, with no echoed
model content; a schema-valid finding remains a proposal and cannot
clear the existing requirements gate. The consumed model attempt still
counts against its budget. The same bridge lock rejects concurrent
operations and the session detects out-of-band checkpoint changes.

These checks demonstrate local application-boundary controls, not
universal prompt-injection resistance or hostile multi-client isolation.
The application and stdio process owner remain trusted; the bridge is
not a network service, sandbox, process-tree supervisor, persistent
authorization store or security scanner. Test doubles deliberately
avoid launching actual QA workloads or consuming paid model APIs.

## Verification

```powershell
& $mcpPy -m pytest integration_tests/mcp -q -n 0
python -m pytest tests/test_agentic_orchestration.py tests/test_agentic_pytest_adapter.py tests/test_agentic_report_evidence.py tests/test_agentic_diagnostic_evidence.py -q -n 0
```

The test-only trusted host uses a temporary workflow and scripted
provider. Planning stages use a runner that refuses invocation. Independent
SDK clients start separate stdio processes at three trusted prepared
phases. They verify actual planning proposal results, duplicate and
wrong-phase rejection, unchanged phase/revision and denied execution.
The fixed-profile translation also maps to the existing registry.
Execution stages use an inert recording runner and real adapter.
The added tests verify exact grant matching, missing/denied/stale
grants, profile mismatch, both budgets, foreign/stale request scope,
no rejected runner calls, replay refusal, and client-side approval
field rejection over stdio. The authorization-only runner cannot spawn
a QA process or publish a report. The evidence-specific test runner
publishes synthetic safe observations through the real RunReportStorage
and adapter validation. Nine outcome cases, scoped read/refusal, and
three independent stdio cases qualify result consumption without actually
launching pytest. They are not evidence of a real QA run.

Eight new adversarial cases cover pre-dispatch rejection with no
provider or runner calls, concurrent/replayed execution, out-of-band
checkpoint changes, both valid and invalid injected model outputs,
and independent stdio resource/policy checks.

Expected optional MCP suite: 49 tests, all must execute. The default
test collection remains unchanged. Require the full native sequential
regression, safe count guard, all four hosted jobs before a regular
merge, matching feature/merged trees and successful post-merge CI.
The security evidence job succeeding does not unblock strict image
security.

SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
remains blocked (exit code 42, 14 HIGH findings).
