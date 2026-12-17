# Docker Infrastructure Inventory

Date: 2026-12-17.
Lesson: 7.1.1.
Baseline: aeb27b92.

## Verified execution environment

- Windows 11 AMD64 host.
- Python 3.12.1.
- Docker Desktop 4.51.0.
- Docker Engine and CLI 28.5.2.
- Docker Compose 2.40.3.
- Active Docker context: desktop-linux.
- Docker server platform: Linux AMD64.
- Python dependency integrity passed.
- Existing 46 pinned Python dependencies.

## Existing infrastructure

| Component | Responsibility |
| --- | --- |
| tools/gad/compose.yaml | GAD image pin, platform, development port and health check |
| exercises/gad/environment.py | Disposable container ownership, provisioning, readiness and cleanup |
| exercises/gad/recovery.py | Interrupted disposable execution recovery |
| exercises/gad/dataset.py | Dataset verification and restoration |
| integration_tests/gad/conftest.py | Fixture lifecycle and sequential execution |
| requirements.txt | Pinned Python dependencies |
| pytest.ini | Default regression discovery |
| docs/environment-provisioning.md | Native environment provisioning |
| docs/execution-readiness.md | Execution and reporting contracts |

## GAD execution boundaries

The development environment uses Docker Compose and
publishes its HTTP port on 127.0.0.1:3000.

Disposable GAD execution reads the image and platform
from Compose but provisions its container directly
through the Docker CLI.

The disposable lifecycle preserves local Docker endpoint
verification, image identity, run ownership, dynamic
loopback port publication, HTTP readiness, recovery
evidence and owned resource cleanup.

The existing recovery mechanism remains mandatory.
GAD execution remains sequential.

## Local inventory evidence

- Compose service: gad.
- Pinned GAD image is locally available.
- Image platform: linux/amd64.
- Compose image reference and inspected image ID verified.
- No containers bearing the disposable GAD run label found.
- Existing development container is stopped with exit code 1.
- The development container remains untouched.
- Its historical exit cause was not investigated.
- No image pulls or container mutations performed.

## DevOps reference

Read-only reference: ../hello-world-gitops.
Revision: 3df260a.
Working tree: clean.

Reuse the existing Dockerfile dependency-layer ordering
where applicable.

Its Alpine base image is not automatically suitable
for Playwright browser execution.

No changes to the DevOps repository are permitted.

## Outstanding infrastructure

- Dedicated QA runner image.
- Docker build-context exclusion policy.
- Containerized default regression qualification.
- Container networking and GAD topology qualification.
- Image security scanning.
- CI/CD integration.

These are planned capabilities, not confirmed defects.

No runner architecture has been selected yet.
No runtime code, dependencies or container resources
were changed during this inventory.
