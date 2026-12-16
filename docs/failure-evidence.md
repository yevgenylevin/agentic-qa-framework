# Eligible Structured Failure Evidence

Lesson 6.8.6 adds one optional attachment derived from the controller's
validated `SafeRunReport`. Enable safe reporting, local report persistence,
and failure evidence together.

```powershell
python -m pytest --qa-report --qa-persist-report --qa-failure-evidence -q tests/test_safe_reporting.py
python -m pytest --qa-report --qa-persist-report --qa-failure-evidence -n 2 --dist load -q tests/test_safe_reporting.py
```

The controller publishes `failure-evidence.json` in its run directory. A
complete passing run has an empty execution list and no issue codes. Clean
skips are omitted as well. Absence of failures in the attachment is meaningful
only alongside the run outcome, coverage and completeness fields.

## Schema version 1

| Field | Meaning |
| --- | --- |
| `schema_version`, `run_id` | Schema version `1` and the validated diagnostic run UUID. |
| `session_status`, `outcome` | Observed session status and the safe report outcome, including `unknown` when the evidence cannot establish one. |
| `coverage_verified`, `complete` | The existing independent coverage and completeness decisions. |
| `issues` | The existing closed report codes for collection, session, worker, collector and projection problems. `test_failure_without_evidence` records a native failure without attributing it to an execution or phase. |
| `executions` | Only failed or incomplete executions. Each includes `worker_id`, `test_id`, `outcome`, `complete`, `missing_phases` and `failed_phases`. |
| `failed_phases` | Observed failed phase, duration in milliseconds, ordered allowlisted categories and the existing truncation flag. |

Execution order follows the report's worker and execution UUID order, and
phase order is setup, call, teardown. Issue codes are sorted by the report.
Serialization uses sorted keys, fixed separators and UTF-8. Missing phases
use the existing phase rules, including legitimate omission of a call when
setup fails or skips. An execution with no usable identity can appear only
through run-level completeness and issue codes. Exception categories describe
observed failures and their limits. They cannot establish a root cause.

In a mixed run, one accepted failed phase can establish overall failure while
another native failure lacks a usable projection. `test_failure_without_evidence`
records that gap at run level without creating a failed phase or attributing
it to an execution. The execution and phase lists represent observed safe
evidence. They cannot be used as a complete
failure count when evidence is incomplete. [Lesson 6.8 integration audit](reporting-integration-audit.md)

## Eligibility and finalization

The attachment is disabled by default. The writer accepts a validated safe
report and a Boolean request to generate the attachment. Its name and JSON
shape come from framework code. There is no generic input for attachments,
filenames or caller-supplied data. Raw pytest reports, node IDs, parameter
values, exception text, captured streams, logs, credentials, authentication
state, network content and browser recordings remain outside this boundary.

Output uses the existing private, pinned run directory, shared coordination
lock and atomic links that reject existing names. The controller generates both
projections and publishes the two files before creating the finalization record.
A generation failure leaves the owned allocation for inspection. A write,
collision or interruption can leave safe files or a temporary file without a
finalized record. Storage status and the native pytest outcome remain separate.

Report-only runs retain the existing version 1 publication record with
`report_sha256`. When evidence is enabled, a version 2 publication record binds
the same run UUID and UTC time to an exact `artifacts` map containing SHA-256
digests for `report.json` and `failure-evidence.json`. The ownership record and
safe report schemas remain version 1. Retention verifies the contents and
digest of each declared file and the exact directory contents. It preserves
unrecognized, modified and incomplete publications and applies the same seven-day
policy to eligible versions. Cleanup still removes the publication record
first. [Secure run-owned storage and retention](report-storage.md)

## Future consumers and capture

A future automated consumer can use the allowlisted JSON after checking
publication integrity and schema version. It should carry forward the
completeness fields and issue codes, distinguish missing evidence from observed
failures, and use the UUIDs for correlation. Reading native reports, expanding
arbitrary links, and automated root-cause attribution are outside this contract.

An unauthenticated browser fixture using synthetic content is a candidate for
a separate review. Eligibility would require controls at the capture source
that constrain visible content, network access and browser state, plus
artifact-specific checks before persistence. A screenshot can contain sensitive
visible data, and a trace can include snapshots and network activity. Binary
capture remains deferred until those controls have their own security acceptance.
Authenticated capture and native JUnit or log-file output remain prohibited.
[Playwright screenshot API](https://playwright.dev/python/docs/api/class-page#page-screenshot) · [Playwright Trace Viewer](https://playwright.dev/python/docs/trace-viewer)
