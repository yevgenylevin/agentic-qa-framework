# Chapter 8 - CI/CD and GitHub Actions

Planning date: 2026-12-18.
Status: Approved; implementation not started.
Baseline: 4b45cce.

## Objectives

- Automate mandatory regression execution through GitHub Actions.
- Preserve existing native and container execution interfaces.
- Qualify hosted Linux execution independently.
- Preserve sequential GAD execution and resource ownership.
- Automate secure structured reporting and artifact handling.
- Implement and verify image security gates.
- Establish reliable pull request and integration checks.
- Address outstanding CI/CD requirements of ARCH-008.

## Accepted baseline

- Chapter 7 completed, merged and independently verified.
- Default collection: 2585 tests.
- Native Windows regression: 2580 passed, 5 expected skips.
- Linux AMD64 container regression: 2584 passed, 1 expected skip.
- Native sequential GAD browser matrix: 53 passed.
- Python 3.12 and Playwright 1.65.3.
- Existing 46 pinned Python requirements.
- Qualified container execution: 2 CPUs, 3 GiB memory,
  512 MiB shared memory and two xdist workers.
- Hosted execution remains unqualified.
- Issues #64, #65, #69 and #80 remain open.
- Strict image security acceptance remains blocked.

## Engineering constraints

- Reuse existing framework entry points and execution contracts.
- Do not duplicate framework orchestration inside CI.
- Preserve local development and targeted test execution.
- Apply the risk-based regression policy.
- Preserve independent functional and security outcomes.
- Do not use unrestricted authenticated capture.
- Treat public CI logs and artifacts as disclosure boundaries.
- Qualify safe output before enabling hosted regression.
- Use minimum workflow permissions.
- Prefer reviewed actions pinned to immutable commit SHAs.
- Do not execute untrusted pull request code with secrets
  or privileged credentials.
- Preserve sequential GAD execution.
- Do not mount Docker sockets inside QA runner containers.
- Do not bypass security gates.
- Do not approve vulnerability exceptions automatically.
- Avoid unnecessary paid services and dependencies.
- Preserve Git governance and coding-agent allowance policy.
- Preserve the DevOps reference repository as read-only.

## Lesson 8.1 - CI/CD Architecture and Strategy

### 8.1.1 - Existing CI/CD infrastructure inventory

Review existing workflows, repository configuration,
execution entry points and the DevOps reference pipeline.

### 8.1.2 - Workflow lifecycle, events, jobs and runners

Review GitHub Actions execution architecture, job isolation,
event semantics and failure propagation.

### 8.1.3 - Runner selection and execution topology

Evaluate hosted runner environments and select the native,
container and GAD execution topology.

### 8.1.4 - Trust boundaries, permissions and pipeline design

Define workflow permissions, action pinning, contribution
trust, logging boundaries and initial trigger restrictions.

### 8.1.5 - Architecture review and acceptance

Approve pipeline design, execution contracts, implementation
order and qualification requirements.

Acceptance:
An approved architecture exists before executable workflows
are introduced.

## Lesson 8.2 - Native Hosted Regression

### 8.2.1 - Initial workflow and hosted runner inspection

### 8.2.2 - Python and Playwright provisioning

### 8.2.3 - Dependency and compilation verification

### 8.2.4 - Default hosted regression and skip reconciliation

### 8.2.5 - Failure propagation and acceptance

Acceptance:
Native hosted regression is independently qualified.
Platform-specific outcomes and safe CI output are verified.

## Lesson 8.3 - Containerized Regression

### 8.3.1 - Automated runner image build

### 8.3.2 - Image identity and committed source verification

### 8.3.3 - Container regression and resource budgets

### 8.3.4 - Build caching and reproducibility

### 8.3.5 - Container CI qualification

Acceptance:
An identified runner image builds from committed source
and executes regression within qualified resource limits.

## Lesson 8.4 - GAD Integration

### 8.4.1 - Hosted Docker environment qualification

### 8.4.2 - GAD provisioning and readiness

### 8.4.3 - Sequential cross-browser regression

### 8.4.4 - Failure handling and resource cleanup

### 8.4.5 - GAD CI qualification

Acceptance:
Hosted GAD execution is independently verified without
weakening networking, dataset or ownership safeguards.

## Lesson 8.5 - Reporting and Artifacts

### 8.5.1 - Structured report consumption

### 8.5.2 - Publication manifest and integrity validation

### 8.5.3 - Secure artifact transfer

### 8.5.4 - Failure evidence and retention

### 8.5.5 - Reporting acceptance

Acceptance:
Only validated, approved run-owned artifacts are published.
Test outcomes remain independent of publication outcomes.

## Lesson 8.6 - Security and Quality Gates

### 8.6.1 - Automated Trivy provisioning

### 8.6.2 - Database freshness and image identity

### 8.6.3 - Vulnerability policy enforcement

### 8.6.4 - Controlled security and infrastructure failures

### 8.6.5 - Security gate acceptance

Acceptance:
The image security assessment is automated and fails closed.
Unresolved blocking findings remain visible and actionable.

## Lesson 8.7 - Final Integration

### 8.7.1 - Complete pipeline orchestration

### 8.7.2 - Pull request and main branch triggers

### 8.7.3 - Timeouts, concurrency and execution efficiency

### 8.7.4 - Required checks and merge governance

### 8.7.5 - End-to-end pipeline verification

### 8.7.6 - Final integration and Chapter 8 closure

Acceptance:
Qualified CI workflows provide reliable regression and
security outcomes under existing repository governance.
Outstanding acceptance limitations remain explicit.

## Cross-repository reuse

Approved read-only reference:

https://github.com/yevgenylevin/hello-world-gitops

Local reference: ../hello-world-gitops

Reuse applicable checkout, build, scanning and quality-gate
patterns from the DevOps pipeline.

Do not introduce registry publication, deployment, GitOps
writeback or mandatory cross-repository dependencies.

## Professional tooling

Core:
GitHub Actions, Python, Pytest, Playwright, Docker and Trivy.

Complementary:
Workflow validation and static analysis tooling,
subject to justified selection.

Familiarity:
Jenkins and alternative CI/CD platforms.

Not required:
Repeated Jenkins implementation, Kubernetes, Helm,
Argo CD or production deployment infrastructure.

## Verification strategy

- Use targeted regression during implementation.
- Automate applicable mandatory regression gates.
- Independently qualify hosted environments.
- Preserve expected platform-specific skip behavior.
- Exercise controlled failures and exit-code propagation.
- Distinguish functional, infrastructure, reporting
  and security failures.
- Avoid redundant successful regression executions.
- Preserve independent remote verification.
- Introduce required checks only after qualification.
- Retain explicit unresolved security findings.

## References

- github-actions-readiness.md
- chapter-7-acceptance.md
- docker-image-security.md
- execution-readiness.md
- safe-reporting-contract.md
- report-storage.md
- failure-evidence.md

External references reviewed on 2026-12-18:

- https://automation.co.il/qa-automation-ai/
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- https://docs.github.com/en/actions/reference/security/secure-use
- https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts

## Planning checkpoint

Planned lessons: 7.
Planned sublessons: 36.
Completed sublessons: 0.

Next: Lesson 8.1.1 - Existing CI/CD Infrastructure Inventory.
