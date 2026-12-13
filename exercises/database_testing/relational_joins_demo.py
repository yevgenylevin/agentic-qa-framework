"""Demonstrate SQL join cardinality and relationship checks with SQLite."""

import sqlite3
from contextlib import closing

from exercises.database_testing.constraints_demo import _enable_foreign_keys

_MIN_OUTER_JOIN_VERSION = (3, 39, 0)
_CATEGORY_ITEMS = """
    SELECT c.id AS category_id, c.name AS category_name,
           i.id AS item_id, i.name AS item_name
    FROM categories AS c
"""
_CATEGORY_ITEM_ORDER = "ORDER BY c.id ASC NULLS LAST, i.id ASC"
_INNER_JOIN = f"""
    {_CATEGORY_ITEMS}
    INNER JOIN inventory AS i ON i.category_id = c.id
    {_CATEGORY_ITEM_ORDER}
"""
_LEFT_JOIN = f"""
    {_CATEGORY_ITEMS}
    LEFT OUTER JOIN inventory AS i ON i.category_id = c.id
    {_CATEGORY_ITEM_ORDER}
"""
_RIGHT_JOIN = f"""
    {_CATEGORY_ITEMS}
    RIGHT OUTER JOIN inventory AS i ON i.category_id = c.id
    {_CATEGORY_ITEM_ORDER}
"""
_FULL_JOIN = f"""
    {_CATEGORY_ITEMS}
    FULL OUTER JOIN inventory AS i ON i.category_id = c.id
    {_CATEGORY_ITEM_ORDER}
"""
_CROSS_JOIN = """
    SELECT c.id AS category_id, s.id AS supplier_id
    FROM categories AS c CROSS JOIN suppliers AS s
    ORDER BY c.id, s.id
"""
_SUPPLIER_DETAILS = """
    SELECT i.id AS item_id, i.name AS item_name, c.name AS category_name,
           s.id AS supplier_id, s.name AS supplier_name
    FROM inventory AS i
    LEFT OUTER JOIN categories AS c ON c.id = i.category_id
    INNER JOIN item_suppliers AS link ON link.item_id = i.id
    INNER JOIN suppliers AS s ON s.id = link.supplier_id
    ORDER BY i.id, s.id
"""
_SUPPLIED_ITEMS = """
    SELECT i.id AS item_id, i.name AS item_name
    FROM inventory AS i INNER JOIN item_suppliers AS link ON link.item_id = i.id
    ORDER BY i.id, link.supplier_id
"""
_ITEMS_WITHOUT_SUPPLIERS = """
    SELECT i.id AS item_id, i.name AS item_name
    FROM inventory AS i LEFT OUTER JOIN item_suppliers AS link ON link.item_id = i.id
    WHERE link.item_id IS NULL
    ORDER BY i.id
"""
_FILTER_IN_ON = f"""
    {_CATEGORY_ITEMS}
    LEFT OUTER JOIN inventory AS i ON i.category_id = c.id AND i.quantity >= ?
    {_CATEGORY_ITEM_ORDER}
"""
_FILTER_IN_WHERE = f"""
    {_CATEGORY_ITEMS}
    LEFT OUTER JOIN inventory AS i ON i.category_id = c.id
    WHERE i.quantity >= ?
    {_CATEGORY_ITEM_ORDER}
"""
_ORPHAN_ITEMS = """
    SELECT i.id AS item_id, i.name AS item_name, i.category_id AS missing_category_id
    FROM inventory AS i LEFT OUTER JOIN categories AS c ON c.id = i.category_id
    WHERE i.category_id IS NOT NULL AND c.id IS NULL
    ORDER BY i.id
"""
_INSERT_ITEM = "INSERT INTO inventory (id, name, category_id, quantity) VALUES (?, ?, ?, ?)"


def _create_schema(connection: sqlite3.Connection) -> None:
    connection.execute("CREATE TABLE categories (id INTEGER PRIMARY KEY, name TEXT NOT NULL) STRICT")
    connection.execute("CREATE TABLE suppliers (id INTEGER PRIMARY KEY, name TEXT NOT NULL) STRICT")
    connection.execute(
        """
        CREATE TABLE inventory (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category_id INTEGER REFERENCES categories (id),
            quantity INTEGER NOT NULL
        ) STRICT
        """
    )
    connection.execute(
        """
        CREATE TABLE item_suppliers (
            item_id INTEGER NOT NULL REFERENCES inventory (id),
            supplier_id INTEGER NOT NULL REFERENCES suppliers (id),
            PRIMARY KEY (item_id, supplier_id)
        ) STRICT
        """
    )


def _seed_inventory(connection: sqlite3.Connection) -> None:
    connection.executemany(
        "INSERT INTO categories (id, name) VALUES (?, ?)",
        [(1, "Hardware"), (2, "Stationery"), (3, "Seasonal")],
    )
    connection.executemany(
        _INSERT_ITEM,
        [
            (10, "Hammer", 1, 8),
            (11, "Wrench", 1, 2),
            (20, "Notebook", 2, 0),
            (21, "Binder", 2, 1),
            (30, "Sample kit", None, 4),
        ],
    )
    connection.executemany(
        "INSERT INTO suppliers (id, name) VALUES (?, ?)",
        [(100, "North Supply"), (200, "Metro Supply"), (300, "Spare Supply")],
    )
    connection.executemany(
        "INSERT INTO item_suppliers (item_id, supplier_id) VALUES (?, ?)",
        [(10, 100), (10, 200), (11, 100), (20, 200), (30, 200)],
    )


def _seed_legacy_inventory(connection: sqlite3.Connection) -> None:
    connection.execute("PRAGMA foreign_keys = OFF")
    _create_schema(connection)
    connection.execute("INSERT INTO categories (id, name) VALUES (?, ?)", (1, "Hardware"))
    connection.executemany(
        _INSERT_ITEM,
        [(10, "Hammer", 1, 8), (30, "Sample kit", None, 4), (99, "Legacy item", 999, 1)],
    )
    # Enforcement applies to future writes. The legacy violation remains available to audit.
    _enable_foreign_keys(connection)


def _show_query(
    connection: sqlite3.Connection, label: str, sql: str, parameters: tuple[int, ...] = ()
) -> None:
    with closing(connection.execute(sql, parameters)) as cursor:
        rows = cursor.fetchall()
    print(f"{label} (count={len(rows)}) -> {rows}")


def main() -> None:
    if sqlite3.sqlite_version_info < _MIN_OUTER_JOIN_VERSION:
        raise SystemExit(
            "RIGHT and FULL OUTER JOIN require SQLite 3.39.0 or newer "
            f"(found {sqlite3.sqlite_version})."
        )

    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        _enable_foreign_keys(connection)
        with connection:
            _create_schema(connection)
            _seed_inventory(connection)

        print("Category joins show one-to-many matches and missing sides as None.")
        for label, query in (
            ("INNER JOIN", _INNER_JOIN),
            ("LEFT OUTER JOIN", _LEFT_JOIN),
            ("RIGHT OUTER JOIN", _RIGHT_JOIN),
            ("FULL OUTER JOIN", _FULL_JOIN),
            ("CROSS JOIN of 3 categories and 3 suppliers", _CROSS_JOIN),
            ("Item, category, and supplier details", _SUPPLIER_DETAILS),
            ("Item-only projection repeats items with several suppliers", _SUPPLIED_ITEMS),
            ("Items without suppliers", _ITEMS_WITHOUT_SUPPLIERS),
        ):
            _show_query(connection, label, query)
        _show_query(connection, "Quantity >= 5 in ON preserves categories", _FILTER_IN_ON, (5,))
        _show_query(connection, "Quantity >= 5 in WHERE filters joined rows", _FILTER_IN_WHERE, (5,))

    with closing(sqlite3.connect(":memory:", autocommit=True)) as legacy:
        _seed_legacy_inventory(legacy)
        _show_query(legacy, "Orphans in the disposable legacy dataset", _ORPHAN_ITEMS)
        _show_query(legacy, "Legacy foreign_key_check", "PRAGMA foreign_key_check")


if __name__ == "__main__":
    main()
