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

## Partial multi-account provisioning

Each call to `authenticated_gad_accounts()` owns its unfinished browser
and authenticated client in a separate `ExitStack`. The public login
client closes at the end of authentication. Once the browser and
authenticated client pass validation, the call transfers their cleanup to
the test's account scope. Completed accounts close in reverse acquisition
order at fixture teardown.

If a call fails, it closes its unfinished resources in reverse order
before returning the provisioning exception when cleanup succeeds.
If the test catches that exception, previously returned accounts stay
owned and usable within that test. The helper rejects further provisioning
in the same test because the failed call may have written to the
disposable dataset. The dataset remains unready until the fixture closes
the remaining accounts and attempts its single approved restoration.
Successful restoration verifies the fingerprint and reference data before
the next test may use the dataset.

Controlled tests exercise failures during browser setup, API
authentication, and authenticated-client validation through the real
fixtures. They also verify ownership of two successfully provisioned
accounts and the behavior when a caller catches a failure.

## Cleanup and restoration failures

GAD-owned browser contexts and HTTP clients register their close operations
on acquisition. The account stacks still transfer ownership on successful
provisioning and attempt remaining closures in reverse order. Registration
also closes its browser context and API client inside the mutation scope,
before restoring the dataset.

A single failure propagates as its original exception. When an operation and
its cleanup both fail, a Python 3.12 `BaseExceptionGroup` retains both original
exceptions, with the operation first. Additional closure or restoration
failures stay visible as members at their respective cleanup boundaries.
An interruption such as `KeyboardInterrupt` remains a `BaseException` and
keeps a combined group outside ordinary `except Exception` handling.
Chaining alone left the last cleanup error as the raised exception.
`add_note()` can add context but cannot retain a secondary exception as a
separate exception object. Group messages use fixed text and leave original
tracebacks and exception messages intact. The Docker manager groups removal
failures with startup or operation failures under the same policy.

A verified mutation grants one attempt at the allowlisted restore endpoint.
The attempt consumes permission before rechecking ownership and making the
request. Teardown can make that approved attempt after a closure failure.
Successful restoration verifies the main database fingerprint and reference
data. Failed resource closure or restoration quarantines the dataset for the
remaining disposable session, so later verification cannot make it eligible
for reuse. This also holds when a caller catches a failed provisioning
attempt. A fresh disposable environment is required to continue safely.

Pytest reports call failures and fixture teardown errors in their native
phases. A provisioning failure can carry its immediate closure failures
in the setup or call phase. A separate fixture teardown error can carry
both closure and restoration failures. The lifecycle uses no custom
reporting hooks. Diagnostic publication remains outside this contract.

## Interrupted execution and explicit recovery

`DisposableGad` atomically records the random run ID, local Docker endpoint,
daemon ID, Compose image and platform, and installed image ID under
`.gad-recovery/<run-id>.json`. The name and label are derived from the run ID.
The full container ID starts as JSON `null` and is recorded before startup.
The ignored directory contains no credentials, storage state, HTTP traffic,
or database contents. Keep its records on the same trusted checkout and
Docker installation. They are local ownership evidence, not tamper-proof
records or proof that a process has exited.

| Interruption window | Result |
| --- | --- |
| Before the initial record is written | Docker creation has yet to be issued. A missing record prevents recovery. |
| After the initial record, while creation is pending | Inspection uses only the exact generated name and verifies the candidate against the remaining evidence. If no container is visible, the record stays in place because a create request could finish later. |
| After Docker creates the container, before the ID is recorded | Inspection can supply the full ID if the name, run label, image, daemon and isolation all match. The confirmed recovery command persists this ID before attempting removal. |
| After the ID is recorded | Inspection requires the same full ID and rejects renames and replacement containers. A created, running, or exited container must still meet its corresponding loopback and storage checks. |
| While normal removal runs | Normal teardown clears the record only after Docker reports successful removal. A failed or interrupted removal leaves the record for another read-only inspection. |

The operator inspects one run, verifies independently that its owning
execution has terminated, then explicitly confirms removal with the
inspected full ID. Removal rechecks the recorded endpoint and daemon,
then freshly inspects the exact container. It refuses ambiguous identity,
Compose-managed containers, and isolation mismatches. It makes a single
removal attempt by full ID. Repeated requests for an absent container
perform no removal. The recovery command keeps the record even after
success so absence can be checked again. A record removed by normal
teardown yields a missing-evidence refusal.

Atomic replacement protects readers from partially written JSON during
ordinary process interruption. It provides no guarantee after storage or
host loss. A changed Compose image pin, Docker reset, missing record, or
inconclusive inspection requires separate operator investigation. Avoid
concurrent Docker changes while recovering a run. Recovery uses no
automatic abandonment inference, startup scan, bulk removal, or retry.
Host portability acceptance remains separate. See the
[operator commands and isolated experiment](../tools/gad/README.md#recover-one-interrupted-disposable-run).
