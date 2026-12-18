# Repository Development Governance

Effective from Lesson 3.3.2 onward, use lightweight GitHub Flow:

- Keep `main` as the stable integration branch. Do not commit implementation changes directly to `main`.
- Create one feature branch for each `X.X` lesson, named `feature/lesson-X.X`. Keep that branch active through the lesson.
- Preserve a separate commit for each completed `X.X.X` sublesson.
- Push completed sublessons to the active feature branch and independently verify each pushed sublesson.
- At completion of an `X.X` lesson, automatically create a pull
  request targeting `main` after technical acceptance and independent
  remote verification. Separate authorization for PR creation
  is not required.
- Require full regression at applicable gates under the
  risk-based regression policy. Preserve dependency integrity,
  compilation, source review, documentation consistency and
  Git whitespace validation before merging. Require CI checks
  as well once CI is introduced.
- Merge completed lesson pull requests with regular merge commits to preserve sublesson history.
- After successful merge verification, delete the completed feature branch.
- Never merge, force-push, delete branches, commit, or push without explicit user authorization.
- Distinguish completion of a sublesson on its feature branch from final integration of the lesson into `main`.
- Do not rewrite historical commits or retrospectively reorganize completed lessons.

Consult `COURSE_STATE.md` for the current course checkpoint and active development context.


## Curriculum planning and professional QA tooling

- Before planning each major lesson (including its first sublesson), briefly check relevant published Israeli QA automation curricula, supplementary learning resources, and official tool documentation for meaningful coverage gaps. Use the dated benchmark references in `COURSE_NOTES.md` as starting points; refresh selectively when useful.
- Evaluate the appropriate industry-standard QA tools for the topic and distinguish core engineering skills, practical complementary tools, and optional familiarity. Prefer free or open-source options where practical; verify current licensing and availability before introducing tools.
- Incorporate only relevant exercises that improve the existing portfolio framework or professional readiness. Do not repeat verified material, duplicate full regression suites across tools, or turn each tool or external syllabus into a separate course.
- Keep Python, Pytest, Playwright, API and database testing, Docker/CI/CD, and controlled agentic AI/MCP as the primary direction. Preserve human-led learning, verification, and repository governance.
- Use the AI QA Textbook (https://ai-qa-textbook.lovable.app/en) and relevant official OpenAI and Anthropic learning resources selectively, as previously agreed. Do not require an exhaustive external-resource review or narrate routine checks unless they materially affect a lesson.
- Treat external curricula as coverage benchmarks, not evidence of mastery or binding employer requirements. Plan any substantial expansion explicitly before implementation.

## Coding agent usage and allowance policy

Agreed 2026-12-11. Conserve included coding-agent allowances across sessions while preserving learning quality, portfolio integrity, and existing verification and Git governance.

- Use GitHub Copilot for implementation while its included allowance remains available; switch to Codex when it is exhausted. Prefer included allowances and wait for the next reset rather than purchasing extra credits. Never purchase credits, enable paid overages, or upgrade a subscription without the user's explicit decision.
- ChatGPT handles curriculum research, lesson and architecture planning, scoped implementation instructions, routine documentation, remote source review, PR preparation, and remote verification where repository access permits. The student performs local terminal commands and reviews implementation decisions. Reserve coding-agent execution for work that benefits from local source access, implementation, refactoring, or difficult debugging.
- Keep each coding-agent prompt self-contained and focused: specify objective, relevant paths and interfaces, constraints, acceptance criteria, and required verification. Reuse the current session context when useful; avoid repeating full documentation, scanning unrelated directories, or restarting work already verified. Read the applicable AGENTS.md instructions and the relevant course checkpoint; do not skip necessary context.
- Group closely related changes within a sublesson when efficient, but preserve required sublesson boundaries, human-led learning, separate commits, and verification gates. Do not batch unrelated lessons or delegate autonomous curriculum progression.
- For straightforward implementation, use a lower-cost model or reasoning setting if available and appropriate; reserve stronger reasoning for difficult design, debugging, and review. Do not repeatedly retry an unsuccessful agent prompt without diagnosing the failure.
- Run targeted tests during development and the required full regression at established gates. Let the student execute routine local commands and share concise, relevant results. Avoid duplicate agent-driven test runs and unnecessary log or diff ingestion, without weakening validation, coverage, or security.
- Prefer ChatGPT's GitHub connector for routine documentation and remote administration when changes are authorized and no local uncommitted state is involved. Coordinate with the student's active branch, verify expected remote state, and use the approved review/merge workflow. Never overwrite unpushed local changes.
- At session start and when limits become relevant, use the user's reported allowance/reset information to budget work. Do not assume a particular credit pool, reset interval, model availability, or remaining balance. No guarantee of allowance savings is implied.
- If the available allowance is exhausted, continue useful manual work, planning, research, and review where practical, or pause implementation at a verified checkpoint. Do not reduce essential test coverage, source review, or engineering quality to conserve usage.

The same approach is intended for the future Agentic Software Verification course when that course begins; it does not authorize changes to that separate repository.

## Workflow efficiency and knowledge retention

Agreed on 2026-12-12, effective from Lesson 3.5 onward.

Maintain the current technical pace and engineering quality
while reducing unnecessary administrative overhead.

- Prefer one combined implementation and documentation commit
  per sublesson.
- Do not require a separate documentation commit solely to
  record successful remote verification.
- Perform one independent remote verification after each push.
- Consolidate final integration evidence at lesson completion.
- Keep course records concise, factual and sufficient for
  exact continuation in another conversation.
- Avoid repeating identical detailed records unnecessarily.
- Use targeted tests during development and retain mandatory
  full regression gates.
- Avoid duplicate regression execution without a technical reason.
- Repeat source review only when corrections or new changes
  require it.
- Prefer risk-based coverage over arbitrary test-count growth.
- Prioritize completion of the technical portfolio.
- Suspend mandatory knowledge assessments during portfolio
  development.
- Revisit assessments after portfolio completion.
- Tailor interview preparation and knowledge assessments to
  specific target roles and their technical requirements.
- Record identified knowledge gaps for later review without
  interrupting technical development.
- Avoid unnecessary curriculum expansion.
- Preserve all existing security, dependency, compilation,
  source review, Git governance and integration requirements.
- Preserve explicit authorization requirements for Git mutations.
- Optimize administrative effort, not engineering rigor.

This refinement does not change the approved curriculum,
completed lessons or verified regression baseline.

## Risk-based regression policy

Agreed on 2026-12-18, effective from Lesson 7.7.6 onward.

- Require applicable functional regression when executable
  behavior, tests, dependencies, runtime configuration or
  execution infrastructure changes.
- Documentation-only changes may reuse valid regression
  evidence when executable inputs and relevant execution
  conditions remain unchanged.
- Do not repeat successful pre-merge regression solely because
  a regular merge creates a new commit, provided the merged
  tree matches the verified feature tree.
- Repeat applicable regression when source equivalence cannot
  be established, previous evidence is invalidated or a
  meaningful execution environment change occurs.
- Record the scope, evidence and rationale for omitted
  duplicate regression.
- Preserve independent merge verification, documentation
  validation, required CI checks, security gates, dependency
  integrity and all Git authorization requirements.
- Never represent reused regression evidence as a newly
  executed regression.

## QA-focused learning and development policy

Agreed on 2026-12-13.

Effective from the Playwright section onward, including all
subsequent core QA and automation modules.

### Separate learning from application development

- Maintain the current rapid development pace for applications
  and supporting infrastructure that exist primarily to be tested.
- Delegate frontend, backend and other non-core application
  development to coding agents wherever practical.
- Do not turn application development into a separate full-stack
  development course.
- Explain application technologies only to the extent that they
  materially contribute to professional QA understanding.

### Core QA learning methodology

For Playwright and all subsequent core course topics:

- Explain concepts, objectives, mechanisms and professional usage
  before substantial implementation.
- Include interactive exploration and practical experimentation.
- Discuss test design, risks, expected behavior and assertions.
- Include selected student-written automation exercises.
- Investigate deliberate failures, diagnostics and debugging.
- Use coding agents for larger implementation tasks without
  replacing the student's understanding of core technologies.
- Explain relevant architectural and implementation decisions.
- Prioritize the ability to operate, explain, troubleshoot and
  extend the framework independently.

This methodology applies to UI automation, test architecture,
reporting, diagnostics, Docker, CI/CD, agentic AI, MCP and final
portfolio integration.

Interactive learning exercises are not mandatory formal
assessments. Previously deferred knowledge assessments remain
deferred until portfolio completion.

### Prefer existing open-source solutions

Before developing a new application under test or supporting
component, evaluate suitable existing open-source alternatives.

Selection criteria:

- Appropriate open-source licensing.
- Local execution, preferably with Docker where appropriate.
- Reproducible environments and controllable test data.
- Sufficient complexity for realistic QA scenarios.
- Compatibility with the existing framework.
- Reasonable maintenance and integration overhead.
- No unnecessary paid services.

Prefer adapting and testing suitable existing applications
over developing equivalent applications from scratch.

Develop custom components when existing solutions cannot
adequately satisfy the testing or portfolio objectives.

The principal portfolio contribution must remain the QA
automation framework, test coverage, execution infrastructure,
diagnostics and controlled agentic capabilities.

### Existing governance

- Preserve all current engineering and verification standards.
- Preserve Git governance and coding-agent allowance policy.
- Avoid unnecessary curriculum expansion.
- Maintain the current rapid application development workflow.
- Increase learning depth specifically for core QA technologies.
- Portfolio completion remains the primary objective.

## Cross-repository reuse policy

Agreed on 2026-12-15, effective from Chapter 6 onward.

Approved read-only implementation reference:

- Remote: https://github.com/yevgenylevin/hello-world-gitops
- Local: ../hello-world-gitops

Rules:

- Reuse existing QA framework components first.
- Inspect relevant DevOps implementations before designing
  equivalent infrastructure.
- Adapt proven code, configuration and architectural patterns
  directly into the QA repository where appropriate.
- Prefer QA-specific implementations when they provide
  better suitability, reliability or maintainability.
- Maintain consistent engineering conventions across both
  portfolios where practical.
- Include the DevOps reference path in relevant coding-agent
  implementation prompts.
- Never modify, commit, push or otherwise alter the DevOps
  portfolio repository.
- Do not introduce Git submodules or mandatory cross-repository
  runtime dependencies.
- Keep both portfolios independently executable.
- Document significant reuse decisions and deviations.
- Preserve existing regression, security, dependency integrity
  and Git governance requirements.


## Issue management policy

Agreed on 2026-12-16, effective for all subsequent development.

Follow [the issue management strategy](docs/issue-management.md).

- Track genuine defects, actionable technical debt and meaningful
  verification risks through GitHub Issues.
- Do not create issues automatically for lessons, commits,
  planned features or routine regression executions.
- Check existing issues before creating a new issue.
- Preserve historical finding identifiers and evidence.
- Distinguish confirmed defects from unverified hypotheses.
- Distinguish external application defects from framework defects.
- Reference relevant issue numbers in existing sublesson
  checkpoints, commits and pull requests.
- Record reproduction, corrective changes and verification
  evidence without unnecessary administrative duplication.
- Close issues only after the applicable acceptance gate passes.
- Do not use automatic PR closure when post-merge verification
  remains required.
- Reopen an issue if its verified behavior regresses.
- Keep sensitive diagnostic information out of public issues,
  comments and attachments.
- ChatGPT should handle routine issue administration through
  the GitHub connector where authorized and available.
- Preserve existing Git authorization, regression, security,
  coding-agent allowance and resource ownership policies.
- Do not create additional implementation branches or commits
  solely for routine issue administration.

Issue tracking supports the existing engineering workflow.
It must not become a separate curriculum or administrative burden.
