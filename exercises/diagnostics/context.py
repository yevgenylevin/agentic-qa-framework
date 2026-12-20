"""Validated execution identities for diagnostic correlation."""

from dataclasses import dataclass
from uuid import UUID, uuid4

RUN_ID_OPTION = "--qa-run-id"
RUN_ID_COLLISION_EXIT_CODE = 73


def new_identity() -> UUID:
    return uuid4()


def validate_identity(value: UUID) -> None:
    if type(value) is not UUID:
        raise TypeError("Expected a diagnostic UUID")

    if value.version != 4:
        raise ValueError("Expected a version 4 diagnostic UUID")


def restore_identity(value: str) -> UUID:
    """Restore a generated identity from the worker transport."""

    if type(value) is not str or len(value) != 32:
        raise ValueError("Invalid transported diagnostic identity")

    try:
        identity = UUID(hex=value)
    except ValueError:
        raise ValueError("Invalid transported diagnostic identity") from None

    validate_identity(identity)

    if identity.hex != value:
        raise ValueError("Noncanonical diagnostic identity")

    return identity


@dataclass(frozen=True, slots=True)
class DiagnosticContext:
    run_id: UUID
    worker_id: UUID
    test_id: UUID

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        for identity in (
            self.run_id,
            self.worker_id,
            self.test_id,
        ):
            validate_identity(identity)

        if len({
            self.run_id,
            self.worker_id,
            self.test_id,
        }) != 3:
            raise ValueError("Diagnostic identities must be distinct")

    def to_dict(self) -> dict[str, str]:
        self._validate()

        return {
            "run_id": self.run_id.hex,
            "worker_id": self.worker_id.hex,
            "test_id": self.test_id.hex,
        }
