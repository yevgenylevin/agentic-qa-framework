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
