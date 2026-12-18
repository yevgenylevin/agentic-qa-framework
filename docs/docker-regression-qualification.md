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
