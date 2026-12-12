import pytest
import requests
from werkzeug.datastructures import Headers

from exercises.api_testing.service import create_app


ITEM = {"name": "Notebook", "quantity": 3, "status": "draft"}
KEY_HEADER = "Idempotency-Key"


@pytest.fixture
def client():
    return create_app().test_client()


def _post(client, key, payload=ITEM):
    headers = {} if key is None else {KEY_HEADER: key}
    return client.post("/items", json=payload, headers=headers)


def _assert_error(response, status, code):
    assert response.status_code == status
    body = response.get_json()
    assert set(body) == {"error"}
    assert set(body["error"]) == {"code", "message"}
    assert body["error"]["code"] == code
    assert body["error"]["message"]
    assert "Location" not in response.headers


def test_explicit_http_replay_returns_original_body_and_location(crud_client, openapi_validator):
    original = _post(crud_client, "training.create-1")
    reordered = {"status": "draft", "quantity": 3, "name": "Notebook"}
    replay = _post(crud_client, "training.create-1", reordered)
    conflict = _post(crud_client, "training.create-1", {**ITEM, "quantity": 4})

    for response in (original, replay):
        assert openapi_validator.assert_response(
            response, path="/items", method="POST", expected_status=201
        ) == {"id": 1, **ITEM}
        assert response.headers["Location"] == "/items/1"
    assert replay.content == original.content
    rejected = openapi_validator.assert_response(
        conflict, path="/items", method="POST", expected_status=409
    )
    assert rejected["error"]["code"] == "idempotency_conflict"
    assert crud_client.get("/items").json() == [{"id": 1, **ITEM}]
    assert _post(crud_client, "training.create-1").content == original.content


def test_live_invalid_key_has_documented_error(crud_client, openapi_validator):
    response = _post(crud_client, "first,second")

    assert openapi_validator.assert_response(
        response, path="/items", method="POST", expected_status=400
    ) == {"error": {"code": "invalid_idempotency_key", "message": "Idempotency-Key is invalid."}}
    assert crud_client.get("/items").json() == []


@pytest.mark.parametrize(
    "key",
    [
        pytest.param("", id="empty"),
        pytest.param(" key", id="leading-space"),
        pytest.param("key ", id="trailing-space"),
        pytest.param("first\tsecond", id="tab"),
        pytest.param("key/invalid", id="unsupported-character"),
        pytest.param("caf\u00e9", id="non-ascii"),
        pytest.param("k" * 129, id="too-long"),
    ],
)
def test_invalid_header_neither_allocates_an_id_nor_changes_items(client, key):
    response = _post(client, key)
    _assert_error(response, 400, "invalid_idempotency_key")

    assert client.get("/items").get_json() == []
    assert _post(client, "valid").get_json() == {"id": 1, **ITEM}


def test_duplicate_key_values_visible_to_wsgi_are_rejected(client):
    headers = Headers([(KEY_HEADER, "one"), (KEY_HEADER, "two")])
    response = client.post("/items", json=ITEM, headers=headers)

    _assert_error(response, 400, "invalid_idempotency_key")
    assert client.get("/items").get_json() == []


def test_key_length_boundaries_and_case_sensitive_identity(client):
    max_length_key = "Aa0_.-" + "k" * 122

    for item_id, key in enumerate(("K", "k", max_length_key), start=1):
        created = _post(client, key)
        assert created.status_code == 201
        assert created.get_json() == {"id": item_id, **ITEM}
    assert _post(client, max_length_key).get_json() == {"id": 3, **ITEM}
    assert len(client.get("/items").get_json()) == 3


def test_invalid_payload_does_not_reserve_key_or_consume_an_id(client):
    invalid = {**ITEM, "quantity": -1}
    _assert_error(_post(client, "available", invalid), 400, "invalid_payload")

    created = _post(client, "available")
    assert created.status_code == 201
    assert created.get_json() == {"id": 1, **ITEM}
    _assert_error(_post(client, "available", invalid), 400, "invalid_payload")
    assert _post(client, "available").data == created.data
    assert _post(client, None).get_json() == {"id": 2, **ITEM}


def test_replay_survives_update_and_deletion_without_restoring_the_item(client):
    original = _post(client, "stable")
    path = original.headers["Location"]
    updated = client.patch(path, json={"status": "ready"})
    assert updated.status_code == 200
    assert updated.get_json() == {"id": 1, **ITEM, "status": "ready"}

    replay = client.post(
        "/items", data='\n { "status": "draft", "quantity": 3, "name": "Notebook" }\n',
        content_type="application/json", headers={KEY_HEADER: "stable"},
    )
    assert replay.status_code == 201
    assert replay.data == original.data
    assert replay.headers["Location"] == path
    assert client.get(path).get_json() == updated.get_json()

    assert client.delete(path).status_code == 204
    replay = _post(client, "stable")
    assert replay.status_code == 201
    assert replay.data == original.data
    assert replay.headers["Location"] == path
    assert client.get(path).status_code == 404
    assert client.get("/items").get_json() == []


def test_same_key_can_be_used_independently_in_two_app_instances(client):
    second_client = create_app().test_client()
    alternate = {**ITEM, "name": "Planner"}

    first = _post(client, "shared")
    second = _post(second_client, "shared", alternate)

    assert first.status_code == second.status_code == 201
    assert client.get("/items").get_json() == [{"id": 1, **ITEM}]
    assert second_client.get("/items").get_json() == [{"id": 1, **alternate}]


def test_capacity_rejects_new_keys_but_preserves_replays_conflicts_and_unkeyed_creation(
    client, openapi_validator
):
    first = _post(client, "first")
    assert first.status_code == 201
    for item_id in range(2, 1025):
        response = _post(client, f"key-{item_id}")
        assert response.status_code == 201
        assert response.headers["Location"] == f"/items/{item_id}"

    exhausted = _post(client, "overflow")
    _assert_error(exhausted, 503, "idempotency_capacity_exceeded")
    # Use Flask's in-process response to test the capacity boundary without 1024 HTTP round trips.
    contract_response = requests.Response()
    contract_response.status_code = exhausted.status_code
    contract_response.headers.update(exhausted.headers)
    contract_response._content = exhausted.data
    assert openapi_validator.assert_response(
        contract_response, path="/items", method="POST", expected_status=503
    )["error"]["code"] == "idempotency_capacity_exceeded"

    replay = _post(client, "first")
    assert replay.status_code == 201
    assert replay.data == first.data
    assert replay.headers["Location"] == "/items/1"
    _assert_error(_post(client, "first", {**ITEM, "quantity": 4}), 409, "idempotency_conflict")
    unkeyed = _post(client, None)
    assert unkeyed.status_code == 201
    assert unkeyed.get_json() == {"id": 1025, **ITEM}
    assert client.get("/items").get_json() == [
        {"id": item_id, **ITEM} for item_id in range(1, 1026)
    ]
