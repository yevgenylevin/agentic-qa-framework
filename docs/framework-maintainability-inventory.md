# Framework Maintainability Inventory

## Baseline

- Date: 2026-12-16.
- Baseline commit: 0537cf5.
- Lesson: 6.9.1.
- Default collection: 2583 tests.
- Previous accepted regression: 2578 passed, 5 skipped.

## Dependency inventory

| Component | Observed version |
| --- | --- |
| Python | 3.12.1 |
| pip | 26.3 |
| Playwright Python package and CLI | 1.65.3 |
| Playwright bundled driver | 1.65.2 |
| pytest | 9.1.0 |
| pytest-playwright | 0.10.0 |
| pytest-xdist | 3.9.0 |
| Docker CLI | 28.5.2 |
| Docker Compose | 2.40.3-desktop.1 |
| Node.js | 24.19.0 |
| npm | 11.17.0 |

Dependency integrity passed. The installed packages reported
by pip freeze match requirements.txt.

Chromium, Firefox and WebKit are installed.
The previously observed Playwright package and driver version
difference does not currently require corrective action.

## Repository boundaries

- exercises/: reusable framework components and learning exercises.
- tests/: default deterministic regression suite.
- integration_tests/: explicitly selected integration suites.
- tools/: complementary tooling and infrastructure.
- docs/: architecture and operational documentation.
- requirements.txt: pinned Python environment.
- pytest.ini: default test discovery.
- conftest.py: shared pytest integration.
- tools/swagger/package-lock.json: separate Node dependency lock.
- tools/gad/compose.yaml: GAD infrastructure definition.

## Maintainability findings

| ID | Finding | Planned disposition |
| --- | --- | --- |
| MAINT-001 | Provisioning documentation contains historical lesson-specific instructions | Generalize in 6.9.2 |
| MAINT-002 | Mandatory and optional prerequisite boundaries need clarification | Address in 6.9.2 |
| MAINT-003 | Current baseline requires fresh-checkout qualification | Verify in 6.9.2 |
| MAINT-004 | Extension guidance is distributed across architecture documents | Consolidate in 6.9.3 |
| MAINT-005 | CI and controlled agent execution remain future consumers | Review readiness in 6.9.5 |

These are inventory observations, not confirmed software defects.

## Decisions

- Preserve the existing Python dependency pins.
- Preserve the separate optional Swagger dependency lock.
- Preserve default test discovery and sequential GAD execution.
- Retain the current repository package structure.
- Do not introduce additional packaging without a demonstrated need.
- Keep the DevOps reference repository read-only.
- Do not implement GitHub Actions in this lesson.
- Preserve diagnostic security and artifact ownership contracts.

## Verification boundaries

Windows and Ubuntu WSL2 have historical qualification evidence.
The current baseline has not yet been verified through a fresh checkout.

Native Linux, containerized runners and hosted CI remain unqualified.

The inventory introduces no runtime changes or new dependencies.
