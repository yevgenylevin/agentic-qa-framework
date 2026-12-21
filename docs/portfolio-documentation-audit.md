# Repository and portfolio documentation audit

Lesson 10.6.1 | 2026-12-21

Baseline: main `3ae3400b6b1733d6392fd999bc093cda52baec2c`,
tree `3f8793a57056d74b161093cd3da3ac1f1afafb5a`.
PR #104 merged; all four pre- and post-merge CI jobs passed.
The audit is a tracked-tree, public metadata, selected documentation
and dependency declaration review, not a complete source provenance,
license compatibility, secret/history or fresh-checkout audit.

## Repository structure

The complete tracked tree contains 523 files (blobs), including 263
under exercises, 145 under tests, 20 under integration_tests, 47
under docs, 14 under tools and 22 under .github. No restructure
is needed to support the current project's functional boundaries.

| Path | Role and presentation decision |
| --- | --- |
| exercises/ | Framework, synthetic training applications and reusable QA components. Retain course-compatible package paths. |
| exercises/agentic_qa/ | Local model contracts, controlled STLC workflow, authorization, execution/evidence and MCP/capstone integration. |
| exercises/diagnostics/ | Safe reporting, failure evidence, identity, local storage and retention. |
| exercises/gad/ | External application-specific clients/pages, disposable resource lifecycle and recovery. |
| tests/ | Default pytest collection (functional and infrastructure checks); not all tests are distinct product scenarios. |
| integration_tests/gad/ | Separately invoked sequential target; Docker and installed browsers required. |
| integration_tests/mcp/ | Separately invoked optional pinned SDK qualification; scripted provider and inert test runners. |
| tools/ | Optional GAD, cURL, Postman, Swagger and SDK experiments. Not prerequisites for default functional regression. |
| docs/ | Technical contracts, historical verification, provisioning and reviewer references. |
| .github/ | CI, security assessment and qualified scripts; current four-job qa-ci.yml and historical/manual workflows. |
| AGENTS.md, COURSE_NOTES.md, COURSE_STATE.md | Development governance and course history; retain, but do not make them the public entry point. |

## README inventory and decisions

The current README has 1,034 lines (approximately 46,142 characters).
All 34 distinct relative link paths in the README exist in the
baseline tree. This path check does not establish valid anchor links,
external page availability or command correctness.

| Current content | Action in Lesson 10.6.2 |
| --- | --- |
| Broad "specialized AI agents" and automated defect reporting objectives | Replace with exact controlled local STLC and MCP capability claims; planning proposals, evidence and defect drafts/review are not autonomous multi-agent operation or external publication. |
| Chapter 5/7/8 progress, old test counts and future CI/MCP wording | Keep historical evidence in existing chapter records; public README uses current verified checkpoint and explicitly scoped test counts. |
| Long configuration/fixture/reporting internals | Move useful user/operator commands and caveats into a detailed usage reference linked from the concise README. Preserve current behavior and relevant security restrictions. |
| REST, auth, OpenAPI, HTTP clients, persistent SQLite and SQL examples | Preserve useful technical examples in the usage reference and link existing tool-specific guides; remove them from the front page. |
| Docker, GAD and CI instructions | Link current provisioning, container and GAD guides. Separate optional GAD from default suite and source CI from blocked image security. |
| Chapter 9 and planned Chapter 10 content | Replace with real MCP and capstone entry points; label scripted planning, synthetic review/closure and real native run with G4 blocked. |
| Licensing | Accurately state the repository's declared licensing status; no claim of open-source licensing absent a verified license. |

The historical MCP SDK guide's initial Linux-unverified statement
and CI architecture guide's earlier three-job context are scoped
to their original lessons. The current README must not use them
as current support or count statements. Do not rewrite historical
verification records; add a current-context pointer where needed.
Repository metadata currently describes a "multi-agent testing
framework" and has no topics. Correct public metadata only in
10.7.3 with the appropriate approval; do not overstate autonomous
agents, live-model capability or production readiness.

## Dependencies and licensing

| Component | Reviewed declaration / status |
| --- | --- |
| Default Python runtime | requirements.txt has 46 exact version pins; Python 3.12 supported in qualified environments. |
| Optional MCP | requirements-mcp.txt extends default requirements with 16 pins including Windows-only pywin32 (62 applicable Windows, 61 Linux); official SDK 2.4.0 identified as MIT in the tagged [SDK qualification](mcp-sdk-qualification.md). |
| Optional Swagger | Private tools/swagger package with swagger-ui-dist 5.36.0; npm lockfile v3 lists two dependencies, swagger-ui-dist and @scarf/scarf, both declaring Apache-2.0. Use existing isolated install with --ignore-scripts; node_modules is not tracked. |
| External GAD | Pinned Linux/amd64 image in tools/gad/compose.yaml; external upstream tag [v2.9.0 LICENSE](https://github.com/jaktestowac/gad-gui-api-demo/blob/v2.9.0/LICENSE) is GNU GPL version 3. Preserve attribution, keep separate external application dependency, and do not imply its code is covered by a framework license. Image redistribution is outside this audit and requires separate license review. |
| Runner and CI | Playwright base pinned by digest; actions pinned by commit. No image promotion or redistribution; SEC-IMG-001 remains open. |
| Framework repository | Public GitHub repository; API license field null and complete tree has no named license/notice/copying file. No explicit grant of an open-source project license was identified in the reviewed paths. |

Project visibility alone is not an open-source license. The owner
must choose whether to keep the project unlicensed or grant explicit
license terms after reviewing ownership and third-party provenance.
See [GitHub's licensing guide](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository).
Do not create a LICENSE file or make MIT/other license claims without
explicit authorization. A declaration for original framework code
does not replace external components' license terms. The approved
read-only DevOps reference is not a runtime dependency; review
adapted implementation provenance before any licensing grant.

Package declarations and upstream license files are evidence of
declared terms, not an exhaustive legal audit of installed artifacts,
bundled binaries, transitive dependencies or historical code reuse.
If distributing dependencies or images, review exact package/license
metadata, original notices and distribution obligations separately.
For local/source portfolio use, retain explicit attribution and
pinned external dependency references. Before release, review tracked
source provenance and any copied/adapted material, and obtain owner
approval for the final license wording. Do not add a blanket license
claim while decisions or third-party obligations remain unresolved.

## Documentation handoff and verification

- 10.6.2: replace README with roughly 150–250 readable lines, focused
  on project purpose, verified capabilities, architecture, quickstart,
  example commands, evidence, limitations, links and license status.
  Preserve useful detailed instructions in an existing or dedicated
  technical guide with corrected relative links; no runtime refactor.
- 10.6.3: verify architecture diagram against actual local MCP,
  operator authorization, STLC, registry, adapter and evidence paths;
  complete reproducible quickstart and demo guide.
- 10.6.4: independently verify clean checkout, documented prerequisites,
  commands, dependency integrity, example output and links; review
  disclosure/secret risks, including history and public artifacts,
  before final release acceptance. Do not publish raw sensitive data.
- 10.7: final functional/CI gates, portfolio metadata, release decision
  and interview materials. Maintain historical strict security block,
  unconfirmed native descendant cleanup and simulated model limitations.

Reference review: [GitHub README guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)
and [Automation College AI-era QA syllabus](https://automation.co.il/qa-ai-syllabus/)
support a usable project entry point and clear demonstration of QA
automation and MCP. No new tools, course expansion, dependency changes
or mandatory cross-repository checkout are needed.

No runtime files change in this audit. Reuse Lesson 10.5/10.4
verified functional evidence, with mandatory applicable lesson CI
and independent verification retained.

## Lesson 10.7.3 - Source portfolio and release preparation

Date: 2026-12-21. Reviewed feature commit
`656a7fc130428377a25076fccea624e7c09d06e3`.

### Disclosure review

- Student ran Gitleaks 8.30.1 locally, with redaction, across all
  locally reachable refs: 647 commits, approximately 6.98 MB,
  exit 1, one generic-api-key finding.
- Separately scanned an extracted Git archive of the reviewed HEAD:
  approximately 4.67 MB, exit 1, one finding under the same rule
  and file. The historical location was tests/test_final_api_integration.py
  line 116 at 51128bef68843681f131596758f0a35fb2bd27df;
  the current location was line 121.
- Independent review established the identical literal is a
  synthetic test credential. It is written to a temporary
  environment file, used by an owned loopback VirtualService,
  with process-environment isolation and diagnostic non-disclosure
  assertions. No external service credential is involved in the
  demonstrated path. Both findings classified as the same
  non-secret test fixture. No suppression, history rewrite or
  scanner-exit modification. Do not publish the value or reports.
- This is a bounded rule-based scan of locally reachable history
  and the committed source archive, not proof of absence of all
  secrets, deleted remote-only refs, binary contents or historical
  CI log disclosure. Keep the private scanner reports out of Git.
- Repository-wide Actions artifact inventory: one active artifact,
  qa-failure-qualification-50477030679-1 (ID 17305845489,
  1478 bytes). Independently matched the previously approved
  four-file synthetic failure artifact from Lesson 8.5.4; contents,
  manifest and digests had been verified at publication. Created
  2026-12-19T10:36:33Z, scheduled expiration 2026-12-26T10:36:32Z;
  actual expiration not yet observed. No deletion or new upload.
  PR #105 pre/post-merge artifact listings empty. Reuse the
  verified synthetic demo outputs and safe CI reporting controls;
  no claim of exhaustive historical log inspection.

### Proposed public metadata (owner approval pending)

Description: Python QA automation framework with Playwright, Pytest,
API/database testing, Docker CI/CD and controlled agentic QA through MCP.

Topics: qa-automation, agentic-ai, mcp, python, pytest, playwright,
api-testing, docker, github-actions, llm.

Observed current metadata: public, description refers to multi-agent
testing, no repository topics, no declared license, no releases.
Keep the repository name and visibility unchanged. The README
already distinguishes actual execution, simulated closure and
unsupported scopes; do not imply autonomous multi-agent deployment.

### Source-only portfolio release draft

Suggested title: Agentic QA Framework - Portfolio milestone.
Suggested tag: v0.1.0-portfolio (proposal only, not created).

Draft release scope:

- Python 3.12 automation framework with Playwright UI, API/contract,
  database, reporting, Docker and GitHub Actions qualification.
- Controlled scripted requirements-to-closure workflow and optional
  MCP 2.4.0 integration; separate operator authorization.
- Windows default regression 3809 passed / five expected skips;
  qualified hosted native/container 3813 passed / one expected skip
  each; sequential GAD 53/53; optional MCP 59/59.
- Strict image security blocked (historical exit 42, 14 HIGH);
  SEC-IMG-001 / issue #80 and ARCH-008 open. Native G4 blocked
  on unconfirmed descendant cleanup. Scripted proposals/reviews
  and simulated closure, advisory NO GO; no release authority.

Decision: prepare source-only portfolio materials, not a deployable
product or image release. Before creating any release or tag, verify
the final merged tree and mandatory CI, review final documentation
and disclosure delta, confirm ownership/provenance and license
wording with the owner, and obtain explicit authorization.
No bundled image, binary, dependency, raw report or diagnostic
attachments. Keep attribution and current no-project-license status
unless the owner separately authorizes a license. Metadata changes,
release/tag creation and external distribution remain pending.
