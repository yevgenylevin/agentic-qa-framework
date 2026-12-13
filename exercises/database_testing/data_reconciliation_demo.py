"""Run inventory reconciliation against disposable SQLite snapshots."""

import sqlite3
from contextlib import closing

from exercises.database_testing.data_reconciliation import reconcile_inventory

_INSERT_EXPECTED = "INSERT INTO expected_inventory VALUES (?, ?, ?, ?, ?)"
_INSERT_ACTUAL = "INSERT INTO actual_inventory VALUES (?, ?, ?, ?, ?)"


def _create_snapshot_schema(connection: sqlite3.Connection) -> None:
    # Staging tables accept duplicates and invalid source data for validation.
    connection.executescript("""
        CREATE TABLE categories (id INTEGER PRIMARY KEY) STRICT;
        CREATE TABLE expected_inventory (
            item_code TEXT NOT NULL, name TEXT, quantity INTEGER, status TEXT, category_id INTEGER
        ) STRICT;
        CREATE TABLE actual_inventory (
            item_code TEXT NOT NULL, name TEXT, quantity INTEGER, status TEXT, category_id INTEGER
        ) STRICT;
    """)


def _show_report(connection: sqlite3.Connection, label: str) -> None:
    result = reconcile_inventory(connection)
    print(f"{label} -> valid={result.is_valid}, findings={result.finding_count}")
    print(f"Known quantity totals (expected, actual) -> {result.expected_quantity_total, result.actual_quantity_total}")
    print(f"Counts by category -> {result.finding_counts}")
    for finding in result.findings:
        print(f"  {finding}")


def main() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        with connection:
            _create_snapshot_schema(connection)
            connection.execute("INSERT INTO categories (id) VALUES (?)", (1,))
            expected = [
                ("A-10", "Brush", 4, "active", 1),
                ("B-20", "Roller", 0, "active", 1),
                ("C-30", None, None, "discontinued", None),
            ]
            connection.executemany(_INSERT_EXPECTED, expected)
            connection.executemany(_INSERT_ACTUAL, expected)
        _show_report(connection, "Matching snapshots")

        with connection:
            connection.execute("UPDATE actual_inventory SET quantity = ? WHERE item_code = ?", (0, "A-10"))
            connection.execute("UPDATE actual_inventory SET quantity = ? WHERE item_code = ?", (4, "B-20"))
        _show_report(connection, "Equal totals with item-level discrepancies")

        with connection:
            connection.execute("DELETE FROM actual_inventory WHERE item_code = ?", ("C-30",))
            connection.executemany(
                _INSERT_ACTUAL,
                [("A-10", "Brush", -1, "unknown", 99), ("D-40", "Tape", 0, "active", None)],
            )
        _show_report(connection, "Mixed reconciliation and integrity discrepancies")


if __name__ == "__main__":
    main()
