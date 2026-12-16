# CI/CD and Agentic Execution Readiness

## Scope

Lesson 6.9.5 verifies local automated consumption of
existing framework entry points and approved reports.

This document does not establish hosted CI qualification
or implement an agent execution interface.

## Existing execution interfaces

| Interface | Contract |
| --- | --- |
| python -m pytest -q -n 0 | Default sequential regression |
| python -m pytest -q -n 2 --dist load | Default parallel regression |
| python -m pytest integration_tests/gad -n 0 -q | Sequential disposable GAD integration |
| python -m exercises.data_driven_framework.cli | Existing CSV execution interface |
| python -m exercises.diagnostics.report_retention --dry-run | Read-only retention assessment |

Consumers must preserve the prerequisites, options and
resource ownership rules of each interface.

## Approved reporting interface

Enable the following flags when structured local evidence
is required:

    --qa-report --qa-persist-report --qa-failure-evidence

The controller owns report generation and publication.

Consumers must distinguish:

- Native process exit status.
- Structured test outcome.
- Execution coverage.
- Report completeness.
- Publication status and integrity.
- Failure evidence availability.

A successful publication can describe a failed execution.
A successful test exit code does not establish successful
report publication.

## Artifact consumption contract

Use the existing private run-owned report directory.

Before accepting published evidence:

1. Establish the identity of the current execution.
2. Require a finalized publication record.
3. Verify supported schema and storage versions.
4. Verify consistent run identities.
5. Verify declared artifact names and SHA-256 digests.
6. Validate the complete supported report schema.
7. Evaluate outcome, coverage and completeness independently.
8. Preserve run issues and incomplete evidence.
9. Preserve the original process exit status.

Do not select an arbitrary previous report by modification time.

A missing, unsupported, invalid or incomplete report must not
be interpreted as successful execution.

Digest verification establishes consistency with the manifest.
It does not authenticate an untrusted publisher.

## Future CI/CD requirements

- Provision the pinned Python environment.
- Install applicable browser binaries and system libraries.
- Use existing framework execution entry points.
- Apply explicit execution time budgets.
- Keep default regression separate from GAD integration.
- Preserve sequential GAD execution and ownership checks.
- Preserve test and teardown failure outcomes.
- Verify artifact publication independently.
- Enforce authorized artifact access and retention.
- Do not publish native logs or raw captures as approved evidence.
- Qualify the actual runner before claiming platform support.

GitHub Actions implementation remains deferred to the
dedicated CI/CD curriculum.

## Future agentic execution requirements

- Expose only explicitly approved execution operations.
- Validate arguments against supported options.
- Do not grant arbitrary shell or Docker access.
- Apply bounded execution and resource limits.
- Preserve configuration and authentication restrictions.
- Consume validated structured results.
- Treat diagnostic categories as evidence, not proven root causes.
- Do not infer missing evidence or invent successful outcomes.
- Do not expose raw authenticated traffic or browser state.
- Require human authorization for Git mutations and other
  operations outside the approved execution contract.

Do not introduce a second framework or execution lifecycle
for agent consumers.

## Local verification on 2026-12-16

Baseline commit: 9bb2da7.

### Successful parallel execution

- Two permanent pagination regression scenarios.
- Two xdist workers using load scheduling.
- Tests: 2 passed in 3.83 seconds.
- Native exit code: 0.
- Successful version 2 publication.
- Report and failure evidence schema version 1.
- Both SHA-256 digests verified.
- Consistent run identities.
- Outcome: passed.
- Coverage verified and complete.
- Two observed worker identities.
- No failure evidence entries.
- Temporary consumer validation exit code: 0.

### Controlled sequential failure

- Temporary module with one passing and one failing assertion.
- Tests: 1 passed and 1 intentionally failed in 0.33 seconds.
- Native exit code: 1.
- Successful version 2 publication.
- Both SHA-256 digests verified.
- Consistent schema versions and run identities.
- Outcome: failed.
- Coverage verified and complete.
- One correctly attributed failed execution.
- Failure phase: call.
- Failure category: assertion.
- Selected raw test and exception content absent.
- Temporary consumer validation exit code: 0.
- Temporary test module removed.

## Verification limitations

The temporary consumer scripts are acceptance experiments,
not production artifact validators.

They verify selected schema fields, identity consistency,
digests and expected execution semantics.

Complete untrusted-input validation, hostile publisher
handling, hosted runner qualification, external publication
and actual agent execution remain deferred.

No permanent runtime implementation changes, additional
dependencies or new execution interfaces were introduced.

## Related contracts

- [Environment provisioning](environment-provisioning.md)
- [Framework extension guide](framework-extension-guide.md)
- [Target architecture](target-architecture.md)
- [Safe reporting](safe-reporting-contract.md)
- [Report storage](report-storage.md)
- [Failure evidence](failure-evidence.md)
- [GAD resource lifecycle](gad-resource-lifecycle.md)
