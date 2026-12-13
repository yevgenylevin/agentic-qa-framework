"""Reconcile an observed inventory snapshot against stock movement history."""

import sqlite3
from contextlib import closing
from dataclasses import dataclass

from exercises.database_testing.constraints_demo import _enable_foreign_keys
from exercises.database_testing.data_reconciliation import InventoryReconciliation, reconcile_inventory
from exercises.database_testing.data_reconciliation_demo import _create_snapshot_schema
from exercises.database_testing.query_execution_plans_demo import _explain_plan
from exercises.database_testing.relational_joins_demo import _create_schema, _seed_inventory

_CREATE_MOVEMENT_INDEX = "CREATE INDEX idx_stock_movements_minute ON stock_movements (event_minute)"
_INSERT_MOVEMENT = """
    INSERT INTO stock_movements (event_id, item_id, event_minute, source_ref, quantity_delta, status)
    VALUES (?, ?, ?, ?, ?, ?)
"""
_INSERT_ACTUAL = "INSERT INTO actual_inventory (item_code, name, quantity, status, category_id) VALUES (?, ?, ?, ?, ?)"

_RANKED_MOVEMENTS = """
    WITH ranked_movements AS (
        SELECT event_id, item_id, event_minute, source_ref, quantity_delta, status,
               ROW_NUMBER() OVER (
                   PARTITION BY item_id, source_ref ORDER BY event_minute, event_id
               ) AS source_position
        FROM stock_movements
        WHERE event_minute <= ?
    )
"""
_EXPECTED_AS_OF = f"""
    {_RANKED_MOVEMENTS}, retained_movements AS (
        SELECT item_id, quantity_delta, status,
               ROW_NUMBER() OVER (
                   PARTITION BY item_id ORDER BY event_minute DESC, event_id DESC
               ) AS latest_position
        FROM ranked_movements
        WHERE source_position = 1
    ), movement_totals AS (
        SELECT item_id, SUM(quantity_delta) AS net_change
        FROM retained_movements
        GROUP BY item_id
    )
    SELECT 'SKU-' || i.id AS item_code, i.name AS name,
           i.quantity + COALESCE(t.net_change, 0) AS quantity,
           COALESCE(latest.status, 'active') AS status, i.category_id AS category_id
    FROM inventory AS i
    LEFT JOIN movement_totals AS t ON t.item_id = i.id
    LEFT JOIN retained_movements AS latest ON latest.item_id = i.id AND latest.latest_position = 1
    ORDER BY item_code
"""
_DUPLICATES_AS_OF = f"""
    {_RANKED_MOVEMENTS}
    SELECT 'SKU-' || discarded.item_id AS item_code, discarded.source_ref AS source_ref,
           retained.event_id AS retained_event_id, discarded.event_id AS discarded_event_id
    FROM ranked_movements AS discarded
    JOIN ranked_movements AS retained
      ON retained.item_id = discarded.item_id AND retained.source_ref = discarded.source_ref
     AND retained.source_position = 1
    WHERE discarded.source_position > 1
    ORDER BY item_code, discarded.source_ref, discarded.source_position
"""


@dataclass(frozen=True, slots=True)
class DuplicateSourceEvent:
    item_code: str
    source_ref: str
    retained_event_id: int
    discarded_event_id: int


@dataclass(frozen=True, slots=True)
class InventoryValidation:
    reconciliation: InventoryReconciliation
    duplicate_events: tuple[DuplicateSourceEvent, ...]

    @property
    def is_valid(self) -> bool:
        return self.reconciliation.is_valid and not self.duplicate_events


def validate_inventory_at(connection: sqlite3.Connection, cutoff_minute: int) -> InventoryValidation:
    """Validate an actual snapshot supplied for the inclusive history cutoff.

    Keep the earliest eligible movement for each (item_id, source_ref), breaking
    ties by lowest event ID. Discarded copies fail validation even if the expected
    snapshot matches. The latest retained event supplies status, with the highest
    ID breaking timestamp ties. Inventory rows without events retain opening
    quantities and have active status.

    The caller owns the source connection and transaction. A caller-managed read
    transaction keeps the source queries consistent in the presence of concurrent
    writers. Only disposable staging tables receive writes.
    """
    with closing(connection.cursor()) as cursor:
        cursor.row_factory = None
        expected = cursor.execute(_EXPECTED_AS_OF, (cutoff_minute,)).fetchall()
        duplicates = tuple(
            DuplicateSourceEvent(*row) for row in cursor.execute(_DUPLICATES_AS_OF, (cutoff_minute,))
        )
        actual = cursor.execute(
            "SELECT item_code, name, quantity, status, category_id FROM actual_inventory"
        ).fetchall()
        categories = cursor.execute("SELECT id FROM categories").fetchall()

    with closing(sqlite3.connect(":memory:", autocommit=False)) as staging:
        with staging:
            _create_snapshot_schema(staging)
            staging.executemany("INSERT INTO categories (id) VALUES (?)", categories)
            staging.executemany("INSERT INTO expected_inventory VALUES (?, ?, ?, ?, ?)", expected)
            staging.executemany(_INSERT_ACTUAL, actual)
        return InventoryValidation(reconcile_inventory(staging), duplicates)


def _create_source_data(connection: sqlite3.Connection) -> None:
    _create_schema(connection)
    _seed_inventory(connection)
    connection.execute("""
        CREATE TABLE stock_movements (
            event_id INTEGER PRIMARY KEY,
            item_id INTEGER NOT NULL REFERENCES inventory (id),
            event_minute INTEGER NOT NULL,
            source_ref TEXT NOT NULL,
            quantity_delta INTEGER NOT NULL,
            status TEXT NOT NULL CHECK (status IN ('active', 'discontinued'))
        ) STRICT
    """)
    connection.execute("""
        CREATE TABLE actual_inventory (
            item_code TEXT NOT NULL, name TEXT, quantity INTEGER, status TEXT, category_id INTEGER
        ) STRICT
    """)
    connection.executemany(_INSERT_MOVEMENT, [
        (101, 10, 10, "hammer-receipt", 5, "active"),
        (102, 10, 20, "hammer-shipment", -2, "active"),
        (103, 10, 20, "hammer-status", 0, "discontinued"),
        (104, 10, 21, "hammer-reopened", 4, "active"),
        (201, 20, 20, "notebook-shipment", -1, "active"),
        (202, 20, 10, "notebook-receipt", 4, "discontinued"),
    ])
    # Snapshot captured independently at minute 20.
    connection.executemany(_INSERT_ACTUAL, [
        ("SKU-10", "Hammer", 11, "discontinued", 1),
        ("SKU-11", "Wrench", 2, "active", 1),
        ("SKU-20", "Notebook", 3, "active", 2),
        ("SKU-21", "Binder", 1, "active", 2),
        ("SKU-30", "Sample kit", 4, "active", None),
    ])


def _show_report(label: str, validation: InventoryValidation) -> None:
    print(f"{label} -> valid={validation.is_valid}")
    print(f"  Reconciliation categories -> {validation.reconciliation.finding_counts}")
    for finding in (*validation.duplicate_events, *validation.reconciliation.findings):
        print(f"  {finding}")


def main() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=True, cached_statements=0)) as connection:
        _enable_foreign_keys(connection)
        with connection:
            _create_source_data(connection)

        cutoff = 20
        baseline = validate_inventory_at(connection, cutoff)
        _show_report("Snapshot at minute 20", baseline)
        print(f"Movement access before index -> {_movement_access_plan(connection, cutoff)}")

        with connection:
            connection.execute(_CREATE_MOVEMENT_INDEX)
        print(f"Movement access after index -> {_movement_access_plan(connection, cutoff)}")
        if validate_inventory_at(connection, cutoff) != baseline:
            raise AssertionError("Index creation changed the validation result")

        with connection:
            connection.execute(_INSERT_MOVEMENT, (105, 10, 20, "hammer-receipt", 50, "active"))
        _show_report("Conflicting duplicate source movement", validate_inventory_at(connection, cutoff))

        with connection:
            connection.execute("UPDATE actual_inventory SET quantity = ? WHERE item_code = ?", (9, "SKU-10"))
            connection.execute("DELETE FROM actual_inventory WHERE item_code = ?", ("SKU-20",))
            connection.execute(_INSERT_ACTUAL, ("SKU-999", "Unknown item", 2, "unknown", 99))
        _show_report("Duplicate movement and mismatched snapshot", validate_inventory_at(connection, cutoff))


def _movement_access_plan(connection: sqlite3.Connection, cutoff: int) -> tuple[str, ...]:
    return tuple(
        detail for detail in _explain_plan(connection, _EXPECTED_AS_OF, (cutoff,))
        if "stock_movements" in detail
    )


if __name__ == "__main__":
    main()
