# QA Runner Architecture Decision

Date: 2026-12-17.
Lesson: 7.1.4.
Baseline: e09f6af.

Status: Selected for implementation; runtime qualification pending.

## Selected base image

Registry: Microsoft Artifact Registry.
Image: mcr.microsoft.com/playwright/python.
Version tag: v1.65.3-noble.
Operating system family: Ubuntu 24.04.
Target platform: linux/amd64.

Registry index digest:

    sha256:480ed4660a817474a498c4d4f8cd58871a6d4354e57aa048d8ed53c3f2cc17f6

Selected AMD64 manifest digest:

    sha256:59cd210e49bfff2705f50a78ee85563b73f2e2f8875808533c69a3f8d83063f1

Expected base image reference:

    mcr.microsoft.com/playwright/python:v1.65.3-noble@sha256:59cd210e49bfff2705f50a78ee85563b73f2e2f8875808533c69a3f8d83063f1

The exact version tag, registry index and AMD64
manifest were verified using Buildx imagetools.

An ARM64 manifest exists but remains unqualified.

Registry metadata verification does not establish
runtime compatibility or successful image construction.

## Decision rationale

Use the official version-matched Playwright Python image
to reduce browser provisioning and Linux system-library
maintenance.

Install the existing pinned Python requirements separately.

Verify the actual Python interpreter version, package
integrity, browser executable availability and successful
browser launches during runner qualification.

Python 3.12 remains the intended interpreter family.
Any patch-version difference from the Windows baseline
must be recorded and verified.

Preserve Chromium, Firefox and WebKit support.

## Alternatives considered

### Custom compatible Linux image

A Python 3.12 Debian or Ubuntu-based image with explicit
Playwright browser and system dependency installation.

Retained as a fallback if the selected official image
cannot satisfy the existing dependency and execution
contracts.

Not selected initially because it would increase
browser provisioning and system-library maintenance.

### Alpine-based image

The DevOps reference uses Python Alpine.

Its dependency-layer ordering remains reusable.
Its base image is rejected for this runner because
Playwright Firefox and WebKit browser builds require
a supported glibc-based environment.

### Native execution

Retained as an existing supported execution model.

Native provisioning alone does not satisfy the
containerized runner objective.

## Build and execution constraints

- Preserve existing pinned Python dependencies.
- Reuse existing QA entry points and fixtures.
- Target Linux AMD64 explicitly.
- Keep developer virtual environments out of the image.
- Exclude credentials and private diagnostic artifacts.
- Preserve native execution.
- Evaluate non-root execution and browser sandbox behavior.
- Do not require privileged containers or Docker socket mounts.
- Preserve secure reporting and resource ownership.
- Keep GAD execution conditional on separate qualification.
- Do not introduce cross-repository runtime dependencies.

## Deferred qualification

- Base image runtime inspection.
- Python and browser compatibility.
- Build-context exclusions.
- Image build and reproducibility.
- Non-root execution and shared memory configuration.
- Regression parity.
- Image vulnerability scanning.

No image was downloaded or built during this decision.
No runtime code or dependencies were changed.

## References

- https://playwright.dev/python/docs/docker
- https://mcr.microsoft.com/

## Architecture Acceptance and Implementation Handoff

Accepted on 2026-12-17.

### Execution contract

- Preserve native Windows execution.
- Preserve existing pytest entry points and options.
- Initially qualify the default regression on Linux AMD64.
- Keep the default regression independent of Docker access.
- Preserve native-host sequential GAD execution.
- Keep containerized GAD conditional on separate qualification.
- Retain historical WSL2 evidence within its verified scope.
- Do not claim ARM64 or hosted CI compatibility.

### Implementation constraints

- Establish effective build-context exclusions before
  the first full repository image build.
- Exclude virtual environments, credentials, recovery
  records and private diagnostic artifacts.
- Preserve the existing pinned requirements and fixture
  ownership contracts.
- Do not require privileged execution or Docker socket access.
- Evaluate non-root execution, browser sandbox compatibility
  and private shared-memory sizing.
- Preserve native process exit status.
- Preserve approved reporting and artifact security.
- Do not introduce DevOps repository runtime dependencies.

### Implementation order

1. Establish the runner Dockerfile and safe build context.
2. Verify Python, pinned dependencies and browser compatibility.
3. Qualify image construction, caching and reproducibility.
4. Qualify networking and GAD topology where feasible.
5. Verify storage, configuration and security boundaries.
6. Qualify containerized regression execution.
7. Evaluate image security and vulnerability scanning.
8. Complete integration and CI/CD handoff.

### Pre-merge verification

- Default regression: 2580 passed, 5 skipped in 402.82 seconds.
- GAD browser matrix: 53 passed in 157.40 seconds.
- All five platform-dependent skips reconciled.
- Dependency integrity passed.
- Python compilation passed.
- Git whitespace validation passed.
- No remaining disposable GAD containers.
- DevOps reference repository remains unchanged.

Architecture accepted for implementation.

This acceptance does not establish a qualified runner image
or close ARCH-008.
