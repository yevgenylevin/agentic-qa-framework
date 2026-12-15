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
