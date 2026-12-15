# Fixture Architecture and Dependency Management

## Baseline

Reviewed on 2026-12-15 at commit d42a51a.

The framework uses native pytest fixture composition and the
Playwright pytest plugin. No additional dependency injection
framework is required.

## Shared fixture inventory

| Location | Session | Module | Function |
| --- | ---: | ---: | ---: |
| Root conftest.py | 1 | 0 | 1 |
| tests/conftest.py | 0 | 1 | 11 |
| integration_tests/gad/conftest.py | 2 | 0 | 8 |
| Total | 3 | 1 | 20 |

The inventory excludes built-in, third-party and module-local
test fixtures.

## Dependency direction

- Test scenarios consume fixtures and reusable domain interfaces.
- Fixtures compose configuration, clients and resource owners.
- Core components do not depend on test modules or fixture imports.
- Lifecycle behavior remains owned by the resource components.
- Fixture scopes must reflect ownership and isolation requirements.
- Avoid introducing implicit dependencies through unnecessary
  autouse fixtures.

## Default suite

- OpenAPI validation remains module-scoped.
- API servers and mutable clients remain function-scoped.
- API client factories close clients before server shutdown.
- Persistent inventory tests own their temporary database.
- SQL observers use independent read-only connections.
- In-memory and file-backed database clients remain isolated.
- Deterministic fixtures remain independent of ambient profiles.

## GAD integration suite

- The disposable environment and verified dataset are session-owned.
- The dataset readiness guard runs before each test.
- Mutable accounts and browser contexts remain function-owned.
- Authenticated browser and API resources close before restoration.
- API-only scenarios do not require browser initialization.
- Browser-backed scenarios reuse the applicable session browser.
- GAD remains sequential because it shares mutable infrastructure.
- Existing recovery and resource ownership restrictions remain intact.

## Shared configuration

The root conftest integrates resolved browser settings through
existing Playwright fixtures. It also rejects selected GAD tests
before parallel worker scheduling.

Preserve existing fixture interfaces and capture restrictions.

## Verification baseline

- Default collection: 2225 tests.
- Explicit GAD browser matrix: 52 tests.
- No direct core-to-test imports found by the initial static search.
- Representative API, Playwright and GAD fixture dependencies reviewed.
- Planned setup and teardown sequences inspected.
- Intentional GAD fixture imports in infrastructure fault tests retained.

Collection and execution plans do not establish successful runtime
cleanup. The initial import search does not prove the complete
dependency graph is cycle-free.

## Inspection commands

    python -m pytest --fixtures -q tests
    python -m pytest --fixtures-per-test -q tests/test_playwright_lifecycle.py
    python -m pytest --setup-plan -q -n 0 tests/test_playwright_lifecycle.py
    python -m pytest --setup-plan -q -n 0 integration_tests/gad/test_smoke.py --browser chromium

Use targeted runtime tests to validate actual scope transitions,
isolation, failure handling and teardown behavior.

## Fixture scope and isolation contract

Validated on 2026-12-15.

- Choose fixture scope according to resource ownership,
  mutation risk and isolation requirements.
- Reuse expensive infrastructure without sharing mutable
  test-owned state.
- Keep mutable API applications, clients, database connections
  and browser contexts function-scoped.
- Retain module-scoped OpenAPI validation.
- Preserve session-owned GAD infrastructure and dataset guards.
- Do not increase fixture scope solely to reduce execution time.
- Do not depend on test execution order.

A temporary scope experiment reproduced cross-test state
contamination with a module-scoped mutable list. Changing
the fixture to function scope resolved the failure without
modifying either test.

Runtime verification:

- API, database and Playwright regression: 24/24.
- Reverse-order API workflow execution: 2/2.

Existing fixture scopes are retained. These targeted results
establish isolation for the exercised scenarios, not every
possible test ordering.

## Dependency injection and fixture composition

Validated on 2026-12-15.

- Use native pytest dependency resolution and fixture caching.
- Inject dependencies at the fixture composition boundary.
- Keep reusable components independent of pytest fixture imports.
- Preserve explicit HTTP session and authentication injection.
- Reuse existing configured database factories.
- Keep resource ownership with the appropriate lifecycle component.
- Close dependent resources before their dependencies.
- Preserve ExitStack ownership transfer and partial failure handling.
- Avoid introducing a separate dependency injection framework.

A temporary experiment demonstrated shared dependency identity
within a test, independent state between tests and reverse-order
teardown.

Runtime verification:

- Dependency injection experiment: 2/2.
- Authentication and GAD infrastructure regression: 116/116.

Existing fixture composition is retained. No implementation
changes were justified by the observed results.

## Direct import regression check

`tests/test_architecture_boundaries.py` parses Python files recursively under
`exercises/` using the standard-library AST. It reports imports from the
top-level `tests` and `integration_tests` packages and imports with an exact
`conftest` component, including qualified modules and `from` imports that name
`conftest` as a possible submodule. Relative imports are resolved from the
source file's package under `exercises/`. Failures list the repository-relative
path, line number and import name.

The check covers static `import` and `from` statements. Dynamic imports such
as `importlib.import_module()` and `__import__()`, runtime re-exports and
complete dependency-cycle detection are outside its scope. The intentional
fixture imports in `tests/test_gad_infrastructure.py` are outside the scanned
tree.

## Worker isolation and cross-platform compatibility

Validated on 2026-12-15 at commit a4d2c93.

- Session-scoped fixtures are cached independently per xdist worker.
- Process isolation does not guarantee external resource isolation.
- Default tests support explicit parallel execution.
- GAD remains sequential because it shares mutable infrastructure.
- Preserve controller-resolved settings across worker processes.
- Preserve worker rejection before GAD resource provisioning.

A temporary two-worker experiment using --dist=each verified
one session fixture initialization per worker and four successful
test executions across two independent processes.

Cross-platform verification:

- Windows architecture and worker regression: 12/12.
- Ubuntu WSL2 architecture and worker regression: 12/12.
- Ubuntu WSL2 live Chromium GAD smoke: 9/9.

Existing fixture composition and worker restrictions are retained.
The established provisioning environments were reused.

Native Linux hosts, ARM, hosted CI and containerized runners
remain outside the verified platform scope.
