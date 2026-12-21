# Controlled MCP Workflow Integration

Lesson 10.3.1 | 2026-12-21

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
- qa_request_execution translates a fixed sequential profile to the
  existing RegressionToolProposal contract but always refuses execution
  at this checkpoint. No authorization source is exposed or synthesized.
- The only resources remain qa://capabilities and qa://workflow/status.
  Tool responses share the fixture's strict validation and bounded
  projection boundary; known rejections are safe fixed codes.

## Verification

```powershell
& $mcpPy -m pytest integration_tests/mcp -q -n 0
python -m pytest tests/test_agentic_orchestration.py -q -n 0
```

The test-only trusted host uses a temporary workflow and scripted
provider with an execution runner that refuses invocation. Independent
SDK clients start separate stdio processes at three trusted prepared
phases. They verify actual planning proposal results, duplicate and
wrong-phase rejection, unchanged phase/revision and denied execution.
The fixed-profile translation also maps to the existing registry.
MCP input cannot initiate trusted gates. This is actual STLC
orchestration with scripted model behavior, not actual QA execution.

Expected optional MCP suite: 18 tests, all must execute. The default
test collection remains unchanged; its full regression and all four
hosted jobs are required at the lesson gate. Actual authorized
execution, validated evidence, and broader security qualification
follow in Lessons 10.3.2–10.3.4.

SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
remains blocked (exit code 42, 14 HIGH findings).
