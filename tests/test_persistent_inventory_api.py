import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from threading import Barrier

from flask import request

from exercises.api_testing.service import create_app


ITEM = {"name": "Straße's notebook", "quantity": 3, "status": "draft"}
ITEM_ROW = (1, "Straße's notebook", 3, "draft")


def _inventory_rows(connection):
    with closing(connection.execute(
        "SELECT id, name, quantity, status FROM inventory ORDER BY id"
    )) as cursor:
        return cursor.fetchall()


def test_new_database_has_empty_inventory_and_schema(
    persistent_inventory_client, inventory_database_observer
):
    response = persistent_inventory_client.get("/items")
    assert response.status_code == 200
    assert response.json() == []
    assert _inventory_rows(inventory_database_observer) == []
    with closing(inventory_database_observer.execute("""
        SELECT name FROM sqlite_schema
        WHERE type = 'table' AND name LIKE 'inventory%'
        ORDER BY name
    """)) as cursor:
        assert cursor.fetchall() == [("inventory",), ("inventory_idempotency",)]


def test_live_post_persists_data_and_is_visible_after_reopening(
    inventory_database_path, persistent_inventory_app, live_api_client, inventory_database_observer
):
    with live_api_client(persistent_inventory_app) as client:
        response = client.post("/items", json=ITEM)
        assert response.status_code == 201
        assert response.headers["Location"] == "/items/1"
        assert response.json() == {"id": 1, **ITEM}
        assert _inventory_rows(inventory_database_observer) == [ITEM_ROW]

    reopened = create_app(inventory_database_path=inventory_database_path)
    with live_api_client(reopened) as client:
        item = client.get("/items/1")
        assert item.status_code == 200
        assert item.json() == {"id": 1, **ITEM}
        page = client.get("/items/paginated", params={"name": "STRASSE", "limit": 1})
        assert page.status_code == 200
        assert page.json() == {
            "items": [{"id": 1, **ITEM}],
            "page": 1,
            "limit": 1,
            "total": 1,
            "total_pages": 1,
            "has_next": False,
            "has_previous": False,
        }
    assert _inventory_rows(inventory_database_observer) == [ITEM_ROW]


def test_separate_database_and_default_app_have_private_inventory(
    tmp_path, persistent_inventory_client, inventory_database_observer
):
    assert persistent_inventory_client.post("/items", json=ITEM).status_code == 201
    other_path = tmp_path / "other.sqlite3"
    for app in (create_app(), create_app(inventory_database_path=other_path)):
        with app.test_client() as client:
            assert client.get("/items").json == []
            response = client.post("/items", json={**ITEM, "quantity": 8})
            assert response.status_code == 201
            assert response.json == {"id": 1, **ITEM, "quantity": 8}
    assert _inventory_rows(inventory_database_observer) == [ITEM_ROW]
    with closing(sqlite3.connect(other_path, autocommit=True)) as other:
        assert _inventory_rows(other) == [(1, "Straße's notebook", 8, "draft")]


def test_idempotency_and_monotonic_ids_survive_reopening_after_deletion(
    persistent_inventory_client, inventory_database_path, inventory_database_observer
):
    headers = {"Idempotency-Key": "notebook-request"}
    assert persistent_inventory_client.post("/items", json=ITEM, headers=headers).status_code == 201
    assert persistent_inventory_client.delete("/items/1").status_code == 204

    with create_app(inventory_database_path=inventory_database_path).test_client() as reopened:
        replay = reopened.post("/items", json=ITEM, headers=headers)
        assert replay.status_code == 201
        assert replay.headers["Location"] == "/items/1"
        assert replay.json == {"id": 1, **ITEM}
        conflict = reopened.post("/items", json={**ITEM, "quantity": 8}, headers=headers)
        assert conflict.status_code == 409
        assert conflict.json == {"error": {
            "code": "idempotency_conflict",
            "message": "Idempotency-Key was used with a different payload.",
        }}
        assert _inventory_rows(inventory_database_observer) == []
        fresh = reopened.post("/items", json=ITEM)
        assert fresh.status_code == 201
        assert fresh.json == {"id": 2, **ITEM}
    assert _inventory_rows(inventory_database_observer) == [(2, *ITEM_ROW[1:])]


def test_sqlite_preserves_large_quantities_and_json_text_edges(
    persistent_inventory_app, inventory_database_observer
):
    quantity = 10**30
    payload = {"name": "\x00", "quantity": quantity, "status": "draft\ud800"}
    with persistent_inventory_app.test_client() as client:
        created = client.post("/items", json=payload)
        assert created.status_code == 201
        assert created.json == {"id": 1, **payload}
        assert client.get("/items/1").json == {"id": 1, **payload}
        updated = client.patch("/items/1", json={"quantity": quantity + 1})
        assert updated.status_code == 200
        assert updated.json == {"id": 1, **payload, "quantity": quantity + 1}
        missing = client.get(f"/items/{quantity}")
        assert missing.status_code == 404
        assert missing.json == {"error": {
            "code": "not_found",
            "message": "Item resource was not found.",
        }}
    assert _inventory_rows(inventory_database_observer) == [
        (1, "\x00", "1000000000000000000000000000001", b"draft\xed\xa0\x80")
    ]


def test_full_persisted_idempotency_store_still_allows_replay_and_unkeyed_posts(
    persistent_inventory_app, inventory_database_path, inventory_database_observer
):
    with persistent_inventory_app.test_client() as client:
        headers = {"Idempotency-Key": "original"}
        assert client.post("/items", json=ITEM, headers=headers).status_code == 201
        with closing(sqlite3.connect(inventory_database_path, autocommit=False)) as writer:
            with writer, closing(writer.executemany(
                "INSERT INTO inventory_idempotency (request_key, original_response) VALUES (?, ?)",
                (
                    (f"previous-{index}", json.dumps({"id": index + 2, **ITEM}))
                    for index in range(1023)
                ),
            )):
                pass

        rejected = client.post("/items", json=ITEM, headers={"Idempotency-Key": "new"})
        assert rejected.status_code == 503
        assert rejected.json == {"error": {
            "code": "idempotency_capacity_exceeded",
            "message": "Idempotency record capacity has been reached.",
        }}
        assert _inventory_rows(inventory_database_observer) == [ITEM_ROW]
        replay = client.post("/items", json=ITEM, headers=headers)
        assert replay.status_code == 201
        assert replay.json == {"id": 1, **ITEM}
        unkeyed = client.post("/items", json=ITEM)
        assert unkeyed.status_code == 201
        assert unkeyed.json == {"id": 2, **ITEM}


def test_concurrent_keyed_posts_across_apps_commit_one_item(
    persistent_inventory_app, inventory_database_path, inventory_database_observer
):
    second_app = create_app(inventory_database_path=inventory_database_path)
    barrier = Barrier(2, timeout=5)

    def synchronize_posts():
        if request.method == "POST":
            barrier.wait()

    for app in (persistent_inventory_app, second_app):
        app.before_request(synchronize_posts)

    def post(app):
        with app.test_client() as client:
            return client.post("/items", json=ITEM, headers={"Idempotency-Key": "shared"})

    with ThreadPoolExecutor(max_workers=2) as workers:
        responses = list(workers.map(post, (persistent_inventory_app, second_app)))
    for response in responses:
        assert response.status_code == 201
        assert response.json == {"id": 1, **ITEM}
        assert response.headers["Location"] == "/items/1"
    assert _inventory_rows(inventory_database_observer) == [ITEM_ROW]
