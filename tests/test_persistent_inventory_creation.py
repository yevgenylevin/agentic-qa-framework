import json
from contextlib import closing

import pytest


def _assert_created(response, item_id, payload):
    assert response.status_code == 201
    assert response.headers["Location"] == f"/items/{item_id}"
    assert response.json() == {"id": item_id, **payload}


def _inventory_rows(connection):
    with closing(connection.execute("""
        SELECT id, name, quantity, status, typeof(quantity)
        FROM inventory
        ORDER BY id
    """)) as cursor:
        return cursor.fetchall()


def _idempotency_rows(connection):
    with closing(connection.execute("""
        SELECT request_key, original_response
        FROM inventory_idempotency
        ORDER BY request_key
    """)) as cursor:
        return cursor.fetchall()


@pytest.mark.parametrize(
    ("quantity", "stored_quantity", "storage_class"),
    [
        pytest.param(0, 0, "integer", id="zero"),
        pytest.param(
            9_223_372_036_854_775_807,
            9_223_372_036_854_775_807,
            "integer",
            id="signed-64-bit-maximum",
        ),
        pytest.param(
            9_223_372_036_854_775_808,
            "9223372036854775808",
            "text",
            id="first-integer-above-signed-64-bit-maximum",
        ),
    ],
)
def test_creation_preserves_quantity_at_storage_boundaries(
    persistent_inventory_client, inventory_database_observer, quantity, stored_quantity, storage_class
):
    payload = {"name": "Spare parts", "quantity": quantity, "status": "ready"}

    response = persistent_inventory_client.post("/items", json=payload)

    _assert_created(response, 1, payload)
    assert type(response.json()["quantity"]) is int
    assert _inventory_rows(inventory_database_observer) == [
        (1, "Spare parts", stored_quantity, "ready", storage_class),
    ]


def test_identical_unkeyed_creations_commit_distinct_rows_with_literal_text(
    persistent_inventory_client, inventory_database_observer
):
    name = "Café 東京 — O'Neil's \"parts\"\nSELECT quantity FROM inventory"
    status = "réservé\\backorder_50%"
    payload = {"name": name, "quantity": 7, "status": status}

    first = persistent_inventory_client.post("/items", json=payload)
    _assert_created(first, 1, payload)
    assert _inventory_rows(inventory_database_observer) == [
        (1, name, 7, status, "integer"),
    ]

    second = persistent_inventory_client.post("/items", json=payload)
    _assert_created(second, 2, payload)
    assert _inventory_rows(inventory_database_observer) == [
        (1, name, 7, status, "integer"),
        (2, name, 7, status, "integer"),
    ]
    assert _idempotency_rows(inventory_database_observer) == []


def test_keyed_replay_preserves_both_committed_inventory_and_idempotency_rows(
    persistent_inventory_client, inventory_database_observer
):
    first_payload = {"name": "Notebook", "quantity": 5, "status": "ready"}
    first_headers = {"Idempotency-Key": "notebook-order"}
    second_payload = {"name": "Pencil", "quantity": 2, "status": "draft"}
    second_headers = {"Idempotency-Key": "pencil-order"}

    first = persistent_inventory_client.post("/items", json=first_payload, headers=first_headers)
    _assert_created(first, 1, first_payload)
    assert _inventory_rows(inventory_database_observer) == [
        (1, "Notebook", 5, "ready", "integer"),
    ]
    assert [(key, json.loads(body)) for key, body in _idempotency_rows(inventory_database_observer)] == [
        ("notebook-order", {"id": 1, "name": "Notebook", "quantity": 5, "status": "ready"}),
    ]

    second = persistent_inventory_client.post("/items", json=second_payload, headers=second_headers)
    _assert_created(second, 2, second_payload)
    expected_inventory = [
        (1, "Notebook", 5, "ready", "integer"),
        (2, "Pencil", 2, "draft", "integer"),
    ]
    assert _inventory_rows(inventory_database_observer) == expected_inventory
    committed_idempotency = _idempotency_rows(inventory_database_observer)
    assert [(key, json.loads(body)) for key, body in committed_idempotency] == [
        ("notebook-order", {"id": 1, "name": "Notebook", "quantity": 5, "status": "ready"}),
        ("pencil-order", {"id": 2, "name": "Pencil", "quantity": 2, "status": "draft"}),
    ]

    replay = persistent_inventory_client.post("/items", json=first_payload, headers=first_headers)
    _assert_created(replay, 1, first_payload)
    assert _inventory_rows(inventory_database_observer) == expected_inventory
    assert _idempotency_rows(inventory_database_observer) == committed_idempotency
