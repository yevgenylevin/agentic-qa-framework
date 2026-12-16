# Reporting and Failure Artifact Inventory

Lesson 6.8.1, assessed on 2026-12-16. The QA baseline is `128334e` on
`feature/lesson-6.8`. The read-only `hello-world-gitops` reference is `3df260a`.
Findings come from tracked source, the installed pytest and pytest-playwright
implementations, and the Lesson 6.7 verification record in `COURSE_STATE.md`.
The runtime evidence below comes from that checkpoint and existing tests.

Later Lesson 6.8 commits implemented the safe schema, controller aggregation,
private local publication, explicit retention and structured failure evidence.
The inventory and recommendations below describe the `128334e` starting point.
[Lesson 6.8 integration audit](reporting-integration-audit.md)

## Architecture at the Lesson 6.8.1 baseline

`pytest.ini` discovers `tests/` by default. The explicit `integration_tests/gad/`
entry point uses the same root `conftest.py` and diagnostic plugin. Native pytest
owns terminal reporting, exit status, capture and the setup, call and teardown
reports. The framework layers an opt-in safe phase projection onto those reports.
The standalone CSV runner has its own report schema and filesystem lifecycle.

1. During configuration, `pytest_diagnostics.py` validates recording and output
   options regardless of whether `--qa-diagnostics` is present. With diagnostics
   enabled, it establishes the run and process identities. `pytest_configuration.py`
   separately resolves opt-in browser preferences and observes execution mode.
2. In xdist, the controller passes its run UUID through `workerinput`. Each worker
   creates its own UUID, and `pytest_runtest_protocol` creates an execution UUID per
   item and clears its context from the item stash on exit. In a sequential run the
   executing process owns both run and process identities. GAD stays sequential.
3. `pytest_runtest_makereport` projects an eligible native phase report into validated
   `qa_diagnostic_event` metadata, then emits the same event through `qa.diagnostics`.
   It preserves native outcomes. Failed setup may omit call, and a cleanup failure
   can occur during call. A logging failure can leave valid report metadata available.
4. Native reports continue to reach pytest consumers. There is no framework collector
   or session-end writer for the projection. A missing or invalid worker identity,
   invalid phase data, or other projection failure can leave a report without safe
   metadata. Current code does not account for those omissions.

## Component inventory

| Component | Source and behavior |
| --- | --- |
| Pytest entry and hooks | `pytest.ini`, `conftest.py`, `exercises/file_handling/pytest_configuration.py`, `exercises/diagnostics/pytest_diagnostics.py`. The root registers settings and diagnostics, wraps the Playwright context fixture for browser timeout, disables the plugin's output deletion, and rejects distributed GAD collection before scheduling. The GAD environment fixture also requires sequential execution. |
| Native terminal and JUnit | `pytest.ini`, `exercises/diagnostics/capture_policy.py`, and the installed `_pytest/junitxml.py`. Pytest supports terminal summaries and built-in `--junit-xml`/`--junitxml`. The XML plugin ordinarily installs a controller-side writer, reads native item and collection results, and can include native failure text, node-derived names, properties and configured captured output. The repository denies the XML destination (`xmlpath`) and native log-file output. `pytest-html` is absent from `requirements.txt`. [Pytest output documentation](https://docs.pytest.org/en/stable/how-to/output.html) |
| Safe diagnostic records | `exercises/diagnostics/events.py`, `phase_events.py`, `failures.py`, `context.py`, `event_logger.py` and `pytest_diagnostics.py` in the same package. Reuse the immutable bounded phase data, exception-category summaries, provenance-aware UUID handling and explicit JSON-compatible projections. `qa_event` on the logging record mirrors its JSON message. The logger uses existing handlers and does not install a file sink. |
| Browser capture capability | Installed `pytest_playwright/pytest_playwright.py` from the `pytest-playwright` pin in `requirements.txt`. The plugin's `new_context` registers browser contexts with its recorder. Playwright API tracing has separate request-context instrumentation. The recorder can stage traces/videos and attach retained artifact references to teardown report properties, with optional HTML integration if separately installed. These capabilities are blocked by the repository capture policy. Direct context creation in `tests/test_yaml_playwright_integration.py` and `tests/test_playwright_lifecycle.py` does not use that recorder's browser-context path. [Playwright pytest plugin reference](https://playwright.dev/python/docs/test-runners) |
| GAD | `integration_tests/gad/conftest.py` (`gad_browser_context`, `_open_authenticated_browser`, `_gad_account_scope`), `integration_tests/gad/test_authentication.py`, `exercises/gad/environment.py`, and `tools/gad/TEST_DATA.md`. GAD directly opens browser contexts, applies the page timeout, restricts HTTP to the disposable origin, blocks service workers and closes WebSockets. There is no GAD-specific persistent failure artifact collector. The authentication test transfers state in memory. Docker command output is captured internally and failures are summarized. The development Compose instance is outside the fixture's ownership. |
| Reporting configuration | `exercises/file_handling/config/qa_config.yaml`, `exercises/file_handling/config/environments/production.yaml`, `exercises/file_handling/yaml_configuration_validator.py`, `exercises/file_handling/execution_settings.py`, and `exercises/file_handling/pytest_configuration.py`. YAML `reporting.enabled`, `formats` and `output_directory` serve the CSV runner. The base config enables JSON and CSV under `generated`; production selects JSON. `ProfileExecutionSettings` and `get_safe_effective_settings()` expose execution information, with no pytest persistence or retention settings. |
| Path and write helpers | `exercises/file_handling/artifact_manager.py` (`ArtifactManager`) validates components, rejects existing run directories and checks path containment. `exercises/structured_data/json_atomic_write.py` (`write_json_atomic`) stages a temporary file beside the target, replaces it and removes leftover temp files on ordinary error paths. Reuse as candidates for run allocation and single-writer summaries. They do not supply a security policy, concurrent aggregation, or host-loss durability. |
| Independent reporting paths | `exercises/data_driven_framework/cli.py`, `exercises/data_driven_framework/reporting.py`, `exercises/oop/mini_framework/reporter.py`, `exercises/oop/mini_framework/main.py` and `exercises/file_handling/file_basics.py`. The CSV runner formats JSON and CSV from its own results, the mini-framework can write its own JSON, and the file exercise produces `test_report.txt`. These overlap in formatting, path selection and status summaries. CSV/mini-framework reports can include scenario descriptions and messages and are outside the safe phase schema. Preserve their existing formats and exit contract. |

## Artifact ownership and lifecycle

| Surface | Existing path, ownership and cleanup |
| --- | --- |
| Safe pytest diagnostics | Run and process IDs reside in config stash and test context resides in item stash. The metadata has no artifact path or durable owner. The config projection is a separate allowlisted input for a future summary. There is no shared report file, worker output partition or completion manifest. |
| Plugin artifacts | `--output` defaults to `test-results/`. The plugin derives per-item directory names from slugified node IDs, truncates with a hash when needed, and has a retry suffix when compatible rerun metadata exists. Artifact names include `test-<status>-<n>.png`, `trace.zip` and `video.webm`, with indices for multiple captures. The plugin can stage data in a session temporary directory and ordinarily finalizes retention around teardown. The root no-op `delete_output_dir` preserves any pre-existing output. There is no repository-owned run or worker namespace for plugin destinations, and names derived from raw parameter IDs are unsuitable for approved artifacts. |
| GAD and test-owned files | GAD owns disposable Docker resources and in-memory authentication state. `.gad-recovery/` holds local ownership evidence for explicit recovery and is unrelated to test reports or expiration. Playwright file tests use `tmp_path` for functional downloads. These paths follow their own lifecycle and must remain outside reporting cleanup. See `docs/gad-resource-lifecycle.md`, `tools/gad/README.md` and `tests/test_playwright_file_interactions.py`. |
| Standalone reports | By default the CSV runner writes `exercises/file_handling/generated/<run-id>/reports/execution_report.json` and `.csv` according to configured formats. Its CLI supplies the run ID and can override the output base. `ArtifactManager` also initializes `logs`, `screenshots` and `traces` categories. The presence of those directories does not imply capture. JSON replacement is atomic per file; the JSON/CSV pair is not committed as a unit. Existing code does not expire completed or partial runs. |
| Git and access | `.gitignore` covers `test-results/`, `playwright-report/`, the default exercise output paths and `.gad-recovery/`. It does not establish access restrictions, cover every caller-selected output directory or enforce expiry. No reporting-specific access, storage quota, retention or publication policy is implemented. |

## Existing test coverage

| Evidence | What it establishes |
| --- | --- |
| `tests/test_diagnostic_events.py`, `tests/test_diagnostic_phase_events.py`, `tests/test_diagnostic_failures.py`, `tests/test_diagnostic_context.py` | Field validation, bounded ordered failure summaries, immutable identities and safe projections, structured logging, and exclusion of sensitive input from approved records. |
| `tests/test_pytest_diagnostics_integration.py` | Subprocess phase outcomes and exit status with diagnostics off, enabled and with emitter failure. Phase attribution, worker-to-controller report metadata, UUID propagation and isolation, invalid worker identity handling, and exclusion of raw parametrized identifiers. Run correlation is covered in sequential and two-worker modes. |
| `tests/test_diagnostic_capture_policy.py`, `tests/test_playwright_server_sessions.py` | Rejected recording and raw-output activation via tested CLI, `PYTEST_ADDOPTS` and INI routes, including denied JUnit and log files. Existing output survives sequential and xdist runs. Synthetic authenticated browser/API checks verify safe failure events, in-memory state and absence of new capture at the tested points. |
| `tests/test_credentials.py`, `tests/test_authenticated_local_api_http.py`, `tests/test_http_client_authentication.py`, `tests/test_gad_infrastructure.py` | Representation redaction and authenticated failure boundaries, plus GAD ownership, cleanup faults and native failure visibility. They do not certify unrestricted native output for retention. |
| `tests/test_data_driven_reporting.py`, `tests/test_execution_settings.py`, `tests/test_pytest_configuration.py` | Standalone reporting options, formats and contents, separate run directories and duplicate run rejection, plus independent configuration and xdist projection behavior. They do not test pytest artifact persistence. |

The latest Lesson 6.7 checkpoint records 2,395 default tests passing after merge,
171 targeted security tests passing, and 3 authenticated browser security executions
passing. Before merge, 53 GAD browser-matrix executions passed with capture off and
the existing output marker preserved. This inventory did not rerun those gates.

## Security constraints inherited from Lesson 6.7

- Raw authenticated artifact capture remains prohibited, including screenshots,
  video, traces, DOM or network snapshots, and persisted authentication state.
  GAD's registration response has been observed to contain a password field
  (external application issue #64). In-memory state contains reusable credentials.
  No retained credential exposure was established by this inventory.
- The supported pytest entry points reject enabled recording, full-page screenshots,
  Playwright CLI debugging, `--showlocals`, native JUnit and native log-file output.
  The restrictions apply even when `--qa-diagnostics` is absent. Failure-only
  retention cannot establish capture eligibility, since content may already exist
  in memory or temporary storage before the result is known.
- Publishable content needs explicit field provenance and an allowlisted projection.
  Exclude raw pytest IDs, captured streams, arbitrary log records, exception text or
  notes, credentials, headers, cookies, and request/response bodies. `SecretValue`
  protects ordinary representations. Revealed values require source-side controls,
  and text redaction cannot sanitize arbitrary binary artifacts. Verify with synthetic
  sentinels without printing their values. [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- Native interactive output is outside the sanitized contract. The pytest option
  guard does not sandbox direct capture APIs, arbitrary plugins or shell redirection.
  Any future eligibility change requires independent verification of source capture,
  access, retention and publication. The earlier local debugging proposal in
  `docs/target-architecture.md` is not authorization to record authenticated content.
  See `docs/diagnostic-architecture.md` and the current acceptance for issue #66.

## DevOps reference assessment

At `3df260a`, `Jenkinsfile` separates build, Trivy scan and image publication.
The scan exits nonzero for the configured CRITICAL threshold before image push.
That stage ordering is a model for checking artifact safety before a future
publication step. `README.md` describes the stage and requests a manual pipeline
screenshot as evidence. `Jenkins Pipeline Console Output.txt` contains task and
final-status evidence, and `JenkinsScreenShot.png` is tracked alongside it.
The pipeline supplies no test-result publisher, artifact archiver, or retention
configuration. Use the explicit gate and bounded summary pattern. Keep raw
console transcripts and screenshots out of the QA publication design, and leave
the deployment job and its credential-bearing Git URL outside the reuse scope.

## Gaps by severity

| Severity | Finding | Evidence and consequence |
| --- | --- | --- |
| High | ARCH-002 / #67. Durable phase results and completeness are missing. | The accepted phase projection is transient. Failures before item execution, interrupted sessions, worker loss and projection failures can leave gaps. Distinguish failed, skipped, unexecuted and unavailable evidence before interpreting partial results. |
| High | ARCH-001 / ARCH-002. No approved artifact persistence or eligibility policy. | The deny-by-default guard is active. Native XML, logs, raw parameter-derived names and browser recordings can expose sensitive content if enabled or copied. A future GAD seam must preserve isolation and refuse authenticated capture. This is a risk of unsafe integration, with existing controls in place. |
| High | ARCH-002. Ownership and retention are unimplemented for pytest outputs. | The plugin has a generic output base and item-derived names. The cleanup override avoids unowned deletion. No current paths or writer rules establish isolation for concurrent persistent runs, access controls, or expiry. |
| Medium | Browser and infrastructure failure coverage differs by producer. | Managed and direct contexts have different recording seams, and a pre-browser setup error cannot have a browser image. Safe lifecycle summaries can explain failures earlier than a capture layer. |
| Medium | Several result and configuration models cover overlapping needs. | Native pytest reports, safe diagnostic events, CSV/JSON and the teaching reporter carry related outcomes with different schemas. The safe event exists in report metadata and a log record. A collector consuming both would risk double counting. Existing CSV settings are not a pytest reporting contract. |
| Low | No approved machine-readable interchange or browsing interface. | Native JUnit and optional HTML integration exist upstream. A local safe summary can be validated before committing to a transport or consumer. |

## Recommended Lesson 6.8 sequence

Lesson 6.8.2 implements the in-memory portion of step 1. See the
[Safe Report Schema and Completeness Contract](safe-reporting-contract.md).

1. Define the safe result schema, completeness rules and access/expiry contract.
   Include stable run and execution identity, separate phases, run-level failures,
   collector errors, and incomplete executions. Start with status-only evidence.
2. Consume `qa_diagnostic_event` once through the pytest report stream. Establish
   a single controller writer and validate the sequential and xdist path, including
   independent invocations, missing projections, startup and teardown failures,
   worker loss and interrupted execution. Preserve native outcomes and the CSV contract.
3. Establish exclusive run storage and per-worker paths where worker files are
   needed. Evaluate `ArtifactManager` for path allocation and `write_json_atomic`
   for controller summaries. Enforce access, bounded retention and ownership-checked
   cleanup before adding persisted attachments. Verify collision and partial-write cases.
4. Evaluate explicitly eligible synthetic, unauthenticated artifact sources only.
   Exercise pre-browser failures through safe phase evidence and review the managed
   and direct context seams separately. Verify allowed contents and denied capture,
   including archive contents and filenames, with synthetic sentinel tests.

## Deferred functionality and open decisions

- GitHub Actions, Jenkins integration, uploads, external dashboards and report
  ingestion belong to later integration work. HTML reporting, links to raw artifacts,
  and JUnit re-enablement are deferred. A future JUnit representation would need
  approved fields and consumer validation.
- Rich browser attachments remain deferred pending explicit eligibility and source-side
  security checks. Raw authenticated capture and private authenticated debugging remain
  prohibited. Recovery records and ordinary test temporary files stay outside cleanup.
- Open decisions include whether safe JSON alone meets the first consumer's needs,
  how to attribute collection and worker loss without raw names, whether worker files
  are necessary, and what cross-platform permissions, expiry defaults and orphan
  cleanup rules can be verified. The seven-day target in `docs/target-architecture.md`
  is a proposal rather than an implemented retention period.
