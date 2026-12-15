# GAD Resource Lifecycle Contract

Established in Lesson 6.3.1 on 2026-12-15.

## Ownership

- Preserve DisposableGad and DefaultDataset.
- Preserve fixture-owned environment and dataset boundaries.
- Register cleanup immediately after resource acquisition.
- Close acquired resources in reverse acquisition order.
- Never mutate or remove development environment resources.

## Failure handling

- Attempt cleanup of previously acquired resources after
  partial provisioning failures.
- Preserve primary operation and provisioning failures.
- Preserve secondary cleanup and restoration failures.
- Do not silently suppress cleanup failures.
- Retain native pytest setup, call and teardown reporting.
- Do not introduce custom reporting hooks in this lesson.

## Dataset restoration

- Attempt restoration at most once per mutation scope.
- Attempt resource closure before dataset restoration.
- Require fresh ownership verification before restoration.
- Failed restoration must invalidate dataset readiness.
- Failed resource closure must not permit unsafe reuse.
- Do not introduce automatic destructive retries.

## Security and compatibility

- Preserve local Docker and loopback restrictions.
- Preserve sequential GAD execution.
- Do not introduce credential-bearing diagnostics.
- Preserve existing public fixture interfaces where practical.
- Reuse existing components before introducing abstractions.
- No new dependencies are planned.

## Experimental evidence

Python ExitStack experiment:
- Partial provisioning failure reproduced.
- Reverse-order cleanup confirmed.
- Restoration failure displaced the provisioning exception.
- Original exception remained in __context__.

Pytest yield fixture experiment:
- One intentional test failure.
- One intentional teardown error.
- Both failures independently reported.
- Test exception was not injected into the fixture generator.
- Expected exit code: 1.

Implementation and permanent fault-injection coverage follow
in Lessons 6.3.2 and 6.3.3.
