# Diagnostic Architecture and Security Contract

Established in Lesson 6.7.1 on 2026-12-16.

Baseline: 84d8c0a.
Primary finding: ARCH-001.
GitHub issue: #66.
Dependent finding: ARCH-002, issue #67.

## Objective

Provide useful, structured and safe diagnostic evidence
without exposing credentials or changing resource ownership.

Use the existing Python logging infrastructure and pytest
capture mechanisms. Do not introduce a separate logging
framework or persistent reporting system in this lesson.

## Baseline inventory

Tracked Python files scanned: 307.

| Mechanism | Matching files | Matching lines |
| --- | ---: | ---: |
| Logging | 2 | 5 |
| Log capture | 9 | 32 |
| Sensitive data | 21 | 134 |
| Failure diagnostics | 3 | 10 |
| Browser capture | 2 | 2 |
| Diagnostic context | 3 | 21 |

The inventory is lexical rather than exhaustive.
Third-party and dynamically invoked behavior requires
separate inspection and runtime verification.

## Existing components to preserve

- SecretValue and the credential loader.
- Authenticated HTTP transport exception sanitization.
- Restricted GAD account provisioning diagnostics.
- Allowlisted effective execution settings.
- GAD resource ownership and dataset restoration.
- Primary and secondary failure preservation.
- Existing pytest logging and capture interfaces.
- Existing artifact path management for later reporting work.

Do not introduce competing credential, resource ownership
or execution configuration mechanisms.

## Diagnostic findings

### DIAG-001: Structured event contract

No common framework-owned structured event contract has
been established.

Define validated event types, severity and permitted fields.

Owner: Lesson 6.7.2.

### DIAG-002: Revealed sensitive values

SecretValue protects its ordinary string representations.
Explicit revelation produces a normal string.

Representation protection alone does not protect subsequent
logging, assertions or diagnostic serialization.

Owner: Lesson 6.7.3.

### DIAG-003: Failure message exposure

Native exception messages, assertion explanations, exception
chains, captured output and test identifiers may carry
sensitive values.

Actual retained-output exposure has not been established.

Owner: Lessons 6.7.3 and 6.7.4.

### DIAG-004: Diagnostic context and attribution

Establish consistent diagnostic context and distinguish
setup, call and teardown outcomes.

Preserve primary and secondary failures without publishing
unrestricted exception content.

Verify context isolation across scenarios and workers.

Owner: Lessons 6.7.4 and 6.7.5.

### DIAG-005: Capture eligibility

Disabled capture defaults do not establish that explicit
capture activation is prevented on sensitive paths.

Inspect supported plugin options and direct capture paths.

Verify enforcement before browser artifact integration.

Owner: Lesson 6.7.6.

## Proposed event contract

Evaluate a bounded set of fields:

- Event type.
- Severity.
- Run identifier.
- Safe suite and scenario identifiers.
- Worker and browser identifiers when applicable.
- Execution phase.
- Outcome.
- Duration with explicit units.
- Approved operation identifiers.
- Approved error category.

Do not accept arbitrary request or response objects,
unrestricted exception messages or arbitrary metadata.

Generate and validate diagnostic identifiers at trusted
boundaries. A syntactically valid string is not necessarily
safe for publication.

## Security boundaries

Use synthetic sentinels for sensitive-data verification.

Exclude credentials, tokens, cookies, authorization headers,
raw payloads, authenticated storage state, personal data,
private configuration and unrestricted exception content
from ordinary framework diagnostics.

Treat logging messages, arguments, structured fields,
tracebacks, exception notes and test identifiers as separate
potential disclosure paths.

Prefer preventing sensitive data from entering diagnostic
events over attempting to remove it after serialization.

Text redaction does not establish safety for screenshots,
videos, browser traces or other binary artifacts.

Keep raw authenticated capture disabled.

Do not claim that arbitrary third-party output or local
pytest debugging modes are safe without verification.

Do not publish synthetic sentinel values in evidence.

## Lesson boundaries

6.7.2: Structured logging and event validation.
6.7.3: Sensitive-data protection and redaction.
6.7.4: Phase-aware failure and cleanup diagnostics.
6.7.5: Diagnostic context and parallel execution isolation.
6.7.6: Capture restrictions and final security acceptance.

Lesson 6.8 owns persistent reporting, artifact storage,
retention, access controls and publication.

The 6.7 security gate must pass before eligible diagnostic
capture is integrated in Lesson 6.8.

## Acceptance requirements

- Structured event contract verified.
- Invalid and sensitive diagnostic inputs rejected or
  safely handled according to the approved contract.
- Synthetic sentinel absence verified in approved output.
- Setup, call and teardown outcomes distinguished.
- Primary and secondary failure evidence preserved safely.
- Scenario and worker context isolation verified.
- Explicit capture activation restrictions verified.
- Existing framework behavior and regression preserved.

If security acceptance fails, retain safe status-only
diagnostics and block the affected capture integration.

## Baseline verification

- Python files scanned: 307.
- Default inventory: 2256 tests.
- Collection: 2256 in 3.34 seconds.
- Credential, authentication and infrastructure regression:
  93/93 in 7.32 seconds.
- Pytest: 9.1.0.
- pytest-playwright: 0.10.0.
- Playwright: 1.65.3.
- pytest-xdist: 3.9.0.
- Dependency integrity passed.
- No source implementation changes.
- No new dependencies.
- No coding-agent invocation.

## Reference material

- https://docs.python.org/3.12/howto/logging-cookbook.html
- https://docs.pytest.org/en/stable/how-to/logging.html
- https://playwright.dev/python/docs/test-runners
- https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- https://www.johnbryce.co.il/catalog/professionals-courses/testing-automation/
- https://automation.co.il/qa-ai-syllabus/

## Related contracts

- target-architecture.md
- architecture-gap-analysis.md
- architecture-migration-plan.md
- gad-resource-lifecycle.md
- fixture-architecture.md
- issue-management.md

## Implemented event contract

Established in Lesson 6.7.2.

Package: exercises/diagnostics.

- events.py defines the validated immutable event model.
- event_logger.py emits events through Python standard logging.
- The dedicated logger namespace is qa.diagnostics.
- EventType, Operation, Phase and Outcome restrict categorical
  fields to explicitly approved values.
- Duration accepts non-negative integers in milliseconds.
- Boolean durations and incompatible field types are rejected.
- Severity is derived from the operation outcome.
- Explicit projection returns a fresh JSON-compatible dictionary.
- Validation errors do not echo rejected input values.
- The logger accepts only validated DiagnosticEvent instances.
- Structured records expose the payload through qa_event.
- JSON messages and structured metadata represent the same event.
- Existing logger levels, handlers and propagation are preserved.
- No persistent logging destination is introduced.

Initial event type: operation_completed.

Initial operations: api_read and api_write.

The interface is verified independently of application consumers.
Production event integration remains pending.

The initial implementation does not establish comprehensive
protection against arbitrary third-party output, exception
messages, test identifiers or browser artifacts.

Duration upper bounds and configurable logging-level names
remain security review targets for Lesson 6.7.3.

Verification:

- Diagnostic event tests: 22/22 in 0.25 seconds.
- Combined targeted regression: 157/157 in 79.18 seconds.
- Default inventory: 2278 tests.
- Compilation and dependency integrity passed.

## Sensitive-data protection

Established in Lesson 6.7.3.

Related findings: DIAG-002 and DIAG-003.
Parent GitHub issue: #66.

Controlled synthetic experiments reproduced two weaknesses:

- Diagnostic durations accepted excessively large integers.
- Structured severity names depended on the mutable Python
  logging-level registry.

Both weaknesses were corrected using RED-GREEN verification.

The diagnostic duration contract now permits integers from
zero through MAX_DURATION_MS (86400000 milliseconds).
This is a serialization contract limit, not an execution
timeout or artifact retention policy.

Structured severity names are fixed to INFO and WARNING
according to the event outcome.

Native logging severity numbers remain unchanged.

Additional synthetic sentinel verification established:

- Revealed sensitive strings are rejected in categorical
  fields and the duration field.
- SecretValue objects are rejected as event inputs.
- Validation messages do not echo rejected sensitive values.
- Rejected events do not generate diagnostic records.
- Emitting an event while handling an active exception does
  not attach its exception information or stack trace.
- Tested structured payloads and captured messages exclude
  the synthetic sentinel.

SecretValue representation protection does not extend to
explicitly revealed strings.

Native exception text and native logging-level names remain
potential disclosure surfaces outside the approved payload.

Do not publish unrestricted LogRecord objects or arbitrary
third-party logging output as approved diagnostic evidence.

Prefer prevention and explicit projection over generic
text redaction. No generic redaction utility is introduced
without a demonstrated consumer.

No real credential disclosure was established.

Verification:

- RED: 23 passed, 4 intentional failures in 0.42 seconds.
- GREEN: 27/27 in 0.12 seconds.
- Extended diagnostic regression: 34/34 in 0.24 seconds.
- Combined security regression: 207/207 in 8.75 seconds.
- Default inventory: 2290 tests.
- Compilation and dependency integrity passed.

Safe failure summaries, context isolation and capture
restrictions remain subject to subsequent acceptance gates.

## Phase-aware failure diagnostics

Established in Lesson 6.7.4.

Related findings: DIAG-003 and DIAG-004.
Parent GitHub issue: #66.
Dependent reporting issue: #67.

Implemented components:

- failures.py: bounded exception classification.
- phase_events.py: validated phase event contract.
- pytest_diagnostics.py: opt-in pytest integration.
- event_logger.py: shared structured event emission.

Failure summaries use approved error categories instead
of exception class names or unrestricted exception text.

Exception-group member ordering is preserved within the
following traversal limits:

- Maximum summarized members: 8.
- Maximum nesting depth: 8.
- Maximum visited nodes: 32.

Truncation is explicitly represented.

Exception notes are represented only by a Boolean presence
indicator for visited exceptions.

Exception messages, note contents, causes, tracebacks and
local variables are not included in approved summaries.

Existing GAD operation and cleanup exception preservation
remains unchanged.

Pytest integration:

- Explicit activation through --qa-diagnostics.
- Disabled by default.
- Supported phases: setup, call and teardown.
- Supported outcomes: passed, failed and skipped.
- Failed phases require a validated failure summary.
- Nonfailed phases exclude failure summaries.
- Duration uses the existing bounded diagnostic contract.
- Native pytest reports are returned unchanged.
- Raw test identifiers are excluded from phase events.
- Expected failures retain pytest's skipped outcome.
- Strict unexpected passes retain pytest's failed outcome.

Pytest phase attribution does not imply resource lifecycle
attribution. Cleanup failures may occur inside a call phase.

An absent call-phase report must not be interpreted as a
successful call.

Controlled subprocess verification covered ten scenarios
in three execution modes:

- Diagnostics disabled: no diagnostic events.
- Diagnostics enabled: 28 validated phase events.
- Diagnostic emitter failure: no diagnostic events.

Native phase outcomes and subprocess exit status remained
unchanged in all three modes.

Synthetic credential verification additionally covered:

- Credential loading and subsequent failure projection.
- Authenticated HTTP request preparation.
- Injected authenticated transport failure.
- Sanitized HTTP exception representations and traceback.
- Approved structured events and captured messages.

No synthetic sentinel was observed in the tested approved
diagnostic surfaces.

Native pytest failure output remains a potential disclosure
surface and is not approved for unrestricted publication.

Diagnostic processing exceptions currently result in omitted
events. Diagnostic completeness tracking remains required
before acceptance of persistent reports in Lesson 6.8.

Run and test correlation, worker isolation and capture
restrictions remain pending.

Verification:

- Initial phase experiment: 5/5 scenarios, 14 reports.
- Initial failure summary regression: 21/21 in 0.24 seconds.
- Lifecycle compatibility: 120/120 in 3.27 seconds.
- Combined diagnostic regression: 75/75 in 0.60 seconds.
- Configuration compatibility: 117/117 in 67.59 seconds.
- Subprocess integration: 3/3 in 2.24 seconds.
- Credential boundary regression: 2/2 in 0.92 seconds.
- Final targeted regression: 220/220 in 72.70 seconds.
- Default inventory: 2336 tests.
- Compilation and dependency integrity passed.

## Diagnostic context and execution isolation

Established in Lesson 6.7.5.

Related finding: DIAG-004.
Related GitHub issues: #66 and #67.

DiagnosticContext establishes three immutable identities:

- Run identity: generated by the pytest controller.
- Worker identity: generated independently per execution process.
- Test identity: generated per pytest item execution protocol.

All identities use UUID version 4 and canonical lowercase
hexadecimal serialization.

Context validation rejects invalid types, unsupported UUID
versions, malformed transport values and duplicate identities
within a context.

UUID format validation alone does not establish provenance.
The pytest integration generates identities internally and
does not derive them from raw test identifiers, credentials,
environment variables or user-supplied run names.

Execution context ownership:

- Run and worker identities reside in pytest configuration stash.
- Test execution context resides in pytest item stash.
- The controller propagates its run identity through workerinput.
- Each worker generates its own worker identity.
- Test context remains consistent across execution phases.
- Test context is removed when the execution protocol finishes.

Missing or malformed worker run identities suppress diagnostic
projection rather than creating misleading replacement identities.

PhaseEvent supports optional validated context for compatibility
with manually constructed events.

The pytest integration requires valid context before producing
a diagnostic phase event.

Approved phase projections are available through the existing
diagnostic logger and qa_diagnostic_event report metadata.

Logger emission failure does not discard a valid projection
already attached to the native pytest report.

Native pytest outcomes remain unchanged.

Controlled verification established:

- Sequential execution: one run, one worker, eight test identities.
- Parallel execution: one run, two workers, eight test identities.
- Both successful modes produced 24 correlated phase events.
- Separate parallel invocations produced disjoint identity sets.
- Missing and invalid worker identities suppressed projection.
- Disabled diagnostics produced no diagnostic projections.
- Sensitive parametrized identifiers were excluded.
- Test context cleanup was verified.
- Diagnostic emitter failure preserved valid report projections.

The diagnostic regression itself was also executed with two
xdist workers and diagnostics enabled.

The diagnostic context fixture was renamed to avoid unintended
Playwright browser parametrization.

Persistent artifact ownership, diagnostic completeness tracking
and publication controls remain assigned to Lesson 6.8.

Verification:

- Context model regression: 24/24 in 0.21 seconds.
- Fixture isolation regression: 24/24 in 0.34 seconds.
- Combined integration regression: 102/102 in 3.81 seconds.
- Phase and parallel integration: 29/29 in 13.32 seconds.
- Complete diagnostic regression: 110/110 in 12.54 seconds.
- Extended subprocess integration: 9/9 in 12.59 seconds.
- Parallel diagnostic regression: 111/111 in 14.70 seconds.
- Final targeted regression: 253/253 in 75.62 seconds.
- Default inventory: 2369 tests.
- Compilation and dependency integrity passed.

## Interim capture policy and security acceptance

Established in Lesson 6.7.6.

Related findings: DIAG-002, DIAG-003 and DIAG-005.
Related GitHub issues: #66 and #67.

### Capture boundary investigation

Installed pytest-playwright version: 0.10.0.

The initial collection experiment accepted explicit tracing,
video and screenshot activation in both the default and GAD
suites.

All ten baseline invocations completed without creating
browser artifact files because test bodies were not executed.

Source review established that:

- Browser tracing can include screenshots, snapshots and sources.
- Playwright API request tracing uses the same tracing option.
- Failure-only recording can create temporary sensitive artifacts
  before the final test outcome becomes available.
- The plugin automatically deletes its configured output directory
  even when recording is disabled.
- Existing framework authentication snapshots remain in memory.

The investigation established an enforcement gap, not evidence
of an existing credential disclosure.

### Interim enforcement

The framework applies a default-deny capture policy during
pytest configuration, before collection and resource creation.

The policy applies independently of --qa-diagnostics.

Restricted configuration includes:

- Browser and API tracing.
- Video recording.
- Automatic screenshots and full-page screenshot activation.
- Playwright CLI debugging.
- Native traceback local-variable display.
- Native JUnit XML output.
- Explicit and INI-configured raw log files.

Policy errors contain fixed option names rather than supplied
values or destination paths.

CLI, PYTEST_ADDOPTS and pytest configuration-file activation
paths are covered by regression tests.

The root delete_output_dir fixture temporarily disables the
plugin's automatic output-directory deletion.

Existing directory content is preserved in sequential and
parallel executions.

### Synthetic authenticated security verification

The existing local session server was reused to exercise:

- Server-issued authentication cookies.
- In-memory browser storage state.
- Synthetic credential-bearing local storage.
- Independently authenticated Playwright API requests.
- Safe structured failure diagnostics.
- Absence of browser video recording.
- Absence of new files in the plugin's temporary artifact directory
  at the tested observation points.

Chromium, Firefox and WebKit passed.

The temporary artifact inspection is a version-specific test
against the pinned pytest-playwright implementation, not a
production dependency on private plugin interfaces.

The complete GAD browser matrix passed with diagnostics enabled
and recording explicitly disabled.

The selected GAD output directory retained its original marker
and contained no additional entries after execution.

### Security boundary and limitations

The interim policy governs supported framework entry points and
tested capture interfaces.

It is not a sandbox against arbitrary Python code, third-party
plugins, direct capture calls or shell redirection.

Native terminal output and exception details are not approved
sanitized evidence.

Absence of files at tested observation points does not establish
comprehensive filesystem confidentiality.

No raw authenticated recording, private debugging exception,
persistent diagnostic collector or publication path is authorized.

Lesson 6.8 must independently establish capture eligibility,
source-side enforcement, run-owned storage, worker isolation,
completeness tracking, access control, expiry and publication
restrictions before enabling eligible artifacts.

Issue #64 remains an external GAD application finding.

Issue #66 remains open until post-merge security acceptance.

Issue #67 remains open for Lesson 6.8.

### Verification

- Baseline capture configuration investigation: 10/10.
- Interim capture policy verification: 28/28.
- Capture policy regression: 25/25 in 24.58 seconds.
- Combined diagnostic regression: 136/136 in 37.97 seconds.
- Authenticated browser security matrix: 3/3 in 10.67 seconds.
- Combined security regression: 315/315 in 57.54 seconds.
- Full sequential regression: 2395/2395 in 191.88 seconds.
- Full parallel diagnostic regression: 2395/2395 in 185.59 seconds.
- Sequential GAD browser matrix: 53/53 in 170.91 seconds.
- GAD output preservation: passed.
- Unexpected GAD output entries: zero.
- Default inventory: 2395 tests.
- Compilation and dependency integrity passed.

Pre-merge security acceptance passed.

Final authorization requires the established merge and
post-merge verification procedure.

## Final security gate acceptance

Date: 2026-12-16.

Lesson 6.7 was merged through pull request #71.

The merged implementation matches the accepted feature tree.

Post-merge verification:

- Default regression: 2395/2395.
- Targeted security regression: 171/171.
- Authenticated browser security matrix: 3/3.
- Dependency integrity passed.

The mandatory Lesson 6.7 security gate is accepted.

This acceptance authorizes Lesson 6.8 implementation work,
not unrestricted artifact recording or publication.

The interim capture restrictions remain active until
replacement controls are independently implemented and verified.

Issue #66 is eligible for closure based on the accepted
policy and synthetic security verification.

Issue #67 remains open for reporting, ownership, completeness
tracking and artifact policy enforcement.

All previously documented security limitations remain applicable.

## Lesson 6.8 implementation status

The historical Lesson 6.7 deferrals above led to a controller-owned safe report,
explicit private local publication and ownership-checked retention in Lesson 6.8.
Supported JUnit, native `--log-file` and browser recording options remain blocked.
The integration audit found that pytest's separate `--debug` writer ran before
the configuration guard. Lesson 6.8.7.1 rejects the effective debug option
during pytest startup, before it can open the destination. With the project's
initial conftest, the diagnostics plugin checks pytest's preliminary parsed
options during historic `pytest_addoption` registration. A preloaded diagnostics
plugin also checks the options in `pytest_load_initial_conftests`. Pytest 9.1.0
has already combined command-line, environment and configuration arguments at
these points. Its `pytest_cmdline_parse` wrapper opens the native trace only
after configuration parsing returns. Review this ordering when upgrading pytest.
The guard applies to runs that load the repository's diagnostic plugin.
[Pytest plugin discovery](https://docs.pytest.org/en/9.0.x/how-to/writing_plugins.html) · [Pytest startup hook reference](https://docs.pytest.org/en/9.0.x/reference/reference.html#pytest.hookspec.pytest_load_initial_conftests)

[Lesson 6.8 integration audit](reporting-integration-audit.md)
