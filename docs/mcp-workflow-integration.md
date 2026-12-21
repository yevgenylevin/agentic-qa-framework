# Controlled MCP Workflow Integration

Lessons 10.3.1–10.3.2 | 2026-12-21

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
  No raw requirements, model text, review record or execution evidence.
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

The call returns only an attempt-recorded receipt projection. Native
exit code, validated evidence and QA verdict are not yet disclosed.
A failed or missing report cannot be represented as a passing run.
The capabilities resource describes the authorization requirement;
it does not announce that a grant exists. The fixture still denies
all execution. The host and its grant sources remain trusted local
components, and authorization state is not recovered across restarts.

Stable denials distinguish stale/foreign requests, disabled execution,
authorization rejection, duplicate attempts, exhausted planning or
execution budgets, and reconciliation required. Rejection details and
authorization IDs are never echoed.

## Verification

```powershell
& $mcpPy -m pytest integration_tests/mcp -q -n 0
python -m pytest tests/test_agentic_orchestration.py tests/test_agentic_pytest_adapter.py -q -n 0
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
field rejection over stdio. The runner cannot spawn a QA process or
publish a report. These are actual authorization controls evaluated
with offline doubles, not evidence of a real QA run.

Expected optional MCP suite: 28 tests, all must execute. The default
test collection remains unchanged; its full regression and all four
hosted jobs are required at the lesson gate. Validated evidence and
broader security qualification follow in Lessons 10.3.3–10.3.4.

SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
remains blocked (exit code 42, 14 HIGH findings).
