# Chapter 7 - Docker and Containerized QA Execution

Planning date: 2026-12-16.
Status: Planned; implementation not started.
Baseline: 384740f.

## Objectives

- Establish reproducible and portable QA execution environments.
- Preserve existing native execution interfaces.
- Qualify containerized regression execution.
- Preserve resource ownership and diagnostic security.
- Prepare the framework for GitHub Actions integration.
- Address the Docker portion of ARCH-008.

## Accepted starting baseline

- Chapter 6 completed, merged and independently verified.
- Default collection: 2585 tests.
- Default regression: 2580 passed, 5 platform-dependent skips.
- GAD browser matrix: 53/53 passed.
- Windows 11 execution verified.
- Historical Ubuntu 24.04 WSL2 qualification retained.
- Native Linux and containerized runners remain unqualified.
- Python 3.12.1 and Playwright 1.65.3.
- Existing 46 pinned Python dependencies.
- Docker Engine 28.5.2.
- GAD 2.9.0, pinned by immutable image digest.
- Issues #64, #65 and #69 remain open.

## Scope and engineering constraints

- Reuse existing framework entry points and fixtures.
- Do not duplicate the framework inside a container.
- Preserve Docker-independent default regression.
- Preserve sequential GAD execution.
- Preserve existing GAD ownership and recovery contracts.
- Preserve safe reporting and artifact publication contracts.
- Do not enable unrestricted authenticated capture.
- Do not expose GAD to public networks.
- Do not mount the Docker socket by default.
- Do not require privileged runner containers.
- Do not introduce unnecessary paid services.
- Do not introduce dependencies without justification.
- Do not modify the DevOps reference repository.
- Keep both portfolio repositories independently executable.
- Preserve existing Git and issue management governance.
- Defer formal knowledge assessments until portfolio completion.

## Lesson 7.1 - Docker Architecture and QA Execution Strategy

### 7.1.1 - Existing Docker infrastructure inventory

Review existing Compose configuration, GAD lifecycle,
recovery mechanisms, environment provisioning, dependency
contracts and DevOps reference implementations.

### 7.1.2 - Containers, images, layers and isolation

Review namespaces, resource isolation, writable layers,
image identity and the container execution lifecycle.
Avoid repeating previously demonstrated fundamentals.

### 7.1.3 - Host-based versus containerized QA execution

Compare execution models, prerequisites, networking,
resource ownership, portability and diagnostic boundaries.

### 7.1.4 - Runner image selection and architecture decision

Compare a version-matched official Playwright image,
a custom compatible Linux image and native provisioning.
Document the selected strategy and rejected alternatives.

### 7.1.5 - Architecture review and acceptance

Establish supported and conditional execution modes,
security boundaries and implementation order.

Acceptance:
A justified runner architecture and documented execution
contract exist before container implementation begins.

## Lesson 7.2 - Reproducible QA Runner Image

### 7.2.1 - Dockerfile instructions and build lifecycle

Establish the selected runner image build structure.

### 7.2.2 - Python and Playwright provisioning

Preserve pinned Python requirements and qualify compatible
browser binaries and Linux system dependencies.

### 7.2.3 - Build context, caching and dependency layers

Minimize build context and reuse dependency layers.
Exclude credentials, local environments, recovery records
and private diagnostic artifacts.

### 7.2.4 - Image pinning and reproducibility

Record base image identity, platform and dependencies.
Evaluate build size, caching and reproducibility.

### 7.2.5 - Runner image verification and integration

Verify dependency integrity, test collection, browser
startup and representative framework scenarios.

Acceptance:
The selected image builds and executes the existing
framework without relying on a developer's local venv.
Image and browser compatibility are demonstrated.
Native execution remains supported.

## Lesson 7.3 - Container Networking and Orchestration

### 7.3.1 - Bridge networking, DNS and port publishing

Understand service discovery and network isolation.

### 7.3.2 - Host and container loopback boundaries

Verify localhost behavior across host and container
network namespaces.

### 7.3.3 - Compose orchestration and health checks

Reuse existing Compose and readiness contracts.
Introduce additional orchestration only when justified.

### 7.3.4 - GAD topology and ownership constraints

Evaluate containerized GAD execution without bypassing
endpoint verification, resource ownership or recovery.
Retain native-host GAD execution if no suitable
containerized topology is qualified.

### 7.3.5 - Networking failure investigation and acceptance

Investigate unavailable services, incorrect endpoints,
readiness failures and unintended network exposure.

Acceptance:
Supported network paths are documented and verified.
GAD remains isolated and sequential.
Unsupported execution topologies remain unqualified.

## Lesson 7.4 - Storage, Configuration and Security

### 7.4.1 - Bind mounts, volumes and ephemeral storage

Evaluate filesystem ownership, persistence and isolation.

### 7.4.2 - Configuration injection and secret handling

Reuse existing configuration contracts.
Prevent credentials from entering image layers,
build arguments, logs and unauthorized artifacts.

### 7.4.3 - Non-root execution and privilege boundaries

Evaluate user identities, filesystem permissions,
browser sandbox compatibility and Docker access.

### 7.4.4 - Safe report persistence and retention

Preserve run identity, artifact ownership, permissions,
publication integrity and retention requirements.

### 7.4.5 - Security verification and integration

Use synthetic sentinels to verify image, configuration,
storage and reporting boundaries.

Acceptance:
The supported runner does not weaken Chapter 6 security.
Unauthorized captures and unsafe publication remain blocked.
Any remaining security limitations are explicit.

## Lesson 7.5 - Containerized Regression Execution

### 7.5.1 - Default sequential regression

Execute the existing default regression in the runner.

### 7.5.2 - Parallel execution and resource budgets

Qualify supported xdist execution under explicit CPU
and memory budgets. Measure execution time and stability.

### 7.5.3 - Browser matrix qualification

Verify Chromium, Firefox and WebKit compatibility.

### 7.5.4 - Conditional GAD execution qualification

Execute sequential GAD only through a qualified topology.
Otherwise retain and verify the native-host execution path.

### 7.5.5 - Host versus container regression parity

Reconcile collection, outcomes, skips, environment-specific
behavior, reporting and native process exit codes.

### 7.5.6 - Runner qualification and acceptance

Document supported execution modes and resource limits.

Acceptance:
Existing regression semantics are preserved.
Platform-specific differences have documented explanations.
No tests are weakened merely to obtain container parity.

## Lesson 7.6 - Image Security and Troubleshooting

### 7.6.1 - Image inspection and dependency provenance

Record image identity, installed dependencies and
relevant build provenance.

### 7.6.2 - Vulnerability scanning

Evaluate Trivy or a suitable alternative.
Verify licensing and availability before adoption.

### 7.6.3 - Vulnerability classification and scan policy

Define severity, applicability, exceptions, database
freshness and scanner failure handling.

### 7.6.4 - Container failure investigation

Investigate startup failures, timeouts, resource exhaustion,
browser failures and process exit status.

### 7.6.5 - Cleanup, recovery and security acceptance

Verify owned resource cleanup and interruption behavior.
Distinguish infrastructure failures from test failures.

Acceptance:
Image scanning and troubleshooting procedures are verified.
Unresolved findings are explicitly classified.
No unrelated containers or resources are removed.

## Lesson 7.7 - Final Integration and CI/CD Handoff

### 7.7.1 - Requirements and architecture reconciliation

Reconcile implementation with Chapter 7 requirements
and Chapter 6 acceptance boundaries.

### 7.7.2 - Reproducible clean-build verification

Verify the selected runner from a clean checkout and build.

### 7.7.3 - Full regression and security acceptance

Complete mandatory regression, dependency integrity,
source review, security and documentation gates.

### 7.7.4 - Supported execution mode matrix

Document verified host, container and browser combinations.
Retain explicit unsupported and deferred capabilities.

### 7.7.5 - GitHub Actions readiness contract

Document regression entry points, resource budgets,
scan requirements, safe artifact handling and exit codes.

Defer actual GitHub Actions workflows to Chapter 8.

### 7.7.6 - Final integration and Chapter 7 closure

Complete pull request, merge and post-merge verification
under existing repository governance.

Acceptance:
Chapter 7 is integrated and independently verified.
Chapter 8 has a defined execution and security contract.

## Architecture decision boundaries

The dedicated runner image remains subject to Lesson 7.1
architecture approval.

The preferred initial scope is a Linux amd64 runner for
the Docker-independent default regression suite.

Native-host sequential GAD remains supported.
Containerized GAD is conditional on separate qualification.

Do not weaken security or ownership controls solely to
achieve containerized execution.

A scanner may be introduced during Lesson 7.6.
Automated CI enforcement belongs to Chapter 8.

Kubernetes, Helm, Argo CD, GitOps writeback, registry
publication and distributed GAD are not required deliverables.

## Cross-repository reuse

Read-only reference:

https://github.com/yevgenylevin/hello-world-gitops

Local reference: ../hello-world-gitops

Reuse applicable dependency-layer ordering and build
patterns from the DevOps Dockerfile.

Do not blindly reuse its Alpine base image.
Browser compatibility determines the QA runner base.

Reuse relevant Jenkinsfile scanning and gate patterns
during subsequent CI/CD planning.

## Verification strategy

- Prefer targeted regression during implementation.
- Preserve mandatory lesson integration gates.
- Record platform-specific skips and their justification.
- Preserve process exit status independently of reporting.
- Verify report completeness, coverage and publication.
- Use controlled failure experiments for core QA behavior.
- Avoid redundant full regression without technical reason.
- Do not create issues for ordinary planned work.
- Track confirmed defects under existing issue governance.

## Curriculum references

Reviewed on 2026-12-16:

- https://automation.co.il/qa-ai-syllabus/
- https://docs.docker.com/build/building/best-practices/
- https://docs.docker.com/build/cache/optimize/
- https://docs.docker.com/build/building/secrets/
- https://docs.docker.com/engine/storage/bind-mounts/
- https://docs.docker.com/engine/containers/resource_constraints/
- https://playwright.dev/python/docs/docker
- https://playwright.dev/python/docs/browsers
- https://trivy.dev/docs/latest/

External curricula are coverage benchmarks, not evidence
of mastery or binding employer requirements.

## Existing architecture references

- chapter-6-acceptance.md
- architecture-migration-plan.md
- target-architecture.md
- environment-provisioning.md
- execution-readiness.md
- gad-resource-lifecycle.md
- safe-reporting-contract.md
- report-storage.md

## Planning checkpoint

Planned lessons: 7.
Planned sublessons: 37.
Completed Chapter 7 sublessons: 0.

No implementation, runtime changes, new dependencies,
container operations or coding-agent invocations occurred
during curriculum planning.

Next: Lesson 7.1.1 - Existing Docker infrastructure inventory.
