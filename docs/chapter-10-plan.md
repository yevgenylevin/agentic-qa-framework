# Chapter 10 - MCP and Final Project

Planning and student approval: 2026-12-21.
Status: Approved; implementation not started.
Baseline: 665824cc0c0750d383a0cf74d84aafc0999f5916.

## Objectives

- Expose qualified QA capabilities through a controlled local Model
  Context Protocol (MCP) interface and independent client.
- Reuse the existing state-driven STLC, authorization, tool registry,
  execution, evidence, triage and closure contracts.
- Deliver a reproducible end-to-end capstone with real qualified QA
  execution, explicitly distinguished from scripted model behavior.
- Review security findings and remaining qualification boundaries.
- Prepare a concise, user-facing README and an independently runnable
  portfolio suitable for technical review and interview presentation.
- Complete the ten-chapter course without unnecessary expansion or
  paid model API expenditure.

## Accepted baseline

| Qualification | Evidence |
| --- | --- |
| Chapter 9 | 40/40 sublessons; PR #99 merged |
| Main HEAD | 665824cc0c0750d383a0cf74d84aafc0999f5916 |
| Verified tree | 063405dd19695beeef93b58befea0b4c56062100 |
| Windows sequential | 3809 passed, 5 expected skips |
| Hosted native/container | 3813 passed, 1 expected skip each |
| Hosted sequential GAD | 53/53 passed |
| Combined scratch regression | 1235/1235 passed |
| Pre-merge CI | 50760776937, three jobs passed |
| Post-merge CI | 50761923895, three jobs passed |
| Strict image security | Blocked, exit code 42, 14 HIGH findings |

The remote main HEAD, PR merge, CI job conclusions and open issue #80
were independently reconfirmed during planning. Tree, local regression
and branch cleanup evidence originate from the completed checkpoint;
this document is not a new execution result.

SEC-IMG-001, issue #80 and ARCH-008 remain open. Existing source
qualification and strict image security are separate decisions.

## Architecture and constraints

The proposed dependency direction is:

    External MCP consumer / independent local client
        -> restricted MCP interface
        -> existing STLC orchestrator
        -> deterministic authorization, budgets and tool registry
        -> existing QA execution interfaces and validated evidence
        -> reviewed closure recommendation

- No second execution engine or replacement orchestrator.
- Select an official Python MCP SDK and pin a compatible version only
  after a dependency, licensing, installation and platform check.
- Qualify local transport first, with an independent client and no
  mandatory live LLM. Do not presume compatibility with remote
  OpenAI or Anthropic consumers; hosted OAuth, public exposure and
  cloud deployment are outside the initial scope.
- Keep model output and MCP input untrusted. Transport access is not
  execution authorization. The client cannot self-grant approvals.
- Reuse typed allowlisted operations, current workflow/revision
  checks, trusted approval bindings, resource and execution budgets,
  safe evidence projections and report identity/integrity checks.
- No arbitrary shell, Docker, filesystem, credential or Git access.
  No external issue publication without explicit human authorization.
- Preserve actual pytest outcomes, GAD sequential isolation, security
  gates and human review. Do not infer success from missing evidence.
- Routine regression and CI remain independent of paid providers.
- Do not claim live-model performance, unattended execution,
  production approval, live GAD adapter qualification, durable
  recovery, scenario-level execution traceability, or descendant
  termination unless independently qualified in the applicable scope.

## Phase A - MCP engineering

### Lesson 10.1 - MCP Fundamentals and Architecture

- 10.1.1 - Chapter 9 closure record, Chapter 10 planning and readiness audit.
- 10.1.2 - MCP protocol, clients, servers, tools, resources and prompts.
- 10.1.3 - SDK selection, dependency compatibility and local transport experiment.
- 10.1.4 - QA MCP architecture, capability mapping and trust boundaries.

Acceptance: Approve the integration boundary, selected SDK/protocol
version, dependency resolution, supported operations, permissions and
acceptance criteria before substantial implementation.

### Lesson 10.2 - MCP Server and Client Implementation

- 10.2.1 - Local MCP server and protocol compatibility.
- 10.2.2 - Typed QA tools, safe resources and bounded output schemas.
- 10.2.3 - Independent local MCP client and interactive discovery.
- 10.2.4 - Protocol, transport, lifecycle and error-handling verification.

Acceptance: A genuine local MCP client and server demonstrate discovery,
validated invocation, structured output, malformed input handling,
transport and lifecycle failure behavior without paid model services.

### Lesson 10.3 - Controlled Agentic QA Integration

- 10.3.1 - Integration with the existing orchestration and tool registry.
- 10.3.2 - Human authorization, revision checks and execution budgets.
- 10.3.3 - Validated execution evidence and safe QA result consumption.
- 10.3.4 - Unauthorized operations, injection testing and integration verification.

Acceptance: MCP requests reach only qualified capabilities. Invalid,
unauthorized, stale and budget-exhausted requests fail closed without
unauthorized resource calls or workflow changes. Existing evidence,
execution and security authorities remain intact.

### Candidate capability policy

| Capability | Policy |
| --- | --- |
| Discover supported capabilities | Read-only |
| Analyze approved requirements | Restricted to approved inputs |
| Retrieve workflow status | Authorized workflow only |
| Propose test scenarios | Validated proposal only |
| Propose test execution | Requires separate trusted authorization |
| Retrieve execution evidence | Authorized run and validated projection only |
| Draft defect reports | Evidence-bound draft only |
| Retrieve closure recommendation | Validated workflow and review evidence |
| Arbitrary shell or Docker | Prohibited |
| Source changes, Git mutation, external publication | Not exposed |
| Verdict or security gate override | Prohibited |

These are candidate capabilities, not an approved tool count or claim of
current implementation. Implement only operations supported by the
existing contracts. Any state-changing or execution capability requires
an independently reviewed authorization boundary.

## Phase B - Final project and qualification

### Lesson 10.4 - End-to-End Capstone Project

- 10.4.1 - Final case study, requirements and measurable acceptance criteria.
- 10.4.2 - MCP-driven requirements analysis, risk planning and test design.
- 10.4.3 - Controlled real native test execution, failure analysis and evidence.
- 10.4.4 - Reviewed QA closure, degraded workflow and reproducible demonstration.

Reuse the inventory API or GAD case study and qualified native execution
interfaces; select the smallest useful scenario after readiness review.
Do not build another application solely for the capstone.

Demonstrate a successful workflow from requirements through authorized
execution and reviewed closure. Demonstrate a degraded workflow with
failure or missing evidence, an unauthorized action denial, explicit
remaining risks and an appropriate closure recommendation. Label all
scripted model responses and simulated evidence. A real native test
operation must not be misrepresented as live-model or live GAD adapter
qualification.

Acceptance: A reviewer can reproduce the demonstration, understand
each approval and evidence boundary, and distinguish actual test
outcomes, workflow status and QA recommendations.

### Lesson 10.5 - Security, Reliability and Technical Debt Review

- 10.5.1 - Final attack-surface and disclosure audit.
- 10.5.2 - SEC-IMG-001 and ARCH-008 remediation feasibility review.
- 10.5.3 - Dependency, portability, failure recovery and resource ownership review.
- 10.5.4 - Final security and engineering acceptance matrix.

Make a time-boxed, evidence-driven remediation assessment for issue #80.
If applicable patched dependencies are available, evaluate changes using
the existing full regression and fresh exact-image security gates.
Never lower policy thresholds, classify findings as false positives
without evidence or hide unresolved findings. No unapproved exception,
image promotion or deployment.

Acceptance: Document verified, conditional and blocked scopes
separately. If strict security remains blocked, retain the existing
finding and clearly restrict the source portfolio's claims.
Close findings only after their required acceptance and independent
integration verification.

## Phase C - Portfolio and publication readiness

### Lesson 10.6 - Repository and User Documentation

- 10.6.1 - Repository structure, stale content, dependencies and licensing audit.
- 10.6.2 - Complete user-facing README rewrite.
- 10.6.3 - Architecture diagrams, quickstart, demonstration and technical guides.
- 10.6.4 - Independent fresh-checkout usability verification.

The current README is approximately 46,000 characters. Replace its
development-oriented presentation with a concise user entry point,
targeting approximately 150-250 lines excluding diagrams when useful.

Proposed README sections:

1. Project overview and value.
2. Verified key capabilities and technology stack.
3. One accurate architecture diagram.
4. Quickstart with prerequisites, installation and first successful run.
5. Representative regression, MCP and agentic workflow commands.
6. Current verification and CI evidence with date/scope.
7. Security, limitations and supported execution environments.
8. Links to detailed technical guides.
9. Verified licensing terms.

Move useful extended instructions to existing or dedicated guides.
Remove stale chapter plans, historical counts, redundant execution
instructions, long SQL examples and implementation details from the
public entry point. Preserve historical evidence in COURSE_STATE.md,
COURSE_NOTES.md and existing acceptance documentation; no history
rewrites or unnecessary directory restructuring. Update stale links
and avoid duplicated instructions or unverified feature claims.

Acceptance: A fresh checkout can reproduce the documented supported
quickstart and demo without secrets, paid services or a private
cross-repository dependency.

### Lesson 10.7 - Final Integration and Portfolio Presentation

- 10.7.1 - Complete functional regression and acceptance matrix.
- 10.7.2 - Final CI, independent merge verification and course closure.
- 10.7.3 - GitHub presentation, project metadata and release preparation.
- 10.7.4 - Interview demonstration, CV description and LinkedIn presentation preparation.

Prepare three review depths:

- Recruiter (approximately 30 seconds): purpose, skills, architecture,
  factual accomplishments.
- QA lead (approximately 5 minutes): quickstart, test infrastructure,
  verification, MCP workflow and limitations.
- Technical interviewer (approximately 15 minutes): live reproducible
  demonstration, source review, controlled failure and engineering
  tradeoffs.

Acceptance: Portfolio metadata, demo, CV wording and LinkedIn post
draft are ready for student review. Prepare a source-only release
decision distinct from image security acceptance. Publication,
posting, release/tag creation and external distribution require
explicit student authorization and applicable final checks.

## Deliverables

Reuse existing guides where appropriate; introduce new files only
when needed to serve a distinct audience.

- Concise public README.md.
- This approved chapter plan and complete COURSE_STATE.md record.
- MCP architecture, capability policy and usage documentation.
- System-wide architecture overview and reproducible quickstart/demo.
- Final engineering acceptance matrix and safe example outputs.
- Portfolio materials: short project description, interview demo
  script, CV description and LinkedIn post draft.

## Verification and allowance policy

Apply AGENTS.md without relaxation. One feature branch per X.X lesson,
one commit per completed X.X.X sublesson, push and independently verify
each; regular merge only after applicable acceptance and mandatory CI.
All Git mutations, including commits, pushes, merges and branch
deletion, require explicit student authorization.

Use small, validated downloadable patches. Prefer targeted tests in
development; retain applicable full Windows, hosted native/container
and sequential GAD integration gates, dependency integrity, compilation,
documentation consistency, source/whitespace review and independent
verification. Documentation-only changes may reuse valid evidence
under the risk-based regression policy; record why. Reconcile test
collection and hosted pass-count guards when executable suites change.
Do not count reused regression as newly executed.

Verify in a fresh checkout and distinguish evidence from assumptions.
No paid LLM APIs or additional coding-agent credits. Use routine local
commands, lightweight patches and lower-cost reasoning where appropriate;
reserve stronger reasoning for difficult design, authorization and
failure investigation. With the reported 16% of the five-hour
allowance at planning, stop substantial implementation until reset.

Exclude unneeded new orchestration frameworks, multiple autonomous
agents, RAG/vector databases, web dashboards, cloud deployment,
duplicated execution engines and cosmetic refactoring. Avoid artificial
test-count growth. Additional scope requires explicit approval.

## Planning reference review

Reviewed selectively on 2026-12-21:

- Official MCP specification (2026-07-28):
  https://modelcontextprotocol.io/specification/2026-07-28
- Official Python SDK and v2 migration documentation:
  https://github.com/modelcontextprotocol/python-sdk
  and https://py.sdk.modelcontextprotocol.io/
- The Automation College AI-era QA syllabus:
  https://automation.co.il/qa-ai-syllabus/
- OpenAI MCP integration and tool approval:
  https://developers.openai.com/api/docs/guides/tools-connectors-mcp
- Anthropic MCP connector:
  https://platform.claude.com/docs/en/agents-and-tools/mcp-connector

The SDK documents v2 as its stable line; verify actual package version,
protocol compatibility, Python 3.12 support and dependency lock
compatibility before selecting it. Do not assume older v1 tutorials
match the selected API. External curricula are benchmarks rather than
evidence of mastery or employer requirements. AI QA Textbook was
not retrievable during this planning review; revisit selectively if
it materially contributes to a later lesson.

## Chapter completion and release criteria

- [x] Chapter 9 final integration checkpoint recorded.
- [ ] MCP server and independent client qualified.
- [ ] Existing authorization, state, resource and security controls preserved.
- [ ] Successful and degraded capstone scenarios reproducible.
- [ ] Applicable regression and all required hosted integration gates passed.
- [ ] Security findings resolved or accurately documented as blocked.
- [ ] README and technical documentation accurate and concise.
- [ ] Independent fresh-checkout usability verification completed.
- [ ] Final acceptance and limitations recorded.
- [ ] All chapter lesson branches merged and independently verified.
- [ ] Interview demonstration, CV and LinkedIn preparation complete.

Planned lessons: 7.
Planned sublessons: 28.
Completed sublessons at planning approval: 0.

Next: Lesson 10.1.1 - Chapter 9 Closure, Chapter 10 Planning and
Readiness Audit. Verify the documentation patch on the lesson feature
branch, then resume after the allowance reset.
