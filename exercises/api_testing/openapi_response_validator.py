from collections.abc import Mapping
from typing import Any

import requests

from exercises.api_testing.json_schema_validator import (
    JsonSchemaValidator,
    SchemaConfigurationError,
)
from exercises.api_testing.response_assertions import (
    assert_content_type,
    assert_empty_body,
    assert_status_code,
)
from exercises.api_testing.response_processing import (
    get_media_type,
    is_json_media_type,
    parse_json_response,
)


class OpenApiResponseConfigurationError(ValueError):
    """Raised when an OpenAPI response contract is invalid or unsupported."""


class OpenApiResponseValidator:
    """Validate HTTP responses against documented OpenAPI operations."""

    _DRAFT_2020_12 = (
        "https://json-schema.org/draft/2020-12/schema"
    )


    def __init__(
        self,
        specification: Mapping[str, Any],
    ) -> None:
        if not isinstance(specification, Mapping):
            raise OpenApiResponseConfigurationError(
                "The OpenAPI specification must be a mapping."
            )

        paths = specification.get("paths")
        if not isinstance(paths, Mapping):
            raise OpenApiResponseConfigurationError(
                "The OpenAPI specification must define a paths mapping."
            )

        components = specification.get("components", {})
        if not isinstance(components, Mapping):
            raise OpenApiResponseConfigurationError(
                "OpenAPI components must be a mapping."
            )

        schemas = components.get("schemas", {})

        if not isinstance(schemas, Mapping):
            raise OpenApiResponseConfigurationError(
                "OpenAPI component schemas must be a mapping."
            )

        for name, schema in schemas.items():
            try:
                JsonSchemaValidator(schema)
            except SchemaConfigurationError as exc:
                raise OpenApiResponseConfigurationError(
                    f"Component schema {name!r} is invalid or unsupported."
                ) from exc

        self._paths = paths
        self._components = components

    def assert_response(
        self,
        response: requests.Response,
        *,
        path: str,
        method: str,
        expected_status: int,
    ) -> Any:
        """Assert the response matches the explicitly selected operation."""

        if not isinstance(path, str) or not path:
            raise OpenApiResponseConfigurationError(
                "The OpenAPI path template must be a non-empty string."
            )
        if not isinstance(method, str) or not method:
            raise OpenApiResponseConfigurationError(
                "The HTTP method must be a non-empty string."
            )
        if (
            type(expected_status) is not int
            or not 100 <= expected_status <= 599
        ):
            raise OpenApiResponseConfigurationError(
                "Expected status must be an HTTP status code."
            )

        operation = self._get_operation(path, method.lower())
        response_contract = self._get_response_contract(
            operation,
            expected_status,
        )
        required_headers = self._get_required_headers(
            response_contract
        )
        schema_validators = self._get_content_validators(
            response_contract
        )

        assert_status_code(response, expected_status)

        for header_name in required_headers:
            if header_name not in response.headers:
                raise AssertionError(
                    f"Expected required response header {header_name!r}."
                )

        if schema_validators is None:
            assert_empty_body(response)
            return None

        media_type = get_media_type(response)
        if media_type not in schema_validators:
            if len(schema_validators) == 1:
                assert_content_type(
                    response,
                    next(iter(schema_validators)),
                )
            supported_types = ", ".join(sorted(schema_validators))
            raise AssertionError(
                "Expected documented response content type "
                f"one of {supported_types}, got "
                f"{media_type or '<missing>'}."
            )

        assert_content_type(response, media_type)
        payload = parse_json_response(response)

        try:
            schema_validators[media_type].assert_valid(payload)
        except SchemaConfigurationError as exc:
            raise OpenApiResponseConfigurationError(
                "The response schema contains an invalid or "
                "unsupported reference."
            ) from exc

        return payload

    def _get_operation(
        self,
        path: str,
        method: str,
    ) -> Mapping[str, Any]:
        path_item = self._paths.get(path)
        if not isinstance(path_item, Mapping):
            raise OpenApiResponseConfigurationError(
                f"OpenAPI path template {path!r} is not documented."
            )

        operation = path_item.get(method)
        if not isinstance(operation, Mapping):
            raise OpenApiResponseConfigurationError(
                f"OpenAPI operation {method.upper()} {path} "
                "is not documented."
            )

        if not isinstance(operation.get("responses"), Mapping):
            raise OpenApiResponseConfigurationError(
                f"OpenAPI operation {method.upper()} {path} "
                "must define response mappings."
            )

        return operation

    def _get_response_contract(
        self,
        operation: Mapping[str, Any],
        expected_status: int,
    ) -> Mapping[str, Any]:
        responses = operation["responses"]
        response_key = str(expected_status)
        if response_key not in responses:
            if "default" in responses:
                raise OpenApiResponseConfigurationError(
                    "Default OpenAPI responses are not supported; "
                    "an exact status response is required."
                )
            raise OpenApiResponseConfigurationError(
                f"HTTP status {expected_status} is not documented "
                "for this operation."
            )

        response_contract = responses[response_key]
        seen_references: set[str] = set()
        while isinstance(response_contract, Mapping):
            if "$ref" not in response_contract:
                break

            reference = response_contract["$ref"]
            if len(response_contract) != 1:
                raise OpenApiResponseConfigurationError(
                    "Response references with sibling fields "
                    "are not supported."
                )
            if not isinstance(reference, str):
                raise OpenApiResponseConfigurationError(
                    "Response component references must be strings."
                )
            if reference in seen_references:
                raise OpenApiResponseConfigurationError(
                    "A cyclic response component reference was found."
                )
            seen_references.add(reference)
            response_contract = self._resolve_response_reference(
                reference
            )

        if not isinstance(response_contract, Mapping):
            raise OpenApiResponseConfigurationError(
                f"Response {expected_status} must be a mapping."
            )

        return response_contract

    def _resolve_response_reference(
        self,
        reference: str,
    ) -> Mapping[str, Any]:
        prefix = "#/components/responses/"
        if not reference.startswith(prefix):
            raise OpenApiResponseConfigurationError(
                "Only local components/responses references are "
                "supported."
            )

        name = self._decode_pointer_token(reference[len(prefix):])
        if not name or "/" in name:
            raise OpenApiResponseConfigurationError(
                "Response references must identify one response component."
            )

        responses = self._components.get("responses")
        if not isinstance(responses, Mapping):
            raise OpenApiResponseConfigurationError(
                "The referenced responses component mapping is missing."
            )

        target = responses.get(name)
        if not isinstance(target, Mapping):
            raise OpenApiResponseConfigurationError(
                f"Response component {name!r} is unresolved."
            )

        return target

    @staticmethod
    def _decode_pointer_token(token: str) -> str:
        decoded: list[str] = []
        index = 0
        while index < len(token):
            character = token[index]
            if character != "~":
                decoded.append(character)
                index += 1
                continue

            if index + 1 >= len(token) or token[index + 1] not in "01":
                raise OpenApiResponseConfigurationError(
                    "A local component reference has an invalid "
                    "JSON Pointer escape."
                )

            decoded.append("/" if token[index + 1] == "1" else "~")
            index += 2

        return "".join(decoded)

    @staticmethod
    def _get_required_headers(
        response_contract: Mapping[str, Any],
    ) -> tuple[str, ...]:
        headers = response_contract.get("headers", {})
        if not isinstance(headers, Mapping):
            raise OpenApiResponseConfigurationError(
                "Response headers must be a mapping."
            )

        required_headers: list[str] = []
        for name, definition in headers.items():
            if not isinstance(name, str) or not name:
                raise OpenApiResponseConfigurationError(
                    "Response header names must be non-empty strings."
                )
            if not isinstance(definition, Mapping):
                raise OpenApiResponseConfigurationError(
                    f"Response header {name!r} must be a mapping."
                )
            if "$ref" in definition:
                raise OpenApiResponseConfigurationError(
                    "Referenced response headers are not supported."
                )

            required = definition.get("required", False)
            if type(required) is not bool:
                raise OpenApiResponseConfigurationError(
                    f"Response header {name!r} required flag "
                    "must be boolean."
                )
            if required:
                required_headers.append(name)

        return tuple(required_headers)

    def _get_content_validators(
        self,
        response_contract: Mapping[str, Any],
    ) -> dict[str, JsonSchemaValidator] | None:
        if "content" not in response_contract:
            return None

        content = response_contract["content"]
        if not isinstance(content, Mapping) or not content:
            raise OpenApiResponseConfigurationError(
                "Response content must map at least one media type."
            )

        validators: dict[str, JsonSchemaValidator] = {}
        for declared_media_type, media_definition in content.items():
            if not isinstance(declared_media_type, str):
                raise OpenApiResponseConfigurationError(
                    "Response media types must be strings."
                )
            media_type = (
                declared_media_type.split(";", 1)[0]
                .strip()
                .lower()
            )
            if not media_type or not is_json_media_type(media_type):
                raise OpenApiResponseConfigurationError(
                    "Only JSON response media types are supported."
                )
            if media_type in validators:
                raise OpenApiResponseConfigurationError(
                    f"Response media type {media_type!r} is declared "
                    "more than once."
                )
            if not isinstance(media_definition, Mapping):
                raise OpenApiResponseConfigurationError(
                    f"Response media type {media_type!r} must be a mapping."
                )

            schema = media_definition.get("schema")
            if not isinstance(schema, (Mapping, bool)):
                raise OpenApiResponseConfigurationError(
                    f"Response media type {media_type!r} must define "
                    "a JSON Schema."
                )

            schema_document = {
                "$schema": self._DRAFT_2020_12,
                "components": dict(self._components),
                "allOf": [schema],
            }
            try:
                validators[media_type] = JsonSchemaValidator(
                    schema_document
                )
            except SchemaConfigurationError as exc:
                raise OpenApiResponseConfigurationError(
                    f"The schema for response media type "
                    f"{media_type!r} is invalid or unsupported."
                ) from exc

        return validators
