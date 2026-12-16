# Lesson 6.1.3 — Target architecture and dependency boundaries

## Scope and architectural goals

This target extends the existing QA framework at `1cf67c00906affc28c5a190b70a8decd208f0d28` on `feature/lesson-6.1`. It addresses the findings in the [gap analysis](architecture-gap-analysis.md) using the implementations in the [architecture inventory](architecture-inventory.md). The [course checkpoint](../COURSE_STATE.md) records the historical Windows-local baseline of 2103/2103 default tests, 20/20 sequential GAD tests, and 52/52 GAD browser-matrix executions.

The target preserves current local entry points and teaches the same framework through its normal operation. It gives future Docker, CI/CD, and controlled agentic/MCP execution the same configuration, lifecycle, and results contracts as human-led runs. Boundaries are logical and follow responsibilities. Existing file locations, absolute imports, and commands remain the compatibility baseline. Physical relocation, separately installed packages, GAD parallelism, and deployment platforms require independent justification. This document defines behavior and acceptance criteria. Lesson 6.1.4 owns implementation sequencing.

## Responsibility mapping and dependency direction

| Boundary | Existing implementation | Target responsibility |
| --- | --- | --- |
| Execution entry points | `pytest.ini`, `README.md`, `exercises/data_driven_framework/cli.py` (`main`) | Select the suite or dataset, resolve applicable options and prerequisites, own the run identity, and return the correct outcome. Keep default pytest, explicit GAD, and CSV invocations distinct. |
| Configuration and environment | `exercises/file_handling/unified_configuration_loader.py` (`load_unified_configuration`), `exercises/file_handling/yaml_configuration_loader.py` (`load_configuration`), `exercises/file_handling/environment_configuration_adapter.py` (`build_environment_overrides`), `exercises/file_handling/yaml_configuration_validator.py` (`validate_configuration`) | Resolve validated, typed settings for entry points that opt into profiles. Credentials are resolved separately through `exercises/file_handling/credential_loader.py` (`load_required_secret`). |
| Fixture and resource composition | `tests/conftest.py` (`_serve_api`, `api_client_factory`), `integration_tests/gad/conftest.py` (`gad_environment`, `gad_browser_context`, `_gad_account_scope`) | Own creation, scope, dependency injection, and teardown. Share lifecycle services where helpful while keeping suite-specific policies with the suite. |
| Reusable components | `exercises/api_testing/http_client.py` (`HttpClient`), `exercises/api_testing/retry_policy.py` (`RetryPolicy`), `exercises/api_testing/openapi_response_validator.py` (`OpenApiResponseValidator`), `exercises/database_testing/database_client_factory.py` (`create_database_client`) | Supply HTTP, validation, retry, and database primitives that can be used independently of pytest and applications. Keep configured factories as explicit composition seams. |
| Domain clients and page objects | `exercises/gad/accounts.py` (`authenticate_api`, `provision_account`), `exercises/gad/pages/articles.py` (`ArticlesPage`), `exercises/gad/pages/registration.py` (`RegistrationPage`) | Encapsulate application-specific API operations, locators, and browser synchronization. Receive managed clients or pages and keep business expectations in scenarios. |
| Test scenarios and exercises | `tests/test_api_workflow_integration.py`, `integration_tests/gad/test_business_workflows.py`, `tests/test_yaml_playwright_integration.py`, `exercises/data_driven_framework/orchestrator.py` (`execute_run`) | Own test data, sequencing, and outcome assertions. Preserve standalone teaching entry points. Keep the reused mini-framework modules behind the CSV workflow's existing adapters. |
| Applications under test and test doubles | `exercises/api_testing/service.py` (`create_app`), `exercises/api_testing/virtual_service.py` (`VirtualService`), `tools/gad/compose.yaml` | Expose application behavior to tests. Keep the Flask app, virtual service, and external GAD image behind their interfaces and lifecycle owners. |
| Diagnostics and results | `exercises/file_handling/artifact_manager.py` (`ArtifactManager`), `exercises/data_driven_framework/reporting.py` (`persist_reports`), `exercises/structured_data/json_atomic_write.py` (`write_json_atomic`), pytest and pytest-playwright reporting | Own run-scoped paths, phase outcomes, safe configuration summaries, and permitted artifact metadata. Reuse the CSV helper conventions while preserving its result and exit-code contract. |
| Future CI/CD and agentic interfaces | Documented CLI entry points in `README.md` are the integration seam. | Invoke approved named entry points with validated options, explicit permissions, and bounded execution. Consume structured status and approved artifacts. Keep human authorization for Git mutations and access to sensitive resources. |

Arrows show permitted calls or dependencies between responsibilities. Dashed arrows represent future entry points.

```mermaid
flowchart TD
    CI["CI jobs and approved agent or MCP tools"] -.-> Entry["QA entry points"]
    Entry --> Settings["Settings resolution"]
    Entry --> Fixtures["Fixtures and resource managers"]
    Entry --> Scenarios["Scenarios and assertions"]
    Entry --> Results["Diagnostics and results"]
    Scenarios --> Fixtures
    Scenarios --> Domain["Domain clients and page objects"]
    Scenarios --> Core["Reusable components"]
    Fixtures --> Domain
    Fixtures --> Core
    Fixtures --> Target["Applications and test doubles"]
    Domain --> Core
    Domain --> Target
    Target -->|local Flask storage only| Core
    Fixtures --> Results
    Settings --> Primitives["Validation, retry policy, and secret types"]
    Core --> Primitives
    Results --> Primitives
```

Entries and fixtures pass validated settings or explicit values to consumers. Configured factories may use settings helpers, and settings validation may reuse a leaf policy such as `RetryPolicy`. Shared clients must remain independent of fixture and scenario imports. Domain code may call the application over its interface. Local fixtures may start an application through its factory, and the training Flask app may keep using shared SQLite primitives through storage. The external GAD application remains a runtime boundary. Output services accept sanitized events from execution and resource owners. They do not own fixture state or test outcomes. Future orchestrators use typed, allowlisted actions and never gain direct access to Docker lifecycle commands, arbitrary shell execution, secrets, or raw artifacts through the QA interface.

## Configuration contract

**Precedence.** For profile-aware commands, select the environment explicitly and resolve base YAML → named environment YAML → dotenv → process environment → explicit runtime overrides. Use the existing loaders with strict validation of the base and successive merged settings. Reject overrides that change the selected environment or violate the schema. Retain YAML-only configuration exercises and the existing credential precedence of process before dotenv. Missing or blank required credentials fail validation without disclosing their contents.

| Setting class | Target rule |
| --- | --- |
| CLI and user execution settings | For supported fields, explicitly supplied CLI options populate the highest runtime layer and win over a lower profile value. Omitted CLI flags must preserve profile values on profile-aware commands. Keep environment and dotenv-file selection as inputs to resolution. Explicit pytest browser choices replace the profile's browser selection for that run, including a list for browser matrices. Headed mode and timeout apply only where the entry point exposes them. Preserve existing plugin flags and defaults when running without a profile. Normalize units at the boundary, including converting `QA_TIMEOUT` seconds to browser milliseconds once. CSV retains its explicit environment, dataset, run ID, env file, and output override. |
| Deterministic local fixtures | Keep function-local server, database, client, and temporary paths independent of ambient profiles, proxy settings, and credentials. Tests that exercise the configuration system inject their own configuration inputs. A normal checkout run must not silently pick up a remote endpoint or workspace dotenv override for a deterministic fixture. |
| Fixture-owned controls | Default pytest workers require explicit opt-in for that invocation. GAD is serial even if a profile enables parallelism. Reject incompatible worker requests. GAD uses a verified local Docker endpoint and a fixture-assigned dynamic loopback port, the image and platform specified in Compose, ownership checks, an approved restore operation, and bounded readiness and restoration. Ordinary CLI, dotenv, and YAML overrides cannot change these rules, widen networking, replace the pinned image, or redirect the integration suite to the development instance. |
| Secrets and transport | Keep actual values out of ordinary settings and reports. Resolve configured credential references at the consumer boundary, use synthetic identities for GAD, and preserve authenticated HTTPS validation with the existing explicit loopback exception. |
| Safe effective settings | Report an allowlist such as suite, profile name, browser selection, headed flag, worker count, timeout with units, and diagnostic policy. Source labels such as profile or CLI may accompany those fields. Omit raw environment/config dumps, credential references or values, full URLs, user-specific paths, headers, and account identifiers. |

## Execution support matrix

| Mode | Status | Prerequisites and execution contract |
| --- | --- | --- |
| Default pytest on a Windows host | **Verified baseline** | Run `python -m pytest` from the checkout with a Python 3.12 virtual environment and `requirements.txt`. Install the Playwright browser binaries matching the pinned Python package for the browsers selected. Allow loopback listeners and per-test temporary files. Sequential by default, with opt-in such as `-n 2 --dist load`. Docker, Node, and GAD are outside its prerequisites. |
| GAD pytest on a Windows host | **Verified baseline** | Run `python -m pytest integration_tests/gad -n 0`, including when supplying multiple browser options. Require Docker CLI access to the verified local endpoint, an already available digest-pinned Linux/amd64 GAD image, compatible Playwright binaries, and access from the test process to the port published on Docker host loopback. Compose manages the separate development instance and provides image metadata for the disposable test harness. |
| Standalone CSV on a Windows host | **Existing checkout entry point** | `python -m exercises.data_driven_framework.cli` takes a named profile, CSV input, and run ID and writes configured JSON/CSV outputs to a writable destination. Preserve the existing exit-code semantics for success, failed checks, and execution errors. It uses the Python environment and its data libraries. It does not launch browsers or Docker. |
| Optional tools | **Existing, opt-in** | `tools/curl/README.md` and `tools/postman/README.md` describe tools that use a running local service. `tools/swagger/README.md` and `tools/swagger/package-lock.json` define the separately provisioned Node tooling for the Swagger UI demo. `tools/gad/README.md` documents the optional Compose-based development instance. |
| Linux host execution | **Proposed validation target** | Validate each core entry point independently on a clean Linux host with Python 3.12, the pinned dependencies, appropriate browser binaries and system libraries where applicable, and working loopback and temporary-file semantics. GAD additionally needs a usable local Unix-socket Docker endpoint and the pinned image on a compatible platform. Existing endpoint doubles are not host acceptance evidence. |
| Hosted CI, containerized runner, ARM | **Conditional** | CI orchestration may invoke accepted host entry points. Containerized GAD execution requires separate evidence of local Docker ownership and host-loopback reachability from the test process. Other architectures require explicit image, browser, and runner compatibility validation. Socket access alone does not establish port reachability. |

## Resource lifecycle contract

- Preserve module scope for the default OpenAPI validator and function scope for mutable loopback servers, clients, and databases. Close clients before servers, shut down and join server threads, and release database handles before their temporary directories are disposed. With xdist each process owns its own fixture instances. Plugin-managed browsers remain session-scoped in their process and test contexts remain function-scoped.
- Reuse `exercises/gad/environment.py` (`DisposableGad`, `wait_until`) and `exercises/gad/dataset.py` (`DefaultDataset`, `DefaultDataset.verify`, `DefaultDataset.restore`). The GAD session starts its own labeled container, verifies identity, image, and network binding, and polls for readiness within a fixed budget. The dataset fixture then verifies the fingerprint and reference data. Each test checks readiness. Ownership is rechecked before destructive operations, which apply only to the disposable instance.
- The account scope owns one mutation and one restoration attempt for that test. Register each client or context with `ExitStack` as soon as it is acquired. If a later step fails, close acquired resources in reverse order before restoring the dataset where ownership and mutation eligibility are established. A passed or failed assertion follows the same teardown ordering. A successful restore must verify the settled main-database fingerprint and references. Module-local data requires its own verified strategy.
- When setup or call fails, preserve that phase and primary error. Attach close, restore, and container-removal failures as separate teardown evidence, with safe summaries. If cleanup is the only failure, the run fails at teardown. Restoration failure leaves readiness invalid and blocks further use or mutation of that dataset. Session cleanup still attempts verified removal. Ordinary fixture teardown cannot guarantee recovery after process termination. Any separate recovery operation requires fresh ownership verification against recorded identity and run metadata, and human review when ownership cannot be established. No automatic removal of uncertain resources.

## Diagnostics and security contract

The bullets below record the original target. At the Lesson 6.8 audit,
the controller aggregates validated worker projections and is the sole report
writer. The implementation uses dedicated pinned storage and atomic
no-overwrite publication, with explicit seven-day cleanup for finalized local
reports. There are no worker artifact directories in this implementation. The
earlier local debugging exception remains an unimplemented proposal and grants
no capture permission. Raw authenticated capture is prohibited. Binary capture
and CI publication remain deferred. [Lesson 6.8 integration audit](reporting-integration-audit.md)

- **Phase-aware results.** Record a run ID, safe suite and scenario identifiers, browser and worker where applicable, phase, outcome, and authorized artifact references. Treat parametrized test IDs and exception text as potentially sensitive before writing or publishing them. Report setup, call, and teardown separately, including cleanup errors alongside the primary outcome. Before a browser exists, emit safe prerequisite, startup, or readiness diagnostics. Browser diagnostics may use the plugin's supported hooks for managed contexts. GAD's directly created contexts need an explicit, policy-controlled capture path that preserves their local-origin, service-worker, and WebSocket restrictions. API diagnostics default to approved operation labels, status, and duration.
- **Artifact ownership.** Allocate a unique run-owned output directory before collection, with worker-owned subdirectories and per-test/attempt names. The controller owns the merged summary and publication. Workers write their own files and do not write a shared report concurrently. Reuse `ArtifactManager` for path ownership where compatible and `write_json_atomic` for single-writer summaries. Keep plugin cleanup within its run-owned directory so separate runs cannot erase one another's artifacts.
- **Capture policy.** Apply ARCH-001 first. The pinned GAD application can return a password field, and browser storage state can contain reusable cookies. Keep authenticated storage state in memory during normal runs. Disable persistence and publication of raw authenticated traces, state, request or response payloads, network logs, screenshots, videos, and DOM snapshots by default. Capture screenshots or traces only for explicitly eligible diagnostic cases with controlled content. `SecretValue` and text filters help with representations and structured logs. Binary and archive artifacts require prevention at the capture boundary or explicit artifact-specific validation.
- **Access and expiry.** CI publication is limited to approved safe summaries and vetted artifacts, with access limited to authorized project contributors through CI controls. The target default is seven days for normal diagnostic files. When expiry or scoped access cannot be enforced, skip publication. A local debugging exception requires explicit per-run opt-in, synthetic identities on the disposable local environment, the smallest necessary capture, a private run directory, and expiry within 24 hours. Keep those files out of uploads, source control, and agent inputs. If privacy or expiry controls cannot be guaranteed, use sanitized diagnostics. Raw authenticated storage state stays in memory by default even for local debugging. These retention defaults are design choices subject to validation before implementation.

## DevOps adaptation decisions

Reference paths below are relative to the read-only DevOps repository. [Source at 3df260a](https://github.com/yevgenylevin/hello-world-gitops/tree/3df260acbe84bc0861f15ddace997cd3002974b5)

| Reference pattern | Target decision |
| --- | --- |
| `Dockerfile` installs pinned dependencies in a layer before app source. | Reuse layer ordering when a QA runner image is warranted. Select a base against the approved Python and Playwright browser/system dependency matrix. The reference Alpine Flask service image serves as an example for build structure. |
| `Jenkinsfile` has separate build, Trivy scan, push, and deployment stages. | Reuse explicit gates in the planned CI/CD curriculum. QA CI calls the same commands as local runs, records test and teardown outcomes, and collects approved evidence on failure. Use provider-native controls appropriate to the QA repository. |
| `Jenkinsfile` binds credentials externally and blocks publication on CRITICAL image findings. | Where authentication is required, bind least-privilege secrets to the consuming step or use a suitable provider identity. Exclude credentials in Git URLs and direct writes to main. For an adopted runner image, scan the built artifact at a recorded immutable identity, retain policy and scan outcome, and apply an explicit severity policy before use or publication. Publication is optional and references an immutable digest when used. |
| `environments/dev/values.yaml`, `environments/stage/values.yaml`, `environments/prod/values.yaml`, `k8s/deployment.yaml`, and `helm/hello-world/templates/deployment.yaml` separate environment settings and declare CPU/memory resources. | Keep existing QA configuration layering and use measured browser and worker resource demand to define runner budgets. Kubernetes, Helm, Argo CD, and canary delivery remain conditional on an actual deployment requirement. They add no runtime dependency to the QA checkout. |

## Traceability and acceptance criteria

| Finding | Target acceptance evidence |
| --- | --- |
| ARCH-001 Credential-bearing traffic | Synthetic sentinel checks cover logs, reports, browser and API artifacts, and storage snapshots. Disallowed data remains outside retained output and CI. The local exception enforces access and expiry. |
| ARCH-002 Uneven diagnostics | Inject setup failures before browser creation, call failures, and teardown failures in both suites. Check phase attribution, primary and secondary errors, concurrent run isolation, and separate xdist worker output. |
| ARCH-003 Partial GAD cleanup | Inject failure after the first account is live, failure during further provisioning, and a restore error. Verify reverse-order closes, at most one authorized restore, readiness revocation on failure, and owned-only container removal. Evaluate interrupted recovery separately. |
| ARCH-004 Configuration contract | Verify all five precedence layers and explicit CLI overrides with conflicting input, actual browser selection and units, safe effective settings, local test independence from ambient overrides, and rejection or containment of GAD safety overrides. |
| ARCH-005 Runner portability | Confirm the Windows baseline on a clean setup. Establish Linux host acceptance per suite before claiming support, including browser launch, local reachability, and GAD image and ownership checks. Confirm default opt-in parallelism and GAD serial enforcement. |
| ARCH-006 Provisioning and checkout | Confirm Python and dependency integrity, working checkout entry points, resolvable fixture resources, and optional tooling independence. Additional packaging requires a supported consumer and tests for that installation mode. |
| ARCH-007 Dependency direction | Review explicit imports for new cycles and reverse dependencies. Verify Flask and GAD contracts, pytest collection, and the teaching and CSV entry points affected by any boundary change. |
| ARCH-008 Runner image and scan gate | If adopted, verify reproducible provisioning, browser startup, output on test failure, immutable scan identity, and gate pass and fail outcomes without requiring publication. |

Implementation acceptance retains the course's regression, dependency integrity, compilation, source and documentation review, and Git whitespace checks, plus CI gates once introduced. This lesson establishes the target and does not generate new regression evidence.

## Remaining decisions and risks

The bullets record the Lesson 6.1.3 questions. Local reporting schema and
retention decisions are now documented in the Lesson 6.8 contracts, and GAD
recovery is covered by the [resource lifecycle contract](gad-resource-lifecycle.md).
See the [integration audit](reporting-integration-audit.md) for open reporting risks.

- Choose the supported Linux runner image or host distribution and validate browser/system libraries, Docker endpoint access, and loopback reachability before claiming support. Container placement and ARM compatibility remain open.
- Select the report schema and supported plugin integration points, confirm phase reporting on partial setup, and validate capture eligibility and retention controls. GAD's password-bearing response and artifact gaps remain current risks until implementation is verified.
- Decide how interrupted-run ownership evidence is retained and who may approve recovery. Fault-injection evidence for partial multi-account provisioning and combined failures remains incomplete.
- Determine whether measured execution needs justify a runner image, dependency groups, or installed packaging. If scanning is adopted, choose scanner provisioning, severity thresholds, and exception ownership in the appropriate curriculum work.
