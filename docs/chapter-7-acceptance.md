# Chapter 7 Architecture and Integration Acceptance

## Baseline

- Date: 2026-12-18.
- Lesson: 7.7.
- Branch: feature/lesson-7.7.
- Chapter 7 starting revision: 384740f.
- Lesson 7.7 baseline:
  fd74b495332ad705f1a50f58d9f33199eb1ac70e.
- Default collection: 2585 tests.
- Native regression: 2580 passed, 5 skipped.
- Container regression: 2584 passed, 1 skipped.
- Native sequential GAD browser matrix: 53 passed.

Historical qualification does not replace the final
Chapter 7 acceptance gates.

## Lesson 7.7.1 - Requirements and Architecture Reconciliation

Verified: 2026-12-18.

### Source change reconciliation

Local and independent remote comparisons between the
Chapter 7 starting revision and Lesson 7.7 baseline matched.

- Changed files: 13.
- Insertions: 3736.
- Deletions: 0.
- New Dockerfile and .dockerignore.
- Eleven new or updated documentation files.
- Existing Python implementation unchanged.
- Existing test implementation unchanged.
- Pinned requirements unchanged.
- Pytest configuration unchanged.
- GAD orchestration unchanged.
- No GitHub Actions workflows introduced.
- Git whitespace validation passed.

### Chapter 7 requirements

| Requirement | Evidence | Disposition |
| --- | --- | --- |
| Runner architecture | Lesson 7.1, PR #75 | Accepted |
| Reproducible runner construction | Lesson 7.2, PR #76 | Final clean-build gate pending |
| Networking and orchestration | Lesson 7.3, PR #77 | Accepted within tested scope |
| Storage and security boundaries | Lesson 7.4, PR #78 | Accepted within tested scope |
| Container regression parity | Lesson 7.5, PR #79 | Functionally qualified |
| Image scanning and troubleshooting | Lesson 7.6, PR #81 | Procedures verified |
| Unconditional image security acceptance | Issue #80 | Blocked |
| Hosted CI execution | Chapter 8 | Deferred |

### Chapter 6 contract reconciliation

The existing architecture remains intact:

- ARCH-001: authenticated capture restrictions preserved.
- ARCH-002: safe reporting and failure evidence preserved.
- ARCH-003: resource ownership and recovery preserved.
- ARCH-004: configuration and execution contracts preserved.
- ARCH-005: Linux AMD64 container qualification added
  within the tested execution scope.
- ARCH-006: pinned dependency and checkout contracts preserved.
- ARCH-007: existing dependency direction preserved.
- ARCH-008: runner implementation and scanner policy
  established; final security and CI qualification remain open.

No historical architecture finding is reopened or closed
solely by this reconciliation.

### Preserved security and operational boundaries

- Default regression remains independent of Docker access.
- GAD remains native-host and sequential.
- Containerized and distributed GAD remain unsupported.
- Existing Docker endpoint and resource ownership
  verification remain mandatory.
- Public GAD exposure and privileged runner execution
  remain prohibited.
- Docker socket mounting is not required.
- Raw authenticated artifact capture remains prohibited.
- Approved structured report publication remains separate
  from the native test process outcome.
- Full non-root regression and sandbox-enabled Chromium
  remain unqualified.
- Untrusted web content remains outside the runner scope.
- ARM64 and hosted CI remain unqualified.
- Windows-side ACL security and cross-platform retention
  remain unqualified.
- External artifact publication remains deferred.

### Functional qualification versus image security

The Lesson 7.6 discovery scan reported:

- Critical: 0.
- High: 14.
- Medium: 1019.
- Low: 57.
- Total scanner records: 1090.

The strict HIGH/CRITICAL policy gate returned exit code 42
in the controlled experiment.

The identified runner remains functionally qualified
within its previously verified controlled workload.

Unconditional image security acceptance and promotion
remain blocked under SEC-IMG-001, GitHub issue #80.

No approved vulnerability exceptions exist.

Any new image requires verification of its exact identity
and applicable security findings using a fresh database.
Historical scan results must not be treated as proof of
the security status of a newly built image.

### Outstanding issues

| Issue | Disposition |
| --- | --- |
| #64 | External GAD registration behavior; retain |
| #65 | External GAD search behavior; retain |
| #69 | Module-local database restoration limitation; retain |
| #80 | Runner image security findings; retain |

Passing characterization or functional regression tests
do not establish remediation of these findings.

### Cross-repository reuse

The DevOps repository remains a read-only reference.

Applicable Docker dependency-layer ordering and explicit
scan gate patterns were reused or evaluated during
previous Chapter 7 lessons.

The browser-compatible Playwright base remains preferred
over the DevOps Alpine base.

No GitOps writeback, registry publication or mandatory
cross-repository runtime dependency is introduced.

### Final acceptance gates

| Gate | Status |
| --- | --- |
| Requirements and architecture reconciliation | Completed |
| Reproducible clean-build verification | Passed - 7.7.2 |
| Full regression and security acceptance | Functional passed; security gate verified; image acceptance blocked - 7.7.3 |
| Supported execution mode matrix | Completed - 7.7.4 |
| GitHub Actions readiness contract | Completed - 7.7.5 |
| Merge and post-merge verification | Passed - 7.7.6 |

A completed Chapter 7 integration does not by itself
authorize image promotion or close issue #80.

ARCH-008 remains open.

No runtime changes, dependency changes, test modifications,
image rebuilds or coding-agent invocations were required
for this reconciliation.

## Lesson 7.7.2 - Reproducible Clean-Build Verification

Verified: 2026-12-18.

### Clean checkout and build

- Exact source revision:
  ed0cdbb054fd6c3558df0d306edab68796d535a5.
- Independent detached checkout created.
- Checkout working tree clean.
- Committed and archived files: 397/397.
- Missing files: 0.
- Unexpected files: 0.
- Raw Git blob mismatches: 0.
- Linux AMD64 runner built with --pull and --no-cache.
- Pinned base image identity preserved.
- Dependency installation and source COPY executed anew.
- WORKDIR metadata instruction reused.
- Build duration: 45.67 seconds.
- Build exit code: 0.

### Clean runner identity

- Image ID:
  sha256:e5a85c83b0dfcbd317e3eb3fc7582b2cec4a3aade0c5bb4bd5587a7236c0888f.
- Source revision label verified.
- Image size: 1118837992 bytes.
- Five historical base layers matched.
- Python 3.12.3.
- Playwright 1.65.3.
- Previous runner identity preserved.

### Dependency reproducibility

Both historical and clean runner images:

- Pinned requirements: 46.
- Installed Python distributions: 52.
- OS packages: 508.
- Duplicate Python distribution names: 0.
- Requirement version mismatches: 0.

Python name/version inventory SHA-256:

1fba4266223928eadcba781bd86d493801b42e608325c815ac7c2ef403b224f3

OS package inventory SHA-256:

dbf7ef6fcdedc9de1736568d9b7c13e7fe5bd6e3e144171e725d5f974c9383de

Both inventory fingerprints matched across images
using the same comparison algorithm.

Clean runner requirements SHA-256:

d9814304880ef12eaf1cb08ab15a723eabf10ceb51027631b4d47b98fe91d6d6

Raw requirements content matched the committed build context.

Dependency integrity passed with exit code 0.

### Runtime source and browser verification

- Runtime files compared: 360/360.
- Host archive and container source fingerprints matched.

Runtime source inventory SHA-256:

259ac0167ec3e40f87cfd851e3db63bae4707a200d0e787e9e8f51f004cb1abb

- Native collection: 2585 test identities.
- Container collection: 2585 test identities.
- Case-sensitive collection differences: 0.
- Both collection exit codes: 0.
- Chromium 159.0.8154.6: passed.
- Firefox 159.0: passed.
- WebKit 27.2: passed.
- Synthetic browser startup and page assertions: 3/3.
- Browser verification exit code: 0.
- External networking disabled during runtime verification.

### Resource preservation and acceptance

- Original container inventory preserved.
- Previous qualified runner preserved.
- Owned temporary build directory removed.
- Clean runner retained for final acceptance.

Clean-build source and dependency reproducibility
verified within the inspected scope.

Browser startup and collection parity verified.

Byte-identical image reproducibility and authenticated
upstream provenance remain unestablished.

Full functional regression of the new image and fresh
security evaluation remain mandatory in Lesson 7.7.3.

Issue #80 and ARCH-008 remain open.

No runtime, dependency or test modifications.
No coding-agent invocation.

## Lesson 7.7.3 - Full Regression and Security Acceptance

Verified: 2026-12-18.

### Tested identities

- Feature revision: 5d03d5c.
- Clean runner source revision:
  ed0cdbb054fd6c3558df0d306edab68796d535a5.
- Clean runner image ID:
  sha256:e5a85c83b0dfcbd317e3eb3fc7582b2cec4a3aade0c5bb4bd5587a7236c0888f.
- Intervening source changes restricted to documentation.
- Git whitespace validation passed.

### Functional integration regression

Native and container dependency integrity passed.
Native and container Python compilation passed.

| Execution | Passed | Skipped | Duration |
| --- | --- | --- | --- |
| Native parallel | 2580 | 5 | 159.97 seconds |
| Clean container parallel | 2584 | 1 | 136.94 seconds |
| Native sequential GAD matrix | 53 | 0 | 141.85 seconds |
| Total | 5217 | 6 | 438.76 seconds |

All regression exit codes: zero.
Container process exit code: zero.
Container OOMKilled: false.

The previously documented platform-specific skips
remain expected and unchanged.

The clean runner is functionally qualified within
the tested Linux AMD64 controlled workload.

### Scanner and database verification

- Trivy 0.77.0 portable Windows AMD64 executable.
- Release asset SHA-256 matched independently.
- Scanner version verification passed.
- No Trivy environment overrides.
- Empty configuration and ignore files.
- Vulnerability database schema: 2.
- Database repository: mirror.gcr.io/aquasec/trivy-db:2.
- Database updated: 2026-12-18 07:06:25 UTC.
- Database downloaded: 2026-12-18 13:35:14 UTC.
- Database age before scan: 6.48 hours.
- Database age after scan: 6.54 hours.
- Final freshness verification passed.

Database SHA-256:

6e5e24f6085fd612f1af2cbd996c32e260d39c1b60a56ba36ef2b1cf29be5eb8

The database fingerprint matches the previously used
Lesson 7.6 database and remained unchanged.

### Clean runner vulnerability assessment

- Exact immutable local image identity verified.
- Local Docker image source only.
- No registry fallback.
- Linux AMD64.
- OS and library vulnerability scanning.
- All severity levels and unfixed findings included.
- Offline dependency identification.
- Database update disabled during scanning.
- Scan duration: 72.31 seconds.
- Discovery exit code: 0.
- Structured report schema: 2.

| Severity | Previous runner | Clean runner |
| --- | --- | --- |
| Critical | 0 | 0 |
| High | 14 | 14 |
| Medium | 1019 | 1019 |
| Low | 57 | 57 |
| Unknown | 0 | 0 |
| Total | 1090 | 1090 |

Ecosystem findings and package record counts also matched
the historical assessment.

All five previously investigated high-severity
vulnerability identifiers were reproduced with
matching record counts.

The unresolved setuptools SBOM-derived finding remains
unresolved. No false-positive classification is asserted.

Both historical third-party SBOM accuracy warnings
were reproduced.

Discovery report SHA-256:

438c57743ce82b1d345b6f927caba192a2df70cad80c1a2f585afc0e4dae865c

### Strict security gate evaluation

- HIGH/CRITICAL gate blocking records: 14.
- Gate exit code: 42.
- Filtered report image identity verified.
- Discovery and filtered blocking record differences: 0.
- Original discovery report fingerprint unchanged.
- Vulnerability database fingerprint unchanged.
- Final evidence integrity verification passed.

The controlled comparison establishes equivalent
observed vulnerability counts and blocking finding
identifiers across the two assessed runner images.

It does not establish comprehensive security coverage,
byte-identical image contents or vulnerability remediation.

### Resource and artifact preservation

- Owned regression container removed.
- Original container inventory preserved.
- Six historical GAD recovery records unchanged.
- Previous qualified runner preserved.
- Clean runner retained.
- Owned temporary scanner directory removed.
- Raw scan artifacts not committed.

### Final technical acceptance disposition

Functional integration regression: passed.

Image vulnerability assessment and strict policy
enforcement: verified.

Unconditional image security acceptance: blocked.
Image promotion and registry publication: blocked.

SEC-IMG-001, GitHub issue #80, remains open.
ARCH-008 remains open.

No vulnerability exceptions approved.
No dependency upgrade or security policy relaxation.
No runtime or test modifications.
No coding-agent invocation.

The remaining Chapter 7 lessons will document the
supported execution matrix and CI/CD readiness contract,
then complete final integration.

Actual automated CI enforcement remains in Chapter 8.

## Lesson 7.7.4 - Supported Execution Mode Matrix

Verified: 2026-12-18.

### Execution environments

| Environment and execution mode | Disposition |
| --- | --- |
| Windows 11 default sequential | Qualified |
| Windows 11 default parallel, two xdist workers | Qualified |
| Windows 11 native-host sequential GAD | Qualified |
| Windows 11 standalone CSV execution | Chapter 6 qualification retained |
| Ubuntu 24.04 WSL2 | Historical qualification within verified scope |
| Linux AMD64 historical runner, default sequential | Qualified at previously verified image identity |
| Linux AMD64 clean runner, two-worker xdist load | Qualified |
| Linux AMD64 clean runner, browser startup | Qualified for all three engines |
| Restricted non-root browser and reporting workloads | Previously qualified representative workloads only |
| Full non-root regression | Unqualified |
| Sandbox-enabled Chromium | Unqualified |
| Native Linux outside verified WSL2 paths | Unqualified |
| ARM64 | Unqualified |
| Containerized GAD | Unsupported |
| Distributed GAD | Prohibited |
| Hosted CI execution | Deferred to Chapter 8 |

Historical runner sequential qualification remains
valid at the recorded image identity. The final
clean runner passed parallel regression; a separate
full sequential run was not repeated at that identity.

### Browser support

| Workload | Chromium | Firefox | WebKit |
| --- | --- | --- | --- |
| Native Windows synthetic UI | Qualified | Qualified | Qualified |
| Native Windows sequential GAD | Qualified | Qualified | Qualified |
| Historical Linux AMD64 synthetic UI matrix | Qualified | Qualified | Qualified |
| Clean Linux AMD64 browser startup | Verified | Verified | Verified |
| Containerized GAD | Unsupported | Unsupported | Unsupported |

The historical containerized synthetic browser matrix
passed 181 selected executions in Lesson 7.5.3.

The clean runner passed three browser startup probes
and its full default parallel regression.

The historical WebKit cookie inspection warning remains
unresolved. Cross-site SameSite enforcement remains
unqualified.

### Qualified runner resource budget

The clean runner completed its default parallel regression
in 136.94 seconds using:

- Linux AMD64.
- Python 3.12.3.
- Playwright 1.65.3.
- Two CPU equivalents.
- 3 GiB memory ceiling.
- No additional swap.
- 512 MiB private shared memory.
- Two xdist workers.
- Load scheduling.
- External networking disabled.
- Default container execution identity.
- No privileged execution or Docker socket mounting.

Minimum viable resource requirements remain unmeasured.

These are the tested resource settings, not universal
minimum system requirements.

### Collection and platform-specific outcomes

| Execution | Collected | Passed | Expected skips |
| --- | --- | --- | --- |
| Native Windows default | 2585 | 2580 | 5 |
| Linux AMD64 container default | 2585 | 2584 | 1 |
| Native sequential GAD matrix | 53 | 53 | 0 |

Windows skips:

- Two directory symlink scenarios.
- One file symlink scenario.
- One POSIX permission scenario.
- One POSIX descriptor-relative publication scenario.

Linux container skip:

- Windows junction scenario.

The native and container default collection identities
match exactly. No tests were weakened for parity.

### Reporting and security applicability

- Local structured success and failure reporting qualified
  within the existing sequential and xdist load contracts.
- Native process exit codes remain authoritative.
- Report publication success is evaluated independently.
- Raw authenticated capture remains prohibited.
- Binary artifact eligibility remains unqualified.
- Windows-side ACL security remains unqualified.
- Cross-platform retention remains unqualified.
- External artifact publication remains deferred.
- Untrusted web content remains outside runner scope.
- Unconditional image security acceptance remains blocked.

The clean Linux AMD64 runner is functionally qualified.
Its image promotion and registry publication remain
blocked under issue #80.

### Acceptance

Supported, conditional, unsupported and deferred execution
modes reconciled against Chapter 6 and Chapter 7 evidence.

No new execution topology is authorized by this matrix.

ARCH-008 remains open.

No runtime, dependency or test modifications.
No additional regression or coding-agent invocation.

## Lesson 7.7.5 - GitHub Actions Readiness Contract

Verified: 2026-12-18.

The [GitHub Actions readiness contract](github-actions-readiness.md)
consolidates the requirements for Chapter 8 implementation.

- Existing execution entry points preserved.
- Hosted runner qualification requirements established.
- Native-host sequential GAD boundary retained.
- Qualified container resource budget documented.
- Execution deadlines and failure classifications retained.
- Immutable image scanning and strict security gate defined.
- Approved structured reporting and artifact boundaries retained.
- CI permissions and trust boundaries identified.
- DevOps Jenkinsfile reviewed read-only.
- Registry publication and GitOps writeback excluded.

No hosted execution capability is claimed.
No GitHub Actions workflows introduced.
No security exceptions approved.

Issue #80 and ARCH-008 remain open.

No runtime, dependency or test modifications.
No additional regression or coding-agent invocation.

## Lesson 7.7.6 - Final Integration and Chapter 7 Closure

Date: 2026-12-18.

### Pre-merge acceptance

- Lesson baseline:
  fd74b495332ad705f1a50f58d9f33199eb1ac70e.
- Verified pre-acceptance feature revision:
  81ab81e5ec3be3f84378aad74f8ffbd3046bf4a6.
- Five preceding sublesson commits independently verified.
- Local and remote feature branches synchronized.
- Four documentation files changed.
- 1043 insertions and zero deletions before this checkpoint.
- Runtime source comparison passed with exit code 0.
- Local documentation references: 16/16 valid.
- Git whitespace validation passed.

### Consolidated technical acceptance

- Clean-build source and dependency reproducibility verified.
- Linux AMD64 runner functionally qualified.
- Native default regression: 2580 passed, 5 expected skips.
- Clean container regression: 2584 passed, 1 expected skip.
- Native sequential GAD browser matrix: 53 passed.
- Total final pre-merge regression: 5217 passed, 6 skips.
- Total regression duration: 438.76 seconds.
- All regression exit codes: zero.
- Dependency integrity and compilation passed.
- Existing container and recovery identities preserved.
- Chapter 6 ownership and reporting contracts preserved.
- Supported execution mode matrix documented.
- GitHub Actions readiness contract established.

Full technical regression was completed in Lesson 7.7.3.
Subsequent changes are documentation-only.
Runtime source equivalence was independently reconfirmed.

### Security disposition

Vulnerability assessment and strict security gate
enforcement were verified.

The clean runner has 14 HIGH vulnerability records.
The strict HIGH/CRITICAL gate returned exit code 42.

Unconditional image security acceptance and promotion
remain blocked under issue #80.

No security exceptions approved.
ARCH-008 remains open.

No GitHub Actions workflows introduced.
No DevOps reference repository modifications.

### Integration readiness

Chapter 7 is ready for pull request integration within
the documented functional and security boundaries.

Regular merge and post-merge native regression
remain mandatory.

No additional regression or coding-agent invocation
was necessary during this reconciliation.

### Final post-merge acceptance

Verified: 2026-12-18.

- Pull request: #82.
- Final feature commit:
  3eb71188e141f49a9a3599635aa5fc73ce17793d.
- Merge commit:
  baeac87c30f2b204f9cf99791640ce705affd841.
- Regular merge preserving all six sublesson commits.
- Four documentation files changed.
- 1140 insertions and zero deletions.
- Local and remote main synchronized.
- Independent remote merge verification passed.
- Feature and merged tree hashes identical:
  40d77b8357d2b69f7a33b37499757a40f98e2e20.
- Post-merge source differences: zero.
- Working tree clean.

The user approved the risk-based regression policy
on 2026-12-18.

This decision supersedes the previously planned duplicate
post-merge native regression requirement for this lesson.

Valid pre-merge regression evidence is retained:

- Native default: 2580 passed, 5 expected skips.
- Clean container: 2584 passed, 1 expected skip.
- Native sequential GAD: 53 passed.
- All regression execution exit codes: zero.

No new post-merge functional regression was executed.

Chapter 7 functional integration is complete.
Unconditional image security acceptance and promotion
remain blocked under issue #80.

ARCH-008 remains open.
No vulnerability exceptions approved.
No Chapter 8 CI/CD workflows implemented.

## References

- [Chapter 7 plan](chapter-7-plan.md)
- [Chapter 6 acceptance](chapter-6-acceptance.md)
- [Runner architecture](docker-runner-architecture.md)
- [Runner image](docker-runner-image.md)
- [Networking](docker-networking.md)
- [Storage and security](docker-storage-security.md)
- [Regression qualification](docker-regression-qualification.md)
- [Image security](docker-image-security.md)
- [Course checkpoints](../COURSE_STATE.md)
- [SEC-IMG-001](https://github.com/yevgenylevin/agentic-qa-framework/issues/80)
