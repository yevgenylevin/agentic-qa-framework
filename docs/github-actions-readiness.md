# GitHub Actions Readiness Contract

Established: 2026-12-18.
Lesson: 7.7.5.

## Scope

This document defines the requirements for subsequent
GitHub Actions implementation.

Chapter 7 does not implement workflows, hosted execution,
automated artifact publication or deployment infrastructure.

Hosted runner qualification remains pending Chapter 8.

## Existing execution entry points

| Interface | Contract |
| --- | --- |
| python -m pytest -q -n 0 | Native default sequential |
| python -m pytest -q -n 2 --dist load | Default parallel |
| python -m pytest integration_tests/gad -n 0 -q | Native sequential GAD |
| python -m exercises.data_driven_framework.cli | Standalone CSV interface |
| python -m pip check | Dependency integrity |
| python -m compileall -q exercises tests integration_tests conftest.py | Python compilation |
| python -m exercises.diagnostics.report_retention --dry-run | Read-only retention assessment |

The complete sequential GAD browser matrix uses:

    python -m pytest integration_tests/gad --browser chromium --browser firefox --browser webkit -n 0 -q

Preserve the existing pytest discovery configuration.

Do not duplicate test orchestration inside CI or introduce
a second framework execution interface.

## Proposed pipeline responsibilities

Chapter 8 will implement and qualify:

1. Checkout an identified source revision.
2. Provision the pinned Python and browser environment.
3. Verify dependency integrity and compilation.
4. Execute the default regression.
5. Qualify and execute sequential GAD separately.
6. Build the runner image from verified committed source.
7. Execute container regression within qualified limits.
8. Assess the exact runner image using a fresh database.
9. Preserve independent functional and security outcomes.
10. Verify approved structured reporting and publication.

Pull request and main integration checks will be
established after the actual workflows are qualified.

The final job topology, triggers, required checks and
runner selection remain Chapter 8 design decisions.

## Container execution contract

- Target architecture: Linux AMD64.
- Build from committed source only.
- Preserve the digest-pinned Playwright base image.
- Preserve all 46 pinned Python requirements.
- Record the exact Git revision and runner image identity.
- Preserve existing build-context exclusions.
- Qualify cache use independently of clean-build evidence.
- Do not mount the Docker socket inside the QA runner.
- Do not use privileged runner containers.
- Do not expose GAD publicly.
- Do not execute untrusted web content in the runner.

Qualified parallel regression configuration:

    docker run --rm --init --network none --pull never --cpus 2 --memory 3g --memory-swap 3g --shm-size 512m <verified-image-id> python -m pytest -q -n 2 --dist load

The image identity placeholder must be replaced with
the verified local image ID.

Qualified resource configuration:

- CPU ceiling: two CPU equivalents.
- Memory ceiling: 3 GiB.
- Additional swap: disabled.
- Private shared memory: 512 MiB.
- Two xdist workers using load scheduling.
- External networking disabled during default regression.

These are qualified settings, not measured minimum
system requirements.

Provisioning, builds and scanner database acquisition
have separate network requirements.

## GAD execution boundary

GAD integration remains native-host and sequential.

Hosted GAD qualification requires independent verification
of the actual selected host, local Docker endpoint,
loopback publication, image identity, readiness,
dataset restoration and owned resource cleanup.

Do not infer hosted Linux GAD support from Windows
or historical WSL2 qualification.

Do not run GAD through the QA runner image or xdist.

## Baseline expectations

| Suite | Expected passed | Expected skips |
| --- | --- | --- |
| Native Windows default | 2580 | 5 |
| Linux AMD64 container default | 2584 | 1 |
| Native sequential GAD browser matrix | 53 | 0 |

Default collection baseline: 2585 test identities.

The platform-dependent skip rationale is documented
in the Chapter 7 acceptance register.

These counts describe the current revision and must
evolve through controlled framework development.
Do not permanently hard-code them as universal gates.

## Execution deadlines and diagnostics

Record and enforce explicit time budgets during CI
implementation.

Historical final regression durations:

- Native parallel: 159.97 seconds.
- Clean container parallel: 136.94 seconds.
- Native sequential GAD: 141.85 seconds.
- Clean image build: 45.67 seconds.
- Vulnerability discovery scan: 72.31 seconds.

Hosted provisioning and execution budgets must be
measured independently.

Timeouts, process failures, resource exhaustion,
browser failures and infrastructure failures must remain
distinguishable.

Use ownership-aware cleanup and preserve the original
execution failure independently of cleanup outcomes.

## Image security gate

Reuse the Lesson 7.6 security policy and Lesson 7.7.3
verification procedures.

- Verify scanner acquisition and integrity.
- Assess the exact immutable image identity.
- Use a fresh vulnerability database.
- Require database age between zero and 24 hours.
- Require evaluation before the declared next update.
- Verify database fingerprint consistency.
- Include all severities and unfixed findings.
- Reject invalid reports, wrong image identities,
  scanner failures and expired databases.
- Block unapproved HIGH and CRITICAL findings.
- Classify unknown severities.
- Review medium findings according to risk.
- Record and monitor low findings.

Any approved exceptions must be individually scoped,
evidenced, owned, authorized and time-limited.

No exceptions are currently approved.

Historical controlled gate semantics:

- Discovery exit code 0: scan execution succeeded.
- Strict gate exit code 0: no matching blocking findings.
- Strict gate exit code 42: blocking findings detected.
- Other nonzero scanner exit codes: fail closed.

The feature-branch gate uses Trivy convert on the validated discovery
report and independently reconciles the filtered HIGH and CRITICAL
records, including unfixed findings and duplicates. CI reports aggregate
counts for the five severities. Raw reports and scanner diagnostics stay
in the runner's temporary directory without artifact uploads.

The gate returns 42 for verified blocking findings and 1 for
infrastructure failures or invalid evidence. Unresolved UNKNOWN findings
also fail the gate with 1 when there are no verified HIGH or CRITICAL
findings. When both are present, the gate reports the need to classify
UNKNOWN and preserves exit code 42.

The controlled qualification step runs before the real gate. It uses
the pinned converter with synthetic reports, tests input rejection and
mocked converter failures, and runs a Docker-only missing-image scan
with an isolated copy of the database. The checksum control exercises
the same checksum command as provisioning on a disposable file. It
covers the checksum mechanism only. The real gate evaluates the
original discovery report and retains its own exit status.

### Hosted security gate acceptance - Lesson 8.6

The four feature-branch hosted qualification runs established:

- Pinned Trivy 0.77.0 provisioning with verified archive integrity.
- Fresh database schema, timestamps and fingerprint verification.
- Committed image source and immutable image identity verification.
- Independent reconciliation of blocking vulnerability records.
- Eighteen controlled security and infrastructure scenarios.
- Correct propagation of exit codes 0, 1 and 42.
- Separation of synthetic controls from real image assessment.
- No raw security artifact publication.

The latest qualified assessment, workflow run 50483982001,
recorded 1198 vulnerability records: 14 HIGH, zero CRITICAL,
1125 MEDIUM, 59 LOW and zero UNKNOWN.

The production gate returned exit code 42 as required.
Controlled nonblocking reports do not establish that the
real runner is free of blocking vulnerabilities.

The automated security gate is technically accepted within
the qualified scenarios. Complete scanner provisioning failure
and independent release signature verification remain unqualified.
The checksum control verifies the mechanism only.

The qualified security evidence applies to the exact assessed
image and database identities recorded in COURSE_STATE.md.
A newly built image requires its own security assessment.

Unconditional image security acceptance remains blocked.
ARCH-008 remains open pending final pipeline integration
and resolution of outstanding security acceptance limitations.

SEC-IMG-001, issue #80, remains open.

Do not bypass the security gate to obtain a green pipeline.
Functional qualification does not authorize image promotion.

## Approved structured reporting

When structured local evidence is required, enable:

    --qa-report --qa-persist-report --qa-failure-evidence

Preserve the controller-owned reporting lifecycle.

Validate the current run-owned publication before accepting
or transferring any report.

Require:

- Current run identity.
- Consistent ownership records.
- Supported storage and report schema versions.
- Finalized version 2 publication manifest.
- Exact report and failure-evidence artifact names.
- Matching SHA-256 digests.
- Validated complete supported schemas.
- Independently evaluated outcome, coverage and completeness.

Keep report publication status independent of the native
test process exit status.

Missing or incomplete evidence must not establish success.
A successful publication may describe a failed test run.

Manifest digests establish internal consistency,
not authenticity of an untrusted publisher.

Production consumer validation and external publication
require Chapter 8 qualification.

## Artifact security and retention

- Local report root: .qa-reports.
- Preserve run-specific ownership.
- Preserve the seven-day local retention policy.
- Do not select a report by modification time.
- Do not upload an entire report root indiscriminately.
- Do not publish raw authenticated captures.
- Do not publish browser recordings, arbitrary logs,
  native JUnit output, traffic or authentication state.
- Do not cache credentials, recovery records or reports.
- Treat CI logs as an external disclosure boundary.
- Verify safe output before enabling hosted execution.

The repository is public; CI output must not be assumed
private.

External artifact access and retention policy must be
explicitly qualified before publication is enabled.

The existing local retention policy does not automatically
establish equivalent GitHub artifact authorization.

## CI permissions and trust

Use minimum required permissions.

Evaluate pull request contribution trust before executing
code with access to credentials or privileged resources.

Do not run untrusted pull request code with a privileged
token or repository secrets.

Prefer reviewed, immutable action references.
Do not grant unnecessary persistent Git credentials.

Do not introduce automatic repository mutations,
registry publication or GitOps writeback.

## Cross-repository reuse

Read-only reference:

https://github.com/yevgenylevin/hello-world-gitops

Its Jenkinsfile demonstrates separate checkout, build,
security scan and publication stages.

Reuse the staged verification and failure-gate principles.

Do not reuse its critical-only scan acceptance policy,
registry publication or GitOps configuration writeback.

Neither portfolio depends on the other's runtime.

## Chapter 8 acceptance prerequisites

- Qualify actual hosted runner execution.
- Verify expected test and infrastructure failure behavior.
- Verify fail-closed scanner behavior and database freshness.
- Verify safe report consumption on passing and failing runs.
- Verify authorized artifact handling.
- Establish appropriate pull request and integration gates.

ARCH-008 remains open until its outstanding
security and CI qualification requirements are satisfied.

No GitHub Actions workflow is implemented by this document.

## References

- [Chapter 7 acceptance](chapter-7-acceptance.md)
- [Execution readiness](execution-readiness.md)
- [Safe reporting contract](safe-reporting-contract.md)
- [Report storage](report-storage.md)
- [Failure evidence](failure-evidence.md)
- [Image security](docker-image-security.md)
- [GitHub-hosted runners](https://docs.github.com/en/actions/how-tos/manage-runners/github-hosted-runners/use-github-hosted-runners)
- [Secure pull request target usage](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target)
