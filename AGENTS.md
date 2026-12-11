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
