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
| #67 | Acceptance criteria satisfied; closure pending final gate |
| #68 | Acceptance criteria satisfied; closure pending final gate |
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
| Supported execution mode reconciliation | Pending |
| Full default regression | Pending |
| Sequential GAD regression and browser matrix | Pending |
| Subsequent chapter handoff | Pending |
| Merge and post-merge verification | Pending |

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
