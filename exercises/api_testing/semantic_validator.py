from dataclasses import dataclass
from typing import Any

from exercises.api_testing.json_schema_experiment import ITEM_SCHEMA
from exercises.api_testing.json_schema_validator import JsonSchemaValidator


@dataclass(frozen=True)
class SemanticViolation:
    """Structured diagnostic for a business rule violation."""

    path: tuple[str | int, ...]
    code: str
    message: str


class SemanticConfigurationError(ValueError):
    """Raised for invalid semantic validation expectations."""


class SemanticValidationError(AssertionError):
    """Raised when a payload violates business rules."""

    def __init__(
        self,
        violations: tuple[SemanticViolation, ...],
    ) -> None:
        self.violations = violations
        super().__init__(
            f"Semantic validation failed with "
            f"{len(violations)} violation(s)"
        )


class ItemSemanticValidator:
    """Validate application-specific item semantics."""

    def __init__(self) -> None:
        self._schema_validator = JsonSchemaValidator(ITEM_SCHEMA)

    def validate(
        self,
        payload: Any,
        *,
        expected_id: int | None = None,
        expected_fields: dict[str, Any] | None = None,
    ) -> tuple[SemanticViolation, ...]:
        """Return semantic violations after structural validation."""

        if expected_id is not None and (
            type(expected_id) is not int or expected_id <= 0
        ):
            raise SemanticConfigurationError(
                "Expected ID must be a positive integer."
            )

        self._validate_expected_fields(expected_fields)

        self._schema_validator.assert_valid(payload)

        violations: list[SemanticViolation] = []

        for field in ("id", "quantity"):
            if type(payload[field]) is not int:
                violations.append(
                    SemanticViolation(
                        path=(field,),
                        code="strict_integer",
                        message=f"{field} must be an exact integer.",
                    )
                )

        for field in ("name", "status"):
            if not payload[field].strip():
                violations.append(
                    SemanticViolation(
                        path=(field,),
                        code="non_blank",
                        message=f"{field} must not be blank.",
                    )
                )

        if (
            expected_id is not None
            and type(payload["id"]) is int
            and payload["id"] != expected_id
        ):
            violations.append(
                SemanticViolation(
                    path=("id",),
                    code="id_mismatch",
                    message="Returned ID does not match expected ID.",
                )
            )

        invalid_fields = {
            violation.path[0]
            for violation in violations
        }

        if expected_fields is not None:
            for field in ("name", "quantity", "status"):
                if (
                    field in expected_fields
                    and field not in invalid_fields
                    and payload[field] != expected_fields[field]
                ):
                    violations.append(
                        SemanticViolation(
                            path=(field,),
                            code="field_mismatch",
                            message=(
                                f"Returned {field} does not match "
                                "the expected value."
                            ),
                        )
                    )

        return tuple(violations)

    @staticmethod
    def _validate_expected_fields(
        expected_fields: dict[str, Any] | None,
    ) -> None:
        if expected_fields is None:
            return

        if not isinstance(expected_fields, dict):
            raise SemanticConfigurationError(
                "Expected fields must be a dictionary."
            )

        for field, value in expected_fields.items():
            if field not in ("name", "quantity", "status"):
                raise SemanticConfigurationError(
                    "Unsupported expected field."
                )

            if field == "quantity":
                if type(value) is not int or value < 0:
                    raise SemanticConfigurationError(
                        "Expected quantity must be a "
                        "non-negative integer."
                    )
            elif not isinstance(value, str) or not value.strip():
                raise SemanticConfigurationError(
                    f"Expected {field} must be a non-blank string."
                )

    def assert_valid(
        self,
        payload: Any,
        *,
        expected_id: int | None = None,
        expected_fields: dict[str, Any] | None = None,
    ) -> None:
        """Raise an assertion error for semantic violations."""

        violations = self.validate(
            payload,
            expected_id=expected_id,
            expected_fields=expected_fields,
        )

        if violations:
            raise SemanticValidationError(violations)
