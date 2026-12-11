import copy

import pytest

from exercises.api_testing.error_contract_validator import (
    ErrorContractValidator,
)
from exercises.api_testing.json_schema_validator import (
    SchemaValidationError,
)
from exercises.api_testing.semantic_validator import (
    SemanticConfigurationError,
    SemanticValidationError,
)


@pytest.fixture
def validator():
    return ErrorContractValidator()


def error_payload(
    code="invalid_payload",
    message="Invalid request.",
):
    return {
        "error": {
            "code": code,
            "message": message,
        },
    }


@pytest.mark.parametrize(
    "status,code",
    [
        (400, "invalid_json"),
        (400, "invalid_payload"),
        (404, "not_found"),
        (405, "method_not_allowed"),
        (415, "unsupported_media_type"),
    ],
)
def test_valid_error_contract(validator, status, code):
    assert validator.validate(
        status,
        error_payload(code),
        expected_status=status,
        expected_code=code,
    ) == ()


def test_exact_message_match(validator):
    assert validator.validate(
        400,
        error_payload(),
        expected_status=400,
        expected_code="invalid_payload",
        expected_message="Invalid request.",
    ) == ()


@pytest.mark.parametrize(
    "payload",
    [
        None,
        [],
        {},
        {"error": None},
        {"error": []},
        {"error": {"message": "Invalid"}},
        {"error": {"code": "invalid_payload"}},
        error_payload(code=400),
        error_payload(code=""),
        error_payload(message=42),
        error_payload(message=""),
        {**error_payload(), "extra": True},
        {"error": {
            "code": "invalid_payload",
            "message": "Invalid",
            "extra": True,
        }},
    ],
)
def test_structural_validation_prerequisite(
    validator, payload
):
    with pytest.raises(SchemaValidationError):
        validator.validate(
            400,
            payload,
            expected_status=400,
            expected_code="invalid_payload",
        )


@pytest.mark.parametrize(
    "overrides",
    [
        {"expected_status": 200},
        {"expected_status": 500},
        {"expected_status": 401},
        {"expected_status": 400.0},
        {"expected_status": True},
        {"expected_status": "400"},
        {"expected_code": "unknown"},
        {"expected_code": ""},
        {"expected_code": None},
        {"expected_code": "not_found"},
        {"expected_message": "   "},
        {"expected_message": 42},
    ],
)
def test_invalid_configuration(validator, overrides):
    expectations = {
        "expected_status": 400,
        "expected_code": "invalid_payload",
        **overrides,
    }

    with pytest.raises(SemanticConfigurationError):
        validator.validate(
            400,
            error_payload(),
            **expectations,
        )


def test_configuration_error_precedence(validator):
    with pytest.raises(SemanticConfigurationError):
        validator.validate(
            400,
            None,
            expected_status=404,
            expected_code="invalid_payload",
        )


@pytest.mark.parametrize(
    "actual_status,expected_codes",
    [
        (200, ["status_mismatch", "code_status_mismatch"]),
        (500, ["status_mismatch", "code_status_mismatch"]),
        (404, ["status_mismatch", "code_status_mismatch"]),
        (400.0, ["status_mismatch"]),
        ("400", ["status_mismatch"]),
        (True, ["status_mismatch"]),
    ],
)
def test_actual_status_mismatch(
    validator, actual_status, expected_codes
):
    violations = validator.validate(
        actual_status,
        error_payload(),
        expected_status=400,
        expected_code="invalid_payload",
    )

    assert [v.code for v in violations] == expected_codes
    assert violations[0].path == ("status_code",)


@pytest.mark.parametrize("field", ["code", "message"])
@pytest.mark.parametrize("value", ["   ", "\t\n"])
def test_non_blank_error_fields(validator, field, value):
    payload = error_payload()
    payload["error"][field] = value

    violations = validator.validate(
        400,
        payload,
        expected_status=400,
        expected_code="invalid_payload",
        expected_message="Invalid request.",
    )

    assert len(violations) == 1
    assert violations[0].path == ("error", field)
    assert violations[0].code == "non_blank"


@pytest.mark.parametrize(
    "actual_code",
    ["unknown", "INVALID_PAYLOAD"],
)
def test_unknown_error_code(validator, actual_code):
    violations = validator.validate(
        400,
        error_payload(actual_code),
        expected_status=400,
        expected_code="invalid_payload",
    )

    assert len(violations) == 1
    assert violations[0].path == ("error", "code")
    assert violations[0].code == "unknown_code"


def test_wrong_code_for_same_status(validator):
    violations = validator.validate(
        400,
        error_payload("invalid_json"),
        expected_status=400,
        expected_code="invalid_payload",
    )

    assert len(violations) == 1
    assert violations[0].code == "code_mismatch"
    assert violations[0].path == ("error", "code")


def test_recognized_code_with_wrong_status(validator):
    violations = validator.validate(
        400,
        error_payload("not_found"),
        expected_status=400,
        expected_code="invalid_payload",
    )

    assert [v.code for v in violations] == [
        "code_status_mismatch",
        "code_mismatch",
    ]


def test_message_mismatch(validator):
    violations = validator.validate(
        400,
        error_payload(message="SENSITIVE_ACTUAL"),
        expected_status=400,
        expected_code="invalid_payload",
        expected_message="SENSITIVE_EXPECTED",
    )

    assert len(violations) == 1
    assert violations[0].path == ("error", "message")
    assert violations[0].code == "message_mismatch"
    assert "SENSITIVE_ACTUAL" not in violations[0].message
    assert "SENSITIVE_EXPECTED" not in violations[0].message


def test_multiple_violations_in_fixed_order(validator):
    payload = error_payload(
        "unsupported_media_type",
        "Unexpected message.",
    )

    expectations = {
        "expected_status": 400,
        "expected_code": "invalid_payload",
        "expected_message": "Invalid request.",
    }

    first = validator.validate(
        404, payload, **expectations
    )

    second = validator.validate(
        404, payload, **expectations
    )

    assert isinstance(first, tuple)
    assert first == second

    assert [v.code for v in first] == [
        "status_mismatch",
        "code_status_mismatch",
        "code_mismatch",
        "message_mismatch",
    ]


def test_assert_valid_success(validator):
    assert validator.assert_valid(
        400,
        error_payload(),
        expected_status=400,
        expected_code="invalid_payload",
    ) is None


def test_assert_valid_semantic_failure(validator):
    payload = error_payload("invalid_json")

    expectations = {
        "expected_status": 400,
        "expected_code": "invalid_payload",
    }

    with pytest.raises(SemanticValidationError) as exc_info:
        validator.assert_valid(
            400, payload, **expectations
        )

    assert exc_info.value.violations == validator.validate(
        400, payload, **expectations
    )


def test_assert_valid_configuration_failure(validator):
    with pytest.raises(SemanticConfigurationError):
        validator.assert_valid(
            400,
            error_payload(),
            expected_status=404,
            expected_code="invalid_payload",
        )


def test_assert_valid_structural_failure(validator):
    with pytest.raises(SchemaValidationError):
        validator.assert_valid(
            400,
            {},
            expected_status=400,
            expected_code="invalid_payload",
        )


def test_reuse_and_mutation_isolation(validator):
    payload = error_payload()
    original = copy.deepcopy(payload)

    expectations = {
        "expected_status": 400,
        "expected_code": "invalid_payload",
    }

    assert validator.validate(
        400, payload, **expectations
    ) == ()

    assert validator.validate(
        500, payload, **expectations
    )

    assert validator.validate(
        400, payload, **expectations
    ) == ()

    assert payload == original


def make_response(status=400, body=None, media_type="application/json"):
    import json

    import requests

    response = requests.Response()
    response.status_code = status
    response.encoding = "utf-8"

    if media_type is not None:
        response.headers["Content-Type"] = media_type

    if body is None:
        body = json.dumps(error_payload()).encode("utf-8")

    response._content = body

    return response


@pytest.mark.parametrize(
    "media_type",
    [
        "application/json",
        "application/json; charset=utf-8",
        "Application/JSON",
    ],
)
def test_assert_response_success(validator, media_type):
    response = make_response(media_type=media_type)

    assert validator.assert_response(
        response,
        expected_status=400,
        expected_code="invalid_payload",
        expected_message="Invalid request.",
    ) is None


@pytest.mark.parametrize(
    "media_type",
    [
        None,
        "text/html",
        "application/problem+json",
    ],
)
def test_response_wrong_content_type(validator, media_type):
    response = make_response(media_type=media_type)

    with pytest.raises(AssertionError, match="content type"):
        validator.assert_response(
            response,
            expected_status=400,
            expected_code="invalid_payload",
        )


@pytest.mark.parametrize(
    "body",
    [
        b"",
        b'{"error":',
        b"<html>Internal error</html>",
    ],
)
def test_response_invalid_json(validator, body):
    from exercises.api_testing.response_processing import (
        InvalidJsonError,
    )

    response = make_response(body=body)

    with pytest.raises(InvalidJsonError):
        validator.assert_response(
            response,
            expected_status=400,
            expected_code="invalid_payload",
        )


@pytest.mark.parametrize("body", [b"null", b"{}"])
def test_response_invalid_envelope(validator, body):
    response = make_response(body=body)

    with pytest.raises(SchemaValidationError):
        validator.assert_response(
            response,
            expected_status=400,
            expected_code="invalid_payload",
        )


def test_response_status_precedes_body_processing(validator):
    response = make_response(
        status=500,
        body=b"<html>Internal error</html>",
        media_type="text/html",
    )

    with pytest.raises(AssertionError, match="status"):
        validator.assert_response(
            response,
            expected_status=400,
            expected_code="invalid_payload",
        )


def test_response_invalid_status_type(validator):
    response = make_response(status=400.0)

    with pytest.raises(AssertionError, match="status"):
        validator.assert_response(
            response,
            expected_status=400,
            expected_code="invalid_payload",
        )


def test_response_wrong_error_code(validator):
    response = make_response(
        body=(
            b'{"error":{"code":"invalid_json",'
            b'"message":"Invalid request."}}'
        ),
    )

    with pytest.raises(SemanticValidationError) as exc_info:
        validator.assert_response(
            response,
            expected_status=400,
            expected_code="invalid_payload",
        )

    assert exc_info.value.violations[0].code == "code_mismatch"


def test_response_wrong_message(validator):
    response = make_response()

    with pytest.raises(SemanticValidationError) as exc_info:
        validator.assert_response(
            response,
            expected_status=400,
            expected_code="invalid_payload",
            expected_message="Different message.",
        )

    assert exc_info.value.violations[0].code == "message_mismatch"


def test_response_configuration_precedence(validator):
    response = make_response(
        status=500,
        body=b"invalid JSON",
        media_type="text/html",
    )

    with pytest.raises(SemanticConfigurationError):
        validator.assert_response(
            response,
            expected_status=404,
            expected_code="invalid_payload",
        )


@pytest.fixture
def flask_client():
    from exercises.api_testing.service import create_app

    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def adapt_flask_response(response):
    return make_response(
        status=response.status_code,
        body=response.get_data(),
        media_type=response.headers.get("Content-Type"),
    )


@pytest.mark.parametrize(
    "method,path,kwargs,expected_status,expected_code",
    [
        (
            "POST",
            "/items",
            {
                "json": {
                    "name": "Keyboard",
                    "quantity": -1,
                    "status": "active",
                },
            },
            400,
            "invalid_payload",
        ),
        (
            "POST",
            "/items",
            {
                "data": '{"name":',
                "content_type": "application/json",
            },
            400,
            "invalid_json",
        ),
        (
            "GET",
            "/items/999",
            {},
            404,
            "not_found",
        ),
        (
            "DELETE",
            "/items",
            {},
            405,
            "method_not_allowed",
        ),
        (
            "POST",
            "/items",
            {
                "data": "invalid content",
                "content_type": "text/plain",
            },
            415,
            "unsupported_media_type",
        ),
        (
            "PATCH",
            "/items/999",
            {"json": {}},
            400,
            "invalid_payload",
        ),
    ],
)
def test_flask_error_contract_integration(
    validator,
    flask_client,
    method,
    path,
    kwargs,
    expected_status,
    expected_code,
):
    response = flask_client.open(
        path,
        method=method,
        **kwargs,
    )

    validator.assert_response(
        adapt_flask_response(response),
        expected_status=expected_status,
        expected_code=expected_code,
    )

    assert flask_client.get("/items").get_json() == []


def test_rejected_patch_preserves_resource(
    validator, flask_client
):
    from exercises.api_testing.semantic_validator import (
        ItemSemanticValidator,
    )

    created = flask_client.post(
        "/items",
        json={
            "name": "Keyboard",
            "quantity": 5,
            "status": "active",
        },
    )

    assert created.status_code == 201

    before = created.get_json()
    path = f"/items/{before['id']}"

    rejected = flask_client.patch(
        path,
        json={
            "quantity": -1,
            "name": "Mouse",
        },
    )

    validator.assert_response(
        adapt_flask_response(rejected),
        expected_status=400,
        expected_code="invalid_payload",
        expected_message=(
            "quantity must be a non-negative integer."
        ),
    )

    retrieved = flask_client.get(path)

    assert retrieved.status_code == 200

    ItemSemanticValidator().assert_valid(
        retrieved.get_json(),
        expected_id=before["id"],
        expected_fields={
            field: before[field]
            for field in ("name", "quantity", "status")
        },
    )


def test_real_response_wrong_expected_code(
    validator, flask_client
):
    response = flask_client.post(
        "/items",
        json={},
    )

    with pytest.raises(SemanticValidationError) as exc_info:
        validator.assert_response(
            adapt_flask_response(response),
            expected_status=400,
            expected_code="invalid_json",
        )

    assert [
        v.code for v in exc_info.value.violations
    ] == ["code_mismatch"]
