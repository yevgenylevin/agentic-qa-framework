# Safe Report Schema and Completeness Contract

Lesson 6.8.2 defines the in-memory version 1 contract for ARCH-002 and issue #67.
The schema builds on the accepted Lesson 6.7 phase projections. `SafeRunReport`
and `ExecutionEvidence` live in `exercises/diagnostics/reporting.py`.

## Version 1 schema

| Run field | Contract |
| --- | --- |
| `schema_version` | Integer `1`. The model emits one version. |
| `run_id` | Canonical lowercase UUIDv4 hex from the diagnostic controller. |
| `session_status` | `unknown`, `finished`, or `interrupted`. `finished` records an observed session termination and says nothing about success. |
| `coverage_verified` | Boolean assertion supplied by the future controller after independently establishing coverage of the intended execution set. Defaults to `false`. |
| `complete` | Derived from session status, coverage, absence of run issues, and evidence for every recorded execution. |
| `outcome` | `passed`, `failed`, `no_tests`, or `unknown`. This is a safe summary, with native pytest exit status handled independently. |
| `issues` | Unique codes in lexicographic order, with no text payload or per-code count. |
| `executions` | Execution evidence ordered by process UUID, then execution UUID. |

Each execution has `context`, `phases`, `missing_phases`, `complete`, and `outcome`.
`context` reuses `DiagnosticContext`: `run_id`, `worker_id` (the executing process,
including the local process in sequential mode), and `test_id` (one execution,
including a distinct attempt when the diagnostic protocol supplies one). `phases`
uses the full Lesson 6.7 `PhaseEvent.to_dict()` shape in setup, call, teardown
order. `missing_phases` lists demonstrably required phases without usable evidence.

Construction accepts validated phase models or a tuple of their JSON-compatible
projections through `ExecutionEvidence.from_projections()`. The projection boundary
requires exact phase, context, and failure fields and rebuilds `PhaseEvent`,
`DiagnosticContext` and `FailureSummary` with their existing validation. Missing or
unsupported keys, noncanonical identities, incompatible failure data and inconsistent
derived fields are rejected. UUID validity checks syntax and distinctness. The
controller is still responsible for provenance.

The models are frozen and own immutable tuples. `to_dict()` returns a fresh JSON
shape. Matching phases collapse to a single entry. Different evidence for the same
phase, a call paired with failed or skipped setup, mixed contexts, duplicate
execution IDs, and cross-run attribution are rejected. Arrival order cannot change
the projection. Consumers that require stable JSON bytes should also choose explicit
encoder options. Version 1 does not define input deserialization of a whole report.

## Execution outcome and completeness

| Observed evidence | Execution outcome | Required evidence |
| --- | --- | --- |
| Setup, call and teardown pass | `passed` | Complete. |
| An observed phase fails | `failed` | Completeness is independent. The failed phase retains its diagnostic category, such as `assertion`, and any other observed failures. |
| Setup fails, then teardown runs | `failed` | Complete with both reports. Call is legitimately omitted. |
| Setup skips, teardown passes | `skipped` | Complete. Call is legitimately omitted. |
| Call or teardown skips, with all required phases present and no failure | `skipped` | Complete. |
| A required phase has no projection | `unknown` unless a phase already establishes `failed` | Incomplete. Setup and teardown are required. A successful setup establishes the call requirement. Without setup evidence, a missing call is unresolved and setup itself is already missing. |
| Invalid or conflicting phase evidence | Rejected | A future collector must flag the appropriate run issue and avoid treating a disputed phase as valid. Other accepted evidence can still describe the execution. |

The safe phase metadata represents pytest's verdict and carries no xfail marker.
An expected failure can appear as `skipped`, a strict unexpected pass as `failed`,
and a non-strict unexpected pass as `passed`. This schema cannot distinguish any
of those from ordinary results with the same phase outcome. It does not infer
xfail or xpass from failure categories. The phase rules cover the ordinary
execution protocol. A setup-only invocation needs independently established
execution semantics to explain an omitted call after successful setup.

## Run completeness and controller ownership

Run issues are presence flags from a finite allowlist:

- `collection_failed` and `session_error` establish a failed run even if every
  observed execution passed or no item reports exist.
- `worker_lost` invalidates completeness. `interrupted` is a session status and
  likewise prevents completeness. Both leave the outcome unknown unless known
  execution or session failures establish failure.
- `missing_projection`, `invalid_projection`, `conflicting_projection`, and
  `collector_error` indicate evidence gaps. These codes carry no optional message,
  worker name, arbitrary metadata, or exception representation.

Only a finished session with independently verified coverage, no issue codes,
and complete evidence for every recorded execution is complete. Known failures
remain visible in incomplete runs. A complete run with executions and no failures
is `passed`, including an all-skipped run. Independently verified coverage of zero
executions yields `no_tests`. A collection-only or interrupted run must not be
marked complete merely because it produced no failed executions.

The intended controller owns aggregation and any later summary writer. It must
establish the expected execution set and terminal session facts independently of
the projection stream, account for executions with zero projections, and distinguish
worker loss, collection errors and collector failure with closed codes. Direct pytest
and xdist workers remain phase-evidence producers. They do not own a shared report.
Trusted routing and coverage proof are responsibilities of later integration.

## Security and deferred work

The report projects approved data only. It does not accept raw pytest reports,
node IDs, parameter values, captured streams, arbitrary logging records, exception
messages or notes, credentials, browser state or request/response bodies. Parser
validation reports fixed errors and drops exception chains that could echo input.
Synthetic sentinels exercise both accepted projections and rejected data.

Persistence, path allocation, pytest hooks, xdist transport, capture, retention,
cleanup and publication are deferred. The native JUnit, log-file and browser
recording restrictions from Lesson 6.7 remain in force.
