# Chapter 8 - CI/CD Architecture

## Existing Infrastructure Inventory

Date: 2026-12-18.
Lesson: 8.1.1.
Baseline: 860a1b7.

### Repository infrastructure

- No committed GitHub Actions workflows.
- No historical GitHub Actions workflow runs.
- Main branch protection not enabled.
- No repository rulesets returned.
- GitHub CLI unavailable on the development workstation.
- Existing Dockerfile and build-context exclusions.
- Digest-pinned Playwright 1.65.3 base image.
- Multi-stage dependency and runner image build.
- Existing 46 pinned Python requirements.
- Default pytest discovery restricted to tests/.
- Existing GAD Compose configuration.
- Existing CI/CD readiness contract.

### Repository Actions configuration

Verified through repository settings screenshots:

- Actions enabled.
- All actions and reusable workflows allowed.
- Full-length commit SHA enforcement disabled.
- Check, workflow, status, artifact and log retention:
  90 days.
- Fork PR approval required for first-time contributors.
- Default GITHUB_TOKEN permissions:
  read repository contents and packages.
- Actions permitted to create and approve pull requests.

These settings represent the initial inventory, not the
approved CI security configuration.

Configuration decisions and changes belong to Lesson 8.1.4.

### Existing execution interfaces

- Native sequential default regression.
- Native parallel default regression.
- Containerized default regression.
- Native sequential GAD integration.
- Dependency integrity verification.
- Python compilation.
- Structured reporting and failure evidence.
- Image security inspection and vulnerability scanning.

See github-actions-readiness.md for exact execution
commands, resource budgets and acceptance requirements.

### DevOps reference pipeline

Read-only reference: hello-world-gitops/Jenkinsfile.

Existing stages:

1. Checkout.
2. Docker image build.
3. Trivy security scan.
4. Registry publication.
5. GitOps configuration update.

Reuse checkout, build, scanning and failure-gate patterns.

Do not reuse the CRITICAL-only vulnerability gate,
registry publication or GitOps writeback.

The QA framework requires independent functional
acceptance and strict HIGH/CRITICAL security assessment.

### Inventory conclusion

Existing framework and container execution interfaces
provide the foundation for CI implementation.

Hosted runner execution, workflow behavior, artifact
publication and automated security gates remain unqualified.

No new workflows, dependencies or repository settings
changes are required during this inventory.

## Workflow Lifecycle, Events, Jobs and Runners

Lesson: 8.1.2.

- Repository events initiate workflow runs.
- Workflows define jobs, steps and execution conditions.
- Steps normally execute sequentially within one job.
- Independent jobs may execute concurrently.
- Job dependencies are expressed through needs.
- Standard GitHub-hosted VM jobs use fresh environments.
- Separate jobs do not implicitly share files, installed
  dependencies or locally built Docker images.
- Cross-job data transfer requires an explicit contract.
- Dependency caches do not replace validated artifacts.
- Workflow event and checked-out revision identities
  must be recorded.
- Push and pull request events have distinct semantics.
- Manual workflow dispatch requires workflow availability
  on the default branch.
- Privileged pull request target execution is outside
  the initial workflow scope.
- Test process failure must remain visible to CI.
- Reporting and cleanup must not mask execution failure.

Runner selection and final job topology remain subject
to Lesson 8.1.3 architecture evaluation.

No executable workflow has been introduced.

Official references:

- https://docs.github.com/en/actions/get-started/understand-github-actions
- https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- https://docs.github.com/en/actions/concepts/runners/github-hosted-runners

## Runner Selection and Execution Topology

Lesson: 8.1.3.

### Selected runner

Standard GitHub-hosted ubuntu-24.04 x64.

Published public-repository runner specification:

- Four CPUs.
- 16 GB RAM.
- 14 GB SSD storage.
- Standard hosted runner usage available without
  additional runner charges for public repositories.

The explicit Ubuntu version aligns with the existing
Noble-based Playwright runner environment.

The hosted runner image itself is not immutable.
Record actual runtime environment characteristics
during qualification.

### Rejected and deferred alternatives

- ubuntu-latest: avoid unnecessary OS-version drift.
- ubuntu-slim: insufficient CPU for the existing
  qualified two-worker configuration.
- Windows hosted runner: deferred until justified.
- Self-hosted runner: unnecessary maintenance and
  security overhead for the initial architecture.
- Larger paid runners: no demonstrated requirement.

### Selected execution topology

Three independently provisioned hosted jobs:

1. Native regression.
2. Container build, regression and security assessment.
3. Native-host sequential GAD regression.

Independent jobs may execute concurrently.

Keep the container build, regression and image scan
within the same job initially.

Verify that functional regression and security
assessment use the same immutable image identity.

Preserve independent functional and security outcomes.
A functional failure must not silently suppress scanning
of a successfully built image.

Do not require external image publication or
cross-job Docker image transfer.

### Initial resource configuration

- Native regression: two xdist workers.
- Container regression: two xdist workers.
- Container CPU ceiling: two CPU equivalents.
- Container memory ceiling: 3 GiB.
- Additional container swap: disabled.
- Container shared memory: 512 MiB.
- Container default regression: isolated networking.
- GAD: sequential native-host execution.
- GAD browsers: Chromium, Firefox and WebKit.

Measure hosted runtime characteristics, available
storage, provisioning duration and resource usage
before confirming hosted execution suitability.

Preserve applicable Windows-specific verification
when platform-sensitive behavior changes.

Hosted execution remains unqualified.

Final workflow triggers, permissions, timeout budgets,
artifact policies and required integration checks
remain subject to subsequent lesson acceptance.

Official reference:

https://docs.github.com/en/actions/reference/runners/github-hosted-runners

## Trust Boundaries, Permissions and Pipeline Design

Lesson: 8.1.4.

### Verified repository configuration

- GitHub Actions enabled.
- Selected actions and reusable workflows policy.
- Full-length action commit SHA enforcement enabled.
- Broad GitHub-owned action category disabled.
- Marketplace verified creator category disabled.
- Explicit external action allowlist:
  - actions/checkout@*
  - actions/setup-python@*
- Repository retention: 30 days.
- Fork PR approval required for all external contributors.
- Default workflow token permissions: read-only.
- Automated pull request creation and approval disabled.

Repository configuration verified through authenticated
GitHub CLI REST API responses.

### Workflow security requirements

- Initially restrict workflow triggers to the trusted
  qualification feature branch.
- Specify explicit minimum permissions.
- Disable persistent checkout credentials.
- Verify action sources and immutable commit references.
- Do not introduce repository secrets.
- Do not use pull_request_target.
- Do not interpolate untrusted event data into shell commands.
- Do not introduce automatic repository mutations.
- Preserve independent functional and security outcomes.
- Preserve native execution exit codes.
- Use explicit runtime and resource limits.

### Diagnostic and artifact boundaries

- Treat hosted CI logs as public disclosure boundaries.
- Qualify safe output before enabling hosted regression.
- Do not print credentials or arbitrary environment dumps.
- Do not publish raw authenticated captures.
- Do not enable artifact publication before qualification.
- Review additional actions before expanding the allowlist.
- Establish explicit approved artifact retention during
  Lesson 8.5.

### Administrative tooling

GitHub CLI 2.108.0 installed and authenticated on the
Windows development workstation.

Repository settings can now be managed and verified
through authenticated REST API requests.

Existing Git remote connectivity verified.

Branch protection and required CI checks remain
deferred until Lesson 8.7.4.

No executable workflow has been introduced.

## Architecture Review and Acceptance

Lesson: 8.1.5.
Date: 2026-12-18.

Status: Architecture accepted; hosted implementation pending.

### Accepted architecture

- Standard GitHub-hosted ubuntu-24.04 x64 runners.
- Independent native, container and GAD jobs.
- Colocated container build, regression and image scanning.
- Existing execution commands and resource budgets retained.
- Sequential GAD execution preserved.
- Independent functional and security outcomes.
- Restricted action allowlist and immutable action references.
- Minimum workflow permissions and no repository secrets.
- Public CI diagnostic and artifact disclosure boundaries.
- Gradual workflow qualification before required CI checks.

### Implementation order

1. Introduce a restricted hosted runner inspection workflow.
2. Qualify Python and Playwright provisioning.
3. Qualify native hosted regression.
4. Qualify containerized regression.
5. Qualify hosted sequential GAD.
6. Qualify structured reporting and artifact transfer.
7. Implement strict image security enforcement.
8. Establish final integration and required checks.

### Acceptance boundaries

- Hosted execution has not yet been qualified.
- No executable workflow exists.
- Automated artifact publication remains unqualified.
- Image security acceptance remains blocked under issue #80.
- ARCH-008 remains open.
- Required CI checks remain deferred.
- Chapter 7 historical regression evidence remains valid
  for unchanged executable inputs.

Proceed to Lesson 8.2.1 after Lesson 8.1 integration.

## Unified Pipeline Orchestration

Lesson 8.7.1 introduces `Agentic QA CI` in
`.github/workflows/qa-ci.yml`. It runs only for pushes to
`feature/lesson-8.7`. Each of the three independent jobs uses
a standard GitHub-hosted Ubuntu 24.04 AMD64 runner, verifies
the source revision and environment, and retains the
qualification workflows' SHA-pinned actions and read-only
permissions. The original qualification workflows retain
their existing triggers.

| Job | Execution and prerequisites | Provisional timeout |
| --- | --- | --- |
| `native-regression` | Runs the qualified two-worker regression. Reporting compilation requires verified Python dependencies. Each local reporting control requires successful reporting compilation and an active run, so a failed regression or another failed reporting control does not suppress it. | 60 minutes |
| `container-regression-security` | Builds one local Linux AMD64 image. The source verification step publishes the immutable ID after image identity, committed source, and inspection cleanup checks pass. Container regression and all production security consumers use that ID. | 60 minutes |
| `gad-integration` | Runs the qualified native-host GAD regression sequentially across Chromium, Firefox, and WebKit with local Docker, dataset restoration, and ownership-aware cleanup. | 30 minutes |

Trivy provisioning starts after successful image and source
verification even if container regression fails. Scanner
verification, database acquisition, and discovery depend on
successful upstream security steps. Controlled security
qualification and production policy evaluation each depend on
verified discovery. A failed control leaves the production
gate free to evaluate otherwise valid evidence. The explicit
`!cancelled()` checks let those steps run after earlier
failures while stopping them on cancellation.

Regression, reporting, infrastructure, controlled security,
and production policy outcomes remain visible at their own
steps. The production gate retains exit codes `0`, `1`,
and `42`. Raw reports and diagnostics stay local to their
runner. The pipeline has no cross-job image transfer, external
artifact upload, registry publication, deployment, or GitOps
writeback.

The initial implementation awaits hosted qualification.
Main and pull request triggers, required checks, and
repository rules remain deferred. Issue #80 and ARCH-008
remain open.

## Pull Request and Main Branch Triggers

Lesson 8.7.2 extends the unified workflow to support
pushes to main and pull requests targeting main.

Pull request activities: opened, synchronize and reopened.

The temporary feature/lesson-8.7 push trigger remains
available during pipeline qualification.

Each job verifies the permitted event and source ref,
the exact GITHUB_SHA checkout and clean working tree.

Pull request execution targets the simulated merge revision.
Privileged pull_request_target execution remains prohibited.

All existing execution, security, ownership and reporting
contracts are preserved.

Hosted feature push execution is qualified.
Actual hosted pull request and main push execution remain
subject to final integration verification.

The temporary feature push trigger must be retired before
final Chapter 8 integration to avoid duplicate execution.

## Timeouts, Concurrency and Execution Efficiency

Lesson 8.7.3 introduces workflow-level concurrency groups
and evidence-informed execution budgets.

Superseded feature and pull request executions are configured
for cancellation within their respective source-ref groups.

Main branch executions use unique run-specific groups and
are not automatically cancelled by subsequent main pushes.

The three hosted jobs remain independent and parallel.

Job timeout budgets:

- Native regression and reporting: 45 minutes.
- Container regression and security: 55 minutes.
- Sequential GAD integration: 30 minutes.

Targeted provisioning, image build and reporting step
timeouts were adjusted without changing functional regression
or security-specific timeout contracts.

No caching or increased worker counts were introduced.

Cancellation does not establish successful verification.
Forced cancellation does not guarantee normal cleanup completion.

Normal hosted execution was qualified under the revised
budgets. Actual supersession and deliberate timeout
enforcement remain unqualified.

## Required Checks and Merge Governance

Lesson 8.7.4 establishes an active repository ruleset
protecting the main branch.

GitHub ruleset ID: 29989353.

Required checks:

- Native regression and local reporting.
- Container regression and image security.
- Sequential GAD integration.

All three checks must originate from the GitHub Actions
application, ID 15368.

Pull requests must be up to date with main.
Only regular merge commits are permitted.

Force pushes, main branch deletion and administrator bypass
are prohibited.

Zero mandatory approving reviewers are configured for
single-maintainer operation. Independent source review
and explicit human merge authorization remain mandatory.

Unresolved review conversations prevent merging.
Stale review approvals are dismissed after reviewable changes.

The ruleset does not affect feature branches.

Functional qualification does not override the production
security gate. A failing required security check prevents
successful integration into main.

No security exceptions or bypass mechanisms are approved.

Ruleset configuration and main branch protection are verified.
Actual pull request enforcement remains subject to
end-to-end verification in Lesson 8.7.5.

## End-to-End Pull Request Verification

Lesson 8.7.5 retires the temporary feature branch push trigger
and restricts permanent execution to main pushes and pull
requests targeting main.

All three source identity guards reject feature branch
push references.

Pull request #89 and workflow run 50506353393 qualified
actual pull request execution against the simulated merge
revision.

Native regression, container regression, sequential GAD
integration, structured reporting and controlled security
qualification passed.

The production security gate returned exit code 42 for
14 HIGH vulnerability records.

All three required checks completed. GitHub reported
the pull request as mergeable without source conflicts,
but blocked by merge governance.

The expected security-based merge restriction is verified.

No merge attempt, policy relaxation, exception or
administrator bypass was performed.

Successful main push execution remains pending final
integration and resolution of the blocking image findings.

SEC-IMG-001, issue #80, and ARCH-008 remain open.

## Source Integration and Image Security Acceptance

Lesson 8.7.6 separates the source CI decision from strict
acceptance of an evaluated runner image.

| Decision | Evidence and scope |
| --- | --- |
| Source integration eligibility | The three routine CI jobs must pass. The container job requires verified functional regression, infrastructure, discovery, controlled qualification, and a valid strict verdict with zero UNKNOWN findings. Verified HIGH or CRITICAL findings remain visible and may coexist with passing source CI. |
| Vulnerability assessment completion | The strict evaluator verifies the immutable image ID, database freshness and fingerprints, discovery integrity, and reconciliation of filtered blocking records. The source assessment consumes its in-process verdict with the original strict exit code, severity counts, and image ID. A warning and job summary identify blocked image acceptance. |
| Unconditional image security acceptance | `Agentic QA - Image Security Acceptance` is manually dispatched on `main` once the workflow revision is available on the default branch. The historical `feature/lesson-8.6` push qualification remains available. The workflow uses the direct strict gate with exit codes 0 for verified nonblocking results, 1 for invalid evidence or unresolved UNKNOWN without blockers, and 42 for verified HIGH or CRITICAL findings. |
| Future image promotion eligibility | Requires strict acceptance for the exact image proposed for promotion and a separately authorized promotion process. The manual workflow builds its own image, and its result applies to that verified image and database. |

Routine CI continues on `main` pushes and pull requests
targeting `main`. The container job builds once and uses the
same immutable image ID for regression and security. A
functional failure still permits assessment after verified
discovery. A controlled qualification failure rejects source
evidence even if the strict evaluator can reconcile the report.
Raw reports and diagnostics stay on the runner.

The revised workflows were independently qualified on 2026-12-19.

- PR #89 source CI run 50510032956: success.
- Required-check name updated with explicit authorization.
- Ruleset 29989353 remains active with three GitHub Actions
  required checks, strict up-to-date enforcement, regular merge
  commits and zero bypass actors.
- PR #89 merged with all ten feature commits preserved.
- Merge commit:
  829c3633da04f6b5f45610c50aee554a1da1a990.
- Main push source CI run 50511063228: success.
- Manual strict image security run 50512945763:
  expected failure at vulnerability enforcement, exit code 42.
- All controlled security scenarios passed.
- Fourteen HIGH vulnerability records remained verified.
- No external artifacts published.

The successful source CI result does not establish unconditional
image security acceptance. The strict workflow evaluates the
separately built image and its verified vulnerability database.

Chapter 8 technical acceptance is complete within the approved
scope. SEC-IMG-001, issue #80, and ARCH-008 remain open.
