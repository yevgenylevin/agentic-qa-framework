"""Exclusive local publication of controller-owned safe reports."""

import hashlib
import json
import os
import stat
import time
from contextlib import ExitStack
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from exercises.diagnostics.context import validate_identity
from exercises.diagnostics.failure_evidence import FailureEvidence
from exercises.diagnostics.reporting import SafeRunReport


REPORT_ROOT = ".qa-reports"
PUBLICATION_RECORD = "publication.json"
REPORT_RECORD = "report.json"
FAILURE_EVIDENCE_RECORD = "failure-evidence.json"
_ROOT_LOCK = "coordination.lock"
_ROOT_RECORD = b'{"storage_version":1}\n'
_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
_BINARY = getattr(os, "O_BINARY", 0)


class ReportStorageError(RuntimeError):
    """A safe storage failure with no filesystem or report details."""


class ReportRunCollision(ReportStorageError):
    """The run directory already exists and must never be adopted."""


class _StorageBusy(OSError):
    pass


class _Directory:
    def __init__(self, path, stack, *, parent=None, windows=None, private=False, delete=False):
        self.path = path
        self.parent = parent
        self.windows = windows
        self.private = private
        self.delete = delete
        if windows is not None:
            self.handle = windows.open(path, private=private, delete=delete)
            stack.callback(windows.close, self.handle)
            self.fd = None
        else:
            name, options = parent.address(path.name) if parent else (path, {})
            self.fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | _NOFOLLOW, **options)
            stack.callback(os.close, self.fd)
        self.verify()

    def verify(self):
        if self.parent is not None:
            self.parent.verify()
        if self.windows is not None:
            self.windows.verify(self.handle, self.path, private=self.private, delete=self.delete)
        else:
            pinned = os.fstat(self.fd)
            if self.parent is not None and not os.path.samestat(pinned, self.parent.stat(self.path.name)):
                raise OSError("Report directory identity changed")
            if self.private and (pinned.st_uid != os.geteuid() or pinned.st_mode & 0o077):
                raise OSError("Report directory permissions are not private")

    def address(self, name):
        return (name, {"dir_fd": self.fd}) if self.fd is not None else (self.path / name, {})

    def stat(self, name):
        path, options = self.address(name)
        return os.stat(path, follow_symlinks=False, **options)

    def mkdir(self, name):
        self.verify()
        path, options = self.address(name)
        if self.windows is not None:
            self.windows.mkdir(path)
        else:
            os.mkdir(path, 0o700, **options)

    def open(self, name, flags):
        path, options = self.address(name)
        return os.open(path, flags | _NOFOLLOW | _BINARY, 0o600, **options)

    def link(self, source, destination):
        if self.fd is None:
            os.link(self.path / source, self.path / destination)
        else:
            os.link(source, destination, src_dir_fd=self.fd, dst_dir_fd=self.fd, follow_symlinks=False)

    def unlink(self, name):
        path, options = self.address(name)
        os.unlink(path, **options)

    def names(self):
        self.verify()
        return os.listdir(self.fd if self.fd is not None else self.path)

    def remove(self):
        self.verify()
        if self.windows is not None:
            self.windows.remove(self.handle)
        else:
            os.rmdir(self.path.name, dir_fd=self.parent.fd)


def _open_checkout(path: Path, stack: ExitStack) -> _Directory:
    if not path.is_absolute() or ".." in path.parts:
        raise OSError("Invalid reporting checkout path")
    windows = None
    if os.name == "nt":
        from exercises.diagnostics._report_storage_windows import WindowsDirectories

        if any(part.endswith((".", " ")) or ":" in part for part in path.parts[1:]):
            raise OSError("Ambiguous Windows reporting path")
        windows = WindowsDirectories(path.anchor)
    elif (
        os.name != "posix" or path.anchor != "/" or not _NOFOLLOW
        or not hasattr(os, "O_DIRECTORY")
        or not {os.open, os.stat, os.mkdir, os.link, os.unlink} <= os.supports_dir_fd
        or not {os.stat, os.link} <= os.supports_follow_symlinks
    ):
        raise OSError("Secure report storage is unavailable")

    directory = _Directory(Path(path.anchor), stack, windows=windows)
    for part in path.parts[1:]:
        directory = _Directory(directory.path / part, stack, parent=directory, windows=windows)
    return directory


def _regular_file(info):
    return stat.S_ISREG(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400


def _open_verified_file(directory: _Directory, name: str, flags: int) -> int:
    directory.verify()
    info = directory.stat(name)
    if not _regular_file(info):
        raise OSError("Unsafe report ownership record")
    fd = directory.open(name, flags | getattr(os, "O_NONBLOCK", 0))
    try:
        opened = os.fstat(fd)
        if not _regular_file(opened) or not os.path.samestat(info, opened):
            raise OSError("Report ownership record identity changed")
    except BaseException:
        os.close(fd)
        raise
    return fd


def _read_record(directory: _Directory, name: str, expected: bytes) -> None:
    with os.fdopen(_open_verified_file(directory, name, os.O_RDONLY), "rb") as stream:
        if stream.read(len(expected) + 1) != expected:
            raise OSError("Invalid report ownership record")


def _publish_bytes(directory: _Directory, name: str, payload: bytes) -> None:
    directory.verify()
    temporary = f".{name}.tmp"
    fd = directory.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    created = None
    try:
        with os.fdopen(fd, "wb") as stream:
            created = os.fstat(stream.fileno())
            stream.write(payload)
        directory.verify()
        current = directory.stat(temporary)
        if not _regular_file(current) or not os.path.samestat(created, current):
            raise OSError("Staged report identity changed")
        directory.link(temporary, name)
        directory.verify()
        published = directory.stat(name)
        if not _regular_file(published) or not os.path.samestat(created, published):
            raise OSError("Published report identity changed")
    finally:
        try:
            directory.verify()
            if created is not None and os.path.samestat(created, directory.stat(temporary)):
                directory.unlink(temporary)
        except OSError:
            # A failed unlink may leave safe staged bytes. The final link is authoritative.
            pass


def _json_bytes(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def _owner_record(run_id: UUID) -> bytes:
    return _json_bytes({"storage_version": 1, "run_id": run_id.hex})


def _publication_time() -> datetime:
    return datetime.now(UTC)


def _publication_record(run_id: UUID, payload: bytes, evidence: bytes | None) -> bytes:
    report_digest = hashlib.sha256(payload).hexdigest()
    marker = {
        "run_id": run_id.hex,
        "published_at": _publication_time().isoformat(timespec="seconds").replace("+00:00", "Z"),
    }
    if evidence is None:
        marker.update(storage_version=1, report_sha256=report_digest)
    else:
        marker.update(storage_version=2, artifacts={
            REPORT_RECORD: report_digest,
            FAILURE_EVIDENCE_RECORD: hashlib.sha256(evidence).hexdigest(),
        })
    return _json_bytes(marker)


def _verify_root_lock(root: _Directory, fd: int) -> None:
    root.verify()
    info = os.fstat(fd)
    current = root.stat(_ROOT_LOCK)
    if (not _regular_file(current) or not os.path.samestat(info, current)
            or info.st_nlink != 1 or info.st_size != 0):
        raise OSError("Report coordination file changed")


def _lock_root(root: _Directory, stack: ExitStack, *, exclusive: bool, create: bool = False) -> int:
    if create:
        root.verify()
        try:
            fd = root.open(_ROOT_LOCK, os.O_RDWR | os.O_CREAT | os.O_EXCL)
        except FileExistsError:
            pass
        else:
            os.close(fd)
    fd = _open_verified_file(root, _ROOT_LOCK, os.O_RDWR)
    stack.callback(os.close, fd)
    _verify_root_lock(root, fd)
    if root.windows is not None:
        from exercises.diagnostics._report_storage_windows import lock_report_root

        if not lock_report_root(fd, exclusive):
            raise _StorageBusy("Report storage is in use")
    else:
        import fcntl

        try:
            fcntl.flock(fd, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        except BlockingIOError:
            raise _StorageBusy("Report storage is in use") from None
    _verify_root_lock(root, fd)
    return fd


def _open_root(checkout: _Directory, stack: ExitStack) -> _Directory:
    try:
        checkout.mkdir(REPORT_ROOT)
    except FileExistsError:
        created = False
    else:
        created = True
    root = _Directory(checkout.path / REPORT_ROOT, stack, parent=checkout, windows=checkout.windows, private=True)
    if created:
        _publish_bytes(root, "root.json", _ROOT_RECORD)
    # A cooperating controller may be between mkdir and publishing the root record.
    deadline = time.monotonic() + 0.5
    while True:
        try:
            _read_record(root, "root.json", _ROOT_RECORD)
            return root
        except FileNotFoundError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.025)


class RunReportStorage:
    def __init__(self, run_id: UUID, directory: _Directory, record: bytes, stack: ExitStack, lock_fd: int):
        self._run_id = run_id
        self._directory = directory
        self._record = record
        self._stack = stack
        self._lock_fd = lock_fd
        self._available = True

    @classmethod
    def allocate(cls, checkout_path: Path, run_id: UUID) -> "RunReportStorage":
        try:
            validate_identity(run_id)
            with ExitStack() as stack:
                root = _open_root(_open_checkout(checkout_path, stack), stack)
                lock_fd = _lock_root(root, stack, exclusive=False, create=True)
                try:
                    root.mkdir(run_id.hex)
                except FileExistsError:
                    raise ReportRunCollision("QA report run identity already exists.") from None
                directory = _Directory(root.path / run_id.hex, stack, parent=root, windows=root.windows, private=True)
                record = _owner_record(run_id)
                _publish_bytes(directory, "owner.json", record)
                return cls(run_id, directory, record, stack.pop_all(), lock_fd)
        except (OSError, TypeError, ValueError):
            pass
        raise ReportStorageError("Could not allocate owned report storage")

    def publish(self, report: SafeRunReport, *, failure_evidence: bool = False) -> None:
        if (not self._available or type(report) is not SafeRunReport or report.run_id != self._run_id
                or type(failure_evidence) is not bool):
            raise ReportStorageError("Invalid report publication request")
        self._available = False
        try:
            _read_record(self._directory.parent, "root.json", _ROOT_RECORD)
            _verify_root_lock(self._directory.parent, self._lock_fd)
            _read_record(self._directory, "owner.json", self._record)
            evidence = None
            if failure_evidence:
                if set(self._directory.names()) != {"owner.json"}:
                    raise OSError("Unexpected content in the owned report directory")
                evidence = _json_bytes(FailureEvidence(report).to_dict())
            payload = _json_bytes(report.to_dict())
            _publish_bytes(self._directory, REPORT_RECORD, payload)
            if evidence is not None:
                _publish_bytes(self._directory, FAILURE_EVIDENCE_RECORD, evidence)
                if set(self._directory.names()) != {"owner.json", REPORT_RECORD, FAILURE_EVIDENCE_RECORD}:
                    raise OSError("Unexpected content in the owned report directory")
            _publish_bytes(self._directory, PUBLICATION_RECORD, _publication_record(self._run_id, payload, evidence))
            return
        except (OSError, TypeError, ValueError):
            pass
        raise ReportStorageError("Could not publish safe report")

    def close(self) -> None:
        self._available = False
        self._stack.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
