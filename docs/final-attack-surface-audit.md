# Final attack-surface and disclosure audit

Lesson 10.5.1 | 2026-12-21

## Scope and evidence

Source baseline: `657c7e6390b2e85acfe9db22668e0c5d3169894a`,
tree `91160dbbe100577f1d91c2321fd833aad11734d5`.
PR #103 is merged. Pre-merge CI 50868651223 and post-merge CI
50869589124 each independently show success for all four jobs.
The Windows 3809 passed / five expected skips and MCP 59/59 results
are reused checkpoint evidence, not new executions.

This is a targeted source, test-evidence and disclosure review,
not a penetration test, full code audit, secret scan, supply-chain
attestation or new vulnerability scan. Review the implementation,
not just the advertised tool descriptions. Threat actors considered:
an untrusted MCP caller, manipulated requirement/model output,
an out-of-scope evidence consumer and accidental artifact disclosure.
The application, isolated local operator, reviewed checkout,
interpreter, dependencies and host OS remain trusted.

## Attack-surface decisions

| Surface / threat | Controls and evidence | Qualification boundary |
| --- | --- | --- |
| MCP tool/resource access | Fixture has three tools; workflow has six. Both expose only two fixed resource URIs. Strict schemas, extra-field rejection, fixed sequential profile, stable errors and bounded results. | Qualified local fixture and application-bound workflow; no general shell, file, Docker, Git, publication or approval endpoint. |
| Identity, phase and replay | Bridge checks current workflow ID, revision and active phase under a nonblocking lock. Session rechecks checkpoint, duplicate work and live receipt; adapter independently checks trusted grant and limits. Prior negative and concurrent tests. | One trusted application/session; IDs are scope handles, not credentials or caller authentication. No hostile multi-client isolation or persistent authorization recovery qualified. |
| Prompt injection and excessive agency | Requirements and model responses remain data/proposals. Approved host inputs, typed validation, deterministic transition gates and separate execution authorization constrain effects. Valid and invalid injected outputs tested. | No general prompt-injection immunity; only tested scripted-provider behavior. No live-provider security or performance claim. |
| Execution and resource ownership | Fixed registry arguments, trusted interpreter and repository, allowlisted runtime environment, one capstone attempt; direct child stdout/stderr suppressed and timeout enforced. | Not an OS sandbox. No descendant termination assurance. Real capstone exit zero and complete evidence still required reconciliation, leaving G4 blocked. |
| Evidence selection and false success | Same active revision and bridge-invoked run only; session compares the retained receipt and adapter evidence. Separate native status, report outcome, completeness, counts and cleanup status. | Report coverage is not scenario coverage. Missing or inconsistent evidence and unresolved cleanup prevent a qualified verdict. |
| Availability and protocol handling | Planning and execution budgets, timeouts, nonblocking session lock, strict schema and 16 KiB result limit. | Result bounds do not establish wire-level input quotas, resistance to arbitrary resource exhaustion or remote service availability. |
| Dependency, container and CI trust | Exact pins, source identity verification, read-only CI permissions, pinned action references and checkout credential persistence disabled. Functional container and discovery evidence are separate from strict security. | Pins alone do not attest dependency contents or live upstream security. SEC-IMG-001 / #80 and ARCH-008 remain open. Strict image gate blocked (42, 14 HIGH). |
| GAD and authenticated data | Existing sequential GAD ownership/capture restrictions and private reporting policy retained; MCP capstone uses inventory regression, not live GAD adapter invocation. | Existing hosted GAD qualification is separate; no live agentic GAD adapter claim. |

Source anchors:
[mcp_contracts.py](../exercises/agentic_qa/mcp_contracts.py),
[mcp_server.py](../exercises/agentic_qa/mcp_server.py),
[mcp_workflow.py](../exercises/agentic_qa/mcp_workflow.py),
[mcp_client.py](../exercises/agentic_qa/mcp_client.py),
[pytest_adapter.py](../exercises/agentic_qa/pytest_adapter.py),
[process_runner.py](../exercises/agentic_qa/process_runner.py),
[workflow adversarial tests](../integration_tests/mcp/test_workflow_security.py),
[capstone case study](capstone-case-study.md),
[agentic trust boundaries](agentic-trust-boundaries.md),
[GAD resource lifecycle](gad-resource-lifecycle.md) and
[CI](../.github/workflows/qa-ci.yml).

## Disclosure review

| Channel | Approved public content | Restricted / not established |
| --- | --- | --- |
| MCP responses and errors | Fixed capability metadata, workflow/run IDs for the live session, phase/revision, proposal counts/digest, outcome enums, bounded counts and fixed rejection codes. | Raw inputs/model responses, authorization IDs, reports, diagnostic identities, paths and arbitrary exception text. IDs/digests are not authentication; do not reuse live identifiers as public examples unless reviewed. |
| Capstone CLI | Reviewed bounded JSON summary; distinguish scripted models and reviews, simulated evidence, real native execution, blocked G4 and advisory NO GO. | Raw reports, executable logs and private files; a finalized simulated closure is not release authority. |
| Native diagnostics and local artifacts | Safe report contract and reviewed aggregate facts. | Native pytest output, authenticated traces, screenshots, videos, JUnit, browser state, raw reports and local recovery records are not portfolio attachments. Keep private even if ignored. |
| Hosted CI | Safe summaries, exit codes, validation controls and job conclusions. MCP wrapper withholds raw output and checks exact pass count. | No claim that every possible SDK/host failure log or historical CI output is scrubbed. No public raw artifact upload; private staging is not publication permission. |
| Repository and build context | Tracked code/docs, empty secret templates, synthetic examples, permitted reviewed evidence. | No local secrets, browser auth exports, raw scan artifacts or generated reports. Ignore patterns are safeguards, not a content scanner. |

The complete recursive tracked tree at the baseline contained 522
blobs. A targeted path review found no tracked generated
`.qa-reports`, `.gad-recovery`, test-results, playwright-report,
private key extensions or non-template .env files. Authentication
named source/tests and Postman templates are expected: the reviewed
.env.example token is empty and the Postman local environment's
credential variables are empty; the collection references variables.
This is a filename inventory plus selected template review, not a
content scan of all 522 blobs or Git history. It cannot establish
absence of committed secrets or leaked historical logs.

[Git exclusions](../.gitignore) and
[Docker exclusions](../.dockerignore) cover common generated paths.
The Docker build context still permits reviewed source/docs and
test inputs; do not put private artifacts in allowlisted directories.
Use a clean tracked checkout for builds. Local ignore rules do not
remove previously committed files, protect other paths, or redact
terminal output.

Relevant controls: [safe reporting contract](safe-reporting-contract.md),
[report storage](report-storage.md),
[artifact inventory](reporting-artifact-inventory.md),
[MCP regression guard](../.github/scripts/mcp_regression.py) and
[image security evidence](docker-image-security.md).

## Portfolio disclosure gate

Before any release, README rewrite, example upload or interview demo:

- Use a clean, reviewed source checkout and synthetic examples;
  review staged paths, content and external links for sensitive data.
- Perform a fresh tracked-content and history secret review using
  suitable local tooling, without echoing discovered values.
  Review public CI logs/artifact listings and demo outputs separately.
  If a real secret is found, stop publication and rotate/revoke it;
  do not assume deletion or ignoring the file resolves exposure.
- Use only reviewed bounded summaries and sanitized error codes;
  never share raw reports, authenticated traffic or scanner JSON.
- Label simulated outcomes and historical scan evidence explicitly.
  State that the real native run did not establish G4 acceptance.
- Separate demonstrated local source behavior from image promotion,
  live-model behavior, remote hosting and production authorization.
- Keep the strict image security block and issue #80 visible. Do not
  publish an unconditional security/readiness claim or promote an image.

## Disposition and next steps

No new confirmed defect requiring a runtime change was established
by this scoped review. Conditional host trust, wire-level resource
limits, secret/history review and descendant cleanup remain limitations,
not verified passes. The public source portfolio decision is deferred
to final engineering acceptance and publication readiness. Existing
security and architecture findings are not closed. Lesson 10.5.2
will review SEC-IMG-001 and ARCH-008 remediation feasibility;
10.5.3 covers recovery, portability and resource ownership;
10.5.4 consolidates the final acceptance matrix.

No executable files, dependency pins, configuration, test collection
or security thresholds change in this sublesson. Reuse the valid
Lesson 10.4 regression evidence under AGENTS.md, provided the exact
source baseline and doc-only scope are confirmed. Preserve mandatory
lesson-level CI and applicable full regression gates.

Reference check on 2026-12-21:
[Automation College AI-era QA syllabus](https://automation.co.il/qa-ai-syllabus/),
[official MCP security guidance](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices),
[OWASP prompt injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/)
and [OWASP excessive agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/).
These support the focus on application-enforced permissions, scope
and disclosure; they do not certify this framework. No new tooling,
paid service or curriculum expansion is warranted for this audit.

## Lesson 10.5.2 - Remediation feasibility and disposition

Review date: 2026-12-21. Baseline feature commit
`357d6f1d915adaefc08f4086017b9b168fc42a9f`.

The historical qualified Noble runner (Playwright 1.65.3, Python
3.12) has 14 HIGH scanner records across five vulnerabilities.
The official upstream advisories were rechecked for the affected
distribution and package families. The existing
[image security record](docker-image-security.md) and
[issue #80](https://github.com/yevgenylevin/agentic-qa-framework/issues/80)
remain authoritative for the observed image and open acceptance criteria.

| Component | Historical HIGH records | Published fix / feasibility |
| --- | ---: | --- |
| D-Bus | 7 | Noble 1.14.10-4ubuntu4.2; [Ubuntu advisory](https://ubuntu.com/security/CVE-2026-143951). |
| glibc | 2 | Noble 2.39-0ubuntu8.13; [Ubuntu advisory](https://ubuntu.com/security/CVE-2026-136270). |
| shadow-utils | 2 | Noble 1:4.13+dfsg1-4ubuntu3.4; [Ubuntu advisory](https://ubuntu.com/security/CVE-2026-150246). |
| GStreamer | 2 | Noble 1.24.2-1ubuntu4+esm1 via ESM Apps; [Ubuntu advisory](https://ubuntu.com/security/CVE-2025-3887). Standard repository remediation not established. |
| setuptools | 1 | Fix threshold 78.1.1; [GitHub advisory](https://github.com/advisories/GHSA-5rjg-fvgr-3xxf). Historical 70.3.0 metadata remains unresolved. |

Eleven historical records have published standard Ubuntu fixes.
This does not establish candidate availability in the exact image's
package repositories, successful installation, unchanged behavior,
or any reduction in the current strict gate's observed finding count.
The GStreamer fix requires a distribution-channel decision; the
setuptools finding requires component-level provenance evidence,
not merely an import check or an additional installed wheel.

A targeted OS-only candidate could address some records, but would
leave unresolved findings and require a new exact-image build,
identity and full regression/security qualification. A newer
Playwright release requires compatible package and browser versions
([official Docker guidance](https://playwright.dev/python/docs/docker)).
The Ubuntu 26.04 migration changes the default Python to 3.14
([Ubuntu Python availability](https://ubuntu.com/developers/docs/reference/availability/python/)),
outside the established Python 3.12 runner contract. Neither
alternative has been built, scanned or qualified.

**Student-approved decision:** defer image changes and continue the
source portfolio. Do not run the proposed disposable package-candidate
experiment, rebuild the image, adopt ESM, change dependencies,
remove packages or alter scanners to pursue partial remediation
during the final portfolio phase. This is a time-boxed feasibility
review, not successful remediation or risk acceptance for deployment.

- SEC-IMG-001 / issue #80: open, known security finding.
- ARCH-008: open; runner implementation, functional qualification and
  demonstrated scan-gate behavior retained within their recorded
  scope; unconditional image security acceptance remains outstanding.
- Strict security: blocked, historical exit 42 with 14 HIGH records.
  No new scan, waiver, exception, false-positive classification or
  image promotion. Source CI assessment does not override the gate.
- Source portfolio engineering may proceed with explicit limitations;
  publication and release decisions remain subject to final acceptance.

Revisit when a supported patched base or consistent package update
path is available, or if image distribution/deployment becomes a
requirement. Before accepting a changed runner, confirm applicable
package versions and component provenance, pin the candidate identity,
verify the installed dependencies and browser compatibility, run
applicable full native/container/GAD/MCP regression and CI gates,
and independently verify a fresh database and exact-image strict
security result. Preserve the existing HIGH/CRITICAL policy and
fail-closed infrastructure/UNKNOWN handling. Close no finding
until its documented criteria and independent verification are met.

## Lesson 10.5.3 - Dependency, portability and recovery review

Review date: 2026-12-21. Baseline feature commit
`47c733f61959fc573f4b72ebaea49362999de21f`.
Reuse the verified Lesson 10.4 checkpoint; no new execution evidence.

| Area | Qualified scope / evidence | Remaining boundary |
| --- | --- | --- |
| Default dependencies | Python 3.12; 46 exact version pins in requirements.txt; established pip check and compilation gates. | Version pins are not hashes, SBOM attestations or a complete license/security audit. New Python versions and dependency upgrades require qualification. |
| Optional MCP dependencies | Separate MCP 2.4.0 environment; original pins preserved; 62 applicable pins on Windows, 61 on hosted Linux. Protocol 2026-07-28; 59/59 optional tests on both at 10.4 checkpoint. | Do not install optional MCP packages into the default runner by assumption. No live paid provider, remote server, alternate protocol or other SDK version qualified. |
| Native portability | Windows 11 AMD64/Python 3.12.1: 3809 passed, five expected skips. Hosted Ubuntu 24.04 x86_64/Python 3.12: 3813 passed, one expected skip. Earlier WSL2 independent checkout and recovery evidence retained. | Latest WSL2 fresh-checkout repeat, macOS/ARM, other OS/Python combinations and arbitrary filesystems are not established by hosted Linux results. |
| Container portability | Existing digest-pinned Playwright Noble Linux AMD64 runner; hosted default container regression 3813 passed, one expected skip. Earlier container parallel mode qualified separately. | Containerized GAD, MCP inside the default runner image, untrusted browser workloads and image security acceptance are not qualified. |
| GAD lifecycle | Separate sequential hosted GAD suite 53/53; earlier disposable-resource ownership and interrupted-run recovery experiments. | No distributed GAD, live agentic GAD adapter qualification, unattended recovery, Docker daemon/host-loss recovery or unrelated container cleanup. |
| Workflow checkpoint | Strict schema, workflow identity, append-only history semantics, expected revision, atomic replacement and single-writer session checks; adversarial out-of-band change and bridge concurrency tests. | Not a transactional multi-writer database or durable orchestration restart. Grants, budgets, in-memory artifacts and live receipts are session-local. A checkpoint alone cannot safely reconstruct authority or resume execution. |
| Native subprocess | Existing fixed invocation, bounded time, immediate child handling and private output. Actual capstone run completed with validated report. | DirectChildRunner cannot confirm descendant termination; G4 remains blocked pending reconciliation even on exit zero. No automatic repeat or fabricated cleanup proof. |
| Report ownership | Private run directories, validated manifest/identity, supported local filesystem permissions and controller coordination; explicit retention dry-run/apply and prior qualification. | No general network filesystem, hostile administrator, storage loss or automatic cleanup/recovery guarantee; do not delete incomplete or unavailable records merely because old. |

Evidence and implementation anchors:
[environment provisioning](environment-provisioning.md),
[default requirements](../requirements.txt),
[optional MCP requirements](../requirements-mcp.txt),
[SDK qualification](mcp-sdk-qualification.md),
[container regression](docker-regression-qualification.md),
[GAD lifecycle](gad-resource-lifecycle.md),
[report storage](report-storage.md),
[workflow persistence](../exercises/agentic_qa/persistence.py),
[direct child runner](../exercises/agentic_qa/process_runner.py),
[capstone](capstone-case-study.md), and
[CI](../.github/workflows/qa-ci.yml).
The SDK qualification guide's Linux statement is historical as of
Lesson 10.1.3; later hosted MCP qualification supersedes it for the
tested local transport/runtime scope. The public quickstart must use
the latest qualified evidence, not historical support statements.

### Failure recovery and ownership decisions

- Native launch or completion failure: preserve native and evidence
  status separately; no inferred verdict, automatic retry or grant
  reuse. Unconfirmed resource state requires operator reconciliation.
- Workflow process interruption: validate existing checkpoint for
  inspection, not automatic continuation. Keep it private; do not
  manufacture missing review records, attempt budgets or receipts.
- Interrupted disposable GAD run: use the existing read-only inspection
  of the exact recovery record, confirm owning execution ended, then
  explicitly approve removal by matching full ID after fresh ownership
  and daemon checks. Do not bulk-remove, prune, or target development
  containers. Inconclusive scope or incomplete evidence means stop.
- Interrupted report publication: treat missing/incomplete/invalid
  evidence as such; preserve data according to the existing storage and
  retention rules. Only a validated eligible owned run may expire
  through the established explicit cleanup interface.
- CI failure: distinguish infrastructure from product/test failure.
  Use bounded output and independent job/source evidence; do not
  waive a failed gate or present a retry as cause diagnosis.

### Disposition

No new confirmed runtime defect established by this targeted review.
Retain the recorded functional qualifications and clearly document
unsupported scopes. No new implementation, dependency migration,
recovery mechanism or expanded platform testing is needed for the
current source portfolio objective. Fresh-checkout quickstart
verification remains due in 10.6.4. SEC-IMG-001 / issue #80 and
ARCH-008 remain open; historical strict image gate exit 42, 14 HIGH.
No exception, image promotion, unattended operation or production
readiness claim. Next: consolidate the 10.5.4 acceptance matrix.

## Lesson 10.5.4 - Final security and engineering acceptance matrix

Review date: 2026-12-21. Baseline feature commit
`33964c82ea5be3eab4a710c15054946b0b9e0b4e`.
This closes the Lesson 10.5 review scope, not Chapter 10, the course,
a release decision or an image-security waiver.

Status terminology: verified means demonstrated for the stated
scope and recorded conditions; conditional means dependent on
specified prerequisites or further acceptance; blocked means a
required criterion is unmet. Unsupported/unqualified capabilities
are not accepted by inference from related passing tests.

| Acceptance area | Status | Evidence / limitation |
| --- | --- | --- |
| Default functional regression | Verified | Lesson 10.4 Windows 3809 + five expected skips; hosted native/container 3813 + one expected skip each. |
| Sequential GAD integration | Verified | Hosted 53/53 at Lesson 10.4; disposable ownership and isolation contract retained. |
| Local MCP protocol and workflow | Verified | Pinned SDK 2.4.0, negotiated 2026-07-28, 59/59 optional tests on Windows and hosted Linux; separate application-owned authorization. |
| Controlled scripted STLC and evidence handling | Verified | Existing typed proposals, exact scope, budgets, replay refusal, safe projection, reviewed simulated pass/failure and missing-publication behavior. No live-model claim. |
| Real native capstone operation | Verified for execution only | Actual exit 0, 3814 report executions, complete validated aggregate evidence; G4 blocked because descendant cleanup was not confirmed. No per-scenario execution proof. |
| Reviewed QA closure | Verified for simulation | Reviewed simulated pass finalized with advisory NO GO; simulated failure stayed active in closure with NO GO; missing publication blocked G4. No release authority. |
| Local reporting and diagnostic disclosure | Verified within contract | Validated same-run evidence, bounded projections, private storage/retention and qualified hosted summary controls. Not proof of universal log sanitization. |
| Dependency and runtime portability | Conditional | Exact tested pins/environments retained; other runtimes/platforms, hash-locked supply-chain attestation and fresh-checkout usability remain unqualified or pending. |
| Resource recovery | Conditional | Verified owned GAD recovery and supported local report retention; no durable workflow restart or independent process-tree cleanup. |
| Strict image security | Blocked | SEC-IMG-001 / [issue #80](https://github.com/yevgenylevin/agentic-qa-framework/issues/80): historical exit 42, 14 HIGH. ARCH-008 open for unconditional image acceptance. Remediation deferred explicitly, not waived. |
| Source integration security evidence | Verified for 10.4 | Controlled scan identity/policy/failure handling and separate source decision; passing CI does not mean strict image approval. |
| Public source portfolio readiness | Conditional | Continue documentation and usability work. Fresh tracked-content/history secret review, public output review, licensing and independently verified final acceptance remain due. |
| Image promotion or production deployment | Blocked / outside scope | No strict image pass, approved exception or deployment authorization. |
| Hosted or unattended agentic service | Unqualified | No remote authorization, hostile multi-client isolation, live model evaluation, live agentic GAD adapter or durable recovery qualification. |

Evidence basis: [course checkpoint](../COURSE_STATE.md),
[capstone](capstone-case-study.md), [MCP workflow integration](mcp-workflow-integration.md),
[execution readiness](execution-readiness.md),
[image security](docker-image-security.md) and
[CI source integration assessment](../.github/scripts/source_integration_assessment.py).
PR #103 pre-merge 50868651223 and post-merge 50869589124 each had
four successful CI jobs. Counts above are reused checkpoint
evidence, not results of new executions.

### Lesson integration gate

All Lesson 10.5 changes are documentation-only. At the 10.5.3
verified tip, comparison against main
`657c7e6390b2e85acfe9db22668e0c5d3169894a` showed exactly
COURSE_STATE.md and this document changed. Confirm the same final
scope after 10.5.4 and verify clean state, staged whitespace,
documentation consistency and both file hashes. Under the approved
risk-based policy, reuse the valid 10.4 Windows regression,
dependency and compilation evidence unless execution inputs or
conditions changed. No need to repeat the native capstone demo or
simulate already qualified paths. This reuse is not a new regression.

Require the regular pull request, all four required hosted jobs
(native, optional MCP, sequential GAD, container/security evidence),
authorized regular merge, equivalent feature/merge trees,
successful post-merge CI and independent verification before
branch cleanup. Failed or missing jobs must not be waived.
The mandatory CI may rebuild the routine qualified source runner
for evidence; this is not the deferred remediation candidate and
does not grant image promotion authority.

### Portfolio handoff

Proceed to Lesson 10.6 only after 10.5 integration. Preserve the
above scope distinctions in the public README and demonstration
guides. In particular, disclose the image-security block and
native cleanup limitation near the relevant verified capabilities;
label the scripted model, simulated outcomes and advisory NO GO.
Document the supported prerequisites without promising unrelated
platforms. Reconcile stale historical documentation, licenses,
secret/history review and fresh-checkout usability before the final
10.7 regression and acceptance checkpoint. Release, posting and
external distribution remain subject to explicit student approval.

## Lesson 10.7.1 - Final functional acceptance checkpoint

Date: 2026-12-21. Executed source: merged PR #105,
`dde233fad67cfca2159249ace126f83c4e9b9732`, tree
`29fbe5d4dc9c61163406ed7945138c7c3d43d25b`.
This consolidates the previous matrix without changing its security
dispositions. Final course integration is still pending.

| Gate | Disposition | Evidence and scope |
| --- | --- | --- |
| Windows default regression | Passed, newly executed | Student ran `python -m pytest -q -n 0`: 3809 passed, five expected skips, 362.31 seconds. Clean checkout on the identified source. |
| Windows dependency integrity and compilation | Passed, newly checked | Student pip check reported no broken requirements; compileall of exercises, tests, integration_tests and conftest.py reported no errors. |
| Hosted default native/container regression | Verified, reused | Recorded 3813 passed and one expected skip in each scope; PR #105 pre/post-merge mandatory CI successful. |
| Hosted sequential GAD | Verified, reused | Recorded 53/53; PR #105 post-merge installation failure required an unchanged-source retry, which completed the regression successfully. |
| Optional MCP | Verified, reused | 59/59 on fresh Windows checkout and qualified hosted Linux scope; actual local fixture discovery, denial and clean disconnect. |
| Reviewer usability | Verified, reused | Fresh Windows checkout, 50 pagination tests and all three scripted capstone modes independently demonstrated in 10.6.4. |
| Native capstone | Execution only, reused | Real process exit 0 and validated aggregate report; unconfirmed descendant cleanup blocks G4. No individual scenario qualification. |
| Reviewed/degraded capstone closure | Simulation only, reused | Simulated passing lane finalized, degraded lane remained active; both advisory NO GO, neither release authorized. |
| Security/disclosure | Blocked or conditional | SEC-IMG-001 / issue #80 and ARCH-008 open. Historical strict exit 42, 14 HIGH. Fresh source/history and public artifact disclosure review pending; no new scan. |
| Final lesson integration | Pending | Four required CI jobs, regular authorized merge, matching trees, independent post-merge CI verification and branch cleanup. |
| Source-only release and portfolio publication | Pending | Separate source disclosure and licensing review; explicit owner approval. No image promotion, production deployment or autonomous service claim. |

PR #105 [pre-merge CI](https://github.com/yevgenylevin/agentic-qa-framework/actions/runs/50889709407)
and [post-merge CI](https://github.com/yevgenylevin/agentic-qa-framework/actions/runs/50890610033):
all four jobs independently verified after the post-merge retry.
The failed installation attempt remains part of the run history.
Do not infer a product regression or waive the CI requirement.

The updated local default regression is new evidence. The other
qualified runs are reused under the documentation-only regression
policy because no executable inputs have changed. If such inputs
change, requalify applicable gates. Counts are scoped executions,
not unique requirements or a combined coverage percentage.
Complete the end-of-lesson integration gate after all four
Lesson 10.7 sublessons; functional acceptance alone is not course
completion or release approval.
