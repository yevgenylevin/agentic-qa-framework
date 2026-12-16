# Test Data Management Contract

Established in Lesson 6.5.1 on 2026-12-16.
Reviewed baseline: 110b932.

## Principles

- Separate test definitions, seed data, generated inputs,
  mutable application state and observed results.
- Treat committed scenario definitions as read-only.
- Validate complete datasets before executing scenarios.
- Preserve intentionally invalid application inputs.
- Keep expected results independent of observed results.
- Do not depend on test execution order.
- Reuse existing loaders, fixtures and lifecycle components.
- Do not introduce a separate data-provider framework.

## Data ownership inventory

| Data source | Owner | Lifetime and isolation |
| --- | --- | --- |
| API pagination scenarios | Dataset loader | Immutable scenario definitions |
| API workflow definitions | Workflow loader | Immutable definitions and fresh decoded payloads |
| Captured workflow identifiers | Workflow execution | Local to one execution |
| Inventory seed records | API fixture | Function-owned application state |
| UI quantity scenarios | Test module | Collection-time definitions; treat as read-only |
| Persistent SQLite inventory | Test fixture | Independent temporary database |
| SQL observations | Independent observer | Read-only verification |
| GAD default dataset | Disposable environment | Session-owned with readiness guards |
| GAD synthetic accounts | Mutation scope | Function-owned identities and authentication |
| Temporary test files | Test fixture | Isolated test-owned paths |

## Determinism and generated data

- Use deterministic inputs for reproducible business scenarios.
- Preserve explicit boundary and negative cases.
- Use stable, unique scenario identifiers.
- Create fresh mutable payloads for each execution.
- Generate unique synthetic identities where required.
- Preserve UUID-based GAD identity generation.
- Preserve secure random credential generation.
- Do not derive credentials from reproducible test seeds.
- Do not expose credentials through test IDs or diagnostics.

## Seed validation

- Establish the expected starting state before mutation.
- Fixed resource IDs require an isolated deterministic baseline.
- Verify seed creation independently of scenario execution.
- Preserve ordered expectations for pagination.
- Keep seed definitions and dependent expectations consistent.
- Do not calculate expected business results from actual responses.

## GAD mutation boundary

- Preserve DisposableGad and DefaultDataset.
- Verify environment ownership before destructive operations.
- Preserve the pinned image and matching database fingerprint.
- Validate required reference data before accepting readiness.
- Close owned resources before restoring the database.
- Allow at most one approved restoration attempt per mutation.
- Quarantine the dataset after failed closure or restoration.
- Provision fresh authentication after restoration.
- Never mutate the development environment.
- Main database restoration excludes module-local databases.
- Preserve sequential GAD execution.

## Parallel execution

- Immutable definitions may be reused safely.
- Mutable application state remains test-owned.
- Worker processes must not share writable database paths.
- Process isolation alone does not establish server isolation.
- Do not enable distributed GAD execution.

## Source review findings

DATA-001: UI quantity cases are stored as mutable dictionaries.
No current consumer mutation was identified. Immutable case
definitions would make the ownership contract explicit.

DATA-002: Inventory seed values are represented in both the
pagination fixture and the integration preparation workflow.
Their final expected state currently agrees. Future changes
could introduce drift between these definitions.

DATA-003: API scenario and workflow loaders already provide
immutable definitions and complete dataset validation.
Preserve these existing mechanisms.

DATA-004: GAD main database restoration does not cover
module-local databases. Preserve this documented limitation.

DATA-005: GAD account provisioning already uses UUID-based
identities and securely generated credentials. No replacement
generator is justified.

## Implementation boundaries

- Address demonstrated data ownership and consistency risks.
- Preserve existing scenario semantics and fixture scopes.
- Keep core components independent of pytest fixtures.
- Preserve existing security and diagnostic restrictions.
- Defer reporting and capture changes to Lessons 6.7 and 6.8.
- No new dependencies are required by this contract.

## Related contracts

- architecture-migration-plan.md
- fixture-architecture.md
- gad-resource-lifecycle.md
- ../tools/gad/TEST_DATA.md

## Immutable UI scenario definitions

Validated in Lesson 6.5.2 on 2026-12-16.

- UI quantity scenarios use frozen, slotted QuantityCase
  dataclasses containing immutable string fields.
- The loader returns a tuple of validated cases.
- Existing YAML validation and scenario identifiers are preserved.
- Browser scenarios consume typed attributes without mutation.
- Invalid dataset definitions are rejected before execution.
- DATA-001 is resolved.

The seeded generation experiment demonstrated reproducible
pseudorandom sequences using independent random.Random instances.
UUID generation demonstrated distinct synthetic identities.
Existing GAD identity and secure credential generation remain
unchanged.

Verification:
- Cross-browser scenario executions: 27/27.
- Dataset immutability and validation regressions: 8/8.
- Combined targeted regression: 35/35 in 18.75 seconds.

No generic data generator or additional dependency is required.

## Shared inventory seed definitions

Validated in Lesson 6.5.3 on 2026-12-16.

- integration_inventory_workflow.yaml is the authoritative
  source of declared inventory seed snapshots.
- Module-scoped fixtures expose immutable seed records.
- Standalone pagination tests prepare records through POST
  without depending on PATCH behavior.
- Workflow integration preserves the original POST and PATCH
  sequence.
- Both preparation paths require an empty starting inventory.
- Creation responses and Location headers are validated.
- Independent GET requests verify the complete resulting
  API-visible inventory.
- Existing pagination expectations remain unchanged.
- Mutable application state remains function-owned.
- DATA-002 is resolved.

The snapshot extraction is deliberately specific to the existing
six-step preparation workflow. It is not a generic workflow
simulator or database persistence validator.

Permanent regression coverage verifies:
- Rejection of a nonempty starting inventory.
- Detection of state inconsistency despite successful creation.

Verification:
- Initial targeted baseline: 51/51 in 3.06 seconds.
- Final targeted regression: 57/57 in 8.49 seconds.
- Two new permanent regression cases.

No application changes or additional dependencies are required.

## Live mutation and restoration verification

Validated in Lesson 6.5.4 on 2026-12-16.

- Two consecutive mutation cycles execute within one
  disposable GAD environment.
- Each cycle uses independently generated synthetic credentials.
- Dataset readiness is unavailable during active mutation.
- Account creation and authenticated access are verified.
- Database fingerprint changes after mutation.
- Owned clients close before restoration.
- Restoration reproduces the original database fingerprint.
- Removed synthetic accounts are no longer discoverable.
- Previous bearer authentication returns HTTP 401 immediately
  after restoration.
- A subsequent mutation cycle operates independently.
- Disposable environment cleanup is verified.

GAD behavior characterization:
- Lookup of a nonexistent synthetic user returns HTTP 404.
- The initial test incorrectly expected HTTP 200.
- The lookup helper now handles both HTTP 404 and successful
  list responses without accepting unrelated HTTP errors.

Verification:
- Infrastructure regression: 59/59 in 2.79 seconds.
- Initial live execution: one failed lookup assertion.
- Corrected live regression: 1/1 in 6.52 seconds.
- Full sequential cross-browser GAD matrix:
  53/53 in 138.99 seconds.

Limitations:
- Authentication behavior after numeric user ID reassignment
  is not established.
- Module-local databases remain outside the restoration contract.
- Distributed GAD execution remains unsupported.

No lifecycle implementation changes or additional dependencies
were required. Authenticated diagnostic capture remained disabled.
The stopped development container was left untouched.

## Parallel execution compatibility

Validated in Lesson 6.5.5 on 2026-12-16.

- Immutable UI and API scenario definitions support xdist.
- Module-scoped inventory seed snapshots support worker-local reuse.
- Function-scoped application state remains isolated.
- Identical test selections pass sequentially and with two workers.
- Both load and loadscope scheduling strategies are supported
  for the verified selections.
- GAD remains sequential-only.

Verification:
- Sequential targeted regression: 74/74 in 11.27 seconds.
- Two-worker load regression: 74/74 in 10.24 seconds.
- Two-worker loadscope regression: 31/31 in 8.33 seconds.
- Total successful executions: 179.
- Equivalent parallel selection reduced elapsed time by 9.1%.

Negative execution experiment:
- Distributed GAD execution attempted with two workers.
- Existing guard rejected execution before tests ran.
- Diagnostic: GAD tests require sequential execution. Use -n 0.
- Pytest exit code: 4.
- No disposable container remained.
- Development container remained untouched.

No additional implementation, dependencies or permanent regression
cases were required. Full-suite parallel verification remains
part of the final integration gate.

## Lesson 6.5 final integration verification

Validated on 2026-12-16.

- Default sequential regression: 2239/2239 in 218.44 seconds.
- Sequential staging regression: 2239/2239 in 216.68 seconds.
- Four-worker staging regression: 2239/2239 in 144.92 seconds.
- Sequential cross-browser GAD matrix: 53/53 in 178.63 seconds.
- Total successful pre-merge executions: 6770.
- Compilation, dependency integrity and whitespace checks passed.
- Disposable environment cleanup verified.
- DATA-001 and DATA-002 resolved.
- Existing DATA-003, DATA-004 and DATA-005 contracts preserved.

The staging profile does not automatically activate parallel
execution. Explicit xdist worker selection is required.

Four-worker staging execution reduced elapsed time by 33.1%
compared with the sequential staging run.

No production application changes, additional dependencies
or coding-agent invocations were required.
