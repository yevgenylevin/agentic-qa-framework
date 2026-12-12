
from pathlib import Path

import pytest
from openapi_spec_validator import validate

from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
    parse_configuration,
)

from jsonschema import Draft202012Validator


SPECIFICATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "exercises"
    / "api_testing"
    / "openapi.yaml"
)


@pytest.fixture
def specification():
    return parse_configuration(
        SPECIFICATION_PATH.read_text(encoding="utf-8")
    )


def test_openapi_specification_is_valid(specification):
    validate(specification)


def test_openapi_version(specification):
    assert specification["openapi"] == "3.1.0"


def test_relative_server_url(specification):
    assert specification["servers"][0]["url"] == "/"


def test_duplicate_operation_keys_are_rejected():
    content = """
paths:
  /items/{item_id}:
    delete:
      operationId: deleteItem
    delete:
      operationId: duplicateDeleteItem
"""

    with pytest.raises(
        ConfigurationError,
        match="Duplicate configuration key",
    ):
        parse_configuration(content)


def test_expected_paths(specification):
    assert set(specification["paths"]) == {
        "/items",
        "/items/paginated",
        "/items/{item_id}",
        "/auth/basic/me",
        "/auth/api-key/me",
        "/auth/bearer/me",
        "/auth/token",
        "/auth/jwt/me",
        "/auth/token/revoke",
        "/auth/resources/{resource_id}",
    }


@pytest.mark.parametrize(
    "path, method, operation_id, statuses",
    [
        (
            "/items",
            "get",
            "listItems",
            {"200"},
        ),
        (
            "/items",
            "post",
            "createItem",
            {"201", "400", "409", "415", "503"},
        ),
        (
            "/items/paginated",
            "get",
            "listPaginatedItems",
            {"200", "400"},
        ),
        (
            "/items/{item_id}",
            "get",
            "getItem",
            {"200", "404"},
        ),
        (
            "/items/{item_id}",
            "put",
            "replaceItem",
            {"200", "400", "404", "415"},
        ),
        (
            "/items/{item_id}",
            "patch",
            "updateItem",
            {"200", "400", "404", "415"},
        ),
        (
            "/items/{item_id}",
            "delete",
            "deleteItem",
            {"204", "404"},
        ),
    ],
)
def test_operation_contract(
    specification,
    path,
    method,
    operation_id,
    statuses,
):
    operation = specification["paths"][path][method]

    assert operation["operationId"] == operation_id
    assert set(operation["responses"]) == statuses
    assert "security" not in specification
    assert operation.get("security", []) == []


def test_authentication_security_scheme_definitions(specification):
    schemes = specification["components"]["securitySchemes"]
    expected = {
        "BasicAuth": {"type": "http", "scheme": "basic"},
        "ApiKeyAuth": {"type": "apiKey", "in": "header", "name": "X-API-Key"},
        "StaticBearerAuth": {"type": "http", "scheme": "bearer"},
        "JwtBearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"},
    }
    assert {
        name: {key: value for key, value in fields.items() if key != "description"}
        for name, fields in schemes.items()
    } == expected


@pytest.mark.parametrize(
    ("path", "method", "scheme", "statuses"),
    [
        ("/auth/basic/me", "get", "BasicAuth", {"200", "401"}),
        ("/auth/api-key/me", "get", "ApiKeyAuth", {"200", "401"}),
        ("/auth/bearer/me", "get", "StaticBearerAuth", {"200", "401"}),
        ("/auth/token", "post", "BasicAuth", {"200", "401"}),
        ("/auth/jwt/me", "get", "JwtBearerAuth", {"200", "401"}),
        ("/auth/token/revoke", "post", "JwtBearerAuth", {"204", "401"}),
        ("/auth/resources/{resource_id}", "get", "JwtBearerAuth", {"200", "401", "403", "404"}),
        ("/auth/resources/{resource_id}", "delete", "JwtBearerAuth", {"204", "401", "403", "404"}),
    ],
)
def test_authentication_operation_security(specification, path, method, scheme, statuses):
    operation = specification["paths"][path][method]

    assert operation["security"] == [{scheme: []}]
    assert set(operation["responses"]) == statuses


@pytest.mark.parametrize(
    ("path", "method", "status", "headers"),
    [
        ("/auth/basic/me", "get", "401", {"WWW-Authenticate": 'Basic realm="qa-training-api"'}),
        (
            "/auth/api-key/me", "get", "401",
            {"WWW-Authenticate": 'ApiKey realm="qa-training-api", header="X-API-Key"'},
        ),
        ("/auth/jwt/me", "get", "401", {"WWW-Authenticate": 'Bearer realm="qa-training-api"'}),
        ("/auth/token", "post", "200", {"Cache-Control": "no-store", "Pragma": "no-cache"}),
    ],
)
def test_authentication_response_documents_exact_header_values(
    specification, path, method, status, headers
):
    response = resolve_component(specification, specification["paths"][path][method]["responses"][status])

    assert set(response["headers"]) == set(headers)
    for name, value in headers.items():
        assert response["headers"][name]["required"] is True
        assert response["headers"][name]["schema"] == {"type": "string", "const": value}


def test_operation_ids_are_unique(specification):
    methods = {"get", "post", "put", "patch", "delete"}

    operation_ids = [
        operation["operationId"]
        for path in specification["paths"].values()
        for method, operation in path.items()
        if method in methods
    ]

    assert len(operation_ids) == len(set(operation_ids)) == 15


def test_item_pagination_documents_query_parameters(specification):
    operation = specification["paths"]["/items/paginated"]["get"]
    parameters = operation["parameters"]

    assert len(parameters) == 8
    assert all(parameter["in"] == "query" for parameter in parameters)
    assert all(parameter.get("required", False) is False for parameter in parameters)
    assert {parameter["name"]: parameter["schema"] for parameter in parameters} == {
        "page": {"type": "integer", "minimum": 1, "maximum": 1000000, "default": 1},
        "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 10},
        "status": {"type": "string", "pattern": r"\S"},
        "name": {"type": "string", "pattern": r"\S"},
        "min_quantity": {"type": "integer", "minimum": 0, "maximum": 1_000_000_000},
        "max_quantity": {"type": "integer", "minimum": 0, "maximum": 1_000_000_000},
        "sort": {"type": "string", "enum": ["id", "name", "quantity", "status"], "default": "id"},
        "order": {"type": "string", "enum": ["asc", "desc"], "default": "asc"},
    }


def test_item_page_schema_reuses_existing_item_schema(specification):
    response_schema = get_response_media(specification, "/items/paginated", "get", "200")["schema"]
    page_schema = resolve_component(specification, response_schema)

    assert page_schema["properties"]["items"]["items"] == {"$ref": "#/components/schemas/Item"}


@pytest.mark.parametrize(
    "method",
    ["get", "put", "patch", "delete"],
)
def test_item_id_parameter_reference(
    specification,
    method,
):
    path = specification["paths"]["/items/{item_id}"]

    assert "parameters" not in path

    assert path[method]["parameters"] == [
        {
            "$ref": "#/components/parameters/ItemId",
        }
    ]


def test_item_id_parameter_definition(specification):
    parameter = specification["components"]["parameters"]["ItemId"]

    assert parameter["name"] == "item_id"
    assert parameter["in"] == "path"
    assert parameter["required"] is True
    assert parameter["schema"]["type"] == "integer"
    assert parameter["schema"]["minimum"] == 1


def test_creation_location_header(specification):
    response = specification["paths"]["/items"]["post"][
        "responses"
    ]["201"]

    location = response["headers"]["Location"]

    assert location["required"] is True
    assert location["schema"]["type"] == "string"


def test_creation_documents_optional_idempotency_header(specification):
    header, = specification["paths"]["/items"]["post"]["parameters"]
    assert header["name"] == "Idempotency-Key"
    assert header["in"] == "header"
    assert header["required"] is False

    schema = create_schema_validator(specification, header["schema"])
    for valid in ("A", "Ab9_.-", "z" * 128):
        assert schema.is_valid(valid)
    for invalid in ("", "z" * 129, "two keys", "a,b", "bad\n", "caf\u00e9"):
        assert not schema.is_valid(invalid)


@pytest.mark.parametrize(
    ("status", "allowed_codes"),
    [
        ("400", {"invalid_json", "invalid_payload", "invalid_idempotency_key"}),
        ("409", {"idempotency_conflict"}),
        ("503", {"idempotency_capacity_exceeded"}),
    ],
)
def test_creation_idempotency_errors_are_status_specific(specification, status, allowed_codes):
    media = get_response_media(specification, "/items", "post", status)
    schema = create_schema_validator(specification, media["schema"])
    for code in (
        "invalid_json", "invalid_payload", "invalid_idempotency_key", "idempotency_conflict",
        "idempotency_capacity_exceeded", "unexpected_error",
    ):
        assert schema.is_valid({"error": {"code": code, "message": "Example."}}) == (code in allowed_codes)
    for code in allowed_codes:
        assert not schema.is_valid({"error": {"code": code, "message": ""}})


def test_delete_response_has_no_content(specification):
    response = specification["paths"]["/items/{item_id}"][
        "delete"
    ]["responses"]["204"]

    assert "content" not in response


def resolve_component(specification, value):
    if "$ref" not in value:
        return value

    reference = value["$ref"]

    assert reference.startswith("#/components/")

    target = specification

    for part in reference[2:].split("/"):
        target = target[part]

    return target


def create_schema_validator(specification, schema):
    return Draft202012Validator({
        "$schema": (
            "https://json-schema.org/draft/2020-12/schema"
        ),
        "components": specification["components"],
        "allOf": [schema],
    })


def get_request_media(specification, path, method):
    operation = specification["paths"][path][method]

    request_body = resolve_component(
        specification,
        operation["requestBody"],
    )

    return request_body["content"]["application/json"]


def get_response_media(
    specification,
    path,
    method,
    status,
):
    operation = specification["paths"][path][method]

    response = resolve_component(
        specification,
        operation["responses"][status],
    )

    return response["content"]["application/json"]


@pytest.mark.parametrize(
    "path, method, expected_example",
    [
        (
            "/items",
            "post",
            {
                "name": "Keyboard",
                "quantity": 5,
                "status": "active",
            },
        ),
        (
            "/items/{item_id}",
            "put",
            {
                "name": "Keyboard",
                "quantity": 5,
                "status": "active",
            },
        ),
        (
            "/items/{item_id}",
            "patch",
            {"quantity": 10},
        ),
    ],
)
def test_request_example_matches_schema(
    specification,
    path,
    method,
    expected_example,
):
    media = get_request_media(
        specification,
        path,
        method,
    )

    example = media["example"]

    assert example == expected_example

    validator = create_schema_validator(
        specification,
        media["schema"],
    )

    validator.validate(example)


@pytest.mark.parametrize(
    "path, method, payload",
    [
        (
            "/items",
            "post",
            {},
        ),
        (
            "/items",
            "post",
            {"name": "Keyboard", "quantity": 5},
        ),
        (
            "/items",
            "post",
            {
                "id": 1,
                "name": "Keyboard",
                "quantity": 5,
                "status": "active",
            },
        ),
        (
            "/items",
            "post",
            {
                "name": "Keyboard",
                "quantity": -1,
                "status": "active",
            },
        ),
        (
            "/items",
            "post",
            {
                "name": "Keyboard",
                "quantity": True,
                "status": "active",
            },
        ),
        (
            "/items",
            "post",
            {
                "name": "   ",
                "quantity": 5,
                "status": "active",
            },
        ),
        (
            "/items/{item_id}",
            "put",
            {"quantity": 10},
        ),
        (
            "/items/{item_id}",
            "patch",
            {},
        ),
        (
            "/items/{item_id}",
            "patch",
            {"quantity": -1},
        ),
        (
            "/items/{item_id}",
            "patch",
            {"unknown_field": "value"},
        ),
    ],
)
def test_request_schema_rejects_invalid_payload(
    specification,
    path,
    method,
    payload,
):
    media = get_request_media(
        specification,
        path,
        method,
    )

    validator = create_schema_validator(
        specification,
        media["schema"],
    )

    assert not validator.is_valid(payload)


@pytest.mark.parametrize(
    "path, method, status",
    [
        ("/items", "get", "200"),
        ("/items", "post", "201"),
        ("/items/{item_id}", "get", "200"),
        ("/items/{item_id}", "put", "200"),
        ("/items/{item_id}", "patch", "200"),
    ],
)
def test_success_response_example_matches_schema(
    specification,
    path,
    method,
    status,
):
    media = get_response_media(
        specification,
        path,
        method,
        status,
    )

    if "example" in media:
        example = media["example"]
    else:
        definition = resolve_component(
            specification,
            media["examples"]["item"],
        )

        example = definition["value"]

    validator = create_schema_validator(
        specification,
        media["schema"],
    )

    validator.validate(example)


@pytest.mark.parametrize(
    "response_name, expected_codes",
    [
        (
            "BadRequest",
            {"invalid_json", "invalid_payload"},
        ),
        (
            "NotFound",
            {"not_found"},
        ),
        (
            "UnsupportedMediaType",
            {"unsupported_media_type"},
        ),
    ],
)
def test_error_examples_match_schema(
    specification,
    response_name,
    expected_codes,
):
    response = specification["components"]["responses"][
        response_name
    ]

    media = response["content"]["application/json"]

    if "example" in media:
        examples = [media["example"]]
    else:
        examples = [
            resolve_component(
                specification,
                definition,
            )["value"]
            for definition in media["examples"].values()
        ]

    validator = create_schema_validator(
        specification,
        media["schema"],
    )

    actual_codes = set()

    for example in examples:
        validator.validate(example)
        actual_codes.add(example["error"]["code"])

    assert actual_codes == expected_codes


@pytest.mark.parametrize(
    "response_name, allowed_codes",
    [
        (
            "BadRequest",
            {"invalid_json", "invalid_payload"},
        ),
        (
            "NotFound",
            {"not_found"},
        ),
        (
            "UnsupportedMediaType",
            {"unsupported_media_type"},
        ),
    ],
)
@pytest.mark.parametrize(
    "error_code",
    [
        "invalid_json",
        "invalid_payload",
        "not_found",
        "method_not_allowed",
        "unsupported_media_type",
        "unknown_error",
    ],
)
def test_error_code_contract(
    specification,
    response_name,
    allowed_codes,
    error_code,
):
    response = specification["components"]["responses"][
        response_name
    ]

    schema = response["content"]["application/json"]["schema"]

    validator = create_schema_validator(
        specification,
        schema,
    )

    payload = {
        "error": {
            "code": error_code,
            "message": "Test error message.",
        }
    }

    expected_validity = error_code in allowed_codes

    assert validator.is_valid(payload) == expected_validity


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"error": {}},
        {"error": "not_found"},
        {
            "error": {
                "code": "not_found",
            }
        },
        {
            "error": {
                "code": "not_found",
                "message": "",
            }
        },
        {
            "error": {
                "code": "not_found",
                "message": 123,
            }
        },
        {
            "error": {
                "code": "not_found",
                "message": "Missing item",
                "unexpected": True,
            }
        },
        {
            "error": {
                "code": "not_found",
                "message": "Missing item",
            },
            "unexpected": True,
        },
    ],
)
def test_specialized_error_preserves_base_constraints(
    specification,
    payload,
):
    response = specification["components"]["responses"][
        "NotFound"
    ]

    schema = response["content"]["application/json"]["schema"]

    validator = create_schema_validator(
        specification,
        schema,
    )

    assert not validator.is_valid(payload)


@pytest.mark.parametrize(
    "path, method, status, response_name",
    [
        ("/items", "post", "400", "ItemCreationBadRequest"),
        ("/items", "post", "409", "IdempotencyConflict"),
        ("/items", "post", "415", "UnsupportedMediaType"),
        ("/items", "post", "503", "IdempotencyCapacityExceeded"),
        ("/items/{item_id}", "get", "404", "NotFound"),
        ("/items/{item_id}", "put", "400", "BadRequest"),
        ("/items/{item_id}", "put", "404", "NotFound"),
        ("/items/{item_id}", "put", "415", "UnsupportedMediaType"),
        ("/items/{item_id}", "patch", "400", "BadRequest"),
        ("/items/{item_id}", "patch", "404", "NotFound"),
        ("/items/{item_id}", "patch", "415", "UnsupportedMediaType"),
        ("/items/{item_id}", "delete", "404", "NotFound"),
    ],
)
def test_operation_error_response_mapping(
    specification,
    path,
    method,
    status,
    response_name,
):
    response = specification["paths"][path][method][
        "responses"
    ][status]

    assert response == {
        "$ref": f"#/components/responses/{response_name}"
    }
