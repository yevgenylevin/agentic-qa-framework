import copy
from dataclasses import dataclass
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError
from referencing import Registry
from referencing.exceptions import Unresolvable


@dataclass(frozen=True)
class SchemaViolation:
    path: tuple[str | int, ...]
    keyword: str | None
    message: str


class SchemaConfigurationError(ValueError):
    """Raised when a schema or reference configuration is unsupported or invalid."""


class SchemaValidationError(AssertionError):
    """Raised when an assertion payload violates one or more schema rules."""

    def __init__(self, violations: tuple[SchemaViolation, ...]) -> None:
        self.violations = violations
        super().__init__(f"JSON Schema validation failed with {len(violations)} violation(s)")


class JsonSchemaValidator:
    """Validate JSON payloads against a Draft 2020-12 JSON Schema."""

    _SUPPORTED_SCHEMA_DECLARATIONS = {
        "https://json-schema.org/draft/2020-12/schema",
        "http://json-schema.org/draft/2020-12/schema",
    }

    def __init__(
        self,
        schema: dict[str, Any] | bool,
    ) -> None:
        if not isinstance(schema, (dict, bool)):
            raise SchemaConfigurationError(
                "A JSON Schema root must be a dictionary or boolean."
            )

        if isinstance(schema, dict):
            root_draft = schema.get("$schema")
            if (
                isinstance(root_draft, str)
                and root_draft not in self._SUPPORTED_SCHEMA_DECLARATIONS
            ):
                raise SchemaConfigurationError(
                    f"Unsupported root $schema declaration: {root_draft}"
                )

        copied_schema = copy.deepcopy(schema)

        try:
            Draft202012Validator.check_schema(copied_schema)
        except SchemaError as exc:
            raise SchemaConfigurationError(
                f"Invalid JSON Schema: {exc.message}"
            ) from exc

        self._validator = Draft202012Validator(
            copied_schema,
            registry=Registry(),
        )

    def validate(
        self,
        payload: Any,
    ) -> tuple[SchemaViolation, ...]:
        try:
            errors = list(
                self._validator.iter_errors(payload)
            )
        except Unresolvable as exc:
            raise SchemaConfigurationError(
                "An unresolved JSON Schema reference was encountered."
            ) from exc

        violations = [
            SchemaViolation(
                path=tuple(error.absolute_path),
                keyword=(
                    error.validator
                    if isinstance(error.validator, str)
                    else None
                ),
                message=str(error.message),
            )
            for error in errors
        ]

        return tuple(sorted(violations, key=self._violation_sort_key))

    @staticmethod
    def _violation_sort_key(
        violation: SchemaViolation,
    ) -> tuple[Any, ...]:
        path_key = tuple(
            (0, component)
            if isinstance(component, str)
            else (1, component)
            for component in violation.path
        )
        return (
            path_key,
            violation.keyword or "",
            violation.message,
        )

    def assert_valid(
        self,
        payload: Any,
    ) -> None:
        violations = self.validate(payload)
        if violations:
            raise SchemaValidationError(violations)
        return None
