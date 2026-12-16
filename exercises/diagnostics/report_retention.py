"""Explicit retention for finalized safe pytest reports."""

import argparse
import hashlib
import json
import os
import re
from contextlib import ExitStack
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from exercises.diagnostics.context import restore_identity
from exercises.diagnostics.report_storage import (
    FAILURE_EVIDENCE_RECORD,
    PUBLICATION_RECORD,
    REPORT_RECORD,
    REPORT_ROOT,
    _ROOT_LOCK,
    _ROOT_RECORD,
    _Directory,
    _StorageBusy,
    _json_bytes,
    _lock_root,
    _open_checkout,
    _open_verified_file,
    _owner_record,
    _read_record,
    _regular_file,
    _verify_root_lock,
)


RETENTION = timedelta(days=7)
_FIRST_PUBLICATION = datetime(1970, 1, 1, tzinfo=UTC)
_V1_FILES = {PUBLICATION_RECORD, REPORT_RECORD, "owner.json"}
_V2_FILES = _V1_FILES | {FAILURE_EVIDENCE_RECORD}
_FIELDS = {"storage_version", "run_id", "published_at"}


@dataclass(frozen=True, slots=True)
class CleanupSummary:
    status: str = "ok"
    eligible: int = 0
    preserved: int = 0
    removed: int = 0
    failed: int = 0


def _file_identity(directory: _Directory, name: str) -> tuple[int, ...]:
    info = directory.stat(name)
    if not _regular_file(info) or info.st_nlink != 1 or (directory.fd is not None and (
        info.st_uid != os.geteuid() or info.st_mode & 0o077
    )):
        raise OSError("Unexpected report file type or ownership")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _verify_files(directory: _Directory, expected: dict[str, tuple[int, ...]]) -> None:
    if set(directory.names()) != expected.keys():
        raise OSError("Unexpected report directory contents")
    if any(_file_identity(directory, name) != identity for name, identity in expected.items()):
        raise OSError("Report file identity changed")


def _artifact_digests(marker: dict) -> dict | None:
    version = marker.get("storage_version")
    if type(version) is not int:
        return None
    if version == 1 and marker.keys() == _FIELDS | {"report_sha256"}:
        return {REPORT_RECORD: marker["report_sha256"]}
    if version == 2 and marker.keys() == _FIELDS | {"artifacts"}:
        artifacts = marker["artifacts"]
        if type(artifacts) is dict and artifacts.keys() == {REPORT_RECORD, FAILURE_EVIDENCE_RECORD}:
            return artifacts
    return None


def _eligible(directory: _Directory, run_id, now: datetime) -> dict[str, tuple[int, ...]] | None:
    names = set(directory.names())
    if names not in (_V1_FILES, _V2_FILES):
        return None
    expected = {name: _file_identity(directory, name) for name in sorted(names)}
    _read_record(directory, "owner.json", _owner_record(run_id))
    with os.fdopen(_open_verified_file(directory, PUBLICATION_RECORD, os.O_RDONLY), "rb") as stream:
        record = stream.read(513)
    if len(record) > 512:
        return None
    marker = json.loads(record)
    if type(marker) is not dict or marker.get("run_id") != run_id.hex or _json_bytes(marker) != record:
        return None
    digests = _artifact_digests(marker)
    if digests is None or names != digests.keys() | {PUBLICATION_RECORD, "owner.json"}:
        return None
    timestamp = marker["published_at"]
    if type(timestamp) is not str or not re.fullmatch(r"[0-9]{4}(-[0-9]{2}){2}T[0-9]{2}(:[0-9]{2}){2}Z", timestamp):
        return None
    published = datetime.fromisoformat(timestamp)
    if published < _FIRST_PUBLICATION or published > now or now - published < RETENTION:
        return None
    for name, digest in digests.items():
        if type(digest) is not str or not re.fullmatch(r"[0-9a-f]{64}", digest):
            return None
        with os.fdopen(_open_verified_file(directory, name, os.O_RDONLY), "rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                return None
    _verify_files(directory, expected)
    return expected


def _remove_run(directory: _Directory, expected: dict[str, tuple[int, ...]], lock_fd: int) -> None:
    # Remove the finalization record first so an interrupted removal cannot qualify again.
    for name in (PUBLICATION_RECORD, FAILURE_EVIDENCE_RECORD, REPORT_RECORD, "owner.json"):
        if name not in expected:
            continue
        _verify_root_lock(directory.parent, lock_fd)
        _verify_files(directory, expected)
        directory.unlink(name)
        del expected[name]
    _verify_root_lock(directory.parent, lock_fd)
    _verify_files(directory, expected)
    directory.remove()


def _inspect_candidate(root: _Directory, name: str, now: datetime, apply: bool, lock_fd: int) -> str:
    with ExitStack() as candidate_stack:
        try:
            run_id = restore_identity(name)
            candidate = _Directory(root.path / name, candidate_stack, parent=root, windows=root.windows,
                                   private=True, delete=apply)
            expected = _eligible(candidate, run_id, now)
            if expected is None:
                return "preserved"
            if not apply:
                return "eligible"
            _verify_root_lock(root, lock_fd)
            _read_record(root, "root.json", _ROOT_RECORD)
            _verify_files(candidate, expected)
        except (OSError, TypeError, ValueError):
            return "preserved"

        try:
            _remove_run(candidate, expected, lock_fd)
        except OSError:
            return "failed"
    # Windows completes the handle-based removal when the directory handle closes.
    try:
        _verify_root_lock(root, lock_fd)
    except OSError:
        return "failed"
    try:
        root.stat(name)
    except FileNotFoundError:
        return "removed"
    except OSError:
        pass
    return "failed"


def cleanup_reports(checkout: Path, *, apply: bool = False, now: datetime | None = None) -> CleanupSummary:
    """Inspect or remove expired reports under the existing framework root."""
    if now is None:
        now = datetime.now(UTC)
    if type(now) is not datetime or now.tzinfo is not UTC or type(apply) is not bool:
        raise ValueError("Expected a UTC clock and a Boolean apply flag")
    try:
        with ExitStack() as stack:
            anchor = _open_checkout(checkout, stack)
            try:
                root = _Directory(anchor.path / REPORT_ROOT, stack, parent=anchor,
                                  windows=anchor.windows, private=True)
            except FileNotFoundError:
                return CleanupSummary("absent")
            if root.fd is not None and (os.listdir not in os.supports_fd or os.rmdir not in os.supports_dir_fd):
                return CleanupSummary("unavailable")
            _read_record(root, "root.json", _ROOT_RECORD)
            lock_fd = _lock_root(root, stack, exclusive=True)
            _read_record(root, "root.json", _ROOT_RECORD)
            counts = dict(eligible=0, preserved=0, removed=0, failed=0)
            for name in sorted(set(root.names()) - {"root.json", _ROOT_LOCK}):
                counts[_inspect_candidate(root, name, now, apply, lock_fd)] += 1
            return CleanupSummary(**counts)
    except _StorageBusy:
        return CleanupSummary("busy")
    except (OSError, TypeError, ValueError):
        return CleanupSummary("unavailable")


class _CleanupParser(argparse.ArgumentParser):
    def error(self, message):
        super().error("Invalid cleanup arguments. Use --dry-run or --apply.")


def main() -> int:
    parser = _CleanupParser(description="Inspect retention of safe reports under the current checkout.",
                            allow_abbrev=False)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--dry-run", action="store_true", help="Inspect eligibility without removing anything (default).")
    action.add_argument("--apply", action="store_true", help="Remove eligible finalized reports.")
    arguments = parser.parse_args()
    result = cleanup_reports(Path.cwd(), apply=arguments.apply)
    print(json.dumps(asdict(result), sort_keys=True))
    return int(result.status in {"busy", "unavailable"} or result.failed > 0)


if __name__ == "__main__":
    raise SystemExit(main())
