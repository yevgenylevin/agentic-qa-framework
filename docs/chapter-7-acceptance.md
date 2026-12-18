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
| Reproducible clean-build verification | Pending - 7.7.2 |
| Full regression and security acceptance | Pending - 7.7.3 |
| Supported execution mode matrix | Pending - 7.7.4 |
| GitHub Actions readiness contract | Pending - 7.7.5 |
| Merge and post-merge verification | Pending - 7.7.6 |

A completed Chapter 7 integration does not by itself
authorize image promotion or close issue #80.

ARCH-008 remains open.

No runtime changes, dependency changes, test modifications,
image rebuilds or coding-agent invocations were required
for this reconciliation.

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
