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
