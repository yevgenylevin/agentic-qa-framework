# Docker Storage, Configuration and Security

## Bind Mounts, Volumes and Ephemeral Storage

Verified: 2026-12-18.

Environment:

- Windows 11 with Docker Desktop.
- Existing Linux AMD64 QA runner image.
- Network-disabled disposable containers.
- Synthetic, non-sensitive test data.

### Storage lifecycle verification

| Storage | Survives restart | Survives container removal |
| --- | --- | --- |
| Writable container layer | Yes | No |
| Bind mount | Yes | Yes |
| Named volume | Yes | Yes |
| tmpfs | No | No |

All four storage mechanisms accepted writes and returned
the original synthetic data.

Bind-mounted data was independently readable from the
Windows host.

The named volume and bind mount preserved their data
after container removal and recreation.

### Read-only mount verification

Read-only bind and volume mounts preserved read access.

Four unauthorized write attempts were rejected with
EROFS:

- Bind-mounted existing file overwrite.
- Bind-mounted new file creation.
- Volume-mounted existing file overwrite.
- Volume-mounted new file creation.

Original synthetic data remained unchanged.

All four Python verification processes exited with code 0.

### QA storage strategy

- Use disposable storage for temporary test data.
- Use narrowly scoped bind mounts for host-accessible outputs.
- Use read-only mounts for externally supplied inputs.
- Use named volumes only where persistence is justified.
- Avoid mounting the complete host workspace unnecessarily.
- Do not treat tmpfs as a complete credential protection
  mechanism.
- Preserve existing reporting ownership and retention rules.

All experimental resources were removed.
The existing GAD development container remained unchanged.

Report persistence and credential handling qualification
remain pending in subsequent sublessons.

References:

- https://docs.docker.com/engine/storage/
- https://docs.docker.com/engine/storage/bind-mounts/
- https://docs.docker.com/engine/storage/volumes/
- https://docs.docker.com/engine/storage/tmpfs/

## Configuration Injection and Secret Handling

Verified: 2026-12-18.

Two network-disabled disposable containers compared
Docker environment injection with a read-only mounted
dotenv file.

### Credential delivery

- Docker env-file injection exposed the synthetic
  credential through container environment metadata.
- The mounted dotenv credential was absent from
  container environment metadata.
- Both delivery mechanisms worked with the existing
  unified configuration and credential loaders.
- Metadata inspection did not print credential values.

### Configuration precedence

Verified browser timeout values:

- Base YAML: 30000 milliseconds.
- Mounted dotenv: 17000 milliseconds.
- Process environment: 23000 milliseconds.
- Explicit runtime override: 31000 milliseconds.

The existing credential loader preserved separation
between general configuration and credential values.

SecretValue string and representation redaction passed.

Additional credential checks:

- Process credential overrides dotenv credential.
- Blank process credential is rejected.
- Missing credential is rejected.

All three checks passed.

### Runner image verification

- Local .env file absent.
- Default API token environment variable absent.
- Tracked .env.example contains an empty token value.
- Synthetic sentinel absent from inspected image metadata.
- Synthetic sentinel absent from inspected build history.

These targeted checks do not constitute an exhaustive
image-layer security scan.

All four Python verification processes exited with code 0.
No synthetic credential appeared in captured loader output.

### Credential handling strategy

- Preserve the existing credential loader and precedence.
- Keep real credentials outside the build context.
- Do not embed credentials through Dockerfile ARG or ENV.
- Use dedicated build secret mounts if build-time
  authentication becomes necessary.
- Prefer narrowly scoped read-only credential mounts
  where compatible with the execution environment.
- Treat Docker environment metadata as potentially sensitive.
- Do not treat read-only mounts as protection against
  privileged processes or Docker administrators.
- Preserve existing diagnostic redaction and safe
  publication contracts.

No new secret-management dependency is required.

All experimental containers and temporary files were
removed. The existing GAD development container was
preserved.

References:

- https://docs.docker.com/build/building/secrets/
- https://docs.docker.com/compose/how-tos/use-secrets/
- https://docs.docker.com/reference/cli/docker/container/run/

## Non-Root Execution and Privilege Boundaries

Verified: 2026-12-18.

### User identity and filesystem permissions

The existing runner defaults to root (UID 0, GID 0).
The pre-existing Playwright user has UID 1001 and
GID 1001.

Verified filesystem behavior:

| Directory | Root | pwuser |
| --- | --- | --- |
| /workspace | Writable | Permission denied |
| /tmp | Writable | Writable |

The Docker socket was absent in both execution modes.
Both identity probes exited with code 0.

### Restricted non-root browser execution

The existing runner successfully executed using:

- pwuser.
- Network isolation.
- All Linux capabilities dropped.
- No new privileges.
- Default seccomp filtering.
- Dedicated shared memory allocation.

Effective and bounding capability masks were zero.
NoNewPrivs was 1 and Seccomp was 2.

Chromium, Firefox and WebKit successfully launched and
verified synthetic page content.

### Chromium sandbox limitation

Explicit Chromium sandbox-enabled launch failed with
"No usable sandbox", exit code 1 and SIGTRAP.

Independent user namespace creation failed with
Operation not permitted.

The exact responsible enforcement layer was not isolated.

Sandbox-enabled Chromium remains unqualified.
Do not weaken Docker security boundaries to bypass
this limitation.

### Representative non-root framework regression

Existing Playwright isolation tests executed using all
three browsers with restricted non-root permissions.

Writable temporary directories were explicitly selected
for Pytest and Playwright output.

- Result: 18 passed.
- Duration: 15.87 seconds.
- Exit code: 0.

### Execution decision

Retain the existing runner image without modifications.

Restricted non-root execution is verified for the tested
synthetic browser workloads only.

Full non-root regression, sandbox-enabled Chromium and
persistent reporting compatibility remain unqualified.

Do not use the current runner for untrusted web content.

References:

- https://playwright.dev/python/docs/docker
- https://docs.docker.com/reference/cli/docker/container/run/

## Safe Report Persistence and Retention

Verified: 2026-12-18.

The existing Chapter 6 reporting implementation was
qualified using restricted non-root Docker execution
and disposable storage.

### Docker-managed volume

A dedicated checkout directory was initialized with
UID 1001, GID 1001 and mode 0700.

The existing Pytest rootdir mechanism selected the
isolated reporting destination.

Verified publications:

- Sequential execution: 1 passed, manifest version 2.
- Parallel xdist load execution: 2 passed,
  manifest version 1.

Both publications succeeded.

Independent read-only verification confirmed:

- Persistent and distinct run identities.
- Valid storage ownership records.
- Reporting directories with mode 0700.
- Reporting files with mode 0600.
- Files owned by UID 1001.
- Single-link final files.
- Matching SHA-256 artifact digests.
- Complete and coverage-verified reports.

### Retention verification

The existing retention CLI preserved both fresh reports.

An explicit simulated UTC clock verified:

- Preservation before the seven-day boundary.
- Identification of eligible expired reports.
- Dry-run without deletion.
- Removal of both eligible finalized reports.
- Preservation of an incomplete publication.
- Preservation of the storage root and coordination lock.

No system clock changes were required.

### Windows-backed bind mount

The tested Docker Desktop filesystem preserved
requested POSIX ownership and permission modes.

Hard-link creation succeeded.

One sequential test passed and report publication
succeeded.

Independent Windows inspection confirmed matching
run identity, SHA-256 digest, completeness, verified
coverage and passing outcome.

A different Linux identity (UID 1002) was denied
access to the report directory.

Windows-side ACL security and cross-platform retention
remain separately unqualified.

### Publication failure isolation

The existing Windows-backed report destination was
remounted read-only.

Observed behavior:

- Test result: 1 passed.
- Pytest exit code: 0.
- Report storage status: allocation_failed.
- Original report digest unchanged.
- Original report inventory unchanged.

Test execution and publication outcomes remained
independent.

### Storage decision

Docker-managed Linux volumes are suitable for the
tested secure publication and retention workflows.

Windows-backed bind mounts support the tested safe
report publication and host inspection workflow.

Do not generalize these results to untested filesystem
drivers or assume Windows ACL qualification.

Preserve existing report ownership, publication,
redaction and retention contracts.

All experimental resources were removed.
The existing GAD development container was preserved.

No framework implementation changes were required.

## Security Verification and Acceptance

Verified: 2026-12-18.

### Image and build-context verification

A dedicated security runner image was built from
committed revision 2fa5b13 using the existing pinned
Dockerfile and dependency layers.

Six synthetic sensitive files were introduced into
the isolated build context.

- Exclusion probes: 6/6 passed.
- Framework files inspected: 392.
- Synthetic sentinel absent from framework files.
- Synthetic sentinel absent from inspected image metadata
  and build history.
- Configuration template preserved.
- Image revision label verified.
- Build exit code: 0.

This was a targeted inspection, not an exhaustive
forensic scan of every inherited image layer.

### Container security regression

Restricted non-root security and reporting regression:

- 238 passed, 1 skipped in 54.72 seconds.
- Skip: Windows junction test.

Authenticated browser capture restrictions:

- 3 passed, 1 skipped in 10.63 seconds.
- Chromium, Firefox and WebKit verified.
- Windows junction skip independently confirmed.

Both regression commands exited with code 0.
No unexpected security failures occurred.

### Native pre-merge regression

- Dependency integrity passed.
- Python compilation passed.
- Git whitespace validation passed.
- Default parallel regression:
  2580 passed, 5 skipped in 195.30 seconds.
- Sequential GAD browser matrix:
  53 passed in 194.70 seconds.
- Total: 2633 passed, 5 expected skips.
- Total duration: 390.00 seconds.
- Both regression exit codes: 0.

### Acceptance boundaries

The tested container workflows preserve the existing
Chapter 6 security and reporting contracts.

Restricted non-root execution is qualified only for
the verified representative workloads.

Full container regression qualification remains in
Lesson 7.5.

Chromium sandbox-enabled execution, full non-root
regression and containerized GAD remain unqualified.

Windows-side ACL security and cross-platform retention
remain separately unqualified.

Image vulnerability scanning remains in Lesson 7.6.

The existing runner must not be used for untrusted web
content.

Experimental images, build contexts and other resources
were removed. The existing runner and GAD development
container were preserved.

No framework implementation or dependency modifications
were required.
