from concurrent.futures import ThreadPoolExecutor

from flask import Flask
import pytest

from exercises.api_testing import service


ITEM_FIELDS = {
    "name": "notebook",
    "quantity": 3,
    "status": "draft",
}


def _create_app() -> Flask:
    factory = getattr(service, "create_app", None)
    assert callable(factory), "service.create_app() must be available"
    app = factory()
    assert isinstance(app, Flask)
    return app


@pytest.fixture
def app() -> Flask:
    return _create_app()


@pytest.fixture
def client(app):
    return app.test_client()


def _post_item(client, payload=None):
    return client.post(
        "/items",
        json=ITEM_FIELDS.copy() if payload is None else payload,
    )


def _assert_item_representation(item) -> dict[str, object]:
    assert isinstance(item, dict)
    assert set(item) == {"id", "name", "quantity", "status"}
    assert type(item["id"]) is int
    assert item["id"] > 0
    assert isinstance(item["name"], str)
    assert item["name"].strip()
    assert type(item["quantity"]) is int
    assert item["quantity"] >= 0
    assert isinstance(item["status"], str)
    assert item["status"].strip()
    return item


def _create_item(client, payload=None) -> dict[str, object]:
    response = _post_item(client, payload)
    assert response.status_code == 201
    return _assert_item_representation(response.get_json())


def _assert_error_envelope(response) -> dict[str, str]:
    body = response.get_json()
    assert isinstance(body, dict)
    error = body.get("error")
    assert isinstance(error, dict)
    assert isinstance(error.get("code"), str)
    assert error["code"].strip()
    assert isinstance(error.get("message"), str)
    assert error["message"].strip()
    return error


def test_module_level_app_remains_available():
    assert isinstance(service.app, Flask)


def test_factory_returns_independent_apps_with_empty_item_stores():
    first_app = _create_app()
    second_app = _create_app()
    first_client = first_app.test_client()
    second_client = second_app.test_client()

    assert first_app is not second_app
    assert first_client.get("/items").get_json() == []
    assert second_client.get("/items").get_json() == []

    created = _post_item(first_client)
    assert created.status_code == 201
    item = _assert_item_representation(created.get_json())
    item_id = item["id"]

    assert first_client.get(f"/items/{item_id}").status_code == 200
    assert second_client.get("/items").get_json() == []
    assert second_client.get(f"/items/{item_id}").status_code == 404

    third_client = _create_app().test_client()
    assert third_client.get("/items").get_json() == []


def test_get_collection_returns_items_sorted_by_id_and_get_returns_item(
    client,
):
    created_items = [_create_item(client) for _ in range(3)]
    expected_ids = sorted(item["id"] for item in created_items)

    collection = client.get("/items")

    assert collection.status_code == 200
    assert [item["id"] for item in collection.get_json()] == expected_ids

    item = created_items[1]
    response = client.get(f"/items/{item['id']}")
    assert response.status_code == 200
    assert response.get_json() == item


@pytest.mark.parametrize("quantity", [3, 0], ids=["positive", "zero"])
def test_post_returns_created_item_and_relative_location(client, quantity):
    payload = {
        "name": "  notebook  ",
        "quantity": quantity,
        "status": " ready ",
    }

    response = _post_item(client, payload)

    assert response.status_code == 201
    item = response.get_json()
    _assert_item_representation(item)
    assert type(item["id"]) is int
    assert item["id"] > 0
    assert item == {"id": item["id"], **payload}
    assert response.headers.get("Location") == f"/items/{item['id']}"


def test_put_replaces_all_mutable_fields_and_is_idempotent(client):
    original = _create_item(client)
    replacement = {
        "name": "planner",
        "quantity": 8,
        "status": "active",
    }

    first = client.put(f"/items/{original['id']}", json=replacement)
    second = client.put(f"/items/{original['id']}", json=replacement)
    expected = {"id": original["id"], **replacement}

    assert first.status_code == 200
    assert first.get_json() == expected
    assert second.status_code == 200
    assert second.get_json() == expected
    assert client.get(f"/items/{original['id']}").get_json() == expected


def test_patch_changes_only_supplied_fields_and_is_idempotent(client):
    original = _create_item(client)
    update = {"status": "active"}
    expected = {**original, **update}

    first = client.patch(f"/items/{original['id']}", json=update)
    second = client.patch(f"/items/{original['id']}", json=update)

    assert first.status_code == 200
    assert first.get_json() == expected
    assert second.status_code == 200
    assert second.get_json() == expected
    assert client.get(f"/items/{original['id']}").get_json() == expected


def test_delete_returns_empty_204_and_removes_item(client):
    item = _create_item(client)

    response = client.delete(f"/items/{item['id']}")

    assert response.status_code == 204
    assert response.get_data() == b""
    assert client.get(f"/items/{item['id']}").status_code == 404


@pytest.mark.parametrize(
    ("method", "payload"),
    [
        ("GET", None),
        ("PUT", ITEM_FIELDS),
        ("PATCH", {"status": "active"}),
        ("DELETE", None),
    ],
)
def test_missing_resources_return_consistent_json_errors(
    client,
    method,
    payload,
):
    original = _create_item(client)
    before = client.get("/items").get_json()
    response = client.open(
        "/items/987654",
        method=method,
        json=payload,
    )

    assert response.status_code == 404
    error = _assert_error_envelope(response)
    assert error["code"] == "not_found"
    assert client.get("/items").get_json() == before
    assert _create_item(client)["id"] == original["id"] + 1


@pytest.mark.parametrize("method", ["POST", "PUT"])
@pytest.mark.parametrize("missing_field", ["name", "quantity", "status"])
def test_post_and_put_require_all_mutable_fields(
    client,
    method,
    missing_field,
):
    item = _create_item(client)
    payload = ITEM_FIELDS.copy()
    del payload[missing_field]
    endpoint = (
        "/items"
        if method == "POST"
        else f"/items/{item['id']}"
    )
    before = client.get("/items").get_json()

    response = client.open(endpoint, method=method, json=payload)

    assert response.status_code == 400
    _assert_error_envelope(response)
    assert client.get("/items").get_json() == before
    assert _create_item(client)["id"] == item["id"] + 1


def test_patch_requires_a_non_empty_field_subset(client):
    item = _create_item(client)
    before = client.get("/items").get_json()

    response = client.patch(f"/items/{item['id']}", json={})

    assert response.status_code == 400
    _assert_error_envelope(response)
    assert client.get("/items").get_json() == before
    assert _create_item(client)["id"] == item["id"] + 1


@pytest.mark.parametrize(
    ("method", "payload"),
    [
        ("POST", {**ITEM_FIELDS, "id": 50}),
        ("PUT", {**ITEM_FIELDS, "id": 50}),
        ("PATCH", {"id": 50}),
        ("POST", {**ITEM_FIELDS, "unexpected": True}),
        ("PUT", {**ITEM_FIELDS, "unexpected": True}),
        ("PATCH", {"unexpected": True}),
        ("POST", ["not", "an", "object"]),
        ("PUT", "not an object"),
        ("PATCH", ["not", "an", "object"]),
        ("PATCH", {"name": "replacement", "quantity": True}),
    ],
)
def test_invalid_payloads_do_not_mutate_state_or_consume_ids(
    client,
    method,
    payload,
):
    original = _create_item(client)
    before = client.get("/items").get_json()
    endpoint = (
        "/items"
        if method == "POST"
        else f"/items/{original['id']}"
    )

    response = client.open(endpoint, method=method, json=payload)

    assert response.status_code == 400
    _assert_error_envelope(response)
    assert client.get("/items").get_json() == before

    next_item = _create_item(client)
    assert next_item["id"] == original["id"] + 1


@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH"])
@pytest.mark.parametrize(
    ("field", "invalid_value"),
    [
        ("name", ""),
        ("name", " \t "),
        ("name", 5),
        ("status", ""),
        ("status", " \t "),
        ("status", False),
        ("quantity", True),
        ("quantity", -1),
        ("quantity", 1.5),
        ("quantity", "3"),
    ],
)
def test_invalid_field_values_do_not_mutate_state_or_consume_ids(
    client,
    method,
    field,
    invalid_value,
):
    original = _create_item(client)
    before = client.get("/items").get_json()
    payload = (
        {field: invalid_value}
        if method == "PATCH"
        else {**ITEM_FIELDS, field: invalid_value}
    )
    endpoint = (
        "/items"
        if method == "POST"
        else f"/items/{original['id']}"
    )

    response = client.open(endpoint, method=method, json=payload)

    assert response.status_code == 400
    _assert_error_envelope(response)
    assert client.get("/items").get_json() == before
    assert _create_item(client)["id"] == original["id"] + 1


@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH"])
def test_malformed_json_does_not_mutate_state_or_consume_ids(
    client,
    method,
):
    original = _create_item(client)
    before = client.get("/items").get_json()
    endpoint = (
        "/items"
        if method == "POST"
        else f"/items/{original['id']}"
    )
    raw_body = '{"name":'

    response = client.open(
        endpoint,
        method=method,
        data=raw_body,
        content_type="application/json",
    )

    assert response.status_code == 400
    _assert_error_envelope(response)
    assert client.get("/items").get_json() == before
    assert _create_item(client)["id"] == original["id"] + 1


@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH"])
def test_non_json_content_returns_415_without_mutating_state(client, method):
    original = _create_item(client)
    before = client.get("/items").get_json()
    endpoint = (
        "/items"
        if method == "POST"
        else f"/items/{original['id']}"
    )

    response = client.open(
        endpoint,
        method=method,
        data='{"name":"notebook","quantity":3,"status":"draft"}',
        content_type="text/plain",
    )

    assert response.status_code == 415
    _assert_error_envelope(response)
    assert client.get("/items").get_json() == before
    assert _create_item(client)["id"] == original["id"] + 1


@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH"])
def test_json_null_body_is_rejected_without_mutating_state(client, method):
    original = _create_item(client)
    before = client.get("/items").get_json()
    endpoint = (
        "/items"
        if method == "POST"
        else f"/items/{original['id']}"
    )

    response = client.open(
        endpoint,
        method=method,
        data="null",
        content_type="application/json",
    )

    assert response.status_code == 400
    _assert_error_envelope(response)
    assert client.get("/items").get_json() == before
    assert _create_item(client)["id"] == original["id"] + 1


@pytest.mark.parametrize(
    ("method", "payload"),
    [
        ("PUT", {"name": "replacement"}),
        ("PATCH", {"quantity": True}),
    ],
)
def test_put_and_patch_validate_payload_before_resource_existence(
    client,
    method,
    payload,
):
    """Invalid payloads take precedence over a missing resource."""
    response = client.open(
        "/items/987654",
        method=method,
        json=payload,
    )

    assert response.status_code == 400
    error = _assert_error_envelope(response)
    assert error["code"] == "invalid_payload"
    assert client.get("/items").get_json() == []


def test_crud_routing_errors_are_json_without_changing_legacy_errors(client):
    crud_not_found = client.get("/items/not-an-id")
    assert crud_not_found.status_code == 404
    assert _assert_error_envelope(crud_not_found)["code"] == "not_found"

    crud_method_not_allowed = client.post("/items/1")
    assert crud_method_not_allowed.status_code == 405
    _assert_error_envelope(crud_method_not_allowed)
    assert "GET" in crud_method_not_allowed.headers["Allow"]

    legacy_not_found = client.get("/legacy-missing")
    assert legacy_not_found.status_code == 404
    assert legacy_not_found.content_type == "text/html; charset=utf-8"
    assert legacy_not_found.get_json(silent=True) is None

    legacy_method_not_allowed = client.post("/health")
    assert legacy_method_not_allowed.status_code == 405
    assert (
        legacy_method_not_allowed.content_type
        == "text/html; charset=utf-8"
    )
    assert legacy_method_not_allowed.get_json(silent=True) is None
    assert set(legacy_method_not_allowed.headers["Allow"].split(", ")) == {
        "GET",
        "HEAD",
        "OPTIONS",
    }


@pytest.mark.parametrize(
    ("method", "endpoint", "required_methods"),
    [
        ("POST", "/items/{item_id}", {"GET", "PUT", "PATCH", "DELETE"}),
        ("DELETE", "/items", {"GET", "POST"}),
    ],
)
def test_unsupported_methods_return_json_405_with_allow_header(
    client,
    method,
    endpoint,
    required_methods,
):
    item = _create_item(client)
    before = client.get("/items").get_json()
    endpoint = endpoint.format(item_id=item["id"])
    response = client.open(endpoint, method=method)

    assert response.status_code == 405
    _assert_error_envelope(response)
    allowed_methods = {
        method.strip()
        for method in response.headers["Allow"].split(",")
    }
    assert required_methods <= allowed_methods
    assert client.get("/items").get_json() == before
    assert _create_item(client)["id"] == item["id"] + 1


def test_ids_increase_and_deleted_ids_are_not_reused(client):
    first = _create_item(client)
    second = _create_item(client)

    assert first["id"] > 0
    assert second["id"] > first["id"]

    assert client.delete(f"/items/{first['id']}").status_code == 204
    third = _create_item(client)

    assert third["id"] > second["id"]
    assert third["id"] != first["id"]


def test_repeated_posts_create_separate_resources(client):
    first = _create_item(client)
    second = _create_item(client)

    assert first["id"] != second["id"]
    assert len(client.get("/items").get_json()) == 2


def test_concurrent_posts_allocate_unique_ids_with_separate_clients(app):
    def create_item(index: int):
        with app.test_client() as thread_client:
            return _post_item(
                thread_client,
                {
                    **ITEM_FIELDS,
                    "name": f"notebook-{index}",
                },
            )

    with ThreadPoolExecutor(max_workers=8) as executor:
        responses = list(executor.map(create_item, range(24)))

    assert all(response.status_code == 201 for response in responses)
    response_items = [
        _assert_item_representation(response.get_json())
        for response in responses
    ]
    item_ids = [item["id"] for item in response_items]
    assert all(type(item_id) is int and item_id > 0 for item_id in item_ids)
    assert len(set(item_ids)) == len(item_ids)
    persisted_items = app.test_client().get("/items").get_json()
    assert len(persisted_items) == len(item_ids)
    assert {
        item["id"]: item
        for item in persisted_items
    } == {
        item["id"]: item
        for item in response_items
    }
