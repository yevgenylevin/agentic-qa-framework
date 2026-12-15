# Environment Provisioning and Portability

Use separate Windows and Ubuntu 24.04 WSL2 checkouts, each with its own `.venv`.
The Lesson 6.3.5 baseline is `a7f64efa78f382240e43aa6aa7364a8463123fee` on
`feature/lesson-6.3`. For the corrected run, use a revision that includes the
reviewed authentication test correction, or apply that test-only patch to the
baseline in the isolated checkout. Record the exact revision and whether the
correction was applied separately.

## Windows 11 AMD64

Install Git, 64-bit Python 3.12 with the `py` launcher, and Docker Desktop with
Linux containers enabled. Open PowerShell in a Windows filesystem directory
outside the primary checkout. Enter the QA repository clone URL and the revision
to verify. Install dependencies from the [pinned requirements](../requirements.txt)
and use the checkout's virtual environment for the Playwright installer.
[Playwright browser installation](https://playwright.dev/python/docs/browsers)

```powershell
$qaRepo = Read-Host 'QA repository clone URL'
$qaRevision = Read-Host 'QA revision to verify'
git clone $qaRepo agentic-qa-windows
Set-Location agentic-qa-windows
git switch --detach $qaRevision
py -3.12 -m venv .venv
$qaPython = '.\.venv\Scripts\python.exe'
& $qaPython -m pip install -r requirements.txt
& $qaPython -m playwright install chromium firefox webkit
```

## Ubuntu 24.04 under WSL2

If Ubuntu 24.04 is missing, install it from Windows PowerShell with
`wsl --install -d Ubuntu-24.04`. Follow the Windows restart prompt if shown,
then use `wsl -l -v` to confirm the distro uses WSL version 2.
[Microsoft WSL installation guide](https://learn.microsoft.com/en-us/windows/wsl/install)

In Docker Desktop, enable the WSL 2 engine under **Settings > General**, use Linux
containers, then enable integration for Ubuntu 24.04 under **Settings > Resources
> WSL Integration** and apply the settings. Use Docker Desktop's integrated Docker
CLI and daemon for this setup. [Docker Desktop WSL 2 backend](https://docs.docker.com/desktop/features/wsl/)

Run the following in the Ubuntu shell. The checkout stays on the native Linux
filesystem under `~`, separate from Windows drives mounted under `/mnt`.
[Microsoft WSL filesystem guidance](https://learn.microsoft.com/en-us/windows/wsl/filesystems)

```bash
sudo apt update
sudo apt install git python3.12 python3.12-venv
cd ~
read -r -p 'QA repository clone URL: ' qa_repo
read -r -p 'QA revision to verify: ' qa_revision
git clone "$qa_repo" agentic-qa-wsl
cd agentic-qa-wsl
git switch --detach "$qa_revision"
python3.12 -m venv .venv
qa_python=.venv/bin/python
"$qa_python" -m pip install -r requirements.txt
"$qa_python" -m playwright install --with-deps chromium firefox webkit
```

`--with-deps` installs the Linux system libraries required by the browsers and
may prompt for elevated privileges for the OS packages. Run Playwright and
pytest as the normal account that owns the checkout and browser installation.
[Playwright system dependencies](https://playwright.dev/python/docs/browsers#install-system-dependencies)

## Docker preflight for GAD

Run from the repository root on either host, using the same account that runs
pytest. Confirm the selected endpoint is a local Windows named pipe or Linux Unix
socket and the server reports `linux/amd64`. The Compose pull makes the pinned
GAD image available locally. The integration suite starts its own disposable
container on a dynamic loopback port. Starting the development Compose service
is unnecessary. See [the GAD README](../tools/gad/README.md) for lifecycle and
explicit interrupted-run recovery instructions.

```text
docker context inspect --format '{{.Endpoints.docker.Host}}'
docker version --format '{{.Server.Version}} {{.Server.Os}}/{{.Server.Arch}}'
docker compose version
docker compose -f tools/gad/compose.yaml pull gad
```

On WSL2, `docker version` must reach the server without `sudo`. If the socket
reports a permission error, check that Docker Desktop integration is active for
this distro and inspect the owner, group and mode of the socket reported by the
preflight. For the usual socket path, use `ls -l /var/run/docker.sock` and `id -nG`
from the same shell. Have an administrator correct access under the host's policy
if needed. Docker group membership confers root-level privileges on the daemon
host. Avoid making the socket world-writable or running the suite with `sudo`.
[Docker socket access and group privileges](https://docs.docker.com/engine/install/linux-postinstall/)

## Regression commands

Run from the root of the isolated checkout in the same shell used for setup.
Use a shell without custom `PYTEST_ADDOPTS` or browser overrides. Default
discovery runs `tests/` without Docker. GAD is opt-in and runs sequentially with
`-n 0`. The two GAD commands exercise a Chromium-only run and the browser matrix,
respectively. The Windows checkpoint used the Chromium-only run and the WSL2
checkpoint used the matrix.

### Windows PowerShell

```powershell
& $qaPython --version
& $qaPython -c 'import sqlite3; print(sqlite3.sqlite_version)'
& $qaPython -m pip check
& $qaPython -m playwright --version
& $qaPython -m pytest --collect-only -q
& $qaPython -m pytest -q -n 0 --tracing off --video off --screenshot off
& $qaPython -m pytest integration_tests/gad -n 0 --browser chromium -q --tracing off --video off --screenshot off
& $qaPython -m pytest integration_tests/gad -n 0 --browser chromium --browser firefox --browser webkit -q --tracing off --video off --screenshot off
```

### Ubuntu Bash

```bash
"$qa_python" --version
"$qa_python" -c 'import sqlite3; print(sqlite3.sqlite_version)'
"$qa_python" -m pip check
"$qa_python" -m playwright --version
"$qa_python" -m pytest --collect-only -q
"$qa_python" -m pytest -q -n 0 --tracing off --video off --screenshot off
"$qa_python" -m pytest integration_tests/gad -n 0 --browser chromium -q --tracing off --video off --screenshot off
"$qa_python" -m pytest integration_tests/gad -n 0 --browser chromium --browser firefox --browser webkit -q --tracing off --video off --screenshot off
```

## Observed verification on 2026-12-15

| Check | Windows | Ubuntu under WSL2 |
| --- | --- | --- |
| Host | Windows 11 AMD64 | Ubuntu 24.04.5 LTS, x86_64, kernel `6.18.58.1-microsoft-standard-WSL2` |
| Runtime | Python 3.12.1, SQLite 3.43.1 | Python 3.12.3, SQLite 3.45.1 |
| Checkout | Fresh checkout and virtual environment, all 46 pinned dependencies installed | Native Linux filesystem checkout and independent virtual environment |
| Dependency integrity | Passed | Passed |
| Default collection | 2225 in 5.71 s | 2225 in 2.43 s |
| Default regression | 2225/2225 passed in 166.54 s | Initially 2224 passed and 1 failed in 133.02 s. After the test correction, 2225/2225 passed in 132.20 s. |
| GAD regression | Chromium 20/20 passed in 73.51 s | Chromium, Firefox and WebKit 52/52 passed in 161.95 s |
| Live interrupted-process recovery | Passed earlier in the primary checkout | Passed |
| Provisioning context | Reused the existing machine-level browser cache and Docker infrastructure | Verified Docker Desktop integration without `sudo` |

Shared versions were Docker Engine 28.5.2, Docker Compose `2.40.3-desktop.1`, and
Playwright Python package and CLI 1.65.3. The browser revisions were Chromium 1255,
Firefox 1572, and WebKit 2388. The Linux bundled driver reported 1.65.2, and the
browser matrix passed with that package and driver combination.

### Malformed IPv6 URL correction

The initial WSL2 failure was an assertion about the error message for
`http://[::1]extra`. The Windows Python build passed the malformed authority
through URL parsing and the framework's authenticated transport check rejected
it with `requires HTTPS`. The Ubuntu build rejected it during URL parsing with
`Invalid IPv6 URL`. Both raised `ValueError` before the HTTP session factory ran.
The [authentication test](../tests/test_http_client_authentication.py) now tests
malformed input separately, asserting the exception type and that the factory
received zero calls. The valid URL transport-policy cases still check the
framework's own messages. Production behavior was unchanged.

## Verification limits

- The Windows check covered a fresh checkout and virtual environment on an
  existing OS with provisioned Docker and a browser cache.
- The Linux results apply to Ubuntu 24.04 on WSL2. Native Linux hosts, ARM,
  containerized runners and hosted CI remain unverified.
- Docker socket access through group membership grants elevated capabilities.
- Local recovery records can be tampered with and may be lost if the host is lost.
- Lesson 6.3.5 introduced no new dependencies or paid infrastructure.
