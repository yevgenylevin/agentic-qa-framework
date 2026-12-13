"""Inspect SQLite plan shapes against a fixed inventory-event distribution.

Plan choices depend on data, indexes, statistics, and SQLite version. EXPLAIN
QUERY PLAN detail is diagnostic text and can change between releases. These
examples use ordinary planner choices without index hints or timing claims.
"""

import sqlite3
from contextlib import closing

_CREATE_TIMESTAMP_INDEX = "CREATE INDEX idx_inventory_timestamp ON inventory_events (stocked_at)"
_DROP_TIMESTAMP_INDEX = "DROP INDEX idx_inventory_timestamp"
_CREATE_WAREHOUSE_INDEX = """
    CREATE INDEX idx_inventory_warehouse_time ON inventory_events (warehouse_id, stocked_at)
"""
_INDEX_LIST = 'SELECT name, "unique" FROM pragma_index_list(?) ORDER BY name'
_INDEX_COLUMNS = "SELECT name FROM pragma_index_info(?) ORDER BY seqno"

_DAY_BY_RANGE = """
    SELECT id AS event_id, stocked_at FROM inventory_events
    WHERE stocked_at >= ? AND stocked_at < ?
    ORDER BY stocked_at, id
"""
_DAY_BY_FUNCTION = """
    SELECT id AS event_id, stocked_at FROM inventory_events
    WHERE date(stocked_at) = ?
    ORDER BY stocked_at, id
"""
_WAREHOUSE_ONLY = """
    SELECT id AS event_id, stocked_at FROM inventory_events
    WHERE warehouse_id = ?
    ORDER BY stocked_at, id
"""
_WAREHOUSE_DAY_FILTER = """
    FROM inventory_events
    WHERE warehouse_id = ? AND stocked_at >= ? AND stocked_at < ?
    ORDER BY stocked_at, id
"""
_WAREHOUSE_DAY = f"SELECT id AS event_id, stocked_at {_WAREHOUSE_DAY_FILTER}"
_WAREHOUSE_DAY_WITH_QUANTITY = f"SELECT id AS event_id, stocked_at, quantity {_WAREHOUSE_DAY_FILTER}"


def _create_inventory_events(connection: sqlite3.Connection) -> None:
    """Seed a busy January and a small February slice with tied times and boundaries."""
    connection.execute(
        """
        CREATE TABLE inventory_events (
            id INTEGER PRIMARY KEY,
            warehouse_id INTEGER NOT NULL,
            stocked_at TEXT NOT NULL,
            quantity INTEGER NOT NULL
        ) STRICT
        """
    )
    # Fixed-width UTC timestamps sort chronologically as SQLite TEXT.
    rows = [
        (event_id, event_id % 12 + 1,
         f"2025-01-{event_id % 28 + 1:02d} {event_id % 24:02d}:00:00", event_id % 20)
        for event_id in range(1, 601)
    ]
    rows.extend([
        (601, 99, "2025-01-31 23:59:59", 4),
        (602, 99, "2025-02-01 00:00:00", 5),
        (603, 99, "2025-02-01 12:30:00", 6),
        (604, 99, "2025-02-02 00:00:00", 7),
        (605, 7, "2025-02-01 10:00:00", 8),
        (606, 99, "2025-02-01 12:30:00", 9),
    ])
    connection.executemany(
        "INSERT INTO inventory_events (id, warehouse_id, stocked_at, quantity) VALUES (?, ?, ?, ?)",
        rows,
    )


def _explain_plan(
    connection: sqlite3.Connection, sql: str, parameters: tuple[int | str, ...] = ()
) -> tuple[str, ...]:
    """Explain a fixed demo query using the same bound values as execution."""
    with closing(connection.execute(f"EXPLAIN QUERY PLAN {sql}", parameters)) as cursor:
        return tuple(detail for _, _, _, detail in cursor)


def _show_plan(
    connection: sqlite3.Connection, label: str, sql: str, parameters: tuple[int | str, ...]
) -> None:
    print(f"{label} -> {' | '.join(_explain_plan(connection, sql, parameters))}")


def _show_index_metadata(connection: sqlite3.Connection) -> None:
    for name, unique in connection.execute(_INDEX_LIST, ("inventory_events",)):
        columns = connection.execute(_INDEX_COLUMNS, (name,)).fetchall()
        print(f"Index metadata {name} (unique={bool(unique)}) -> {[column for (column,) in columns]}")


def main() -> None:
    day = ("2025-02-01 00:00:00", "2025-02-02 00:00:00")
    warehouse_day = (99, *day)
    # Reprepare each EXPLAIN statement so index DDL is reflected immediately.
    with closing(sqlite3.connect(":memory:", autocommit=False, cached_statements=0)) as connection:
        with connection:
            _create_inventory_events(connection)
        print(f"SQLite {sqlite3.sqlite_version}, 606 events across 13 warehouses.")
        before = connection.execute(_DAY_BY_RANGE, day).fetchall()
        _show_plan(connection, "Day range before indexing", _DAY_BY_RANGE, day)
        _show_plan(connection, "Warehouse and day before indexing", _WAREHOUSE_DAY, warehouse_day)

        with connection:
            connection.execute(_CREATE_TIMESTAMP_INDEX)
        _show_index_metadata(connection)
        _show_plan(connection, "Bare timestamp range uses a selective search", _DAY_BY_RANGE, day)
        _show_plan(connection, "date(stocked_at) scans index entries", _DAY_BY_FUNCTION, ("2025-02-01",))
        after = connection.execute(_DAY_BY_RANGE, day).fetchall()
        by_function = connection.execute(_DAY_BY_FUNCTION, ("2025-02-01",)).fetchall()
        if before != after or after != by_function:
            raise AssertionError("Expected equivalent ordered results for the selected day")
        print(f"Both day predicates return the same ordered event IDs -> {[event_id for event_id, _ in after]}")

        with connection:
            connection.execute(_DROP_TIMESTAMP_INDEX)
        _show_plan(connection, "Day range after dropping the timestamp index", _DAY_BY_RANGE, day)

        with connection:
            connection.execute(_CREATE_WAREHOUSE_INDEX)
        _show_index_metadata(connection)
        _show_plan(connection, "Warehouse plus timestamp range", _WAREHOUSE_DAY, warehouse_day)
        _show_plan(connection, "Warehouse-only leftmost prefix", _WAREHOUSE_ONLY, (99,))
        _show_plan(connection, "Timestamp range without warehouse", _DAY_BY_RANGE, day)
        _show_plan(connection, "Warehouse and day with a non-indexed quantity", _WAREHOUSE_DAY_WITH_QUANTITY, warehouse_day)
        print("Planner choices here use the fixture without ANALYZE statistics. Other distributions may enable skip-scan.")


if __name__ == "__main__":
    main()
