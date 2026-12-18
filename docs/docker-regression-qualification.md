# Containerized Regression Qualification

## Lesson 7.5.1 - Default Sequential Regression

Verified: 2026-12-18.

### Execution environment

- Source revision: 20c9e425fff8370bf5fbbe81f92dfdb12a938d74.
- Runner image: agentic-qa-runner:7.5-runner.
- Platform: Linux AMD64.
- Python: 3.12.3.
- Playwright: 1.65.3.
- Docker Engine: 28.5.2.
- Docker server CPUs: 8.
- Docker server memory: 3946483712 bytes.
- Private shared memory: 512 MiB.
- Default runner identity retained.
- External network disabled.

### Verification results

- Clean committed-source build: 3.0 seconds.
- Base and dependency layers reused.
- Source revision label verified.
- Dependency integrity passed.
- Default collection: 2585 tests in 2.70 seconds.
- Sequential regression: 2584 passed, 1 skipped.
- Regression duration: 180.64 seconds.
- Collection and regression exit codes: 0.
- Container exit code: 0.
- OOMKilled: false.
- Skip: Windows junction test.

The existing regression suite executed successfully inside
the container without modifications.

Native Windows execution remains supported.

The observed duration comparison is preliminary and does
not establish a controlled performance benchmark.

Parallel execution, browser matrix and platform parity
qualification remain pending.

Full non-root regression and containerized GAD remain
unqualified.

## Lesson 7.5.2 - Parallel Execution and Resource Budgets

Verified: 2026-12-18.

### Resource configuration

- Existing Lesson 7.5.1 runner reused.
- Pytest-xdist workers: 2.
- Distribution scheduler: load.
- CPU ceiling: 2 CPU equivalents.
- Memory ceiling: 3 GiB.
- Additional swap: disabled.
- Private shared memory: 512 MiB.
- External network disabled.

### Independent resource verification

- cgroup cpu.max: 200000 100000.
- cgroup memory.max: 3221225472.
- cgroup memory.swap.max: 0.
- Docker inspection matched the requested limits.

### Regression results

- 2584 passed, 1 skipped.
- Duration: 130.34 seconds.
- Expected Windows junction skip.
- Pytest and container exit codes: 0.
- OOMKilled: false.
- No unexpected failures or worker crashes.

Sequential and parallel regression outcomes are identical.

Observed duration reduction relative to the sequential
container run: 50.30 seconds, approximately 27.8 percent.

The sequential run did not have identical resource limits.
This comparison is not a controlled performance benchmark.

Peak resource consumption and the minimum viable memory
budget remain unmeasured.

Two-worker load execution is accepted within the tested
resource budget.

## Lesson 7.5.3 - Browser Matrix Qualification

Verified: 2026-12-18.

### Execution configuration

- Existing qualified runner reused.
- Ten Playwright test modules selected.
- Sequential execution.
- Chromium, Firefox and WebKit.
- CPU ceiling: 2 CPU equivalents.
- Memory ceiling: 3 GiB.
- Additional swap disabled.
- Private shared memory: 512 MiB.
- External network disabled.

### Collection and regression results

- Collection: 181 tests in 0.26 seconds.
- Chromium: 56 browser-parameterized executions.
- Firefox: 56 browser-parameterized executions.
- WebKit: 56 browser-parameterized executions.
- Five fixed Chromium lifecycle scenarios.
- Eight browser-independent dataset scenarios.
- Total: 181 passed, 1 warning in 115.10 seconds.
- Zero failures or skips.
- Collection and regression exit codes: 0.
- OOMKilled: false.

### Known diagnostic limitation

The historical WebKit Set-Cookie response inspection
warning was reproduced.

The server-generated cookie declaration was independently
verified, and existing behavioral assertions passed.

The underlying inspection discrepancy remains unresolved.
Cross-site SameSite enforcement remains unqualified.

No test assertions were weakened or modified.

All three browser engines are accepted for the tested
containerized synthetic workloads.

Containerized GAD and sandbox-enabled Chromium remain
outside this qualification scope.

## Lesson 7.5.4 - Conditional GAD Execution Qualification

Verified: 2026-12-18.

### Execution topology

- Native-host sequential GAD execution retained.
- Containerized GAD remains unqualified.
- Runner Docker CLI and socket absence reconfirmed.
- Runner isolation verification exit code: 0.
- Existing endpoint, ownership and recovery contracts preserved.

### Native execution verification

- Native GAD regression exit code: 0.
- Subsequent three-browser collection:
  53 tests in 0.06 seconds.
- Collection exit code: 0.
- Original Docker container inventory unchanged.
- Original GAD development container preserved.
- No new recovery records.

Two historical recovery records dated 2026-12-15
were present before and after execution.

Both records passed read-only recovery inspection.
No corresponding containers were found.
Historical recovery evidence was intentionally preserved.

The regression terminal summary was accidentally cleared.
The detailed outcome counts and duration are unavailable.
Exact regression results will be reconfirmed during the
final integration gate in Lesson 7.5.6.

No Docker socket mounting, privileged execution,
transport-policy relaxation or runtime changes were required.

## Lesson 7.5.5 - Host versus Container Regression Parity

Verified: 2026-12-18.

### Collection identity verification

- Native default collection: 2585 test identities.
- Container default collection: 2585 test identities.
- Case-sensitive collection differences: 0.
- Both collection exit codes: 0.

### Platform-specific skip reconciliation

Native Windows skips:
- Two directory symlink scenarios.
- One file symlink scenario.
- One POSIX permission scenario.
- One POSIX descriptor-relative publication scenario.

All five execute successfully in the Linux container.

The Windows junction scenario passes natively and is
intentionally skipped in the Linux container.

The platform-specific differences fully reconcile the
previous full regression outcomes:
- Native: 2580 passed, 5 skipped.
- Container: 2584 passed, 1 skipped.

No tests were weakened or modified.

### Successful reporting parity

Storage and retention regression:
- Native: 67 passed, 5 skipped in 6.12 seconds.
- Container: 71 passed, 1 skipped in 2.76 seconds.
- Both native pytest exit codes: 0.
- Both acceptance probe exit codes: 0.

Both environments verified:
- Version 2 report publication.
- Consistent ownership and run identities.
- Supported schema versions.
- Matching SHA-256 artifact digests.
- Verified execution coverage.
- Complete passing reports.
- Empty failure evidence execution lists.

### Controlled failure reporting parity

One deliberate assertion failure executed per environment.

- Native: 1 expected failure in 0.09 seconds.
- Container: 1 expected failure in 0.02 seconds.
- Both native pytest exit codes: 1.
- Both structured report outcomes: failed.
- Both publications successful.
- Both artifact digests verified.
- Both acceptance probe exit codes: 0.

Native test outcome and publication success remain
independent.

Temporary acceptance probes and report directories were
removed automatically.

The probes are not production artifact validators.

Collection, platform-specific outcomes, successful reporting
and controlled failure semantics are accepted within the
tested native and containerized execution scopes.

## Lesson 7.5.6 - Runner Qualification and Acceptance

Verified: 2026-12-18.

### Final regression gate

- Native parallel regression:
  2580 passed, 5 skipped in 142.50 seconds.
- Container parallel regression:
  2584 passed, 1 skipped in 129.52 seconds.
- Native sequential GAD browser matrix:
  53 passed in 148.43 seconds.
- Total: 5217 passed, 6 expected skips.
- Total regression duration: 420.45 seconds.
- All regression exit codes: 0.
- Container OOMKilled: false.

Both resource-constrained parallel container regressions
produced identical outcomes in 130.34 and 129.52 seconds.

The missing detailed GAD evidence from Lesson 7.5.4
has been reconfirmed.

Native and container dependency integrity and compilation
passed. Git whitespace validation passed.

Original container and historical recovery record
inventories remained unchanged.

### Qualified execution modes

- Native Windows default sequential and parallel execution.
- Linux AMD64 container default sequential execution.
- Linux AMD64 container two-worker xdist load execution.
- Containerized synthetic Chromium, Firefox and WebKit tests.
- Native-host sequential GAD browser matrix.
- Approved structured success and failure reporting.

### Accepted parallel resource budget

- Two CPU equivalents.
- 3 GiB memory ceiling.
- No additional swap.
- Two xdist workers with load scheduling.
- 512 MiB private shared memory.
- External network disabled.

### Remaining boundaries

- Full non-root regression remains unqualified.
- Sandbox-enabled Chromium remains unqualified.
- Containerized and distributed GAD remain unsupported.
- Untrusted web content is outside the runner scope.
- ARM64 and hosted CI remain unqualified.
- Minimum resource requirements remain unmeasured.
- Image vulnerability scanning remains in Lesson 7.6.
- Clean-build final qualification remains in Lesson 7.7.
- ARCH-008 remains open.

Runner regression qualification is accepted within the
tested scope.

No runtime, dependency or test modifications were needed.
