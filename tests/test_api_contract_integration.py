import copy
import json
from pathlib import Path

import pytest
import requests

from exercises.api_testing.error_contract_validator import (
    ErrorContractValidator,
)
from exercises.api_testing.json_schema_validator import (
    SchemaValidationError,
)
from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.openapi_response_validator import (
    OpenApiResponseValidator,
)
from exercises.api_testing.semantic_validator import (
    ItemSemanticValidator,
    SemanticValidationError,
)
from exercises.file_handling.yaml_strict_parser import (
    parse_configuration,
)


SPECIFICATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "exercises"
    / "api_testing"
    / "openapi.yaml"
)

COLLECTION_PATH = "/items"
RESOURCE_PATH = "/items/{item_id}"


@pytest.fixture
def openapi_validator() -> OpenApiResponseValidator:
    specification = parse_configuration(
        SPECIFICATION_PATH.read_text(encoding="utf-8")
    )
    return OpenApiResponseValidator(specification)


@pytest.fixture
def semantic_validator() -> ItemSemanticValidator:
    return ItemSemanticValidator()


def test_live_crud_response_contracts(
    crud_client: HttpClient,
    openapi_validator: OpenApiResponseValidator,
    semantic_validator: ItemSemanticValidator,
):
    client = crud_client

    # Initial collection contract.
    initial_items = openapi_validator.assert_response(
        client.get(COLLECTION_PATH),
        path=COLLECTION_PATH,
        method="get",
        expected_status=200,
    )
    assert initial_items == []

    # Create resource.
    original_fields = {
        "name": "Keyboard",
        "quantity": 5,
        "status": "active",
    }

    create_response = client.post(
        COLLECTION_PATH,
        json=original_fields,
    )

    created = openapi_validator.assert_response(
        create_response,
        path=COLLECTION_PATH,
        method="post",
        expected_status=201,
    )

    semantic_validator.assert_valid(
        created,
        expected_fields=original_fields,
    )

    item_id = created["id"]
    item_url = f"/items/{item_id}"

    assert create_response.headers["Location"] == item_url

    # Retrieve resource.
    retrieved = openapi_validator.assert_response(
        client.get(item_url),
        path=RESOURCE_PATH,
        method="get",
        expected_status=200,
    )

    semantic_validator.assert_valid(
        retrieved,
        expected_id=item_id,
        expected_fields=original_fields,
    )

    # Replace resource.
    replacement_fields = {
        "name": "Mouse",
        "quantity": 12,
        "status": "inactive",
    }

    replaced = openapi_validator.assert_response(
        client.put(item_url, json=replacement_fields),
        path=RESOURCE_PATH,
        method="put",
        expected_status=200,
    )

    semantic_validator.assert_valid(
        replaced,
        expected_id=item_id,
        expected_fields=replacement_fields,
    )

    # Partially update resource.
    patch_fields = {"quantity": 20}

    expected_updated_fields = {
        **replacement_fields,
        **patch_fields,
    }

    updated = openapi_validator.assert_response(
        client.patch(item_url, json=patch_fields),
        path=RESOURCE_PATH,
        method="patch",
        expected_status=200,
    )

    semantic_validator.assert_valid(
        updated,
        expected_id=item_id,
        expected_fields=expected_updated_fields,
    )

    # Verify persisted collection state.
    items = openapi_validator.assert_response(
        client.get(COLLECTION_PATH),
        path=COLLECTION_PATH,
        method="get",
        expected_status=200,
    )

    assert len(items) == 1

    semantic_validator.assert_valid(
        items[0],
        expected_id=item_id,
        expected_fields=expected_updated_fields,
    )

    # Delete resource.
    deleted = openapi_validator.assert_response(
        client.delete(item_url),
        path=RESOURCE_PATH,
        method="delete",
        expected_status=204,
    )

    assert deleted is None

    # Verify final collection state.
    final_items = openapi_validator.assert_response(
        client.get(COLLECTION_PATH),
        path=COLLECTION_PATH,
        method="get",
        expected_status=200,
    )

    assert final_items == []


@pytest.fixture
def error_validator() -> ErrorContractValidator:
    return ErrorContractValidator()


@pytest.fixture
def existing_item(
    crud_client: HttpClient,
    openapi_validator: OpenApiResponseValidator,
    semantic_validator: ItemSemanticValidator,
):
    fields = {
        "name": "Original Item",
        "quantity": 10,
        "status": "active",
    }

    response = crud_client.post(
        COLLECTION_PATH,
        json=fields,
    )

    item = openapi_validator.assert_response(
        response,
        path=COLLECTION_PATH,
        method="post",
        expected_status=201,
    )

    semantic_validator.assert_valid(
        item,
        expected_fields=fields,
    )

    return item


@pytest.mark.parametrize("method", ["post", "put", "patch"])
@pytest.mark.parametrize(
    ("status", "code", "message"),
    [
        pytest.param(
            400,
            "invalid_json",
            "Request body must contain valid JSON.",
            id="invalid-json",
        ),
        pytest.param(
            400,
            "invalid_payload",
            "quantity must be a non-negative integer.",
            id="invalid-payload",
        ),
        pytest.param(
            415,
            "unsupported_media_type",
            "Request content must be JSON.",
            id="unsupported-media-type",
        ),
    ],
)
def test_live_rejected_write_contracts(
    crud_client: HttpClient,
    openapi_validator: OpenApiResponseValidator,
    error_validator: ErrorContractValidator,
    existing_item,
    method,
    status,
    code,
    message,
):
    item_url = f"/items/{existing_item['id']}"

    if method == "post":
        endpoint = COLLECTION_PATH
        contract_path = COLLECTION_PATH
    else:
        endpoint = item_url
        contract_path = RESOURCE_PATH

    invalid_fields = {
        "name": "Rejected Item",
        "quantity": -1,
        "status": "inactive",
    }

    if code == "invalid_json":
        # A JSON content type with no body is invalid JSON.
        response = crud_client.request(
            method.upper(),
            endpoint,
            headers={"Content-Type": "application/json"},
        )

    elif code == "invalid_payload":
        response = crud_client.request(
            method.upper(),
            endpoint,
            json=invalid_fields,
        )

    else:
        response = crud_client.request(
            method.upper(),
            endpoint,
            json=invalid_fields,
            headers={"Content-Type": "text/plain"},
        )

    payload = openapi_validator.assert_response(
        response,
        path=contract_path,
        method=method,
        expected_status=status,
    )

    error_validator.assert_valid(
        response.status_code,
        payload,
        expected_status=status,
        expected_code=code,
        expected_message=message,
    )

    # Failed writes must not change persisted state.
    items = openapi_validator.assert_response(
        crud_client.get(COLLECTION_PATH),
        path=COLLECTION_PATH,
        method="get",
        expected_status=200,
    )

    assert items == [existing_item]


@pytest.mark.parametrize(
    "method",
    ["get", "put", "patch", "delete"],
)
def test_live_missing_resource_contracts(
    crud_client: HttpClient,
    openapi_validator: OpenApiResponseValidator,
    error_validator: ErrorContractValidator,
    existing_item,
    method,
):
    missing_id = existing_item["id"] + 1
    endpoint = f"/items/{missing_id}"

    if method in ("put", "patch"):
        response = crud_client.request(
            method.upper(),
            endpoint,
            json={
                "name": "Missing Item",
                "quantity": 5,
                "status": "active",
            },
        )
    else:
        response = crud_client.request(
            method.upper(),
            endpoint,
        )

    payload = openapi_validator.assert_response(
        response,
        path=RESOURCE_PATH,
        method=method,
        expected_status=404,
    )

    error_validator.assert_valid(
        response.status_code,
        payload,
        expected_status=404,
        expected_code="not_found",
        expected_message="Item resource was not found.",
    )

    items = openapi_validator.assert_response(
        crud_client.get(COLLECTION_PATH),
        path=COLLECTION_PATH,
        method="get",
        expected_status=200,
    )

    assert items == [existing_item]


def test_live_unsupported_method_error_contract(
    crud_client: HttpClient,
    openapi_validator: OpenApiResponseValidator,
    error_validator: ErrorContractValidator,
    existing_item,
):
    response = crud_client.put(
        COLLECTION_PATH,
        json={
            "name": "Rejected Item",
            "quantity": 5,
            "status": "active",
        },
    )

    # Unsupported operations have no OpenAPI operation contract.
    error_validator.assert_response(
        response,
        expected_status=405,
        expected_code="method_not_allowed",
        expected_message=(
            "Method is not allowed for this item resource."
        ),
    )

    allowed_methods = {
        method.strip().upper()
        for method in response.headers["Allow"].split(",")
    }

    assert {"GET", "POST"} <= allowed_methods
    assert "PUT" not in allowed_methods

    items = openapi_validator.assert_response(
        crud_client.get(COLLECTION_PATH),
        path=COLLECTION_PATH,
        method="get",
        expected_status=200,
    )

    assert items == [existing_item]


def _copy_response_with_payload(
    response: requests.Response,
    payload,
) -> requests.Response:
    modified = copy.copy(response)
    modified.headers = response.headers.copy()
    modified._content = json.dumps(payload).encode("utf-8")
    modified.headers["Content-Length"] = str(
        len(modified.content)
    )
    return modified


def test_detect_live_structural_violation(
    crud_client: HttpClient,
    openapi_validator: OpenApiResponseValidator,
    existing_item,
):
    response = crud_client.get(
        f"/items/{existing_item['id']}"
    )

    original = openapi_validator.assert_response(
        response,
        path=RESOURCE_PATH,
        method="get",
        expected_status=200,
    )

    corrupted = _copy_response_with_payload(
        response,
        {**original, "quantity": "10"},
    )

    with pytest.raises(SchemaValidationError) as failure:
        openapi_validator.assert_response(
            corrupted,
            path=RESOURCE_PATH,
            method="get",
            expected_status=200,
        )

    assert any(
        violation.path == ("quantity",)
        and violation.keyword == "type"
        for violation in failure.value.violations
    )

    assert response.json() == existing_item


@pytest.mark.parametrize(
    ("field", "value", "expected_code"),
    [
        pytest.param(
            "quantity",
            10.0,
            "strict_integer",
            id="fractional-representation",
        ),
        pytest.param(
            "id",
            None,
            "id_mismatch",
            id="incorrect-resource-id",
        ),
    ],
)
def test_detect_live_semantic_violation(
    crud_client: HttpClient,
    openapi_validator: OpenApiResponseValidator,
    semantic_validator: ItemSemanticValidator,
    existing_item,
    field,
    value,
    expected_code,
):
    response = crud_client.get(
        f"/items/{existing_item['id']}"
    )

    original = openapi_validator.assert_response(
        response,
        path=RESOURCE_PATH,
        method="get",
        expected_status=200,
    )

    if field == "id":
        value = existing_item["id"] + 1

    corrupted = _copy_response_with_payload(
        response,
        {**original, field: value},
    )

    # The modified payload remains structurally valid.
    payload = openapi_validator.assert_response(
        corrupted,
        path=RESOURCE_PATH,
        method="get",
        expected_status=200,
    )

    with pytest.raises(SemanticValidationError) as failure:
        semantic_validator.assert_valid(
            payload,
            expected_id=existing_item["id"],
        )

    assert any(
        violation.path == (field,)
        and violation.code == expected_code
        for violation in failure.value.violations
    )

    assert response.json() == existing_item


def test_detect_live_error_contract_violation(
    crud_client: HttpClient,
    openapi_validator: OpenApiResponseValidator,
    error_validator: ErrorContractValidator,
):
    response = crud_client.post(
        COLLECTION_PATH,
        json={
            "name": "Rejected Item",
            "quantity": -1,
            "status": "active",
        },
    )

    original = openapi_validator.assert_response(
        response,
        path=COLLECTION_PATH,
        method="post",
        expected_status=400,
    )

    expected_message = (
        "quantity must be a non-negative integer."
    )

    error_validator.assert_valid(
        response.status_code,
        original,
        expected_status=400,
        expected_code="invalid_payload",
        expected_message=expected_message,
    )

    corrupted_payload = {
        "error": {
            **original["error"],
            "code": "invalid_json",
        }
    }

    corrupted = _copy_response_with_payload(
        response,
        corrupted_payload,
    )

    # Both error codes are permitted by the HTTP 400 schema.
    payload = openapi_validator.assert_response(
        corrupted,
        path=COLLECTION_PATH,
        method="post",
        expected_status=400,
    )

    # Only invalid_payload is correct for this request.
    with pytest.raises(SemanticValidationError):
        error_validator.assert_valid(
            corrupted.status_code,
            payload,
            expected_status=400,
            expected_code="invalid_payload",
            expected_message=expected_message,
        )

    assert response.json() == original

    items = openapi_validator.assert_response(
        crud_client.get(COLLECTION_PATH),
        path=COLLECTION_PATH,
        method="get",
        expected_status=200,
    )

    assert items == []
