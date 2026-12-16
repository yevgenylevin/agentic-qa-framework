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
| `coverage_verified` | Boolean set when the controller independently establishes coverage of the intended execution set. Defaults to `false`. |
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
| Invalid or conflicting phase evidence | Rejected | The collector flags the appropriate run issue and excludes disputed evidence. Other accepted evidence can still describe the execution. |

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
- `test_failure_without_evidence` records any native failed phase that lacks
  an accepted projection for the same execution slot and phase. It also covers
  failures without usable attribution, such as a synthetic xdist worker-crash
  report. The controller retains the issue even when another accepted failed
  phase establishes the run outcome. The code adds no version 1 fields and
  creates no inferred execution identity or failure category.

Only a finished session with independently verified coverage, no issue codes,
and complete evidence for every recorded execution is complete. Known failures
remain visible in incomplete runs. A complete run with executions and no failures
is `passed`, including an all-skipped run. Independently verified coverage of zero
executions yields `no_tests`. A collection-only or interrupted run must not be
marked complete merely because it produced no failed executions.

### Pytest integration

Enable the in-memory report with `--qa-report`. The flag requests validated phase
metadata. `--qa-diagnostics` independently enables the existing structured logger.
Use both flags to request both outputs. The collector consumes only the controller's
`pytest_runtest_logreport` stream. It never receives events from logging handlers.
`get_safe_run_report(config)` returns the immutable report after the controller's
`pytest_sessionfinish` wrapper has completed. A consumer can read it in
`pytest_unconfigure`. The command emits its normal pytest output and exit status.
Reporting has no default console or file sink, and workers have no final report.

The existing diagnostic protocol supplies run and per-execution UUIDs. In report
mode the controller assigns each known xdist connection its process UUID through
`workerinput`. The controller checks incoming phase metadata against the connection's
UUID, the run UUID, and the native phase and outcome, then passes accepted evidence
to the existing schema. A changed execution identity within a slot or a reused
execution UUID across slots invalidates attribution. Identical phase deliveries
collapse, while conflicting versions are excluded. This checks attribution against
the installed framework and its transport. Arbitrary worker code able to alter the
native protocol is outside this trust boundary.

### Coverage verification

1. For a sequential session, record the final selected `session.items` in
   `pytest_collection_finish`. For xdist `load`, use
   `pytest_xdist_node_collection_finished` to compare every worker's ordered selected
   roster. Treat identical worker rosters as one set of execution slots. Items removed
   before that point are deselected and require no execution. Duplicate native IDs
   and inconsistent worker rosters prevent coverage verification.
2. Compare report node and item index against the roster and known connection in
   xdist. Sequential execution resolves its slots from selected native IDs. Verify
   one start and finish per slot and that normalized native phase outcomes cover the
   required phases for each slot. Collection, protocol and phase facts come from
   pytest 9.1.0 and pytest-xdist 3.9.0, independently of safe projection presence.
   Native IDs are used only in the adapter for this check and cleared after
   finalization. Neither they nor native reports enter the report or logging path.
3. Require normal controller finalization and, with xdist, collection and normal
   termination evidence from every registered worker. Coverage can be verified
   even when some or all safe phase projections are unavailable. Missing projection
   codes still prevent a complete report. A completed empty collection reports
   `no_tests`. Collection-only, setup-only, setup-plan, and schedulers other than
   `load` leave coverage unverified. Setup-only can expose partial version 1 phase
   evidence, which uses the ordinary setup/call/teardown completeness rule.

Collection and internal errors use separate closed issue codes. A worker crash,
controller interruption or incomplete selection prevents overall success. Known
failures survive incomplete evidence. A collection error that makes pytest abort
is represented as a collection failure. An actual interrupt is recorded separately.
This contract does not cover hard controller termination or failures before usable
session hooks execute. Collector errors use a closed code and preserve native
outcomes. Failed coverage checks never cause a report to claim a successful run.

## Security and deferred work

The report projects approved data only. It does not accept raw pytest reports,
node IDs, parameter values, captured streams, arbitrary logging records, exception
messages or notes, credentials, browser state or request/response bodies. Parser
validation reports fixed errors and drops exception chains that could echo input.
Synthetic sentinels exercise both accepted projections and rejected data.

Lesson 6.8.4 provides explicit opt-in local storage for this projection. Its
publication status is separate from the report outcome and completeness.
[Secure Run-Owned Report Storage](report-storage.md)

Lesson 6.8.6 provides a separate failure-oriented view of the same validated
report for explicitly enabled local publication. [Eligible Structured Failure Evidence](failure-evidence.md)

Lesson 6.8.5 implements explicit seven-day retention and ownership-checked cleanup.
Automatic cleanup, binary capture and external publication remain deferred. The
native JUnit, log-file and browser recording restrictions remain in force.
The startup guard rejects the native pytest `--debug` hook trace before the
destination is opened. The trace remains outside the safe output contract.
[Lesson 6.8 integration audit](reporting-integration-audit.md)
