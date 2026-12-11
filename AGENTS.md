# Repository Development Governance

Effective from Lesson 3.3.2 onward, use lightweight GitHub Flow:

- Keep `main` as the stable integration branch. Do not commit implementation changes directly to `main`.
- Create one feature branch for each `X.X` lesson, named `feature/lesson-X.X`. Keep that branch active through the lesson.
- Preserve a separate commit for each completed `X.X.X` sublesson.
- Push completed sublessons to the active feature branch and independently verify each pushed sublesson.
- At completion of an `X.X` lesson, create a pull request targeting `main`.
- Require full regression, dependency integrity, compilation, source review, documentation consistency, and Git whitespace validation before merging. Require CI checks as well once CI is introduced.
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
