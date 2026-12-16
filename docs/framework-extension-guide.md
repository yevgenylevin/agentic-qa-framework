# Framework Extension Guide

## Purpose

Extend the existing framework through established interfaces
without introducing unnecessary abstractions, dependencies
or resource ownership changes.

## Extension points

| Extension | Location | Existing interface or pattern |
| --- | --- | --- |
| HTTP automation | exercises/api_testing/ | HttpClient and RetryPolicy |
| Local HTTP sessions | exercises/api_testing/http_client.py | create_local_session |
| API contract validation | exercises/api_testing/ | OpenApiResponseValidator |
| Database automation | exercises/database_testing/ | DatabaseClient and create_database_client |
| Browser page objects | exercises/gad/pages/ | Existing domain page objects |
| Browser synchronization | exercises/gad/responses.py | expect_get_response |
| Configuration | exercises/file_handling/ | Existing typed settings and loaders |
| Fixture composition | Suite-specific conftest.py | Native pytest dependency injection |
| Default test scenarios | tests/ | Deterministic local tests |
| GAD scenarios | integration_tests/gad/ | Sequential disposable integration |
| CSV execution | exercises/data_driven_framework/ | Existing adapters and orchestrator |
| Diagnostics and reporting | exercises/diagnostics/ | Validated events and safe reports |

## Dependency direction

- Entry points and fixtures compose reusable components.
- Scenarios consume fixtures and domain interfaces.
- Domain components receive managed clients and pages.
- Core components must not import tests or conftest.
- Output services must not own application resources.
- Prefer composition and demonstrated reuse.
- Avoid universal base classes and speculative abstractions.

## Adding a test scenario

1. Identify the correct suite and existing fixtures.
2. Define the starting state and expected business outcome.
3. Reuse existing domain and core components.
4. Keep assertions in the scenario.
5. Preserve independent test data and resource ownership.
6. Verify positive and negative behavior where relevant.
7. Run targeted regression and architecture checks.
8. Run mandatory full regression at the integration gate.

## Resource and data ownership

- Preserve existing fixture scopes.
- Keep mutable resources isolated between tests.
- Do not depend on execution order.
- Close dependent resources before their owners.
- Keep committed scenario definitions immutable.
- Preserve deterministic local execution.
- Preserve sequential GAD execution.
- Never mutate the GAD development environment.

## Configuration and security

- Reuse existing configuration resolution.
- Preserve explicit profile selection and precedence.
- Do not bypass fixture-owned safety restrictions.
- Keep credentials outside ordinary configuration projections.
- Preserve authenticated transport restrictions.
- Do not persist raw authenticated browser or API evidence.
- Use only approved structured diagnostics and artifacts.
- Preserve controller-owned reporting and storage isolation.
- Treat external artifact publication as deferred.

## Architecture enforcement

The existing tests/test_architecture_boundaries.py module
uses Python AST parsing to detect prohibited static imports
from exercises into test suites or conftest modules.

Verification on 2026-12-16:

- Architecture regression: 4/4 in 0.46 seconds.
- Preliminary direct import search: no matches.
- No prohibited static imports detected.

Dynamic imports, runtime re-exports and complete dependency
cycle detection are outside the current enforcement scope.

## Existing authoritative contracts

- [Target architecture](target-architecture.md)
- [Environment provisioning](environment-provisioning.md)
- [Fixture architecture](fixture-architecture.md)
- [Reusable components](reusable-components-contract.md)
- [Test data](test-data-contract.md)
- [GAD resource lifecycle](gad-resource-lifecycle.md)
- [Diagnostic architecture](diagnostic-architecture.md)
- [Safe reporting](safe-reporting-contract.md)
- [Report storage](report-storage.md)
- [Failure evidence](failure-evidence.md)
- [Issue management](issue-management.md)

This guide consolidates existing extension rules. It does
not replace the detailed contracts or expand their scope.

## Future consumers

Docker, CI/CD and controlled agentic execution must reuse
approved framework entry points and validated results.

Do not introduce alternative execution paths that bypass
configuration, resource ownership or diagnostic restrictions.
