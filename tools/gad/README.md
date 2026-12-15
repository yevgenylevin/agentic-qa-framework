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

See [Environment provisioning](../../docs/environment-provisioning.md) for
Docker access checks, browser installation, and regression commands on Windows
and Ubuntu 24.04 WSL2.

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

## Recover one interrupted disposable run

Use the virtual environment from the repository root. Find the run ID
in the specific record under `.gad-recovery/`. The filename contains the
run ID. Start with read-only inspection:

```powershell
python -m exercises.gad.recovery inspect <run-id>
```

If a container is verified, independently confirm that the owning
execution has terminated. A name, label, PID, or elapsed time alone is
insufficient. Supply the full container ID returned by inspection:

```powershell
python -m exercises.gad.recovery remove <run-id> --container-id <full-id> --confirm-terminated
```

The command verifies identity and isolation again before removing that
container. If it reports absence, no removal was attempted. Keep the
record if Docker fails or the outcome remains uncertain. A pending
record can outlive an in-flight create, so absence during that window
does not settle the outcome. Successful explicit recovery also retains
the record for repeat inspection. This utility applies only to disposable
test containers.

### Isolated PowerShell interruption experiment

Run in a normal local shell with access to Docker and the pinned image
already installed. This exercise starts one dedicated Python process
and waits until it reports a verified disposable instance. The
experimental marker contains the actual Python PID, which can differ
from the Windows virtual environment launcher PID.

```powershell
$python = (Resolve-Path -LiteralPath '.venv/Scripts/python.exe').Path
docker version --format '{{.Server.Version}}'
if ($LASTEXITCODE -ne 0) { throw 'Local Docker is unavailable' }

$experimentDir = New-Item -ItemType Directory -Force -Path '.gad-recovery'
$experimentScript = Join-Path $experimentDir.FullName ("interrupt-" + [guid]::NewGuid() + ".py")
$experimentMarker = [IO.Path]::ChangeExtension($experimentScript, '.run-id')
@'
import json
import os
import sys
from pathlib import Path
from threading import Event

script = Path(__file__).resolve()
sys.path.insert(0, str(script.parents[1]))
from exercises.gad.environment import DisposableGad

with DisposableGad() as gad:
    script.with_suffix(".run-id").write_text(
        json.dumps({"run_id": gad.run_id, "owner_pid": os.getpid()}), encoding="ascii"
    )
    Event().wait()
'@ | Set-Content -LiteralPath $experimentScript -Encoding ascii

$launcher = Start-Process -FilePath $python -ArgumentList ('"{0}"' -f $experimentScript) -PassThru -WindowStyle Hidden
$deadline = (Get-Date).AddSeconds(90)
while (!(Test-Path -LiteralPath $experimentMarker) -and !$launcher.HasExited -and (Get-Date) -lt $deadline) {
    Start-Sleep -Milliseconds 250
}
if (!(Test-Path -LiteralPath $experimentMarker) -or $launcher.HasExited) { throw 'Dedicated run did not report readiness' }
$ready = Get-Content -LiteralPath $experimentMarker -Raw | ConvertFrom-Json
$owner = Get-Process -Id $ready.owner_pid -ErrorAction Stop
$ownerDetails = Get-CimInstance Win32_Process -Filter "ProcessId = $($owner.Id)"
if (!$ownerDetails.CommandLine -or !$ownerDetails.CommandLine.Contains($experimentScript)) {
    throw 'Python process could not be matched to the dedicated script'
}

$inspection = & $python -m exercises.gad.recovery inspect $ready.run_id
if ($LASTEXITCODE -ne 0 -or $inspection -notmatch '^Verified container: ([a-f0-9]{64})$') {
    throw 'Disposable container could not be verified'
}
$containerId = $Matches[1]
Stop-Process -InputObject $owner -Force -ErrorAction Stop
if (!$owner.WaitForExit(10000) -or !$launcher.WaitForExit(10000)) { throw 'Dedicated execution is still live' }

& $python -m exercises.gad.recovery inspect $ready.run_id
if ($LASTEXITCODE -ne 0) { throw 'Post-interruption inspection failed' }
if ((Read-Host 'Type TERMINATED to confirm the dedicated execution ended') -ceq 'TERMINATED') {
    & $python -m exercises.gad.recovery remove $ready.run_id --container-id $containerId --confirm-terminated
    if ($LASTEXITCODE -ne 0) { throw 'Recovery failed; inspect the retained evidence' }
    & $python -m exercises.gad.recovery inspect $ready.run_id
}
```

The final inspection should report absence. If any identity or termination
check fails, stop the experiment and retain the evidence for investigation.
The experiment leaves its local marker and recovery record for review.
