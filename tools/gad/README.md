# GAD Application Under Test

## Application baseline

- Application: GUI API Demo (GAD)
- Version: 2.9.0
- Platform: Linux/amd64
- Upstream: https://github.com/jaktestowac/gad-gui-api-demo
- Local URL: http://127.0.0.1:3000/
- Deployment: Docker Compose
- Image: pinned by immutable digest in compose.yaml

GAD is an external application dependency. Its source code
is not maintained within this repository.

## Prerequisites

- Docker Engine
- Docker Compose with up --wait support
- Available localhost port 3000

Verified environment:

- Docker Engine 28.5.2
- Docker Compose 2.40.3

## Start the application

Run from the repository root:

    docker compose -f tools/gad/compose.yaml up -d --wait --wait-timeout 120

Proceed only after successful command completion.

## Inspect status and logs

    docker compose -f tools/gad/compose.yaml ps
    docker compose -f tools/gad/compose.yaml logs --tail 50 gad

## Stop the application

    docker compose -f tools/gad/compose.yaml stop

## Start an existing container

    docker compose -f tools/gad/compose.yaml start
    docker compose -f tools/gad/compose.yaml up -d --no-recreate --wait --wait-timeout 120

## Restart the application

    docker compose -f tools/gad/compose.yaml restart
    docker compose -f tools/gad/compose.yaml up -d --no-recreate --wait --wait-timeout 120

## Recreate the environment

    docker compose -f tools/gad/compose.yaml down
    docker compose -f tools/gad/compose.yaml up -d --wait --wait-timeout 120

WARNING: No persistent storage is currently configured.
Removing the container discards its writable layer and
any application data stored exclusively within it.

## Health and readiness

The Docker healthcheck verifies that the application
homepage returns HTTP 200.

This establishes HTTP availability, not complete
functional correctness or database health.

The following endpoint provides additional database
integrity information:

http://127.0.0.1:3000/api/health/dbcheck

Its behavior after legitimate data mutations requires
additional verification.

## Troubleshooting

### Port already allocated

    docker ps --filter "publish=3000"

Identify the container occupying the port before taking
corrective action. Do not remove unrelated containers.

An HTTP 200 response does not prove that the intended
deployment is running.

### Shutdown exit code

GAD v2.9.0 was observed returning container exit code 1
after a requested stop, with npm reporting SIGTERM.

Docker stop completed successfully, and subsequent
startup and health verification passed.

### Unsupported wait option

The verified Compose version does not support --wait
with the start command. Use up --wait after start.

## Security and isolation

- Bind application HTTP access exclusively to localhost.
- Do not expose the intentionally defective application
  to public networks.
- WebSocket port 3010 is not currently published.
- Automatic restart is disabled.
- Existing framework regression tests must remain
  independent of GAD availability.

## Integration smoke suite

Run from the repository root using the project virtual environment.

    .\.venv\Scripts\python.exe -m pytest integration_tests/gad --browser chromium -q

The suite requires Docker, the local image pinned in `compose.yaml`,
and an installed Playwright Chromium browser. It runs sequentially in
one disposable container on a Docker-assigned loopback port. Pytest's
default discovery in `tests/` remains independent of Docker.

The fixture checks HTTP readiness, verifies the default database
fingerprint and Book Shop reference data, then opens each guest page
in a fresh browser context. The reader fixture provisions a unique
account and restores and verifies the default main database on exit.
Main database restoration does not reset module-local databases.
The session fixture removes its owned container at teardown.
