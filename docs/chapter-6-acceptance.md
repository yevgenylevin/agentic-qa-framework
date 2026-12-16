# Chapter 6 Architecture Acceptance

## Baseline

- Date: 2026-12-16.
- Lesson: 6.10.
- Baseline commit: e86afd8.
- Default collection: 2585 tests.
- Previous accepted default regression: 2580 passed, 5 skipped.
- Previous accepted GAD browser matrix: 53 passed.

This register reconciles historical implementation evidence
with the final Chapter 6 integration requirements.

Historical acceptance does not replace mandatory final gates.

## Architecture findings

| Finding | Owner | Evidence | Disposition |
| --- | --- | --- | --- |
| ARCH-001 | 6.7 | PR #71 | Accepted with capture restrictions |
| ARCH-002 | 6.8 | PR #72 | Accepted within supported reporting modes |
| ARCH-003 | 6.3 | PR #26 | Resource lifecycle and recovery accepted |
| ARCH-004 | 6.2 | PR #25 | Configuration contract accepted |
| ARCH-005 | 6.3 | PR #26 | Windows and WSL2 evidence; other runners unqualified |
| ARCH-006 | 6.9 | PR #73 | Checkout and provisioning accepted within verified scope |
| ARCH-007 | 6.4 | PR #27 | Dependency direction enforcement accepted |
| ARCH-008 | Later chapters | Migration plan | Conditional runner image and scanning deferred |

## Supporting implementation evidence

- Lesson 6.5, PR #28: test data ownership, mutation
  preconditions and restoration verification.
- Lesson 6.6, PR #29: focused reusable abstractions
  and existing consumer compatibility.
- Lesson 6.7, PR #71: mandatory diagnostic security gate.
- Lesson 6.8, PR #72: safe reporting, secure local storage,
  retention and structured failure evidence.
- Lesson 6.9, PR #73: reproducible checkout, extension
  contract and automated execution readiness.

## Outstanding issue disposition

| Issue | Disposition |
| --- | --- |
| #64 | External GAD registration behavior; retain |
| #65 | External GAD search behavior; retain |
| #67 | Closed following final acceptance |
| #68 | Closed following final acceptance |
| #69 | Module-local database restoration limitation; retain |

Passing characterization tests do not establish that an
external application defect has been corrected.

## Preserved limitations

- Raw authenticated artifact capture remains prohibited.
- Native unrestricted output is outside the safe report contract.
- Binary artifact eligibility remains unqualified.
- GAD execution remains sequential.
- Module-local database restoration remains unverified.
- Native Linux beyond accepted WSL2 paths remains unqualified.
- ARM, containerized runners and hosted CI remain unqualified.
- Unsupported xdist scheduling modes do not establish coverage.
- Safe reports cannot independently distinguish all xfail/xpass cases.
- Hard termination and host-loss durability remain limited.
- External publication and automatic retention remain deferred.
- Production artifact consumer validation remains deferred.
- Actual agentic execution remains deferred.

## Final acceptance gates

| Gate | Status |
| --- | --- |
| Historical evidence reconciliation | Completed |
| Configuration and dependency integrity | Passed - 6.10.2 |
| Existing execution entry points and CSV outputs | Passed - 6.10.2 |
| Resource lifecycle and fixture integration | Passed - 6.10.3 |
| Integrated diagnostic and security acceptance | Passed - 6.10.4 |
| Supported execution mode reconciliation | Completed - 6.10.5 |
| Full default regression | Passed - 6.10.6 |
| Sequential GAD regression and browser matrix | Passed - 6.10.6 |
| Subsequent chapter handoff | Completed - 6.10.5 |
| Merge and post-merge verification | Passed - 6.10.6 |

## Configuration and execution acceptance

Lesson 6.10.2 verified:

- Python 3.12.1 and Playwright 1.65.3.
- All 46 pinned dependencies match the installed environment.
- Dependency integrity passed.
- Configuration and architecture regression: 21/21 in 2.90 s.
- Execution settings and CLI regression: 96/96 in 62.89 s.
- Total targeted regression: 117/117.
- Standalone CSV CLI: 3 passed, 2 expected failures, 0 errors.
- JSON and CSV report consistency verified.
- Native CLI exit code 1 correctly preserved.
- Acceptance script exit code 0.
- Temporary output directory removed.
- Historical clean-checkout evidence retained from 6.9.2.

Issue #68 acceptance criteria are satisfied within the
documented execution scope. Closure remains subject to
final Chapter 6 acceptance.

The standalone CSV reporting interface remains separate
from the secure pytest reporting contract.

## Resource lifecycle and fixture acceptance

Lesson 6.10.3 verified:

- Infrastructure regression: 60/60 in 6.57 s.
- Fixture and isolation regression: 12/12 in 8.64 s.
- Live dataset restoration: 1/1 in 15.27 s.
- Total successful regression executions: 73/73.
- Partial provisioning and cleanup failure handling.
- Resource ownership and dataset quarantine.
- Default suite fixture composition and state isolation.
- Repeated live mutation and main database restoration.
- Distributed GAD execution rejected with exit code 4.
- No tests executed during the rejected invocation.
- No additional Docker containers remained.
- Existing development container preserved.
- Historical interrupted-process recovery evidence retained.

ARCH-003 acceptance is reconfirmed.

GAD remains sequential. Module-local database restoration
remains outside the verified scope. Issue #69 stays open.

## Integrated diagnostic and security acceptance

Lesson 6.10.4 verified:

- Diagnostic security regression: 243/243 in 54.67 s.
- Reporting regression: 168 passed, 5 skipped in 79.58 s.
- Repeated reporting regression: 168 passed, 5 skipped in 91.09 s.
- Authenticated browser security: 3/3 in 10.03 s.
- Live authenticated GAD reporting: 2/2 in 14.76 s.
- Total successful regression executions: 584.
- Total platform-dependent skipped executions: 10.
- All successful regression exit codes: 0.
- Version 2 publication and both artifact digests verified.
- Complete execution coverage and report integrity verified.
- Controlled live GAD setup, call and teardown failures verified.
- Three intentionally failed executions correctly attributed.
- Expected native failure experiment exit code: 1.
- Failure acceptance script exit code: 0.
- Synthetic exception text and probe filename excluded from reports.
- Temporary test module removed.
- Disposable environment cleanup verified.
- Development container preserved.

The five skips per reporting run cover three unavailable
symlink cases and two POSIX-specific storage cases.

ARCH-001 and ARCH-002 acceptance is reconfirmed within
the existing security and execution contracts.

Issue #67 acceptance criteria are satisfied.
Closure remains subject to final Chapter 6 acceptance.

Raw authenticated capture remains prohibited.
Binary artifact eligibility and external publication
remain outside the accepted scope.

## Supported execution modes

| Execution mode | Qualification |
| --- | --- |
| Windows 11 default sequential | Verified |
| Windows 11 default parallel | Verified |
| Windows 11 sequential GAD | Verified |
| Chromium, Firefox and WebKit | Verified |
| Standalone CSV execution | Verified |
| Local safe report publication | Verified |
| Ubuntu 24.04 WSL2 | Historical qualification |
| Native Linux and ARM | Unqualified |
| Containerized and hosted runners | Unqualified |
| Distributed GAD | Prohibited |
| Actual agentic and MCP execution | Deferred |

Historical WSL2 qualification applies to the revisions
and execution paths actually verified.

Safe reporting coverage is qualified for sequential
execution and xdist load scheduling.

## Subsequent chapter handoff

### Docker

- Reuse pinned Python and browser provisioning contracts.
- Determine whether a dedicated QA runner image is justified.
- Qualify browser dependencies and resource budgets.
- Preserve local Docker endpoint and GAD ownership restrictions.
- Reuse dependency-layer ordering from the DevOps Dockerfile
  where appropriate.

### CI/CD

- Automate existing regression entry points.
- Establish pull request and integration regression gates.
- Keep default and sequential GAD execution separate.
- Preserve native process exit codes.
- Verify publication, coverage and completeness independently.
- Enforce authorized artifact access and retention.
- Qualify the actual hosted runner.
- Adopt immutable image scanning if a runner image is introduced.
- Reuse applicable gate patterns from the DevOps Jenkinsfile.

### Agentic AI and MCP

- Reuse existing framework execution interfaces.
- Validate approved execution arguments.
- Enforce execution time and resource limits.
- Consume validated structured results.
- Preserve missing and incomplete evidence.
- Treat diagnostic categories as observations, not proven causes.
- Prohibit unrestricted shell and Docker access.
- Preserve human authorization for Git mutations.
- Preserve authenticated capture restrictions.

### Cross-repository boundaries

The DevOps repository remains a read-only reference.
Both repositories remain independently executable.

Do not introduce GitOps writeback, cross-repository
runtime dependencies or unrelated deployment infrastructure.

ARCH-008 remains intentionally deferred to the applicable
Docker and CI/CD curriculum.

## Acceptance readiness

Lessons 6.10.1 through 6.10.5 have established the
architecture acceptance evidence and subsequent handoff.

- Targeted successful regression executions: 774.
- Platform-dependent skipped executions: 10.
- Controlled GAD failure scenarios verified: 3.
- Unexpected regression failures: 0.
- Permanent runtime changes: none.
- New dependencies: none.
- Coding-agent invocations: none.

Issues #67 and #68 satisfy their documented acceptance
criteria, with closure pending final integration.

Final Chapter 6 regression and post-merge acceptance
remain mandatory.

## Final pre-merge acceptance

Date: 2026-12-16.

Verified feature revision:
deb42e5517ec4c871c9b9c6ada96b2ad32508ce1.

- Dependency integrity passed.
- Python compilation passed.
- Git whitespace validation passed.
- Default collection: 2585 in 3.35 s.
- Sequential default: 2580 passed, 5 skipped in 381.93 s.
- Parallel default: 2580 passed, 5 skipped in 237.94 s.
- Sequential Chromium GAD: 21/21 in 52.66 s.
- Complete GAD browser matrix: 53/53 in 195.97 s.
- Repeated GAD browser matrix: 53/53 in 183.77 s.
- Total successful pre-merge regression executions: 5287.
- Total skipped pre-merge executions: 10.
- Total pre-merge regression duration: 1052.27 s.
- All regression exit codes: 0.
- Platform-dependent skip reasons reconciled.
- Development container preserved.
- Disposable environment cleanup verified.
- No unexpected failures.
- No permanent runtime changes.

All mandatory pre-merge acceptance gates have passed.

Merge and post-merge verification remain pending.

## Final post-merge acceptance

Date: 2026-12-16.

- Pull request: #74.
- Final feature commit:
  91e1706d2da16b4eee929cb9bf6986352c4b3046.
- Merge commit:
  57efb00de2b8f6e0c9d9fe545ea56ed82c89a854.
- Regular merge preserving all six sublesson commits.
- Three changed files, 509 insertions, zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  5584d44145ffd65e2621550f0cd29fa92239a423.
- Local file comparison exit code: 0.
- Post-merge default parallel regression:
  2580 passed, 5 skipped in 266.69 s.
- Post-merge regression exit code: 0.
- Total successful Lesson 6.10 regression executions: 8641.
- Total platform-dependent skipped executions: 25.
- Three controlled GAD failure scenarios verified.
- No unexpected regression failures.
- Issues #67 and #68 closed following final acceptance.
- Issues #64, #65 and #69 remain open.
- ARCH-008 intentionally deferred.
- No permanent runtime changes.
- No new dependencies.
- No coding-agent invocation.

Chapter 6 is technically completed, merged and accepted
within the documented architecture and security boundaries.

## References

- [Architecture inventory](architecture-inventory.md)
- [Original gap analysis](architecture-gap-analysis.md)
- [Target architecture](target-architecture.md)
- [Migration plan](architecture-migration-plan.md)
- [Reporting integration audit](reporting-integration-audit.md)
- [Environment provisioning](environment-provisioning.md)
- [Framework extension guide](framework-extension-guide.md)
- [Execution readiness](execution-readiness.md)
- [Course checkpoints](../COURSE_STATE.md)
