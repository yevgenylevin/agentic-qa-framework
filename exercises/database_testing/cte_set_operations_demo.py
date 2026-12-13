"""Demonstrate staged validation, bounded traversal, and dataset reconciliation."""

import sqlite3
from contextlib import closing

from exercises.database_testing.constraints_demo import _enable_foreign_keys
from exercises.database_testing.relational_joins_demo import _create_schema, _seed_inventory, _show_query

_LOW_STOCK_BY_CATEGORY = """
    WITH low_stock AS (
        SELECT i.category_id AS category_id, i.quantity AS quantity
        FROM inventory AS i
        WHERE i.category_id IS NOT NULL AND i.quantity <= ?
    ), category_alerts AS (
        SELECT category_id, COUNT(*) AS low_stock_count, SUM(quantity) AS remaining_units
        FROM low_stock
        GROUP BY category_id
    )
    SELECT c.id AS category_id, c.name AS category_name,
           a.low_stock_count AS low_stock_count, a.remaining_units AS remaining_units
    FROM category_alerts AS a INNER JOIN categories AS c ON c.id = a.category_id
    WHERE a.low_stock_count >= ?
    ORDER BY c.id
"""

# The fixed cap bounds the recursive term even if a caller requests more depth.
_LOCATION_TREE = """
    WITH RECURSIVE location_tree(location_id, location_name, depth) AS (
        SELECT id, name, 0 FROM locations WHERE id = ?
        UNION ALL
        SELECT child.id, child.name, tree.depth + 1
        FROM location_tree AS tree INNER JOIN locations AS child ON child.parent_id = tree.location_id
        WHERE tree.depth < MIN(?, 8)
    )
    SELECT location_id AS location_id, location_name AS location_name, depth AS depth
    FROM location_tree
    ORDER BY depth, location_id
"""

_UNION_RECORDS = """
    SELECT item_code AS item_code, quantity AS quantity FROM expected_inventory
    UNION
    SELECT item_code, quantity FROM actual_inventory
    ORDER BY item_code, quantity
"""
_UNION_ALL_RECORDS = """
    SELECT item_code AS item_code, quantity AS quantity FROM expected_inventory
    UNION ALL
    SELECT item_code, quantity FROM actual_inventory
    ORDER BY item_code, quantity
"""
_OVERLAPPING_RECORDS = """
    SELECT item_code AS item_code, quantity AS quantity FROM expected_inventory
    INTERSECT
    SELECT item_code, quantity FROM actual_inventory
    ORDER BY item_code, quantity
"""
_MISSING_RECORDS = """
    SELECT item_code AS item_code, quantity AS quantity FROM expected_inventory
    EXCEPT
    SELECT item_code, quantity FROM actual_inventory
    ORDER BY item_code, quantity
"""
_UNEXPECTED_RECORDS = """
    SELECT item_code AS item_code, quantity AS quantity FROM actual_inventory
    EXCEPT
    SELECT item_code, quantity FROM expected_inventory
    ORDER BY item_code, quantity
"""
_MULTIPLICITY_DIFFERENCES = """
    WITH combined AS (
        SELECT item_code, quantity, 1 AS expected_entry, 0 AS actual_entry FROM expected_inventory
        UNION ALL
        SELECT item_code, quantity, 0, 1 FROM actual_inventory
    ), record_counts AS (
        SELECT item_code, quantity, SUM(expected_entry) AS expected_count,
               SUM(actual_entry) AS actual_count
        FROM combined
        GROUP BY item_code, quantity
    )
    SELECT item_code AS item_code, quantity AS quantity,
           expected_count AS expected_count, actual_count AS actual_count
    FROM record_counts
    WHERE expected_count <> actual_count
    ORDER BY item_code, quantity
"""
_INSERT_ACTUAL = "INSERT INTO actual_inventory (item_code, quantity) VALUES (?, ?)"


def _create_locations(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE locations (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            parent_id INTEGER REFERENCES locations (id)
        ) STRICT
        """
    )
    connection.executemany(
        "INSERT INTO locations (id, name, parent_id) VALUES (?, ?, ?)",
        [
            (1, "Warehouse", None),
            (2, "Aisle A", 1),
            (3, "Aisle B", 1),
            (4, "Shelf A1", 2),
            (5, "Bin A1-1", 4),
            (6, "Overflow", None),
        ],
    )


def _create_reconciliation_data(connection: sqlite3.Connection) -> None:
    connection.execute("CREATE TABLE expected_inventory (item_code TEXT NOT NULL, quantity INTEGER) STRICT")
    connection.execute("CREATE TABLE actual_inventory (item_code TEXT NOT NULL, quantity INTEGER) STRICT")
    records = [("A", 5), ("B", None), ("B", None), ("C", 0), ("D", None)]
    connection.executemany("INSERT INTO expected_inventory (item_code, quantity) VALUES (?, ?)", records)
    connection.executemany(_INSERT_ACTUAL, records)


def _change_actual_records(connection: sqlite3.Connection) -> None:
    connection.execute("UPDATE actual_inventory SET quantity = ? WHERE item_code = ?", (None, "C"))
    connection.execute("DELETE FROM actual_inventory WHERE item_code = ?", ("D",))


def _show_reconciliation(connection: sqlite3.Connection) -> None:
    with connection:
        _create_reconciliation_data(connection)

    for label, sql in (
        ("Identical datasets, missing records", _MISSING_RECORDS),
        ("Identical datasets, unexpected records", _UNEXPECTED_RECORDS),
        ("Identical datasets, different counts", _MULTIPLICITY_DIFFERENCES),
    ):
        _show_query(connection, label, sql)

    with connection:
        connection.execute(_INSERT_ACTUAL, ("B", None))
    print("Set equality compares distinct rows. Multiplicity checks count how often each row occurs.")
    _show_query(connection, "After one duplicate, missing records", _MISSING_RECORDS)
    _show_query(connection, "After one duplicate, unexpected records", _UNEXPECTED_RECORDS)
    _show_query(connection, "After one duplicate, expected and actual counts differ", _MULTIPLICITY_DIFFERENCES)

    with connection:
        _change_actual_records(connection)
    print("Compound set comparisons treat matching NULLs as equal and distinguish NULL from zero.")
    for label, sql in (
        ("UNION removes duplicates", _UNION_RECORDS),
        ("UNION ALL preserves duplicates", _UNION_ALL_RECORDS),
        ("INTERSECT finds shared records", _OVERLAPPING_RECORDS),
        ("EXCEPT finds missing records", _MISSING_RECORDS),
        ("Reverse EXCEPT finds unexpected records", _UNEXPECTED_RECORDS),
        ("Record counts differ (expected, actual)", _MULTIPLICITY_DIFFERENCES),
    ):
        _show_query(connection, label, sql)


def main() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as inventory:
        _enable_foreign_keys(inventory)
        with inventory:
            _create_schema(inventory)
            _seed_inventory(inventory)
        _show_query(inventory, "CTEs find categories with two or more items at stock <= 2", _LOW_STOCK_BY_CATEGORY, (2, 2))

    with closing(sqlite3.connect(":memory:", autocommit=True)) as hierarchy:
        _enable_foreign_keys(hierarchy)
        with hierarchy:
            _create_locations(hierarchy)
        _show_query(hierarchy, "Warehouse traversal through depth 2", _LOCATION_TREE, (1, 2))
        _show_query(hierarchy, "Warehouse traversal through depth 8 stops at the leaves", _LOCATION_TREE, (1, 8))

    with closing(sqlite3.connect(":memory:", autocommit=False)) as reconciliation:
        _show_reconciliation(reconciliation)


if __name__ == "__main__":
    main()
