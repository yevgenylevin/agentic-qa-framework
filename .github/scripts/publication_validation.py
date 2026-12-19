"""CI-only validation of the current run-owned publication."""

import hashlib
import json
import os
import re
from contextlib import ExitStack
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from exercises.diagnostics.failure_evidence import FailureEvidence
from exercises.diagnostics.pytest_reporting import ReportPublication
from exercises.diagnostics.reporting import SafeRunReport
from exercises.diagnostics.report_retention import (
    _artifact_digests,
    _file_identity,
    _verify_files,
)
from exercises.diagnostics.report_storage import (
    FAILURE_EVIDENCE_RECORD,
    PUBLICATION_RECORD,
    REPORT_RECORD,
    REPORT_ROOT,
    _ROOT_RECORD,
    _Directory,
    _json_bytes,
    _lock_root,
    _open_checkout,
    _open_verified_file,
    _owner_record,
    _read_record,
    _verify_root_lock,
)


APPROVED_FILES = frozenset({
    "owner.json",
    PUBLICATION_RECORD,
    REPORT_RECORD,
    FAILURE_EVIDENCE_RECORD,
})

MANIFEST_LIMIT = 512


class PublicationValidationError(RuntimeError):
    """A bounded validation failure without sensitive input details."""


@dataclass(frozen=True, slots=True)
class ValidatedPublication:
    run_id: UUID
    owner: bytes = field(repr=False)
    manifest: bytes = field(repr=False)
    report: bytes = field(repr=False)
    failure_evidence: bytes = field(repr=False)

    def files(self) -> dict[str, bytes]:
        """Return a fresh mapping of the validated immutable payloads."""
        return {
            "owner.json": self.owner,
            PUBLICATION_RECORD: self.manifest,
            REPORT_RECORD: self.report,
            FAILURE_EVIDENCE_RECORD: self.failure_evidence,
        }


def _read_bounded(directory, name, limit):
    with os.fdopen(
        _open_verified_file(directory, name, os.O_RDONLY), "rb"
    ) as stream:
        payload = stream.read(limit + 1)

    if len(payload) > limit:
        raise PublicationValidationError("Publication size exceeded")

    return payload


def _validate_manifest(record, run_id):
    marker = json.loads(record)

    if (
        type(marker) is not dict
        or marker.get("run_id") != run_id.hex
        or type(marker.get("storage_version")) is not int
        or marker["storage_version"] != 2
        or _json_bytes(marker) != record
    ):
        raise PublicationValidationError("Invalid publication manifest")

    digests = _artifact_digests(marker)

    if digests is None:
        raise PublicationValidationError("Invalid publication inventory")

    timestamp = marker["published_at"]

    if (
        type(timestamp) is not str
        or re.fullmatch(
            r"[0-9]{4}(-[0-9]{2}){2}T[0-9]{2}(:[0-9]{2}){2}Z",
            timestamp,
        ) is None
    ):
        raise PublicationValidationError("Invalid publication timestamp")

    published = datetime.fromisoformat(timestamp)

    if not datetime(1970, 1, 1, tzinfo=UTC) <= published <= datetime.now(UTC):
        raise PublicationValidationError("Invalid publication timestamp")

    for digest in digests.values():
        if (
            type(digest) is not str
            or re.fullmatch(r"[0-9a-f]{64}", digest) is None
        ):
            raise PublicationValidationError("Invalid publication digest")

    return digests


def _validate_payload(directory, name, expected, digest):
    payload = _read_bounded(directory, name, len(expected))

    if hashlib.sha256(payload).hexdigest() != digest:
        raise PublicationValidationError("Publication digest mismatch")

    if payload != expected:
        raise PublicationValidationError("Publication content mismatch")

    return payload


def validate_publication(
    checkout: Path,
    report: SafeRunReport,
    publication: ReportPublication,
) -> ValidatedPublication:
    """Validate a finalized publication against trusted controller evidence."""

    if (
        type(report) is not SafeRunReport
        or publication is not ReportPublication.PUBLISHED
    ):
        raise PublicationValidationError("Current publication unavailable")

    try:
        expected_report = _json_bytes(report.to_dict())
        expected_evidence = _json_bytes(
            FailureEvidence(report).to_dict()
        )
        expected_owner = _owner_record(report.run_id)

        with ExitStack() as stack:
            anchor = _open_checkout(checkout, stack)

            root = _Directory(
                anchor.path / REPORT_ROOT,
                stack,
                parent=anchor,
                windows=anchor.windows,
                private=True,
            )

            _read_record(root, "root.json", _ROOT_RECORD)

            # Do not initialize storage or create a coordination file.
            # Defer validation while another controller or cleaner is active.
            lock_fd = _lock_root(root, stack, exclusive=True)

            root_identity = _file_identity(root, "root.json")
            _read_record(root, "root.json", _ROOT_RECORD)

            directory = _Directory(
                root.path / report.run_id.hex,
                stack,
                parent=root,
                windows=root.windows,
                private=True,
            )

            if set(directory.names()) != APPROVED_FILES:
                raise PublicationValidationError(
                    "Unexpected publication files"
                )

            identities = {
                name: _file_identity(directory, name)
                for name in APPROVED_FILES
            }

            owner = _read_bounded(
                directory, "owner.json", len(expected_owner)
            )

            if owner != expected_owner:
                raise PublicationValidationError(
                    "Publication ownership mismatch"
                )

            manifest = _read_bounded(
                directory, PUBLICATION_RECORD, MANIFEST_LIMIT
            )

            digests = _validate_manifest(manifest, report.run_id)

            payload = _validate_payload(
                directory,
                REPORT_RECORD,
                expected_report,
                digests[REPORT_RECORD],
            )

            evidence = _validate_payload(
                directory,
                FAILURE_EVIDENCE_RECORD,
                expected_evidence,
                digests[FAILURE_EVIDENCE_RECORD],
            )

            _verify_files(directory, identities)
            _verify_root_lock(root, lock_fd)
            _read_record(root, "root.json", _ROOT_RECORD)

            if _file_identity(root, "root.json") != root_identity:
                raise PublicationValidationError(
                    "Publication root identity changed"
                )

            return ValidatedPublication(
                run_id=report.run_id,
                owner=owner,
                manifest=manifest,
                report=payload,
                failure_evidence=evidence,
            )

    except PublicationValidationError:
        raise
    except (OSError, TypeError, ValueError):
        raise PublicationValidationError(
            "Publication validation failed"
        ) from None
