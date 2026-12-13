import json
import sqlite3
from contextlib import closing, contextmanager

import pytest


ORIGINAL = {"name": "Notebook", "quantity": 5, "status": "draft"}
NEW_ITEM = {"name": "Journal", "quantity": 8, "status": "ready"}
RETRY_HEADERS = {"Idempotency-Key": "retry-order"}


def _rows(connection, sql):
    with closing(connection.execute(sql)) as cursor:
        return cursor.fetchall()


def _read_state(connection):
    return (
        _rows(connection, "SELECT id, name, quantity, status FROM inventory ORDER BY id"),
        _rows(connection, "SELECT request_key, original_response FROM inventory_idempotency ORDER BY request_key"),
        _rows(connection, "SELECT seq FROM sqlite_sequence WHERE name = 'inventory'"),
    )


@pytest.fixture
def committed_state(persistent_inventory_client, inventory_database_observer):
    client = persistent_inventory_client
    keyed = client.post("/items", json=ORIGINAL, headers={"Idempotency-Key": "existing-order"})
    assert keyed.status_code == 201
    unkeyed = client.post("/items", json={"name": "Pencil", "quantity": 2, "status": "ready"})
    assert unkeyed.status_code == 201

    inventory, keys, sequence = _read_state(inventory_database_observer)
    assert inventory == [(1, "Notebook", 5, "draft"), (2, "Pencil", 2, "ready")]
    assert [(key, json.loads(body)) for key, body in keys] == [
        ("existing-order", {"id": 1, "name": "Notebook", "quantity": 5, "status": "draft"}),
    ]
    assert sequence == [(2,)]
    return inventory, keys, sequence


@pytest.mark.parametrize(
    ("method", "path", "payload", "headers", "status", "code", "message"),
    [
        pytest.param(
            "POST", "/items", {**NEW_ITEM, "quantity": -1}, RETRY_HEADERS,
            400, "invalid_payload", "quantity must be a non-negative integer.",
            id="invalid-post",
        ),
        pytest.param(
            "PUT", "/items/1", {"name": "Journal", "quantity": 8}, None,
            400, "invalid_payload", "name, quantity, and status are required.",
            id="invalid-put",
        ),
        pytest.param(
            "PATCH", "/items/1", {"name": "Journal", "quantity": -1}, None,
            400, "invalid_payload", "quantity must be a non-negative integer.",
            id="invalid-patch",
        ),
        pytest.param(
            "PUT", "/items/99", NEW_ITEM, None, 404, "not_found", "Item resource was not found.",
            id="missing-put",
        ),
        pytest.param(
            "PATCH", "/items/99", {"quantity": 8}, None, 404, "not_found", "Item resource was not found.",
            id="missing-patch",
        ),
        pytest.param(
            "DELETE", "/items/99", None, None, 404, "not_found", "Item resource was not found.",
            id="missing-delete",
        ),
        pytest.param(
            "POST", "/items", NEW_ITEM, {"Idempotency-Key": "existing-order"},
            409, "idempotency_conflict", "Idempotency-Key was used with a different payload.",
            id="key-conflict",
        ),
    ],
)
def test_rejected_mutation_preserves_committed_state(
    persistent_inventory_client, inventory_database_observer, committed_state,
    method, path, payload, headers, status, code, message,
):
    response = persistent_inventory_client.request(method, path, json=payload, headers=headers)

    assert response.status_code == status
    assert response.json() == {"error": {"code": code, "message": message}}
    assert "Location" not in response.headers
    assert _read_state(inventory_database_observer) == committed_state


@contextmanager
def _temporary_rejection_trigger(database_path, create_trigger):
    # The main-schema trigger is visible to the app's separate connections.
    with closing(sqlite3.connect(f"{database_path.as_uri()}?mode=rw", uri=True, autocommit=True)) as setup:
        setup.execute(create_trigger).close()
        try:
            yield
        finally:
            setup.execute("DROP TRIGGER reject_test_mutation").close()


def _assert_trigger_failure(response, caplog, database_path, marker):
    assert response.status_code == 500
    assert "Location" not in response.headers
    assert "Internal Server Error" in response.text
    body = response.text.casefold()
    for detail in (
        marker,
        database_path.name,
        str(database_path),
        database_path.as_posix(),
        "sqlite3",
        "IntegrityError",
        "Traceback",
        "INSERT INTO inventory",
        "UPDATE inventory",
        "DELETE FROM inventory",
    ):
        assert detail.casefold() not in body

    # Confirm the response came from the intended SQLite trigger.
    failures = [record.exc_info[1] for record in caplog.records if record.exc_info]
    assert any(
        isinstance(failure, sqlite3.IntegrityError)
        and failure.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_TRIGGER
        and str(failure) == marker
        for failure in failures
    )


def test_failed_idempotency_insert_rolls_back_inventory_and_allows_retry(
    persistent_inventory_client, inventory_database_path, inventory_database_observer,
    committed_state, caplog,
):
    client = persistent_inventory_client
    with _temporary_rejection_trigger(inventory_database_path, """
        CREATE TRIGGER reject_test_mutation
        BEFORE INSERT ON inventory_idempotency
        WHEN NEW.request_key = 'retry-order' AND EXISTS (
            SELECT 1 FROM inventory
            WHERE id = 3 AND name = 'Journal' AND quantity = 8 AND status = 'ready'
        )
        BEGIN
            SELECT RAISE(ABORT, 'test idempotency write failure');
        END
    """):
        failed = client.post("/items", json=NEW_ITEM, headers=RETRY_HEADERS)
        _assert_trigger_failure(
            failed, caplog, inventory_database_path, "test idempotency write failure"
        )
        assert _read_state(inventory_database_observer) == committed_state

    recovered = client.post("/items", json=NEW_ITEM, headers=RETRY_HEADERS)
    assert recovered.status_code == 201
    assert recovered.headers["Location"] == "/items/3"
    assert recovered.json() == {"id": 3, "name": "Journal", "quantity": 8, "status": "ready"}
    inventory, keys, sequence = _read_state(inventory_database_observer)
    assert inventory == [*committed_state[0], (3, "Journal", 8, "ready")]
    assert keys[:-1] == committed_state[1]
    key, body = keys[-1]
    assert key == "retry-order"
    assert json.loads(body) == {"id": 3, "name": "Journal", "quantity": 8, "status": "ready"}
    assert sequence == [(3,)]


@pytest.mark.parametrize(
    ("method", "payload", "create_trigger"),
    [
        pytest.param("PATCH", {"quantity": 8}, """
            CREATE TRIGGER reject_test_mutation
            AFTER UPDATE ON inventory
            WHEN OLD.id = 1 AND NEW.quantity = 8
            BEGIN
                SELECT RAISE(ABORT, 'test inventory mutation failure');
            END
        """, id="update"),
        pytest.param("DELETE", None, """
            CREATE TRIGGER reject_test_mutation
            AFTER DELETE ON inventory
            WHEN OLD.id = 1
            BEGIN
                SELECT RAISE(ABORT, 'test inventory mutation failure');
            END
        """, id="delete"),
    ],
)
def test_database_rejects_existing_item_mutation_without_persisting_changes(
    persistent_inventory_client, inventory_database_path, inventory_database_observer,
    committed_state, caplog, method, payload, create_trigger,
):
    with _temporary_rejection_trigger(inventory_database_path, create_trigger):
        response = persistent_inventory_client.request(method, "/items/1", json=payload)
        _assert_trigger_failure(
            response, caplog, inventory_database_path, "test inventory mutation failure"
        )
        assert _read_state(inventory_database_observer) == committed_state
