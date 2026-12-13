import json
from contextlib import closing

from exercises.api_testing.service import create_app


ORIGINAL = {"name": "Notebook", "quantity": 5, "status": "draft"}
UNRELATED = {"name": "Pencil", "quantity": 2, "status": "ready"}
ORIGINAL_ROW = (1, "Notebook", 5, "draft", "integer")
UNRELATED_ROW = (2, "Pencil", 2, "ready", "integer")


def _inventory_rows(connection):
    with closing(connection.execute("""
        SELECT id, name, quantity, status, typeof(quantity)
        FROM inventory
        ORDER BY id
    """)) as cursor:
        return cursor.fetchall()


def _seed_inventory(client, *, headers=None):
    first = client.post("/items", json=ORIGINAL, headers=headers)
    assert first.status_code == 201
    assert first.json() == {"id": 1, **ORIGINAL}
    second = client.post("/items", json=UNRELATED)
    assert second.status_code == 201
    assert second.json() == {"id": 2, **UNRELATED}


def test_sequential_put_and_patch_commit_exact_values_across_reopening(
    persistent_inventory_app, inventory_database_path, inventory_database_observer, live_api_client
):
    with live_api_client(persistent_inventory_app) as client:
        _seed_inventory(client)
        assert _inventory_rows(inventory_database_observer) == [ORIGINAL_ROW, UNRELATED_ROW]

        replacement = {"name": "Journal", "quantity": 9_223_372_036_854_775_808, "status": "backorder"}
        replaced = client.put("/items/1", json=replacement)
        assert replaced.status_code == 200
        assert replaced.json() == {"id": 1, **replacement}
        assert type(replaced.json()["quantity"]) is int
        assert _inventory_rows(inventory_database_observer) == [
            (1, "Journal", "9223372036854775808", "backorder", "text"),
            UNRELATED_ROW,
        ]

        reduced = client.patch("/items/1", json={"quantity": 9_223_372_036_854_775_807})
        assert reduced.status_code == 200
        assert reduced.json() == {
            "id": 1, "name": "Journal", "quantity": 9_223_372_036_854_775_807, "status": "backorder",
        }
        assert _inventory_rows(inventory_database_observer) == [
            (1, "Journal", 9_223_372_036_854_775_807, "backorder", "integer"),
            UNRELATED_ROW,
        ]

        updated = client.patch("/items/1", json={"status": "ready"})
        expected_item = {
            "id": 1, "name": "Journal", "quantity": 9_223_372_036_854_775_807, "status": "ready",
        }
        assert updated.status_code == 200
        assert updated.json() == expected_item
        expected_rows = [(1, "Journal", 9_223_372_036_854_775_807, "ready", "integer"), UNRELATED_ROW]
        assert _inventory_rows(inventory_database_observer) == expected_rows

    with live_api_client(create_app(inventory_database_path=inventory_database_path)) as reopened:
        response = reopened.get("/items/1")
        assert response.status_code == 200
        assert response.json() == expected_item
    assert _inventory_rows(inventory_database_observer) == expected_rows


def test_delete_removes_only_target_row_and_survives_reopening(
    persistent_inventory_app, inventory_database_path, inventory_database_observer, live_api_client
):
    with live_api_client(persistent_inventory_app) as client:
        _seed_inventory(client)
        assert _inventory_rows(inventory_database_observer) == [ORIGINAL_ROW, UNRELATED_ROW]

        deleted = client.delete("/items/2")
        assert deleted.status_code == 204
        assert deleted.content == b""
        assert _inventory_rows(inventory_database_observer) == [ORIGINAL_ROW]
        assert client.get("/items/2").status_code == 404

    with live_api_client(create_app(inventory_database_path=inventory_database_path)) as reopened:
        assert reopened.get("/items/2").status_code == 404
        collection = reopened.get("/items")
        assert collection.status_code == 200
        assert collection.json() == [{"id": 1, **ORIGINAL}]
    assert _inventory_rows(inventory_database_observer) == [ORIGINAL_ROW]


def test_keyed_creation_replay_after_update_preserves_current_inventory(
    persistent_inventory_client, inventory_database_observer
):
    client = persistent_inventory_client
    headers = {"Idempotency-Key": "notebook-creation"}
    _seed_inventory(client, headers=headers)
    assert _inventory_rows(inventory_database_observer) == [ORIGINAL_ROW, UNRELATED_ROW]

    updated = client.patch("/items/1", json={"name": "Field notebook", "quantity": 12})
    assert updated.status_code == 200
    assert updated.json() == {"id": 1, "name": "Field notebook", "quantity": 12, "status": "draft"}
    expected_rows = [(1, "Field notebook", 12, "draft", "integer"), UNRELATED_ROW]
    assert _inventory_rows(inventory_database_observer) == expected_rows

    replay = client.post("/items", json=ORIGINAL, headers=headers)
    assert replay.status_code == 201
    assert replay.headers["Location"] == "/items/1"
    assert replay.json() == {"id": 1, **ORIGINAL}
    assert _inventory_rows(inventory_database_observer) == expected_rows
    with closing(inventory_database_observer.execute(
        "SELECT request_key, original_response FROM inventory_idempotency"
    )) as cursor:
        assert [(key, json.loads(body)) for key, body in cursor.fetchall()] == [
            ("notebook-creation", {"id": 1, "name": "Notebook", "quantity": 5, "status": "draft"}),
        ]

    fresh = client.post("/items", json={"name": "Eraser", "quantity": 3, "status": "ready"})
    assert fresh.status_code == 201
    assert fresh.headers["Location"] == "/items/3"
    assert fresh.json() == {"id": 3, "name": "Eraser", "quantity": 3, "status": "ready"}
    assert _inventory_rows(inventory_database_observer) == [
        *expected_rows, (3, "Eraser", 3, "ready", "integer"),
    ]
