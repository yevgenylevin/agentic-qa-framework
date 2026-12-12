import json
import socket
from pathlib import Path
from typing import Any

import pytest
import requests

from exercises.api_testing.json_schema_validator import (
    SchemaValidationError,
)
from exercises.api_testing.openapi_response_validator import (
    OpenApiResponseConfigurationError,
    OpenApiResponseValidator,
)
from exercises.file_handling.yaml_strict_parser import parse_configuration


SPECIFICATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "exercises"
    / "api_testing"
    / "openapi.yaml"
)


@pytest.fixture
def specification() -> dict[str, Any]:
    return parse_configuration(
        SPECIFICATION_PATH.read_text(encoding="utf-8")
    )


def make_response(
    status: int,
    *,
    payload: Any = None,
    body: bytes | None = None,
    media_type: str | None = "application/json",
    headers: dict[str, str] | None = None,
) -> requests.Response:
    response = requests.Response()
    response.status_code = status
    response.encoding = "utf-8"
    response.headers.update(headers or {})
    if media_type is not None:
        response.headers["Content-Type"] = media_type
    response._content = (
        json.dumps(payload).encode("utf-8")
        if body is None
        else body
    )
    return response


def create_specification(
    response_contract: dict[str, Any],
    *,
    path: str = "/resources",
    method: str = "get",
    components: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "paths": {
            path: {
                method: {
                    "responses": {
                        "200": response_contract,
                    },
                },
            },
        },
        "components": components or {},
    }


def test_valid_inline_response_and_required_location_header(
    specification,
):
    response = make_response(
        201,
        payload={
            "id": 7,
            "name": "Keyboard",
            "quantity": 5,
            "status": "active",
        },
        headers={"Location": "/items/7"},
    )
    validator = OpenApiResponseValidator(specification)

    payload = validator.assert_response(
        response,
        path="/items",
        method="post",
        expected_status=201,
    )

    assert payload == {
        "id": 7,
        "name": "Keyboard",
        "quantity": 5,
        "status": "active",
    }


def test_valid_referenced_response(specification):
    response = make_response(
        200,
        payload={
            "id": 7,
            "name": "Keyboard",
            "quantity": 5,
            "status": "active",
        },
    )

    assert OpenApiResponseValidator(specification).assert_response(
        response,
        path="/items/{item_id}",
        method="get",
        expected_status=200,
    ) == {
        "id": 7,
        "name": "Keyboard",
        "quantity": 5,
        "status": "active",
    }


@pytest.mark.parametrize(
    ("path", "status", "payload"),
    [
        pytest.param(
            "/auth/jwt/me", 200,
            {"id": 101, "username": "synthetic_viewer", "roles": ["viewer"], "extra": True},
            id="identity-extra-field",
        ),
        pytest.param(
            "/auth/resources/{resource_id}", 200,
            {"id": 1, "owner_id": "101", "name": "Viewer resource"},
            id="resource-owner-type",
        ),
        pytest.param(
            "/auth/resources/{resource_id}", 403,
            {"error": {"code": "unauthorized", "message": "Insufficient permissions."}},
            id="forbidden-code",
        ),
        pytest.param(
            "/auth/resources/{resource_id}", 404,
            {"error": {"code": "not_found", "message": "Item resource was not found."}},
            id="protected-not-found-message",
        ),
    ],
)
def test_authentication_contract_rejects_invalid_json(specification, path, status, payload):
    with pytest.raises(SchemaValidationError):
        OpenApiResponseValidator(specification).assert_response(
            make_response(status, payload=payload), path=path, method="get", expected_status=status
        )


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("expires_in", 301),
        ("access_token", "not-compact-jwt"),
        pytest.param(
            "access_token",
            "aa.bb.cc\n",
            id="jwt-trailing-newline",
        ),
    ],
)
def test_token_contract_rejects_unexpected_values(specification, field, value):
    payload = {"access_token": "aa.bb.cc", "token_type": "Bearer", "expires_in": 300}
    payload[field] = value
    response = make_response(
        200, payload=payload, headers={"Cache-Control": "no-store", "Pragma": "no-cache"}
    )
    with pytest.raises(SchemaValidationError):
        OpenApiResponseValidator(specification).assert_response(
            response, path="/auth/token", method="post", expected_status=200
        )


@pytest.mark.parametrize("missing", ["Cache-Control", "Pragma"])
def test_token_contract_rejects_missing_cache_headers(specification, missing):
    headers = {"Cache-Control": "no-store", "Pragma": "no-cache"}
    del headers[missing]
    response = make_response(
        200, headers=headers,
        payload={"access_token": "aa.bb.cc", "token_type": "Bearer", "expires_in": 300},
    )
    with pytest.raises(AssertionError, match=missing):
        OpenApiResponseValidator(specification).assert_response(
            response, path="/auth/token", method="post", expected_status=200
        )


def test_unauthorized_contract_requires_authentication_challenge(specification):
    response = make_response(401, payload={
        "error": {"code": "unauthorized", "message": "Authentication required or invalid credentials."},
    })
    with pytest.raises(AssertionError, match="WWW-Authenticate"):
        OpenApiResponseValidator(specification).assert_response(
            response, path="/auth/jwt/me", method="get", expected_status=401
        )


@pytest.mark.parametrize(
    ("path", "method"), [("/auth/token/revoke", "post"), ("/auth/resources/{resource_id}", "delete")]
)
def test_authentication_no_content_contract_rejects_nonempty_body(specification, path, method):
    with pytest.raises(AssertionError, match="empty"):
        OpenApiResponseValidator(specification).assert_response(
            make_response(204, body=b"{}"), path=path, method=method, expected_status=204
        )


def test_nested_schema_references_are_preserved():
    specification = create_specification(
        {
            "description": "Resource envelope",
            "content": {
                "application/json": {
                    "schema": {
                        "$ref": "#/components/schemas/Envelope",
                    },
                },
            },
        },
        components={
            "schemas": {
                "Envelope": {
                    "type": "object",
                    "required": ["data"],
                    "properties": {
                        "data": {
                            "$ref": "#/components/schemas/Resource",
                        },
                    },
                },
                "Resource": {
                    "type": "object",
                    "required": ["id"],
                    "properties": {
                        "id": {"type": "integer"},
                    },
                },
            },
        },
    )
    payload = {"data": {"id": 3}}

    assert OpenApiResponseValidator(specification).assert_response(
        make_response(200, payload=payload),
        path="/resources",
        method="get",
        expected_status=200,
    ) == payload


def test_list_response_validates_items(specification):
    payload = [
        {
            "id": 1,
            "name": "Keyboard",
            "quantity": 5,
            "status": "active",
        },
    ]

    assert OpenApiResponseValidator(specification).assert_response(
        make_response(200, payload=payload),
        path="/items",
        method="get",
        expected_status=200,
    ) == payload


def test_http_status_must_match_expected_status(specification):
    with pytest.raises(AssertionError, match="Expected HTTP status"):
        OpenApiResponseValidator(specification).assert_response(
            make_response(200, payload=[]),
            path="/items",
            method="post",
            expected_status=201,
        )


def test_undocumented_operation_is_configuration_error(specification):
    with pytest.raises(
        OpenApiResponseConfigurationError,
        match="not documented",
    ):
        OpenApiResponseValidator(specification).assert_response(
            make_response(200, payload=[]),
            path="/unknown",
            method="get",
            expected_status=200,
        )


def test_undocumented_status_is_configuration_error(specification):
    with pytest.raises(
        OpenApiResponseConfigurationError,
        match="not documented",
    ):
        OpenApiResponseValidator(specification).assert_response(
            make_response(404, payload={}),
            path="/items",
            method="get",
            expected_status=404,
        )


def test_missing_required_location_header_is_response_violation(
    specification,
):
    with pytest.raises(AssertionError, match="Location"):
        OpenApiResponseValidator(specification).assert_response(
            make_response(
                201,
                payload={
                    "id": 7,
                    "name": "Keyboard",
                    "quantity": 5,
                    "status": "active",
                },
            ),
            path="/items",
            method="post",
            expected_status=201,
        )


def test_wrong_media_type_is_response_violation():
    specification = create_specification(
        {
            "description": "Resource",
            "content": {
                "application/json": {
                    "schema": {"type": "object"},
                },
            },
        }
    )

    with pytest.raises(AssertionError, match="content type"):
        OpenApiResponseValidator(specification).assert_response(
            make_response(
                200,
                body=b"<html/>",
                media_type="text/html",
            ),
            path="/resources",
            method="get",
            expected_status=200,
        )


def test_malformed_json_is_response_violation():
    from exercises.api_testing.response_processing import InvalidJsonError

    specification = create_specification(
        {
            "description": "Resource",
            "content": {
                "application/json": {
                    "schema": {"type": "object"},
                },
            },
        }
    )

    with pytest.raises(InvalidJsonError, match="invalid JSON"):
        OpenApiResponseValidator(specification).assert_response(
            make_response(200, body=b'{"id":'),
            path="/resources",
            method="get",
            expected_status=200,
        )


def test_schema_violation_is_reported():
    specification = create_specification(
        {
            "description": "Resource",
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "required": ["id"],
                        "properties": {"id": {"type": "integer"}},
                    },
                },
            },
        }
    )

    with pytest.raises(SchemaValidationError):
        OpenApiResponseValidator(specification).assert_response(
            make_response(200, payload={"id": "not-an-integer"}),
            path="/resources",
            method="get",
            expected_status=200,
        )


def test_status_specific_error_schema_rejects_wrong_error_code(
    specification,
):
    with pytest.raises(SchemaValidationError):
        OpenApiResponseValidator(specification).assert_response(
            make_response(
                404,
                payload={
                    "error": {
                        "code": "invalid_payload",
                        "message": "Item is missing.",
                    },
                },
            ),
            path="/items/{item_id}",
            method="get",
            expected_status=404,
        )


def test_valid_empty_204_response(specification):
    assert OpenApiResponseValidator(specification).assert_response(
        make_response(204, body=b"", media_type=None),
        path="/items/{item_id}",
        method="delete",
        expected_status=204,
    ) is None


def test_unexpected_204_body_is_response_violation(specification):
    with pytest.raises(AssertionError, match="empty response body"):
        OpenApiResponseValidator(specification).assert_response(
            make_response(
                204,
                body=b"unexpected",
                media_type=None,
            ),
            path="/items/{item_id}",
            method="delete",
            expected_status=204,
        )


@pytest.mark.parametrize(
    "reference",
    [
        None,
        "https://example.com/openapi.json#/components/responses/Resource",
        "#/components/responses/Missing",
    ],
)
def test_unsupported_or_unresolved_response_reference(reference):
    specification = create_specification(
        {"$ref": reference},
        components={"responses": {}},
    )

    with pytest.raises(OpenApiResponseConfigurationError):
        OpenApiResponseValidator(specification).assert_response(
            make_response(200, payload={}),
            path="/resources",
            method="get",
            expected_status=200,
        )


def test_unresolved_nested_schema_reference_is_configuration_error():
    specification = create_specification(
        {
            "description": "Resource",
            "content": {
                "application/json": {
                    "schema": {
                        "$ref": "#/components/schemas/Missing",
                    },
                },
            },
        },
        components={"schemas": {}},
    )

    with pytest.raises(
        OpenApiResponseConfigurationError,
        match="reference",
    ):
        OpenApiResponseValidator(specification).assert_response(
            make_response(200, payload={}),
            path="/resources",
            method="get",
            expected_status=200,
        )


def test_remote_schema_references_are_not_retrieved(monkeypatch):
    def reject_network(*args, **kwargs):
        pytest.fail(
            f"Unexpected network access: {args!r}, {kwargs!r}"
        )

    monkeypatch.setattr(socket, "getaddrinfo", reject_network)
    monkeypatch.setattr(socket.socket, "connect", reject_network)
    specification = create_specification(
        {
            "description": "Resource",
            "content": {
                "application/json": {
                    "schema": {
                        "$ref": "https://example.com/resource.json",
                    },
                },
            },
        }
    )

    with pytest.raises(
        OpenApiResponseConfigurationError,
        match="reference",
    ):
        OpenApiResponseValidator(specification).assert_response(
            make_response(200, payload={}),
            path="/resources",
            method="get",
            expected_status=200,
        )


def test_non_json_response_contract_is_unsupported():
    specification = create_specification(
        {
            "description": "Text resource",
            "content": {
                "text/plain": {
                    "schema": {"type": "string"},
                },
            },
        }
    )

    with pytest.raises(
        OpenApiResponseConfigurationError,
        match="Only JSON",
    ):
        OpenApiResponseValidator(specification).assert_response(
            make_response(200, payload="text"),
            path="/resources",
            method="get",
            expected_status=200,
        )


def test_invalid_json_schema_is_configuration_error():
    specification = create_specification(
        {
            "description": "Resource",
            "content": {
                "application/json": {
                    "schema": {"type": "not-a-json-type"},
                },
            },
        }
    )

    with pytest.raises(
        OpenApiResponseConfigurationError,
        match="schema",
    ):
        OpenApiResponseValidator(specification).assert_response(
            make_response(200, payload={}),
            path="/resources",
            method="get",
            expected_status=200,
        )


def test_invalid_referenced_component_schema_is_configuration_error():
    specification = create_specification(
        {
            "description": "Resource",
            "content": {
                "application/json": {
                    "schema": {
                        "$ref": "#/components/schemas/Resource",
                    },
                },
            },
        },
        components={
            "schemas": {
                "Resource": {
                    "type": "not-a-json-type",
                },
            },
        },
    )

    with pytest.raises(
        OpenApiResponseConfigurationError,
        match="Component schema",
    ):
        OpenApiResponseValidator(specification)


def test_invalid_component_schemas_mapping_is_configuration_error():
    specification = create_specification(
        {"description": "Resource"},
        components={"schemas": []},
    )

    with pytest.raises(
        OpenApiResponseConfigurationError,
        match="schemas must be a mapping",
    ):
        OpenApiResponseValidator(specification)
