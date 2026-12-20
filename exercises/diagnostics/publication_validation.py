"""Read-only snapshots of finalized, run-owned version 2 publications."""

import hashlib
import os
import re
from contextlib import ExitStack
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from exercises.structured_data.json_strict_parsing import parse_json_strict

from .context import validate_identity
from .report_retention import _artifact_digests, _file_identity, _verify_files
from .report_storage import (
    FAILURE_EVIDENCE_RECORD,
    PUBLICATION_RECORD,
    REPORT_RECORD,
    REPORT_ROOT,
    _ROOT_RECORD,
    _Directory,
    _StorageBusy,
    _json_bytes,
    _lock_root,
    _open_checkout,
    _open_verified_file,
    _owner_record,
    _read_record,
    _verify_root_lock,
)


APPROVED_FILES = frozenset({"owner.json", PUBLICATION_RECORD, REPORT_RECORD, FAILURE_EVIDENCE_RECORD})
REPORT_LIMIT = 16 * 1024 * 1024
EVIDENCE_LIMIT = 8 * 1024 * 1024
_MANIFEST_LIMIT = 512


class PublicationValidationError(RuntimeError):
    """A bounded validation failure without sensitive input details."""


class PublicationUnavailable(PublicationValidationError):
    """The expected publication is absent, unfinished or busy."""


class PublicationCollision(PublicationValidationError):
    """The proposed run identity already has a directory entry."""


@dataclass(frozen=True, slots=True)
class ValidatedPublication:
    run_id: UUID
    owner: bytes = field(repr=False)
    manifest: bytes = field(repr=False)
    report: bytes = field(repr=False)
    failure_evidence: bytes = field(repr=False)

    def files(self) -> dict[str, bytes]:
        return {
            "owner.json": self.owner,
            PUBLICATION_RECORD: self.manifest,
            REPORT_RECORD: self.report,
            FAILURE_EVIDENCE_RECORD: self.failure_evidence,
        }


def _read_bounded(directory, name, limit, identity):
    with os.fdopen(_open_verified_file(directory, name, os.O_RDONLY), "rb") as stream:
        info = os.fstat(stream.fileno())
        # Windows path and handle stat can report different timestamp metadata.
        # The handle must refer to the same file and size. Recheck full path metadata
        # under the storage lock once the snapshot is read.
        if (info.st_dev, info.st_ino, info.st_size) != identity[:3]:
            raise PublicationValidationError("Publication file identity changed")
        payload = stream.read(limit + 1)
    if len(payload) > limit:
        raise PublicationValidationError("Publication size exceeded")
    return payload


def _validate_manifest(record, run_id):
    marker = parse_json_strict(record.decode("utf-8"))
    if (
        type(marker) is not dict or marker.get("run_id") != run_id.hex
        or type(marker.get("storage_version")) is not int or marker["storage_version"] != 2
        or _json_bytes(marker) != record
    ):
        raise PublicationValidationError("Invalid publication manifest")
    digests = _artifact_digests(marker)
    if digests is None or any(
        type(digest) is not str or re.fullmatch(r"[0-9a-f]{64}", digest) is None
        for digest in digests.values()
    ):
        raise PublicationValidationError("Invalid publication inventory or digest")
    timestamp = marker["published_at"]
    if (
        type(timestamp) is not str
        or re.fullmatch(r"[0-9]{4}(-[0-9]{2}){2}T[0-9]{2}(:[0-9]{2}){2}Z", timestamp) is None
        or not datetime(1970, 1, 1, tzinfo=UTC) <= datetime.fromisoformat(timestamp) <= datetime.now(UTC)
    ):
        raise PublicationValidationError("Invalid publication timestamp")
    return digests


def _open_existing_root(checkout: Path, stack: ExitStack) -> _Directory:
    # Missing roots are ordinary before the first publication. Existing paths
    # must be pinned and checked before opening any artifacts.
    (checkout / REPORT_ROOT).lstat()
    anchor = _open_checkout(checkout, stack)
    return _Directory(
        anchor.path / REPORT_ROOT, stack, parent=anchor, windows=anchor.windows, private=True
    )


def require_unused_run_identity(checkout: Path, run_id: UUID) -> None:
    """Reject any pre-existing entry for this run without initializing storage."""
    try:
        validate_identity(run_id)
        with ExitStack() as stack:
            root = _open_existing_root(checkout, stack)
            root.stat(run_id.hex)
    except FileNotFoundError:
        return
    except (OSError, TypeError, ValueError):
        pass
    else:
        raise PublicationCollision("Publication run identity already exists")
    raise PublicationValidationError("Could not check publication run identity")


def read_publication(
    checkout: Path,
    run_id: UUID,
    *,
    report_limit: int = REPORT_LIMIT,
    evidence_limit: int = EVIDENCE_LIMIT,
) -> ValidatedPublication:
    """Read the exact finalized inventory under the secure coordination lock."""
    if (
        type(report_limit) is not int or not 0 <= report_limit <= REPORT_LIMIT
        or type(evidence_limit) is not int or not 0 <= evidence_limit <= EVIDENCE_LIMIT
    ):
        raise PublicationValidationError("Invalid publication size limit")
    error_type = PublicationValidationError
    try:
        validate_identity(run_id)
        with ExitStack() as stack:
            try:
                root = _open_existing_root(checkout, stack)
                root.stat(run_id.hex)
            except FileNotFoundError:
                raise PublicationUnavailable("Current publication unavailable") from None
            _read_record(root, "root.json", _ROOT_RECORD)
            lock_fd = _lock_root(root, stack, exclusive=True)
            root_identity = _file_identity(root, "root.json")
            _read_record(root, "root.json", _ROOT_RECORD)

            directory = _Directory(
                root.path / run_id.hex, stack, parent=root, windows=root.windows, private=True
            )
            names = set(directory.names())
            if PUBLICATION_RECORD not in names:
                raise PublicationUnavailable("Current publication unavailable")
            if names != APPROVED_FILES:
                raise PublicationValidationError("Unexpected publication files")
            identities = {name: _file_identity(directory, name) for name in APPROVED_FILES}
            expected_owner = _owner_record(run_id)
            owner = _read_bounded(directory, "owner.json", len(expected_owner), identities["owner.json"])
            if owner != expected_owner:
                raise PublicationValidationError("Publication ownership mismatch")
            manifest = _read_bounded(
                directory, PUBLICATION_RECORD, _MANIFEST_LIMIT, identities[PUBLICATION_RECORD]
            )
            digests = _validate_manifest(manifest, run_id)
            report = _read_bounded(directory, REPORT_RECORD, report_limit, identities[REPORT_RECORD])
            evidence = _read_bounded(
                directory, FAILURE_EVIDENCE_RECORD, evidence_limit, identities[FAILURE_EVIDENCE_RECORD]
            )
            if (
                hashlib.sha256(report).hexdigest() != digests[REPORT_RECORD]
                or hashlib.sha256(evidence).hexdigest() != digests[FAILURE_EVIDENCE_RECORD]
            ):
                raise PublicationValidationError("Publication digest mismatch")

            _verify_files(directory, identities)
            _verify_root_lock(root, lock_fd)
            _read_record(root, "root.json", _ROOT_RECORD)
            if _file_identity(root, "root.json") != root_identity:
                raise PublicationValidationError("Publication root identity changed")
            return ValidatedPublication(run_id, owner, manifest, report, evidence)
    except _StorageBusy:
        error_type = PublicationUnavailable
    except PublicationValidationError:
        raise
    except (OSError, TypeError, ValueError, RecursionError):
        pass
    raise error_type("Publication could not be read safely")
