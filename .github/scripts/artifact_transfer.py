"""CI-only preparation of validated report artifacts for transfer."""

import hashlib
import os
from contextlib import ExitStack
from pathlib import Path

from publication_validation import (
    APPROVED_FILES,
    PublicationValidationError,
    validate_publication,
)
from exercises.diagnostics.report_retention import (
    _file_identity,
    _verify_files,
)
from exercises.diagnostics.report_storage import (
    _Directory,
    _open_checkout,
    _publish_bytes,
    _read_record,
)


TRANSFER_DIRECTORY = "qa-validated-transfer"

TRANSFER_ORDER = (
    "owner.json",
    "report.json",
    "failure-evidence.json",
    "publication.json",
)


class TransferPreparationError(RuntimeError):
    """A bounded transfer preparation failure."""


def stage_publication(checkout, report, publication, staging_root):
    """Stage only a freshly validated current-run publication."""

    checkout = Path(checkout)
    staging_root = Path(staging_root)

    if (
        not staging_root.is_absolute()
        or staging_root.is_relative_to(checkout)
    ):
        raise TransferPreparationError("Invalid transfer staging root")

    try:
        snapshot = validate_publication(
            checkout, report, publication
        )

        files = snapshot.files()

        if set(files) != APPROVED_FILES:
            raise TransferPreparationError("Unexpected transfer inventory")

        with ExitStack() as stack:
            parent = _open_checkout(staging_root, stack)

            # Exclusive creation. Never adopt or replace existing staging.
            parent.mkdir(TRANSFER_DIRECTORY)

            directory = _Directory(
                parent.path / TRANSFER_DIRECTORY,
                stack,
                parent=parent,
                windows=parent.windows,
                private=True,
            )

            if directory.names():
                raise TransferPreparationError("Transfer directory is not empty")

            # The finalization record is written last.
            for name in TRANSFER_ORDER:
                _publish_bytes(directory, name, files[name])

            identities = {
                name: _file_identity(directory, name)
                for name in APPROVED_FILES
            }

            _verify_files(directory, identities)

            for name in TRANSFER_ORDER:
                _read_record(directory, name, files[name])

            _verify_files(directory, identities)

        return snapshot

    except TransferPreparationError:
        raise
    except (PublicationValidationError, OSError, TypeError, ValueError):
        raise TransferPreparationError(
            "Transfer preparation failed"
        ) from None


def describe_transfer(snapshot):
    """Return only the approved file inventory, sizes and digests."""
    files = snapshot.files()

    if set(files) != APPROVED_FILES:
        raise TransferPreparationError("Unexpected transfer inventory")

    return {
        name: {
            "size": len(files[name]),
            "sha256": hashlib.sha256(files[name]).hexdigest(),
        }
        for name in TRANSFER_ORDER
    }
