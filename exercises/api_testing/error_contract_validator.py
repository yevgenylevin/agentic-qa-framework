from typing import Any

import requests

from exercises.api_testing.response_assertions import (
    assert_status_code,
    assert_content_type,
)
from exercises.api_testing.response_processing import (
    parse_json_response,
)

from exercises.api_testing.json_schema_validator import (
    JsonSchemaValidator,
)
from exercises.api_testing.semantic_validator import (
    SemanticConfigurationError,
    SemanticValidationError,
    SemanticViolation,
)


ERROR_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "error": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "minLength": 1,
                },
                "message": {
                    "type": "string",
                    "minLength": 1,
                },
            },
            "required": ["code", "message"],
            "additionalProperties": False,
        },
    },
    "required": ["error"],
    "additionalProperties": False,
}


_ERROR_STATUS_BY_CODE = {
    "invalid_json": 400,
    "invalid_payload": 400,
    "not_found": 404,
    "method_not_allowed": 405,
    "unsupported_media_type": 415,
}


class ErrorContractValidator:
    """Validate error contracts for the item API."""

    def __init__(self) -> None:
        self._schema_validator = JsonSchemaValidator(ERROR_SCHEMA)

    @staticmethod
    def _validate_expectations(
        expected_status: int,
        expected_code: str,
        expected_message: str | None,
    ) -> None:
        if (
            type(expected_status) is not int
            or expected_status not in _ERROR_STATUS_BY_CODE.values()
        ):
            raise SemanticConfigurationError(
                "Expected status must be a supported error status."
            )

        if (
            not isinstance(expected_code, str)
            or expected_code not in _ERROR_STATUS_BY_CODE
        ):
            raise SemanticConfigurationError(
                "Expected error code must be a supported code."
            )

        if _ERROR_STATUS_BY_CODE[expected_code] != expected_status:
            raise SemanticConfigurationError(
                "Expected error code and HTTP status are inconsistent."
            )

        if expected_message is not None and (
            not isinstance(expected_message, str)
            or not expected_message.strip()
        ):
            raise SemanticConfigurationError(
                "Expected message must be a non-blank string."
            )

    def validate(
        self,
        status_code: int,
        payload: Any,
        *,
        expected_status: int,
        expected_code: str,
        expected_message: str | None = None,
    ) -> tuple[SemanticViolation, ...]:
        """Return semantic violations after structural validation."""

        self._validate_expectations(
            expected_status,
            expected_code,
            expected_message,
        )

        self._schema_validator.assert_valid(payload)

        violations: list[SemanticViolation] = []

        valid_status_type = type(status_code) is int

        if not valid_status_type or status_code != expected_status:
            violations.append(
                SemanticViolation(
                    path=("status_code",),
                    code="status_mismatch",
                    message="HTTP status does not match expected status.",
                )
            )

        error = payload["error"]
        code = error["code"]
        message = error["message"]

        for field in ("code", "message"):
            if not error[field].strip():
                violations.append(
                    SemanticViolation(
                        path=("error", field),
                        code="non_blank",
                        message=f"Error {field} must not be blank.",
                    )
                )

        if code.strip():
            if code not in _ERROR_STATUS_BY_CODE:
                violations.append(
                    SemanticViolation(
                        path=("error", "code"),
                        code="unknown_code",
                        message="Application error code is not recognized.",
                    )
                )
            else:
                if (
                    valid_status_type
                    and _ERROR_STATUS_BY_CODE[code] != status_code
                ):
                    violations.append(
                        SemanticViolation(
                            path=("error", "code"),
                            code="code_status_mismatch",
                            message=(
                                "Application error code is inconsistent "
                                "with HTTP status."
                            ),
                        )
                    )

                if code != expected_code:
                    violations.append(
                        SemanticViolation(
                            path=("error", "code"),
                            code="code_mismatch",
                            message=(
                                "Application error code does not match "
                                "expected code."
                            ),
                        )
                    )

        if (
            expected_message is not None
            and message.strip()
            and message != expected_message
        ):
            violations.append(
                SemanticViolation(
                    path=("error", "message"),
                    code="message_mismatch",
                    message="Error message does not match expected message.",
                )
            )

        return tuple(violations)

    def assert_valid(
        self,
        status_code: int,
        payload: Any,
        *,
        expected_status: int,
        expected_code: str,
        expected_message: str | None = None,
    ) -> None:
        """Raise an assertion error for semantic contract violations."""

        violations = self.validate(
            status_code,
            payload,
            expected_status=expected_status,
            expected_code=expected_code,
            expected_message=expected_message,
        )

        if violations:
            raise SemanticValidationError(violations)


    def assert_response(
        self,
        response: requests.Response,
        *,
        expected_status: int,
        expected_code: str,
        expected_message: str | None = None,
    ) -> None:
        """Validate a complete HTTP error response."""

        self._validate_expectations(
            expected_status,
            expected_code,
            expected_message,
        )

        if type(response.status_code) is not int:
            raise AssertionError(
                "HTTP status must be an exact integer."
            )

        assert_status_code(response, expected_status)

        assert_content_type(response, "application/json")

        payload = parse_json_response(response)

        self.assert_valid(
            response.status_code,
            payload,
            expected_status=expected_status,
            expected_code=expected_code,
            expected_message=expected_message,
        )
