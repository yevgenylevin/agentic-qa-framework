# Containerized QA Runner

Status: Containerized regression qualification completed
within the tested scope of Lesson 7.5.

## Architecture

- Linux AMD64.
- Official Playwright Python 1.65.3 Noble base, pinned by digest.
- Python 3.12.3.
- Existing 46 pinned Python requirements.
- Independently cached dependency and framework source layers.
- Default command (CMD): python -m pytest -q -n 0.

## Build from a committed revision

Use a clean Git archive to prevent local credentials,
virtual environments and untracked artifacts from entering
the build context.

Example in PowerShell:

    $revision = git rev-parse HEAD
    $root = Join-Path $env:TEMP ("qa-build-" + [guid]::NewGuid().ToString("N"))
    $context = Join-Path $root "context"
    $archive = Join-Path $root "source.zip"
    New-Item -ItemType Directory -Path $root | Out-Null
    try {
        git archive --format=zip "--output=$archive" $revision
        if ($LASTEXITCODE -ne 0) { throw "Archive failed" }
        Expand-Archive -LiteralPath $archive -DestinationPath $context
        docker build --platform linux/amd64 --target runner --label "org.opencontainers.image.revision=$revision" -t agentic-qa-runner:local "$context"
        if ($LASTEXITCODE -ne 0) { throw "Build failed" }
    }
    finally {
        Remove-Item -LiteralPath $root -Recurse -Force
    }

## Verified collection command

    docker run --rm --init --network none --shm-size 512m --entrypoint python agentic-qa-runner:local -m pytest -q -n 0 --collect-only

Expected inventory: 2585 default tests.

## Verified regression commands

Sequential execution:

    docker run --rm --init --network none --shm-size 512m agentic-qa-runner:local

Resource-constrained two-worker execution:

    docker run --rm --init --network none --cpus 2 --memory 3g --memory-swap 3g --shm-size 512m agentic-qa-runner:local python -m pytest -q -n 2 --dist load

Expected Linux regression: 2584 passed, 1 skipped.

See [Containerized Regression Qualification](docker-regression-qualification.md)
for qualification evidence and limitations.

## Qualification evidence

- All 46 pinned packages verified.
- Chromium, Firefox and WebKit launched successfully.
- All 389 source files reconciled in reproducibility experiments.
- All 18 synthetic exclusion probes absent.
- Cached and cache-disabled environments equivalent.
- Representative API, database and browser regression passed twice.

## Current boundaries

- Native Windows execution remains supported.
- Sequential and resource-constrained two-worker regression qualified.
- Native-host sequential GAD execution remains supported.
- Containerized GAD is not qualified.
- Restricted non-root browser and reporting probes verified.
- Full non-root regression and sandbox-enabled Chromium remain unqualified.
- Targeted safe report persistence, retention and security verification completed.
- Windows-side ACL security and cross-platform retention remain unqualified.
- Image vulnerability scanning and policy evaluation completed.
- Unconditional image security acceptance blocked (issue #80).
- ARM64 and hosted CI execution remain unqualified.
- Byte-identical image reproducibility has not been established.

See [Docker Image Security and Troubleshooting](docker-image-security.md)
for scan evidence and security policy limitations.

Do not mount the Docker socket, expose GAD publicly or use
privileged containers to bypass these boundaries.
