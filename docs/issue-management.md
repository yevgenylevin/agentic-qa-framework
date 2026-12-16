# Issue Management Strategy

Established on 2026-12-16.

## Purpose

Maintain visible, evidence-based defect and risk management
without duplicating the existing development workflow.

The issue tracker supports engineering traceability,
technical debt management and verification accountability.

[Repository issue tracker](https://github.com/yevgenylevin/agentic-qa-framework/issues)

## Tracking boundaries

Create issues for:

- Confirmed application defects.
- Confirmed automation framework defects.
- Test reliability, isolation or test-oracle defects.
- Demonstrated architectural or technical debt.
- Material security, compatibility or reliability risks.
- Significant investigations requiring explicit disposition.

Do not create issues for:

- Routine lessons and sublessons.
- Every implementation commit.
- Ordinary planned functionality.
- Expected failures in deliberate learning exercises.
- Routine successful regression runs.
- Speculative refactoring without demonstrated need.
- Minor implementation mistakes corrected during development
  that do not warrant independent tracking.

## Classification

| Category | Meaning |
| --- | --- |
| Application defect | Incorrect behavior in the application under test |
| Framework defect | Incorrect behavior in automation infrastructure |
| Test defect | Incorrect or unreliable verification behavior |
| Technical debt | Demonstrated architectural or maintenance concern |
| Verification risk | Material behavior requiring investigation |
| External application | Behavior owned by an external application |

Use existing GitHub labels where appropriate.

Detailed classifications and priorities can be recorded in
issue descriptions. Custom labels and chapter milestones
are optional organizational improvements.

Prioritize findings using impact and likelihood.
Do not inflate severity to improve portfolio presentation.

## Issue content

Each issue should contain applicable information:

- Concise descriptive title.
- Existing historical finding identifier, if applicable.
- Affected component and execution environment.
- Expected and observed behavior.
- Reproduction evidence or investigation basis.
- Impact and priority where justified.
- Proposed acceptance criteria.
- Related commits, pull requests and regression evidence.
- Remaining limitations and final disposition.

Keep descriptions proportional to the problem.

Do not present hypotheses as confirmed defects.

## Development lifecycle

1. Identify and investigate a meaningful finding.
2. Search existing issues and avoid duplicates.
3. Create or update the relevant issue.
4. Define ownership and acceptance criteria.
5. Address the finding within the existing lesson branch.
6. Reference the issue in relevant implementation records.
7. Perform targeted verification and source review.
8. Include the issue reference in the lesson pull request.
9. Complete the existing merge and post-merge acceptance gates.
10. Record the final evidence and close the issue when justified.

Use references such as "Refs #66" while verification is pending.

Do not use automatic closing keywords when the required
post-merge acceptance has not yet occurred.

A failed acceptance gate keeps the issue open.
Reopen an existing issue when the same verified behavior regresses.

No separate issue-management branch is required for routine
findings encountered during normal development.

## Resolution semantics

An issue can be closed with an explicit disposition:

- Fixed: reproduced incorrect behavior was corrected.
- Addressed: an identified architectural risk was mitigated.
- Verified acceptable: investigation established acceptance
  within a clearly stated scope.
- Not reproduced: investigation completed without reproducing
  the suspected defect.
- Workaround verified: operational behavior restored without
  establishing an underlying upstream fix.
- Duplicate: another issue owns the same problem.
- Not planned: further work is explicitly declined or deferred.

Closure does not imply that every possible execution environment,
interleaving or failure mode has been verified.

Keep known limitations visible.

External application defects must not be marked fixed merely
because characterization tests pass or framework mitigations
are implemented.

## Public repository security

Treat GitHub issues, comments, attachments and linked evidence
as public disclosure surfaces.

Use sanitized diagnostic summaries and synthetic test data.
Do not publish passwords, tokens, cookies, raw authenticated
captures, private configuration or personal information.

Do not publicly disclose sensitive exploitation details.
Use an appropriate private reporting channel when necessary.

The mandatory diagnostic security gates remain unchanged.

## Retrospective issue import

On 2026-12-16, historical engineering records from completed
Chapters 1 through 6.6 were selectively imported into GitHub Issues.

Original findings were consolidated where appropriate.
Historical discovery evidence is distinct from the actual
GitHub issue creation date.

No historical commits were rewritten.

Initial import:

| Area | Closed | Open |
| --- | ---: | ---: |
| Chapters 1-2 | 10 | 0 |
| Chapter 3 | 10 | 0 |
| Chapter 4 | 1 | 0 |
| Chapter 5 | 5 | 2 |
| Chapter 6 | 8 | 4 |
| Total | 34 | 6 |

Issues #30 through #63 were closed using historical resolution
and investigation evidence.

The import established the following open issue baseline:

| Issue | Finding | Ownership |
| --- | --- | --- |
| #64 | GAD registration credential-bearing response | External application |
| #65 | GAD stale search results after request failure | External application |
| #66 | ARCH-001: Safe logging and diagnostic eligibility | Lesson 6.7 |
| #67 | ARCH-002: Diagnostic collection and artifact isolation | Lesson 6.8 |
| #68 | ARCH-006: Checkout and dependency provisioning | Lesson 6.9 |
| #69 | DATA-004: Module-local database restoration limitation | Conditional verification |

These counts describe the original import, not the current
live issue tracker state.

ARCH-008 remains conditional on a demonstrated runner need.

The historical evidence remains in COURSE_STATE.md and the
existing architecture and component contracts.

## Traceability responsibilities

| Location | Responsibility |
| --- | --- |
| GitHub Issues | Findings, investigation and resolution status |
| Architecture documents | Technical contracts and design decisions |
| COURSE_STATE.md | Learning and implementation checkpoints |
| Git commits | Individual implementation changes |
| Pull requests | Integration evidence and source review |
| Automated tests | Permanent behavioral verification |

Avoid copying complete investigation records into every location.
Use links and references instead.

## Administrative ownership

ChatGPT handles routine issue preparation, classification,
updates and closure through the GitHub connector when authorized.

The student retains control over repository development,
technical decisions and existing Git authorization boundaries.

Coding agents may identify findings and propose issue updates.
They must not independently expand scope, bypass acceptance
gates or publish sensitive information.

No mandatory sprint boards, story points or additional
project-management tooling are required.

The existing curriculum, engineering gates and development
pace remain authoritative.
