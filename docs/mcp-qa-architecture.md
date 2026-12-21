# Controlled QA MCP Architecture

Lesson 10.1.4 | 2026-12-21

## Integration decision

Use the qualified Python MCP SDK 2.4.0, protocol 2026-07-28 and
local stdio for the initial portfolio integration. Keep the SDK in
the optional MCP environment, and place the adapter in the existing
agentic package. The default QA framework must not import MCP.
No network listener, live provider, new execution engine or new
orchestrator is required.

```text
Independent local MCP consumer (untrusted inputs)
  -> stdio / MCP SDK
  -> fixed adapter: validate, scope, serialize, project
  -> application-owned RequirementsExecutionSession
  -> controller, trusted authorization, budgets, fixed tool registry
  -> existing execution adapter -> QA framework -> validated evidence
  -> bounded result projection -> MCP consumer

Trusted local application/operator
  -> approved input, review, authorization and execution configuration
  -> existing application-owned session and authority sources
```

The adapter cannot create approvals, change test verdicts, mutate
the underlying policy or make a release decision. Connectivity
is not authentication or execution authorization. Local process
access alone does not create a trusted human decision.

## Capability mapping

The following names are the intended narrow interface, not current
registered tools. Lesson 10.2 qualifies the protocol independently
with deterministic fixture data; Lesson 10.3 maps it to actual
application-owned contracts. Do not expose a generic method dispatcher.

| Intended capability | Existing authority and permitted behavior |
| --- | --- |
| `qa_get_status` | Read current authorized workflow ID, revision, phase and status from the controller; no raw checkpoint serialization. |
| `qa_analyze_requirement` | `RequirementsExecutionSession.analyze`; only its preloaded approved requirement; bounded provider proposal, no G1 approval. |
| `qa_assess_risks` | `assess_risks`; current RISK_PLANNING phase and existing provider budgets; no readiness assertion. |
| `qa_propose_scenarios` | `select_scenarios`; approved design context, catalog and required IDs selected by the trusted application. Return a safe plan summary; no coverage approval. |
| `qa_request_execution` | Strict fixed-profile proposal. If an independently trusted application grant matches this workflow, revision and exact proposal, reuse `execute` and its adapter; otherwise deny. No caller-supplied approval ID, raw args or profile expansion. |
| `qa_get_execution_evidence` | Authorized session-associated execution receipt and publication-validated evidence only. Separate workflow identity, individual run identity and test outcome. |
| `qa_draft_defect` | Existing `draft_suspected_defect` with application-owned receipt, observed subject, corroboration and validated classification. Internal evidence-bound draft only. |
| `qa_get_closure_recommendation` | Read application-prepared closure recommendation, including unresolved findings and evidence gaps. No caller-authored verdict or finalization. |

Optional fixed resources: `qa://capabilities` (public tool policy)
and `qa://workflow/status` (only the scoped safe projection).
No filesystem URI, caller-selected path, arbitrary resource template
or prompt is needed initially. MCP discovery advertises only actually
registered operations; never present fixture capabilities as qualified
execution. The first live capstone should use the sequential regression
profile; additional existing profiles require their established gates.

## Trust and dispatch contract

- The application creates one fresh session with trusted requirement,
  fixed checkpoint path, provider, review sources, execution policy,
  environment and budgets. There is no new public session-creation or
  restart/recovery API. Scripted provider proposals are the default.
- For workflow-scoped tool calls, validate the workflow UUID and strict
  nonnegative expected revision at dispatch. Read-only discovery and
  a scoped status bootstrap may omit the expected revision. Deny
  foreign, stale, malformed, unknown and out-of-phase calls before
  invoking business operations.
- Serialize access to the session and its mutable controller,
  including status/evidence reads and operator actions. Recheck the
  current binding at dispatch, not just at discovery. Permit at most
  one operation in flight per session; reject concurrent mutations
  rather than introducing unbounded queues. Session-local duplicate
  artifacts, authorization replay and reconciliation are still
  enforced by existing contracts.
- Only the application/operator supplies authoritative requirement
  review, risk/data readiness, coverage reviews, transition approvals,
  execution authorization and closure review. Never expose
  `confirm_requirements`, `prepare_design`, `enter_execution`,
  feedback/clarification transitions, `enter_triage`, `enter_closure`
  or `finalize_closure` as generic MCP mutation tools.
- A valid tool schema is necessary, not sufficient. Apply deterministic
  operation, phase, scope, approval, budget and execution prerequisites
  before privileged work. Bind execution exactly to the existing
  authorization record and require reconciliation after ambiguous
  execution. Do not retry a timed-out execution automatically.
- Reject extra fields, Boolean substitutes for integers, arbitrary
  commands, paths, environment overrides, model configuration, raw
  approval records and caller-supplied evidence or outcome assertions.
  Treat instructions embedded in tool data as data, never authority.
- Use explicit allowlisted response fields; omit raw logs, tracebacks,
  credentials, report paths, internal approval records, authenticated
  traffic and provider settings. Adopt an initial per-result ceiling
  of 16 KiB serialized UTF-8 JSON, at most 50 items per projected
  collection and 256 characters per free-text summary. Reject an
  oversized projection with a safe error rather than silently omitting
  required evidence or exposing a partial verdict.
- Keep protocol errors and tool-level rejections distinct. Return a
  bounded stable reason code without internal exception details.
  A refused pre-dispatch request must not consume execution attempts
  or mutate workflow state. An accepted operation that later fails
  may consume its existing budget or require reconciliation; report
  that uncertainty rather than claiming rollback.
- In the trusted application, retain the six STLC phases, five gates,
  original pytest outcome, and independent closure recommendation.
  A completed protocol exchange, completed workflow or GO advice is
  not a deployment approval.

## Acceptance before and after implementation

| Gate | Required evidence |
| --- | --- |
| 10.1 architecture | SDK/version and local exchange qualified on Windows; pinned optional dependency set; explicit capability and trust policy. Linux runtime remains unqualified. |
| 10.2 protocol | Independent real stdio client/server, discovery, typed contracts, bounded projections, invalid calls, failure and shutdown checks. Fixture data explicitly identified; no hidden QA or model call. |
| 10.3 integration | Existing workflow and execution authority reused; wrong scope, stale revision, wrong phase, forged approval, replay, concurrency, budget exhaustion and injection rejected before unauthorized side effects; validated evidence and safe error handling. |
| 10.4 capstone | Reproducible approved execution plus degraded cases using real qualified QA outcomes and scripted model proposals; preserve review and security boundaries. |

The Lesson 10.1 patch adds no default tests or runtime imports. Keep
the expected default collection at 3814, Windows regression at 3809
passes with five expected skips, hosted native/container at 3813
passes with one expected skip each, and sequential hosted GAD at
53 tests. Require the applicable lesson regression and required CI
before merge; retain the container pass-count guard. Future MCP
test discovery must distinguish the optional SDK environment and
must not silently bypass its qualification.

SEC-IMG-001, issue #80 and ARCH-008 stay open. Strict image security
remains blocked (exit code 42, 14 HIGH findings). Live GAD adapter
execution, production approvals, external provenance, durable session
recovery, scenario-level execution proof and independent descendant
termination remain unqualified.

## References

- [Chapter plan](chapter-10-plan.md)
- [MCP readiness audit](mcp-readiness-audit.md)
- [Protocol fundamentals](mcp-protocol-fundamentals.md)
- [SDK qualification](mcp-sdk-qualification.md)
- [Existing target architecture](agentic-target-architecture.md)
- [Existing trust boundaries](agentic-trust-boundaries.md)
- [State-driven STLC](agentic-stlc-methodology.md)
