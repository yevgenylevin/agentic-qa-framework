# Lesson 6.1.4 — Incremental migration strategy

## Baseline and implementation principles

This plan applies the [architecture inventory](architecture-inventory.md), [gap analysis](architecture-gap-analysis.md), and [target architecture](target-architecture.md) to QA commit `1804724e4732f71f1ed4d7b5c861a7f8baccad38` on `feature/lesson-6.1`. The read-only DevOps reference is [hello-world-gitops at 3df260a](https://github.com/yevgenylevin/hello-world-gitops/tree/3df260acbe84bc0861f15ddace997cd3002974b5). The [course checkpoint](../COURSE_STATE.md) records the historical Windows evidence of **2103/2103 default tests**, **20/20 sequential GAD tests**, and **52/52 GAD browser-matrix executions**. The matrix counts executions across Chromium, Firefox, and WebKit. These counts describe the baseline, while future regressions must account for any intentional inventory changes.

- **Accepted architecture.** Keep the existing checkout commands, deterministic local tests, separate credential handling, logical package boundaries, default opt-in parallelism, and ownership-checked serial GAD runs. The target adds one settings contract and phase-aware diagnostic and artifact contracts around the existing entry points.
- **Proposed implementation.** Use the lesson allocation below to make changes at supported boundaries. Reuse working code and keep each change small enough to review, verify, and revert. Use risk-based verification and intentional failure exercises for core QA behavior. The paths below identify current integration points and candidate edits.
- **Unverified capabilities.** Linux host compatibility requires evidence per entry point. Hosted and containerized GAD, interruption recovery, authenticated artifact eligibility, and compatibility on other architectures all require separate evidence. Keep those capabilities out of support claims until their criteria pass.

The existing curriculum already covers framework integration and diagnostics. The published curricula serve as coverage references, while the pytest and Playwright guides support using existing fixture and runner interfaces for the migration. [John Bryce Testing Automation](https://www.johnbryce.co.il/catalog/professionals-courses/testing-automation/) · [The Automation College QA syllabus](https://automation.co.il/qa-ai-syllabus/) · [Pytest fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html) · [Playwright Pytest plugin](https://playwright.dev/python/docs/test-runners)

## Lesson responsibility matrix

| Lesson | Owned deliverable | Required input |
| --- | --- | --- |
| 6.2 Centralized configuration management | Typed execution settings and precedence contract | Accepted target architecture |
| 6.3 Environment and resource management | Lifecycle and cleanup contract, plus host provisioning evidence | 6.2 settings boundary |
| 6.4 Fixture architecture and dependency management | Suite composition and dependency rules | 6.2 settings and 6.3 resource ownership |
| 6.5 Test data management | Data inputs, seed expectations, and mutation boundaries | 6.3 lifecycle and 6.4 fixture composition |
| 6.6 Reusable abstractions and components | Compatible improvements to shared components with demonstrated callers | 6.4 dependency rules and 6.5 data contract |
| 6.7 Logging and diagnostics | Safe diagnostic events and credential protection policy | 6.2 safe settings and 6.3 failure outcomes |
| 6.8 Reporting and failure artifacts | Phase-aware reports, isolated storage, and artifact policy enforcement | Accepted 6.7 security gate and 6.4 fixture contract |
| 6.9 Framework maintainability and extensibility | Checkout, dependency, and extension contract | Accepted behavior and host evidence from 6.2–6.8 |
| 6.10 Final integration and regression checkpoint | Integrated acceptance and later-chapter handoff | Accepted 6.2–6.9 deliverables |

### Finding ownership and traceability

Each finding has one primary owner. Dependent lessons consume that owner's contract or provide acceptance evidence. They do not create a parallel implementation.

| Finding | Primary implementation owner | Dependent lessons and handoff |
| --- | --- | --- |
| ARCH-001 Credential-bearing traffic | **6.7 Logging and diagnostics** owns the safe data policy, default restrictions, and sentinel validation. | 6.2 preserves separate secret resolution. 6.8 enforces the policy in capture, storage, retention, and publication. 6.9 documents the operating contract. 6.10 verifies the integrated path. |
| ARCH-002 Uneven diagnostics | **6.8 Reporting and failure artifacts** owns phase-aware results and run, worker, and artifact ownership. | 6.3 supplies startup and cleanup outcome information. 6.7 supplies sanitized diagnostic events and eligibility rules. 6.9 documents extension points. 6.10 exercises both suites. |
| ARCH-003 Partial GAD cleanup | **6.3 Environment and resource management** owns resource lifetime, failure handling, and verified cleanup. | 6.4 composes the lifecycle through fixtures. 6.5 owns dataset inputs and mutation semantics within that lifecycle. 6.7 and 6.8 preserve safe failure evidence. 6.10 verifies the combined behavior. |
| ARCH-004 Configuration contract | **6.2 Centralized configuration management** owns precedence, option mapping, validation, and the allowlisted effective-settings model. | 6.3 and 6.4 consume resolved options within fixture constraints. 6.7 renders the safe summary and 6.8 carries it into approved reports. 6.10 verifies entry points. |
| ARCH-005 Runner portability | **6.3 Environment and resource management** owns prerequisites, Windows preservation, and Linux host validation. | 6.4 validates fixture composition on accepted host modes. 6.9 maintains the provisioning documentation. 6.10 records supported modes with evidence. Later Docker and CI/CD design consume that evidence. |
| ARCH-006 Provisioning and checkout | **6.9 Framework maintainability and extensibility** owns the durable checkout/dependency contract. | 6.3 supplies clean-host evidence. 6.4 reviews fixture dependency direction. 6.6 proves shared components still work through existing callers. 6.10 checks clean-checkout integrity. |
| ARCH-007 Dependency direction | **6.4 Fixture architecture and dependency management** owns composition and dependency rules. | 6.5 follows those rules for data providers. 6.6 applies them to shared components. 6.9 documents extension surfaces and reviews drift. 6.10 checks imports and collection. |
| ARCH-008 Runner image and scan gate | **Subsequent Docker and CI/CD curriculum**, conditional on an identified runner need. | 6.3 supplies platform and network evidence. 6.8 provides an artifact policy and result contract. 6.9 records readiness and deferral. 6.10 checks the Chapter 6 handoff without requiring an image or scan. |

## Implementation order and security gates

1. **6.2 → 6.3 → 6.4** establishes settings ownership, then resource ownership, then fixture composition. Introduce profile-aware behavior through explicit opt-in and keep current invocation defaults as the compatibility path. A settings profile never gains control of fixture safety constraints.
2. **6.4 → 6.5 → 6.6** makes dataset ownership explicit before extracting or extending shared abstractions. Leave existing verified interfaces in place unless a demonstrated caller need justifies a compatible change.
3. **6.2 and 6.3 → 6.7 → 6.8** is the mandatory security dependency. Lessons 6.2–6.7 may add safe status and phase information only. Keep raw authenticated browser and API capture disabled in intermediate work and check that plugin flags cannot bypass the restriction on authenticated paths. The 6.7 gate verifies policy and sanitization with synthetic credentials before 6.8 connects any eligible capture. The 6.8 gate independently verifies capture at the source, path ownership, access, expiry, and restricted publication. Leave capture disabled where those controls cannot be proven.
4. **6.9 → 6.10** consolidates the checkout, dependency, and extension contract and verifies the integrated framework. Later Docker and CI/CD consume the accepted host execution and safe artifact contracts. Later agentic/MCP work may invoke the same approved entry points with bounded, validated options and consume only approved evidence. It does not introduce alternate fixture or execution paths.

Treat the public portfolio repository as a disclosure boundary alongside the terminal, local files, CI, and agent inputs. Exclude credential-bearing artifacts, raw captures, secret values, and user-specific output paths from source control and public evidence. Use ignored, run-owned directories and review staged files and referenced attachments before publication. An ignore rule does not restrict access or protect tracked content. Check synthetic sentinels across credentials, HTTP metadata and payloads, browser state, logs, reports, archive contents, and allowed screenshots or traces without printing the sentinel values. Keep authenticated storage state in memory under normal operation. Use synthetic accounts and private, explicitly opted-in local debugging with the target's proposed 24-hour expiry. Ordinary approved diagnostics have a proposed seven-day retention default. Where enforcement is unavailable, capture or publish only the safe alternative allowed by the target contract.

## Incremental lesson plan

### 6.2 Centralized configuration management

- **Scope and reuse.** Extend `exercises/file_handling/unified_configuration_loader.py`, `exercises/file_handling/environment_configuration_adapter.py`, and `exercises/file_handling/yaml_configuration_validator.py` at the entry-point seam. Base YAML → selected environment YAML → dotenv → process environment → explicit runtime overrides remains the single precedence chain. Explicit applicable CLI options populate the runtime layer. Keep the existing YAML-only exercise, CSV CLI at `exercises/data_driven_framework/cli.py`, and `exercises/file_handling/credential_loader.py` behavior. Reuse the API and SQLite configured factories where a consumer already needs them. Establish a safe settings projection for 6.7 and 6.8, without introducing a second loader or reporting system.
- **Targeted verification and acceptance.** Start with `tests/test_unified_configuration.py`, `tests/test_configuration_consistency.py`, `tests/test_credentials.py`, and `tests/test_data_driven_cli.py`. Check conflicting inputs, omitted CLI options, timeout units, environment selection, and invalid values. Demonstrate that legacy commands still work, deterministic fixtures ignore ambient profiles, explicit default parallelism remains opt-in, and GAD safety settings cannot be overridden. Roll back at the entry-point integration or disable the profile opt-in while preserving the original loader and CLI behavior.

### 6.3 Environment and resource management

- **Scope and reuse.** Consume 6.2's settings boundary. Extend `exercises/gad/environment.py`, `exercises/gad/dataset.py`, and the resource seam in `integration_tests/gad/conftest.py`. Preserve `DisposableGad`, `DefaultDataset`, `ExitStack`, fixed readiness budgets, the pinned image, verified local Docker, dynamic loopback port, and readiness checks. Own provisioning, resource close, and restore failure handling here. Keep the development instance outside mutation and cleanup. Document clean host provisioning using `requirements.txt`, `tools/gad/README.md`, and `tools/gad/compose.yaml`. Keep interrupted-process recovery separate from normal fixture cleanup and require fresh identity/ownership verification before any removal.
- **Targeted verification and acceptance.** Extend the fault cases in `tests/test_gad_infrastructure.py` using controlled substitutes and a focused disposable run. Fail second-account provisioning with the first account live. Inject resource-close and restoration failures, including one combined with a primary failure. Verify reverse-order closing, no more than one approved restore attempt, invalidated readiness when restore fails, both errors visible, and owned-only removal. Verify the Windows checkout workflow. Run clean Linux host checks per proposed entry point for Python 3.12, pinned dependencies, Playwright binaries and system libraries as applicable, temporary files, loopback and, for GAD, local Docker/image ownership. Record a result or leave that mode unverified. If needed, revert the lifecycle increment with its callers together and keep the verified serial Windows path. Recovery never broadens removal permissions.

### 6.4 Fixture architecture and dependency management

- **Scope and reuse.** Apply 6.2 and 6.3 contracts through `tests/conftest.py` and `integration_tests/gad/conftest.py`. Keep existing fixture names and scopes by default, including module OpenAPI validation, function-scoped mutable resources, and the session-owned GAD environment and dataset. Inject resource and client dependencies at the composition boundary and keep core modules free from fixture imports. Retain the existing package layout and delegate lifecycle behavior to 6.3.
- **Targeted verification and acceptance.** Compare default and explicit GAD collection, verify scope and teardown transitions, and exercise default sequential and opt-in xdist behavior plus GAD worker rejection. Use `tests/test_playwright_lifecycle.py` and representative API, database, and GAD integration scenarios to confirm independence from ambient settings and cross-test state. Review import direction and cycles. Revert fixture wiring with any affected callers if collection, fixture scope, or teardown ordering changes unexpectedly.

### 6.5 Test data management

- **Scope and reuse.** Build on 6.3's resource lifetime and 6.4's composition rules using `tests/data/`, `exercises/api_testing/api_dataset.py`, `exercises/api_testing/api_workflow.py`, `exercises/gad/dataset.py`, and `tools/gad/TEST_DATA.md`. Make fixture-owned inputs, seed validation, unique synthetic identities, and read-only observations explicit. Keep the GAD main-database restore contract, fingerprint, and reference data checks. Leave module-local data outside that restore claim and avoid expanding into a new data-provider framework.
- **Targeted verification and acceptance.** Use `tests/test_api_workflow_integration.py`, `tests/test_api_dataset_integration.py`, and sequential GAD tests for invalid data, ambient isolation, successful mutation, and verified restoration. Acceptance requires preserved scenario semantics and repeatable isolation without modifying the development container. Roll back dataset consumption and affected case definitions together. Keep the pinned image and matching seed evidence paired.

### 6.6 Reusable abstractions and components

- **Scope and reuse.** Apply 6.4's dependency rules and 6.5's data contract. Extend only demonstrated reuse seams in `exercises/api_testing/http_client.py`, `exercises/database_testing/database_client_factory.py`, `exercises/gad/pages/search.py`, or `exercises/data_driven_framework/adapters.py` as required by actual callers. Preserve configured factories, retry policy, contract validation, page objects, and CSV adapters. Keep assertions with scenarios and app-specific behavior with its domain helpers. Avoid a new framework base class or package relocation.
- **Targeted verification and acceptance.** Drive each proposed shared behavior through at least one existing entry point and its applicable callers. Use focused tests such as `tests/test_http_client.py`, `tests/test_database_client_configuration.py`, `tests/test_data_driven_adapters.py`, and representative GAD search or workflow scenarios when affected. Verify signatures, failure behavior, and import direction. Revert an abstraction with its caller changes when its compatibility or reuse case does not hold.

### 6.7 Logging and diagnostics

- **Scope and reuse.** Consume 6.2's safe settings projection and 6.3's resource outcomes. Reuse `exercises/file_handling/secret_value.py`, sanitized handling in `exercises/gad/accounts.py`, and existing pytest capture. Own the allowed event fields, safe phase and error summaries, capture eligibility, and secret exclusions. Preserve the primary failure and distinguish cleanup errors. This lesson authorizes no raw authenticated capture or external publication.
- **Targeted verification and acceptance.** Extend `tests/test_credentials.py` and `tests/test_authenticated_local_api_http.py` evidence with synthetic sentinels and failure-path checks. Include setup before browser creation, call errors, teardown, combined errors, CLI diagnostics, and exposure through status labels or parametrized test IDs. Verify default capture denial and absence of disallowed values from allowed output. If any check fails, roll back to safe status-only diagnostics and block 6.8 capture until the gate passes.

### 6.8 Reporting and failure artifacts

At `8354019`, the supported local path uses controller aggregation, a single
run-owned writer, explicit retention and one allowlisted JSON failure attachment.
The original scope below records the migration proposal. Worker-owned files,
binary browser capture, private capture modes and CI upload remain deferred.
Final regression and security acceptance are tracked in the
[Lesson 6.8 integration audit](reporting-integration-audit.md).

- **Scope and reuse.** Require accepted 6.7 policy evidence. Use `exercises/file_handling/artifact_manager.py`, `exercises/structured_data/json_atomic_write.py`, and `exercises/data_driven_framework/reporting.py` where suitable. Connect supported pytest and pytest-playwright hooks to a run-owned report, with separate worker paths and a single summary writer. GAD's direct contexts need a policy-controlled seam that preserves routing, service-worker, WebSocket, and state rules. Preserve CSV formats and exit codes. Own enforcement for capture, access, expiry, and future CI eligibility. CI upload wiring remains in the CI/CD curriculum.
- **Targeted verification and acceptance.** Induce setup, call, and teardown failures in both entry points. Check primary and secondary errors, concurrent-run and xdist worker isolation, output cleanup ownership, and atomic summaries. Verify sentinels in allowed output and archives, default denial of raw authenticated captures, explicit private debugging controls and expiry, and exclusion of private artifacts from Git and any future CI upload set. Reuse `tests/test_data_driven_reporting.py` for CSV compatibility. If capture or isolation fails, disable the affected collector and fall back to sanitized phase results.

### 6.9 Framework maintainability and extensibility

- **Scope and reuse.** Consolidate 6.2–6.8 contracts through `README.md`, `pytest.ini`, `requirements.txt`, and `tools/swagger/package-lock.json`. Own checkout prerequisites, dependency/tool separation, and concise extension guidance. Record Windows evidence and any validated Linux modes. Describe the future CI and agent invocation seam using the same approved commands and safe results. Keep optional tools optional. Additional Python packaging or dependency groups require a demonstrated supported consumer.
- **Targeted verification and acceptance.** Confirm clean-checkout imports, resource discovery, dependency integrity, and documented invocations. Review fixture and package boundaries, optional tool independence, and supported modes against actual evidence. Accept only extension guidance consistent with the implemented contracts. Roll back tooling or documentation adjustments that create a new implicit prerequisite while preserving accepted test behavior.

### 6.10 Final integration and regression checkpoint

- **Scope and reuse.** Integrate 6.2–6.9 through the existing entry points in `pytest.ini`, `README.md`, `tools/gad/README.md`, and `exercises/data_driven_framework/cli.py`. Review the earlier findings and accepted evidence, resolve blocking compatibility or security regressions within the owning change, and record the remaining later-chapter handoffs. Keep this checkpoint focused on verification and compatibility.
- **Targeted checks and acceptance.** Confirm collection, CSV invocation and outputs, dependency and diagnostic contracts, and documented host support. Run the full default regression, sequential GAD suite, and complete GAD browser matrix through the normal entry points. Apply the integration gates below and reconcile outcomes with the historical baselines. If a gate fails, isolate and fix or revert the affected increment, revalidate the impacted paths, and repeat any mandatory gate invalidated by the change. Integration stays blocked until required evidence passes.

## Compatibility, evidence, and Git gates

- During implementation, run the smallest checks that can detect the change's actual risks. Confirm unchanged discovery and CLI semantics and check focused fixture, data, or artifact behavior at each boundary. For source changes, retain compilation, dependency integrity, source review, documentation consistency, and Git whitespace validation. Record the exact revision and relevant environment with the results.
- Before merging an implementation lesson, require the established full default regression, dependency integrity, compilation, source review, documentation consistency, Git whitespace checks, and required CI once introduced. Add relevant sequential GAD checks when fixture, resource, settings, data, or diagnostics contracts affect GAD. Use the browser matrix when browser behavior or capture changes materially, and at 6.10. Run distinct sequential or parallel default modes when their semantics or worker isolation need evidence. Share results across equivalent gates on the same accepted revision where governance permits. Repeat after changes that invalidate an earlier result and keep required pre- and post-integration verification.
- Preserve a separate commit per completed sublesson on its lesson feature branch, one independent remote verification per push, and the established lesson PR and merge procedure. Git mutations retain their existing authorization rules. Keep `main` stable. Revert a broken increment with its dependent wiring through the approved branch flow, preserving history and the last verified entry point. Security rollback defaults to disabling capture or publication. Resource rollback preserves ownership checks and never removes resources of uncertain ownership.

## DevOps adaptation and later handoffs

Reference paths below are relative to the read-only DevOps repository. Future implementation prompts should name the applicable paths and preserve self-contained QA execution.

| When needed | Specific references | Adaptation decision |
| --- | --- | --- |
| 6.2 profile review or later deployment settings | `environments/dev/values.yaml`, `environments/stage/values.yaml`, `environments/prod/values.yaml` | Use the separation of defaults and overrides as a reference. Extend the existing QA YAML loader and schema. Copying Helm values into QA would duplicate configuration and import deployment assumptions. |
| Subsequent Docker work if a QA image is justified | `Dockerfile` | Consider dependency-layer ordering. Use a QA-appropriate browser/system dependency base and retain test results through a runner-specific interface. Verify Windows and proposed Linux host contracts independently of this image. [Docker build best practices](https://docs.docker.com/build/building/best-practices/) |
| Subsequent CI/CD and image scanning if an image exists | `Jenkinsfile` | Reuse the build-to-scan gate and scoped credential-binding pattern where applicable, adapted to the selected QA CI provider. Pin scanned image identity, define policy and outcomes, and require the 6.8 safe publication contract. Exclude credentials in Git URLs, direct writes to main, and mutable tag assumptions. Registry publication is conditional. |
| Resource sizing or a separately justified cluster requirement | `helm/hello-world/templates/deployment.yaml`, `helm/hello-world/templates/hpa.yaml`, `k8s/deployment.yaml`, `k8s/service.yaml` | Use requests and limits as references when measuring runner capacity. Kubernetes, Helm, Argo CD, and canary rollout remain conditional; replica counts, autoscaling, and fixed service exposure do not solve local GAD isolation. |

Keep adaptation in the QA repository only after a concrete need and compatibility check. Dependencies on the reference checkout, GitOps writeback, and branch state in another repository are outside the execution contract.

## Outstanding risks and prerequisites

This list records risks identified when the Lesson 6.1.4 plan was written.
For current evidence, see the [GAD lifecycle contract](gad-resource-lifecycle.md),
[environment provisioning](environment-provisioning.md), and the
[reporting integration audit](reporting-integration-audit.md).

- Linux distribution and host availability, browser provisioning, and local Docker/loopback placement still require validation. Hosted, ARM, and containerized GAD remain conditional.
- Evidence is still needed for partial multi-account provisioning, combined primary/cleanup failures, and ownership after interruption. A recovery design and authorization boundary remain separate from fixture teardown.
- The password-bearing GAD response and direct context capture gap remain current. Any shared diagnostic implementation depends on the security gate and on verified source-side eligibility, retention, access, and publication controls.
- QA runner image need, scan policy, and later hosting and identity choices remain in the Docker and CI/CD curriculum. Agentic and MCP orchestration remain later consumers of approved entry points and safe results.
