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
