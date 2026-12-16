# Secure Run-Owned Report Storage

Lesson 6.8.4 adds optional local persistence for the controller's validated
`SafeRunReport`. Use both flags to request publication. `--qa-report` alone
keeps the report in memory, and `--qa-diagnostics` separately enables the
existing structured logger.

```powershell
python -m pytest --qa-report --qa-persist-report -q tests/test_safe_reporting.py
python -m pytest --qa-report --qa-persist-report -n 2 --dist load -q tests/test_safe_reporting.py
```

## Layout and ownership

The reporting root is `.qa-reports` under pytest's `rootpath`, normally the
repository root. The CLI takes no destination or filename. This repository
ignores `.qa-reports/` at any depth. A different repository selected by an
explicit pytest root needs its own ignore rule.

```text
.qa-reports/
  root.json
  coordination.lock
  <canonical diagnostic UUIDv4 hex>/
    owner.json
    report.json
    failure-evidence.json  (explicit opt-in)
    publication.json
```

`root.json` has only `storage_version: 1`. `owner.json` has the same version
and the generated `run_id`. The records contain no path, user, process name,
environment, timestamps, or test-derived data. Each run directory is created
exclusively. A collision or an existing unowned root fails closed. Concurrent
controllers may share the initialized root, and each gets a separate run
directory. During first initialization a controller waits up to half a second
for another controller's root record. A failed initialization can leave a
root that further invocations refuse to adopt.

The controller allocates at session start, before collection. It holds the
directory handles until unconfiguration and publishes after the existing safe
report finalizes. Workers allocate and publish no files. Successful publication
means all requested JSON files and the final `publication.json` record were
created and verified in the owned directory. The terminal prints a closed
storage status, and `get_report_publication(config)` exposes it separately from
`get_safe_run_report(config)`. Allocation and publication failures leave the
native exit status and in-memory report semantics intact. A stored report can
describe a failed or incomplete pytest session.

## Atomic publication

The writer serializes the exact `SafeRunReport` projection and, when requested,
its [structured failure evidence](failure-evidence.md), with sorted keys, fixed
separators, UTF-8 encoding and a trailing newline. It creates an
exclusive sibling temporary file, writes and closes it, rechecks directory
ownership and the staged file identity, and then creates the final hard link
without replacing an existing name. It verifies the directory and final link
again before reporting publication. If that verification fails, the writer
preserves any final link for inspection and reports failure. The local filesystem must support hard
links. An ordinary failed write or link leaves no partial final report.
Cleanup attempts to remove the writer's temporary name after checking identity.
An interrupted process or a failed unlink may leave safe staged bytes.
Durability after abrupt process or host loss remains unverified.

An allocated run can have `owner.json` alone or payload files without a finalization
record. Either state is an incomplete publication. A directory abandoned before
its ownership record was published has insufficient ownership evidence.

## Filesystem security and trust boundary

- On POSIX, storage walks the checkout path with `O_NOFOLLOW` and directory
  descriptors. Creation, inspection, hard links and unlink operations inside
  managed directories are descriptor-relative. It rechecks the path identities
  against the held descriptors and requires the root and run directories to
  belong to the effective user with group and other access cleared. The writer
  requests mode `0700` on directories and `0600` on files. Missing descriptor
  capabilities or unsafe permissions prevent publication. The access guarantee
  requires a filesystem that enforces those modes. Use the native Linux filesystem
  on WSL2. [Python filesystem API](https://docs.python.org/3.12/library/os.html)
- On Windows, storage requires a fixed local drive and walks the checkout from
  its drive anchor. Each directory is opened with `FILE_FLAG_OPEN_REPARSE_POINT`
  and a handle with directory-list access that denies delete sharing.
  Handle queries reject reparse points, including junctions, and compare the
  current path's volume and file ID with the held handle. The storage root and run
  directory have a protected DACL for the owner, SYSTEM, and Administrators.
  The code verifies that DACL, and newly created files inherit it. Python
  3.12.1 does not apply the newer Windows `mkdir(0o700)` behavior, so this path
  uses Win32 directory creation with an explicit security descriptor. Missing
  handle access, unsafe ACLs, and unsupported volumes fail closed. [CreateFileW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) · [Windows file security](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights)
- The storage contract assumes a trusted checkout, account, filesystem driver,
  and administrative environment. The markers provide ownership evidence for
  cooperating controllers. Someone who controls the account or filesystem can
  forge them. Directory handles constrain redirection, but intermediate checks
  cannot guarantee protection against a privileged or same-owner process
  changing mounts, permissions, file contents or names during publication.
  POSIX descriptors keep operations tied to the opened directory if it moves.
  In-place changes from a process already holding sufficient rights and Windows
  drive remapping are outside the supported threat model. An unexpected
  substitution that the writer observes stops publication. Hard-link creation
  is the kernel-enforced final-name collision check.

`ArtifactManager` and `write_json_atomic` remain appropriate for their existing
callers, including the CSV runner and GAD recovery records. Their path checks
and replacement semantics do not provide this writer's pinned, no-overwrite
publication contract. The new writer reuses the diagnostic UUID validator and
the safe report serializer and follows the existing ownership-record pattern.

## Explicit retention and cleanup

Run from the checkout whose `.qa-reports` directory you intend to inspect.
Inspection is the default and `--apply` explicitly enables deletion.

```powershell
python -m exercises.diagnostics.report_retention --dry-run
python -m exercises.diagnostics.report_retention --apply
```

The command prints one JSON object with `status`, `eligible`, `preserved`,
`removed`, and `failed`. Dry-run counts eligible candidates without deleting or
writing files. The filesystem may update access times on reads. Apply counts
successful removals separately. Both modes give a `busy` status when another
process holds the lock and `unavailable` when ownership or coordination cannot
be verified. `absent` means there is no reporting root. The command returns 1
for a busy or unavailable root or a removal failure, 2 for invalid arguments,
and 0 otherwise. Summaries contain counts and fixed statuses only.

The controller publishes `publication.json` after the requested outputs. The
manifest binds the version and run UUID to SHA-256 digests for those bytes and
`published_at`, expressed in UTC as `YYYY-MM-DDThh:mm:ssZ`. Report-only runs use
publication version 1, and runs with failure evidence use version 2. The version 1
ownership and report formats are unchanged. Legacy directories without a
publication record are preserved. A root without a coordination file is left
untouched. A later publication can initialize coordination without migrating
older runs.

Eligibility starts at publication time plus seven 24-hour UTC days, inclusive.
The publisher records whole seconds by dropping the fractional component. The
cleanup clock retains subsecond precision. Cleanup preserves future timestamps
and malformed or unsupported records. Eligibility depends on a reasonably
correct system UTC clock. A forward clock jump can advance expiration, and a
backward jump can delay it. Filesystem modification times provide no age
authorization. A finalized report for a failed or incomplete test execution
is subject to the same retention period as a finalized passing report.

### Cross-process coordination and eligibility

The controller holds a nonblocking shared lock on the root-level
`coordination.lock` from before run allocation until its storage handles close.
Cleanup holds the same lock exclusively, including during dry-run. Any active
controller therefore defers cleanup for the whole root. A publisher arriving
during cleanup reports an allocation failure and pytest continues with the
in-memory report. This uses `flock` on POSIX and a one-byte `LockFileEx` lease on
Windows. The OS releases the lease when the owning handle closes or its process
terminates. The controller and cleaners must use the same local filesystem and
lock file. The record remains after process exit. No PID or file age inference
determines activity. [Python fcntl documentation](https://docs.python.org/3.12/library/fcntl.html) · [Windows LockFileEx](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-lockfileex)

Under the exclusive lock, cleanup verifies the root, pins each candidate with
a canonical UUIDv4 name and checks the exact files for the publication version.
Both versions require `owner.json`, `report.json`, and `publication.json`.
Version 2 additionally requires `failure-evidence.json`. Cleanup validates the
ownership record, age and every declared digest.
Only regular files with one link qualify. Unexpected files, directories, links,
reparse points, and changed identities preserve the candidate. Cleanup
rechecks the coordination file, candidate and expected file identities before
each removal. POSIX operations are descriptor-relative. Windows opens the
candidate with delete access and marks the verified directory handle for removal
after its contents are gone. The reporting root and unrelated storage are outside
the deletion operation. [Windows handle-based file information](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-setfileinformationbyhandle)

Removal invalidates finalization first by deleting `publication.json`, then
removes the optional evidence, the report, the owner record, and the empty run directory. A later
failure can leave a partial directory. Apply reports that failure and future
cleanup preserves the incomplete candidate. The operation is deliberately
non-recursive and has no rollback. Pinning and rechecks narrow substitution
windows. The trust boundary still excludes malicious same-account and
administrative changes, unsupported locking filesystems, and altered host clocks.

## Deferred work

The storage contains safe status and phase summaries only. Raw pytest reports,
captured streams, exception text, node IDs, arbitrary logs, traffic, authentication
state and browser recordings remain outside the persistence contract. Lesson
6.7's JUnit, log-file, and recording restrictions still apply. Future attachment
work needs a separately approved eligibility check and storage contract for
each artifact type. Scheduled cleanup, recovery of incomplete directories and
external publication remain deferred.

Native pytest `--debug` tracing is rejected during startup before a destination
can be opened. This control is separate from the controller's report storage.
[Diagnostic startup and capture controls](diagnostic-architecture.md#lesson-68-implementation-status)

For the final verification commands, use the isolated subprocess checks in the
[Lesson 6.8 integration audit](reporting-integration-audit.md).
