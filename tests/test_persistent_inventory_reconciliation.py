import sqlite3
from contextlib import closing

import pytest

from exercises.api_testing.service import create_app
from exercises.database_testing.data_reconciliation import InventoryFinding, reconcile_inventory


CATALOG = [
    ("Tape Small", 0, "active"),
    ("Tape Wide", 10, "active"),
    ("Tape Clear", 10, "active"),
    ("Tape Bulk", 9_223_372_036_854_775_807, "active"),
    ("Tape Pallet", 9_223_372_036_854_775_808, "discontinued"),
    ("Brush", 9, "active"),
    ("Tape Retired", 10, "discontinued"),
]
CATALOG_TOTAL = 18_446_744_073_709_551_654


@pytest.fixture
def compare_inventory(monkeypatch):
    # SQLite keeps the decimal text exact. The converter supplies Python ints
    # to the existing reconciler, even for quantities outside SQLite INTEGER.
    monkeypatch.setitem(sqlite3.converters, "INVENTORY_QUANTITY", int)

    def compare(sql_rows, api_items):
        expected = [(str(item_id), name, str(quantity), status, None)
                    for item_id, name, quantity, status in sql_rows]
        actual = []
        for item in api_items:
            assert type(item["id"]) is int
            assert type(item["quantity"]) is int
            actual.append((str(item["id"]), item["name"], str(item["quantity"]), item["status"], None))

        with closing(sqlite3.connect(":memory:", detect_types=sqlite3.PARSE_DECLTYPES)) as snapshot:
            snapshot.execute("CREATE TABLE categories (id INTEGER PRIMARY KEY)").close()
            for table, rows in (("expected_inventory", expected), ("actual_inventory", actual)):
                snapshot.execute(f"""
                    CREATE TABLE {table} (
                        item_code TEXT, name TEXT, quantity INVENTORY_QUANTITY TEXT,
                        status TEXT, category_id INTEGER
                    )
                """).close()
                snapshot.executemany(f"INSERT INTO {table} VALUES (?, ?, ?, ?, ?)", rows).close()
            return reconcile_inventory(snapshot)

    return compare


def _seed_catalog(client):
    for name, quantity, status in CATALOG:
        assert client.post("/items", json={"name": name, "quantity": quantity, "status": status}).status_code == 201


def _sql_inventory(connection):
    with closing(connection.execute(
        "SELECT id, name, quantity, status FROM inventory ORDER BY id"
    )) as cursor:
        return cursor.fetchall()


def _collection(client):
    response = client.get("/items")
    assert response.status_code == 200
    return response.json()


def _collect_pages(client, expected_pages, **filters):
    collected = []
    total = sum(len(ids) for ids in expected_pages)
    for page, expected_ids in enumerate(expected_pages, start=1):
        response = client.get("/items/paginated", params={
            "page": page, "limit": 2, "sort": "quantity", "order": "desc", **filters,
        })
        assert response.status_code == 200
        payload = response.json()
        items = payload.pop("items")
        assert [item["id"] for item in items] == list(expected_ids)
        assert payload == {
            "page": page, "limit": 2, "total": total, "total_pages": len(expected_pages),
            "has_next": page < len(expected_pages), "has_previous": page > 1,
        }
        collected.extend(items)
    return collected


def _assert_match(report, quantity_total):
    assert report.is_valid, report.findings
    assert (report.expected_quantity_total, report.actual_quantity_total) == (quantity_total, quantity_total)


def test_complete_and_paginated_collections_reconcile_before_and_after_mutations(
    persistent_inventory_client, inventory_database_observer, compare_inventory,
):
    client = persistent_inventory_client
    _seed_catalog(client)

    rows = _sql_inventory(inventory_database_observer)
    assert rows == [
        (1, "Tape Small", 0, "active"),
        (2, "Tape Wide", 10, "active"),
        (3, "Tape Clear", 10, "active"),
        (4, "Tape Bulk", 9_223_372_036_854_775_807, "active"),
        (5, "Tape Pallet", "9223372036854775808", "discontinued"),
        (6, "Brush", 9, "active"),
        (7, "Tape Retired", 10, "discontinued"),
    ]
    _assert_match(compare_inventory(rows, _collection(client)), CATALOG_TOTAL)
    pages = _collect_pages(client, ((5, 4), (2, 3), (7, 6), (1,)))
    _assert_match(compare_inventory(rows, pages), CATALOG_TOTAL)

    filtered_pages = _collect_pages(
        client, ((2, 3), (1,)), name="tape", status="active", min_quantity=0, max_quantity=10,
    )
    filtered_rows = [row for row in rows if row[0] in {1, 2, 3}]
    _assert_match(compare_inventory(filtered_rows, filtered_pages), 20)

    assert client.patch("/items/1", json={"quantity": 11}).status_code == 200
    assert client.delete("/items/3").status_code == 204
    modified_rows = _sql_inventory(inventory_database_observer)
    assert modified_rows == [(1, "Tape Small", 11, "active"), rows[1], *rows[3:]]
    modified_total = 18_446_744_073_709_551_655
    _assert_match(compare_inventory(modified_rows, _collection(client)), modified_total)
    modified_pages = _collect_pages(client, ((5, 4), (1, 2), (7, 6)))
    _assert_match(compare_inventory(modified_rows, modified_pages), modified_total)


def test_reconciliation_reports_controlled_discrepancies_in_a_copy_of_the_api_collection(
    persistent_inventory_client, inventory_database_observer, compare_inventory,
):
    client = persistent_inventory_client
    _seed_catalog(client)
    rows = _sql_inventory(inventory_database_observer)
    collection = _collection(client)
    _assert_match(compare_inventory(rows, collection), CATALOG_TOTAL)
    by_id = {item["id"]: item for item in collection}
    changed = [
        by_id[2], by_id[2], by_id[3],
        {**by_id[4], "quantity": 9_223_372_036_854_775_810},
        by_id[5], by_id[6], by_id[7],
        {"id": 99, "name": "Unexpected", "quantity": 7, "status": "active"},
    ]

    report = compare_inventory(rows, changed)

    assert not report.is_valid
    assert report.findings == (
        InventoryFinding("duplicate_identifier", "2", "record_count", 1, 2),
        InventoryFinding("field_mismatch", "4", "quantity", 9_223_372_036_854_775_807, 9_223_372_036_854_775_810),
        InventoryFinding("missing_record", "1", "record_count", 1, 0),
        InventoryFinding("quantity_total_mismatch", None, "quantity", CATALOG_TOTAL, 18_446_744_073_709_551_674),
        InventoryFinding("unexpected_record", "99", "record_count", 0, 1),
    )
    assert (report.expected_quantity_total, report.actual_quantity_total) == (
        CATALOG_TOTAL, 18_446_744_073_709_551_674,
    )


def test_separate_live_apps_reconcile_to_their_own_database_after_mutation(
    persistent_inventory_client, inventory_database_observer, tmp_path, live_api_client, compare_inventory,
):
    first = persistent_inventory_client
    second_path = tmp_path / "separate_inventory.sqlite3"
    second_app = create_app(inventory_database_path=second_path)
    with live_api_client(second_app) as second, closing(sqlite3.connect(
        f"{second_path.as_uri()}?mode=ro", uri=True, autocommit=True,
    )) as second_observer:
        assert first.post("/items", json={"name": "Warehouse A", "quantity": 3, "status": "active"}).status_code == 201
        assert second.post("/items", json={"name": "Warehouse B", "quantity": 7, "status": "active"}).status_code == 201
        first_rows = _sql_inventory(inventory_database_observer)
        second_rows = _sql_inventory(second_observer)
        assert first_rows == [(1, "Warehouse A", 3, "active")]
        assert second_rows == [(1, "Warehouse B", 7, "active")]
        _assert_match(compare_inventory(first_rows, _collection(first)), 3)
        _assert_match(compare_inventory(second_rows, _collection(second)), 7)

        assert first.patch("/items/1", json={"quantity": 4}).status_code == 200
        modified_first = _sql_inventory(inventory_database_observer)
        assert modified_first == [(1, "Warehouse A", 4, "active")]
        assert _sql_inventory(second_observer) == second_rows
        _assert_match(compare_inventory(modified_first, _collection(first)), 4)
        _assert_match(compare_inventory(second_rows, _collection(second)), 7)


def test_keyed_creation_recovers_after_rollback_and_application_restart(
    persistent_inventory_app, inventory_database_path, inventory_database_observer,
    live_api_client, compare_inventory,
):
    observer = inventory_database_observer
    payload = {"name": "Tape", "quantity": 8, "status": "active"}
    headers = {"Idempotency-Key": "restock"}
    with live_api_client(persistent_inventory_app) as client:
        seed = client.post("/items", json={"name": "Brush", "quantity": 3, "status": "active"})
        assert seed.status_code == 201
        with closing(sqlite3.connect(
            f"{inventory_database_path.as_uri()}?mode=rw", uri=True, autocommit=True,
        )) as setup:
            # Both writes have run when this trigger aborts the key insert.
            setup.execute("""
                CREATE TRIGGER reject_restock
                AFTER INSERT ON inventory_idempotency
                WHEN NEW.request_key = 'restock'
                    AND EXISTS (SELECT 1 FROM inventory WHERE id = 2 AND name = 'Tape')
                BEGIN
                    SELECT RAISE(ABORT, 'test restock rejection');
                END
            """).close()
            try:
                assert client.post("/items", json=payload, headers=headers).status_code == 500
                assert _sql_inventory(observer) == [(1, "Brush", 3, "active")]
            finally:
                setup.execute("DROP TRIGGER reject_restock").close()

    with live_api_client(create_app(inventory_database_path=inventory_database_path)) as reopened:
        assert _collection(reopened) == [{"id": 1, "name": "Brush", "quantity": 3, "status": "active"}]
        with closing(observer.execute("SELECT request_key FROM inventory_idempotency")) as cursor:
            assert cursor.fetchall() == []

        recovered = reopened.post("/items", json=payload, headers=headers)
        assert recovered.status_code == 201
        assert recovered.headers["Location"] == "/items/2"
        assert recovered.json() == {"id": 2, **payload}

        rows = _sql_inventory(observer)
        assert rows == [(1, "Brush", 3, "active"), (2, "Tape", 8, "active")]
        with closing(observer.execute("SELECT request_key FROM inventory_idempotency")) as cursor:
            assert cursor.fetchall() == [("restock",)]
        _assert_match(compare_inventory(rows, _collection(reopened)), 11)
