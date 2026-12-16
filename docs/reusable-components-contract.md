# Reusable Components Contract

Established in Lesson 6.6.1 on 2026-12-16.

Reviewed baseline: 207e04d.

## Design principles

- Prefer demonstrated reuse over speculative abstraction.
- Prefer composition over unnecessary inheritance.
- Preserve existing public interfaces and failure behavior.
- Keep reusable components independent of pytest fixtures.
- Keep application-specific operations in domain components.
- Keep business expectations and scenario assertions in tests.
- Preserve resource ownership and cleanup responsibilities.
- Preserve configuration, authentication and retry contracts.
- Preserve test data ownership and mutation boundaries.
- Do not introduce universal framework base classes.

## Existing component inventory

| Component | Responsibility | Existing consumers |
| --- | --- | --- |
| HttpClient | HTTP transport and lifecycle | API workflows, fixtures, demonstrations, GAD |
| HttpClient.from_configuration | Configuration-based construction | Configured API consumers |
| RetryPolicy | Bounded retry behavior | HTTP client and integration scenarios |
| Authentication strategies | Explicit request authentication | HTTP client and GAD |
| OpenApiResponseValidator | API contract validation | API scenarios and workflows |
| create_database_client | Configured database construction | Fixtures and demonstrations |
| DatabaseClient | Connection, queries and transactions | Database exercises and fixtures |
| SearchControls | Shared browser search interaction | ArticlesPage and BooksPage |
| matches_get | GAD response matching | Search, pagination, sorting and details |
| CSVTestCase | CSV-to-framework adaptation | Data-driven orchestrator |
| TestRunner and TestReporter | Existing execution and result contracts | Data-driven orchestrator |

## Dependency direction

- Entry points and fixtures compose reusable components.
- Scenarios consume domain and core interfaces.
- Domain components receive managed clients or pages.
- Core components do not import test modules or conftest.
- Domain components do not acquire fixture ownership.
- Output services do not own application state.
- Configuration-based factories remain explicit composition seams.

## Reuse findings

### REUSE-001: Local HTTP session construction

Repeated session construction was identified in GAD, local API
fixtures and several integration consumers.

Common behavior:
- Create an independent requests.Session.
- Disable ambient environment configuration through trust_env.

Caller-specific behavior:
- Connection and read timeouts.
- Redirect restrictions.
- Retry policies.
- Authentication.
- Resource ownership.

Investigate a small reusable session factory without changing
these caller-specific policies or global HTTP client defaults.

Owner: Lesson 6.6.2.

### REUSE-002: Database construction

The existing create_database_client factory already provides
a configuration and validation boundary.

Preserve:
- Closed-client construction.
- Private in-memory defaults.
- Explicit file creation permission.
- Relative path anchoring.
- Transaction and connection ownership.

No additional abstraction is currently justified.

Owner: Lesson 6.6.3.

### REUSE-003: Browser response synchronization

SearchControls, ArticlesPage and BooksPage repeat the pattern
of capturing the current origin, registering a GET response
expectation, executing an action and returning the response.

Investigate a focused helper using the existing matches_get
predicate.

Preserve:
- Response matching semantics.
- Origin and endpoint restrictions.
- Query parameter matching.
- Action ordering.
- Existing timeout and failure behavior.
- Caller-owned pages.
- Domain-specific locators and operations.

Do not introduce a universal BasePage class.

Owner: Lesson 6.6.4.

### REUSE-004: Data-driven adapters

CSVTestCase already adapts validated CSV records to the
existing mini-framework execution and result contracts.

Validated records contain scalar values. The existing shallow
copy provides isolation for this data contract.

Preserve the adapter, runner, reporter and orchestrator
interfaces unless compatibility testing exposes a concrete gap.

Owner: Lesson 6.6.5.

### REUSE-005: Additional response-processing abstractions

No separate implementation is justified by the current review.
Reconsider only if demonstrated caller duplication is identified.

## Verification requirements

- Verify shared behavior through existing consumers.
- Preserve public signatures and failure behavior.
- Test successful and unsuccessful operations.
- Verify import direction and ownership boundaries.
- Preserve standalone entry points.
- Run targeted regressions during implementation.
- Run complete integration regression at the lesson gate.

## Baseline evidence

- Default inventory: 2239 tests.
- Targeted component regression: 396/396 in 8.68 seconds.
- Dependency integrity passed.
- No source implementation changes.
- No new dependencies.
- No coding-agent invocation.

## Related contracts

- architecture-migration-plan.md
- target-architecture.md
- fixture-architecture.md
- test-data-contract.md
- gad-resource-lifecycle.md

## Lesson 6.6.2: Shared local HTTP session construction

Status: Implemented and verified.

REUSE-001 resolved through create_local_session in
exercises/api_testing/http_client.py.

Six existing consumers now reuse the shared factory:
- GAD environment.
- Local API fixtures.
- Final API integration.
- Virtual service integration.
- Concurrent item creation.
- HTTP retry integration.

The factory creates an independent requests.Session and
disables ambient environment configuration.

Caller-specific timeout, redirect, authentication, retry and
resource ownership policies remain unchanged.

The factory does not validate destination addresses.
Authenticated session hardening remains a separate responsibility
inside HttpClient.

Verification:
- Three new shared session regression tests.
- One new GAD transport policy regression test.
- HTTP component regression: 386/386 in 11.53 seconds.
- GAD infrastructure regression: 60/60 in 2.87 seconds.
- Live GAD cross-browser regression: 53/53 in 211.77 seconds.
- Total targeted executions: 499/499.
- Default inventory: 2243 tests.
- Disposable environment cleanup verified.
- No new dependencies or coding-agent invocations.

## Lesson 6.6.3: Database client abstractions

Status: Existing implementation accepted without modification.

REUSE-002 verified through source review, database regression
and standalone consumers.

The existing create_database_client factory remains the
configuration and construction boundary.

DatabaseClient retains connection ownership, query execution,
transaction management and failure recovery responsibilities.

Existing immutable result objects and database diagnostics
remain unchanged.

Verification:
- 21 database regression modules.
- Database regression: 194/194 in 2.46 seconds.
- Standalone configuration demonstration passed.
- Configured busy timeout: 250 milliseconds.
- Standalone integration demonstration passed.
- Independent committed-state observation verified.
- Failed transaction rollback and subsequent recovery verified.
- Persistent inventory reconciliation: zero findings.
- All demonstration clients closed.
- Dependency integrity passed.
- No implementation changes or new regression cases.
- No new dependencies or coding-agent invocations.

Additional database abstraction is not justified by current
consumer requirements.

## Lesson 6.6.4: Reusable browser response synchronization

Status: Implemented and verified.

REUSE-003 resolved through expect_get_response in
exercises/gad/responses.py.

Four existing operations reuse the synchronization helper:
- SearchControls.submit.
- ArticlesPage pagination.
- BooksPage sorting.
- BooksPage detail navigation.

The helper registers the response expectation before invoking
the caller-owned action and returns the matched response.

The existing matches_get predicate remains unchanged.

Preserved behavior:
- HTTP method, status, origin and endpoint matching.
- Required query parameter matching.
- Search origin capture before input modification.
- Action ordering and timeout propagation.
- Domain-specific locators and operations.
- Caller-owned browser resources.
- Existing POST response synchronization.

Verification:
- Thirteen new permanent regression cases.
- Targeted regression: 73/73 in 3.17 seconds.
- Live GAD cross-browser regression: 53/53 in 283.25 seconds.
- Total targeted executions: 126/126.
- Default inventory: 2256 tests.
- Disposable environment cleanup verified.
- Dependency integrity passed.
- No universal page base class introduced.
- No new dependencies or coding-agent invocations.

## Lesson 6.6.5: Data-driven adapters and interoperability

Status: Existing implementation accepted without modification.

REUSE-004 verified through source review, targeted regression
and a direct-versus-integrated execution experiment.

The existing CSVTestCase adapter, TestRunner, TestReporter
and orchestrator interfaces remain unchanged.

Verification:
- Six CSV and data-driven regression modules.
- Targeted regression: 85/85 in 6.94 seconds.
- Mixed-verdict dataset: one passed and two failed scenarios.
- Mixed-verdict pass rate: 33.33 percent.
- Mixed-verdict exit code: 1.
- Successful dataset: one passed scenario.
- Successful dataset exit code: 0.
- Direct and integrated normalized results identical.
- Result identities, descriptions, statuses, durations and
  messages preserved.
- Summary counts verified.
- No actual HTTP requests performed by the experiment.
- Temporary datasets automatically cleaned.
- Dependency integrity passed.
- No implementation changes or new permanent regression cases.
- No new dependencies or coding-agent invocations.

Additional adapter abstractions are not justified by current
consumer requirements.

## Lesson 6.6.6: Final integration and verification

Status: Pre-merge integration accepted.

Final finding dispositions:
- REUSE-001: resolved through shared local HTTP session creation.
- REUSE-002: existing database factory accepted.
- REUSE-003: resolved through shared GET response synchronization.
- REUSE-004: existing data-driven adapter accepted.
- REUSE-005: deferred because additional response-processing
  abstraction is not justified by demonstrated consumer needs.

Final architecture:
- Two focused reusable helpers introduced.
- Six existing HTTP consumers migrated.
- Four existing browser operations migrated.
- Existing database and data-driven interfaces preserved.
- Existing resource ownership boundaries preserved.
- No universal base classes or package relocation.
- Seventeen new permanent default regression cases.
- No new dependencies.

Integration verification:
- Baseline default inventory: 2239 tests.
- Final default inventory: 2256 tests.
- Sequential default regression: 2256/2256 in 174.98 seconds.
- Four-worker staging regression: 2256/2256 in 173.44 seconds.
- Live GAD cross-browser regression: 53/53 in 150.55 seconds.
- Final integration executions: 4565/4565.
- Previous targeted executions: 1300/1300.
- Cumulative pre-merge executions: 5865/5865.
- Parallel compatibility verified.
- Significant parallel performance improvement not demonstrated.
- Disposable environment cleanup verified.
- Dependency integrity passed.
- No known outstanding regression failures.
- No coding-agent invocations.

The mandatory security gate remains scheduled for the transition
from Lesson 6.7 to Lesson 6.8.
