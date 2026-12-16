# Lesson 6.8.7 Reporting Integration Audit

Reviewed on 2026-12-16 on `feature/lesson-6.8`. The cumulative implementation is
`128334e..8354019`. The verification plan targets the 2,566-test default baseline.

## Cumulative assessment

| Commit | Reviewed boundary |
| --- | --- |
| `cfa80c7` | Inventory of the Lesson 6.7 reporting and capture behavior. |
| `3152dbc` | Version 1 safe report schema, execution identity and completeness. |
| `1a5a410` | Controller aggregation from native phase reports in local and xdist runs. |
| `1125700` | Opt-in publication in private run-owned directories. |
| `0558987` | Explicit seven-day retention, coordination and ownership-checked deletion. |
| `8354019` | One eligible, structured failure attachment and version 2 publication manifests. |

The existing diagnostics validate the setup, call and teardown projections.
The report controller consumes one stream, checks native roster and worker
attribution independently of projection availability, discards disputed phase
evidence and derives safe outcomes and completeness. `FailureEvidence` filters
the finalized `SafeRunReport` in memory. The logging path remains independent.
The CSV runner retains its separate reporting contract because its inputs and
retention guarantees differ.

The controller owns the shared lock and pinned run directory. It publishes
JSON through exclusive staging and atomic filesystem links. It publishes the
manifest after the requested outputs. Publication version 1 binds the report
digest, and version 2 binds the two fixed filenames and their digests. Cleanup
takes the exclusive root lock, checks version, age, identity, exact contents
and all declared digests, and removes the manifest first. Unsafe, unrecognized,
legacy or incomplete candidates remain in place. This design relies on trusted
local permissions, filesystem semantics and cooperating processes. Publication
status is separate from native pytest outcome and report completeness.

## Security and evidence findings

| Severity | Finding | Disposition |
| --- | --- | --- |
| High | Native pytest hook tracing could persist raw identifiers. An isolated probe combined `--qa-report` with the built-in `--debug` file option. Pytest exited normally and the native trace contained the synthetic parametrized ID. Pytest opened that file as command-line parsing returned, before the configuration guard. | Lesson 6.8.7.1 checks the effective option during startup. The initial conftest plugin registration and preloaded plugin hook both reject it before the writer can open the destination. [Pytest debug option](https://docs.pytest.org/en/stable/reference/reference.html#cmdoption-debug) |
| Medium | With two native failing calls and one missing projection, the collector retained one failed phase and an incomplete execution but omitted `test_failure_without_evidence`. The run stayed failed and native outcomes remained visible. | Lesson 6.8.7.1 accounts for each observed native failed slot and phase against retained projections. The existing issue code also covers unattributed failures. Counts and attribution for omitted projections remain unknown. |

The supported explicit JUnit, native `--log-file`, and Playwright recording
routes remain guarded when all reporting flags are present. Approved payloads
exclude raw pytest reports, node IDs, captured streams, credentials and browser
state. Native pytest terminal output and its cache remain separate local
surfaces. The audit found no critical defect in the reviewed owned-publication
and cleanup paths. Static inspection and targeted checks leave the final runtime
gate open. The corrective changes are recorded below.

The audit reran 12 isolated configuration guard checks for JUnit, log files
and browser capture with the reporting flags. All passed. Dependency integrity,
documentation links and Git whitespace checks also passed.

The temporary probe confirmed two native failing calls with only one safe failed
call retained. It reported one failed execution, one unknown execution and the
`missing_projection` issue. This is a coverage gap in the failure-oriented view,
with no effect on the native verdict.

## Lesson 6.8.7.1 corrective actions

The audit probe reproduced native file creation. The corrective tests check
that absent destinations are never created and existing destinations keep their
bytes and modification time. The guard uses the pinned pytest parser's effective options, including
environment and configuration addopts, CLI overrides and argument files. It
uses pytest plugin hooks and keeps ordinary `python -m pytest` startup. An
invocation that deliberately excludes the diagnostic plugin or the project's
conftest is outside this guard. Native terminal output still has its own trust
boundary.

The collector now tracks native failed phases independently of whether a
projection is accepted. A report with accepted failures and an omitted native
failure includes `test_failure_without_evidence`. Both safe JSON artifacts
retain the existing schema versions and show this run issue without assigning
a category, phase or identity to unavailable evidence.

Final sequential, parallel and live GAD regression evidence is still pending
before merge verification.

Corrective verification recorded 11 expected RED failures and 153 passing
targeted tests, including sequential and two-worker publication. The default
collection increased from 2,566 to 2,583 tests. Dependency integrity and
Git whitespace checks passed.

## Verification plan

Run from the workspace root with the provisioned virtual environment active.
Use a shell free of inherited `PYTEST_ADDOPTS`, `PYTEST_PLUGINS` and
`PYTEST_DEBUG` overrides and omit native debug tracing. Provision the pinned GAD
image and all three browsers before the live gates. [Environment provisioning](environment-provisioning.md)

```powershell
$qaVerify = Join-Path ([IO.Path]::GetTempPath()) ('agentic-qa-68-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $qaVerify | Out-Null
python -m pip check
python -m compileall -q conftest.py exercises tests integration_tests
python -m pytest -n 0 --collect-only -q tests
python -m pytest -n 0 --collect-only -q integration_tests/gad --browser chromium --browser firefox --browser webkit
python -m pytest -n 0 -q tests --basetemp (Join-Path $qaVerify 'sequential')
python -m pytest -n 2 --dist load -q tests --basetemp (Join-Path $qaVerify 'parallel')
```

Verify safe reporting, persistence, manifests and cleanup through the tests'
disposable workspaces. The integration tests enable persistence inside isolated
subprocesses. This keeps the checkout's reporting root outside the verification.

```powershell
python -m pytest -n 0 -q tests/test_safe_reporting.py tests/test_report_aggregation.py tests/test_pytest_diagnostics_integration.py tests/test_report_storage.py tests/test_report_retention.py tests/test_failure_evidence.py --basetemp (Join-Path $qaVerify 'reporting')
python -m pytest -n 0 -q tests/test_diagnostic_capture_policy.py tests/test_diagnostic_events.py tests/test_diagnostic_failures.py tests/test_diagnostic_phase_events.py tests/test_diagnostic_context.py tests/test_credentials.py tests/test_http_client_authentication.py tests/test_authenticated_local_api_http.py --basetemp (Join-Path $qaVerify 'security')
python -m pytest -n 0 -q tests/test_playwright_server_sessions.py::test_authenticated_session_capture_restrictions --browser chromium --browser firefox --browser webkit --basetemp (Join-Path $qaVerify 'authenticated-browsers')
python -m pytest -n 0 -q integration_tests/gad --qa-report --qa-diagnostics --browser chromium --browser firefox --browser webkit --basetemp (Join-Path $qaVerify 'gad')
git diff --check 128334e HEAD
```

The original audit collected 2,566 default items and 53 GAD matrix items.
After the corrective tests, the default inventory is 2,583. Account for file and directory
symlink tests on Windows when the account lacks permission to create symlinks,
and for the two POSIX-only storage cases on Windows. Windows junction cases
are platform-specific. SQLite older than 3.39 skips the native outer-join test.
Verify the applicable link, locking and substitution
paths independently on a native WSL2 filesystem. A conditional skip records
missing coverage on that host. Record exit codes, skips, durations, publication
isolation and the three authenticated browser outcomes before merge verification.

## Remaining boundaries

Reporting completeness covers local execution and xdist `load`. Unsupported
schedulers leave coverage unverified, and xfail/xpass distinctions remain
limited to the existing projected pytest verdict. Windows and native-filesystem
WSL2 evidence do not qualify native Linux hosts. Abrupt termination can bypass
publication or leave staged files, and host-loss durability remains unverified.
Partial cleanup has no rollback or automatic recovery. Raw authenticated capture
is prohibited. Binary browser artifacts require separate source-side eligibility.
External publication, scheduled cleanup, and GitHub Actions remain deferred.
