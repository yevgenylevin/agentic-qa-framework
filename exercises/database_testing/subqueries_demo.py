"""Demonstrate SQLite subqueries for inventory and relationship validation.

SQLite takes the first row of a multirow scalar subquery. Other engines can
reject it. An explicit ORDER BY on a unique key and LIMIT 1 select one row.
"""

import sqlite3
from contextlib import closing

from exercises.database_testing.constraints_demo import _enable_foreign_keys
from exercises.database_testing.relational_joins_demo import (
    _create_schema,
    _seed_inventory,
    _seed_legacy_inventory,
    _show_query,
)

_ABOVE_OVERALL_AVERAGE = """
    SELECT i.id AS item_id, i.name AS item_name, i.quantity AS quantity
    FROM inventory AS i
    WHERE i.quantity > (SELECT AVG(stock.quantity) FROM inventory AS stock)
    ORDER BY i.id
"""
_ABOVE_CATEGORY_AVERAGE = """
    SELECT i.id AS item_id, i.name AS item_name, i.quantity AS quantity
    FROM inventory AS i
    WHERE i.category_id IS NOT NULL AND i.quantity > (
        SELECT AVG(peer.quantity)
        FROM inventory AS peer
        WHERE peer.category_id = i.category_id
    )
    ORDER BY i.id
"""
_CATEGORY_SUMMARY = """
    SELECT summary.category_id AS category_id, summary.item_count AS item_count,
           summary.average_quantity AS average_quantity
    FROM (
        SELECT i.category_id AS category_id, COUNT(*) AS item_count,
               AVG(i.quantity) AS average_quantity
        FROM inventory AS i
        WHERE i.category_id IS NOT NULL
        GROUP BY i.category_id
    ) AS summary
    WHERE summary.average_quantity >= ?
    ORDER BY summary.category_id
"""

_ORDERED_ITEM_NAMES = """
    SELECT i.name AS item_name
    FROM inventory AS i
    WHERE i.category_id = ?
    ORDER BY i.id DESC
"""
_SCALAR_ITEM_NAMES = f"""
    SELECT ({_ORDERED_ITEM_NAMES}) AS sqlite_first_item,
           ({_ORDERED_ITEM_NAMES} LIMIT 1) AS explicitly_selected_item
"""

_LINKED_ITEM_IDS = """
    SELECT link.item_id AS item_id
    FROM item_suppliers AS link
    WHERE link.supplier_id IN (?, ?)
"""
_ITEMS_FOR_SUPPLIERS = f"""
    SELECT i.id AS item_id, i.name AS item_name
    FROM inventory AS i
    WHERE i.id IN ({_LINKED_ITEM_IDS})
    ORDER BY i.id
"""

_CATEGORIES_WITH_ITEMS = """
    SELECT c.id AS category_id, c.name AS category_name
    FROM categories AS c
    WHERE EXISTS (SELECT 1 FROM inventory AS i WHERE i.category_id = c.id)
    ORDER BY c.id
"""
_CATEGORIES_WITHOUT_ITEMS_NOT_IN = """
    SELECT c.id AS category_id, c.name AS category_name
    FROM categories AS c
    WHERE c.id NOT IN (SELECT i.category_id FROM inventory AS i)
    ORDER BY c.id
"""
_CATEGORIES_WITHOUT_ITEMS = """
    SELECT c.id AS category_id, c.name AS category_name
    FROM categories AS c
    WHERE NOT EXISTS (SELECT 1 FROM inventory AS i WHERE i.category_id = c.id)
    ORDER BY c.id
"""
_INVALID_CATEGORY_REFERENCES = """
    SELECT i.id AS item_id, i.name AS item_name, i.category_id AS missing_category_id
    FROM inventory AS i
    WHERE i.category_id IS NOT NULL
      AND NOT EXISTS (SELECT 1 FROM categories AS c WHERE c.id = i.category_id)
    ORDER BY i.id
"""


def main() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        _enable_foreign_keys(connection)
        with connection:
            _create_schema(connection)
            _seed_inventory(connection)

        _show_query(connection, "Above the overall average (non-correlated WHERE)", _ABOVE_OVERALL_AVERAGE)
        _show_query(connection, "Above the assigned category average (correlated WHERE)", _ABOVE_CATEGORY_AVERAGE)
        _show_query(connection, "Assigned categories averaging at least 1 (subquery in FROM)", _CATEGORY_SUMMARY, (1,))

        print("SQLite takes the first row of a multirow scalar subquery. Other engines can reject it.")
        _show_query(connection, "Hardware candidates ordered by descending unique ID", _ORDERED_ITEM_NAMES, (1,))
        _show_query(connection, "Scalar SELECT with implicit first row and explicit LIMIT 1", _SCALAR_ITEM_NAMES, (1, 1))
        _show_query(connection, "An empty scalar result is NULL", _SCALAR_ITEM_NAMES, (3, 3))

        suppliers = (100, 200)
        _show_query(
            connection, "Supplier link IDs with duplicates", f"{_LINKED_ITEM_IDS} ORDER BY link.item_id", suppliers
        )
        _show_query(connection, "IN returns each matching inventory row once", _ITEMS_FOR_SUPPLIERS, suppliers)

        _show_query(connection, "EXISTS finds categories with assigned items", _CATEGORIES_WITH_ITEMS)
        print("A NULL category ID means unassigned. With NOT IN, that NULL makes a nonmatch unknown.")
        _show_query(connection, "NOT IN misses the empty category", _CATEGORIES_WITHOUT_ITEMS_NOT_IN)
        _show_query(connection, "Correlated NOT EXISTS finds the empty category", _CATEGORIES_WITHOUT_ITEMS)

    with closing(sqlite3.connect(":memory:", autocommit=True)) as legacy:
        _seed_legacy_inventory(legacy)
        _show_query(legacy, "Invalid non-NULL category references in legacy data", _INVALID_CATEGORY_REFERENCES)


if __name__ == "__main__":
    main()
