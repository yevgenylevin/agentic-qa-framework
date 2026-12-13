"""Demonstrate SQLite aggregates and inventory totals at the item level."""

import sqlite3
from contextlib import closing

from exercises.database_testing.constraints_demo import _enable_foreign_keys
from exercises.database_testing.relational_joins_demo import (
    _INSERT_ITEM,
    _create_schema,
    _seed_inventory,
    _show_query,
)

_INVENTORY_SUMMARY = """
    SELECT COUNT(*) AS row_count, COUNT(category_id) AS categorized_count,
           COUNT(DISTINCT category_id) AS distinct_category_count,
           SUM(quantity) AS total_units, AVG(quantity) AS average_quantity,
           MIN(quantity) AS minimum_quantity, MAX(quantity) AS maximum_quantity
    FROM inventory
    WHERE id BETWEEN ? AND ?
"""
_BY_CATEGORY_AND_QUANTITY = """
    SELECT category_id, quantity, COUNT(*) AS item_count
    FROM inventory
    GROUP BY category_id, quantity
    ORDER BY category_id ASC NULLS LAST, quantity ASC
"""
_FILTER_ROWS = """
    SELECT category_id, SUM(quantity) AS total_units
    FROM inventory
    WHERE quantity >= ?
    GROUP BY category_id
    ORDER BY category_id ASC NULLS LAST
"""
_FILTER_GROUPS = """
    SELECT category_id, SUM(quantity) AS total_units
    FROM inventory
    GROUP BY category_id
    HAVING SUM(quantity) >= ?
    ORDER BY category_id ASC NULLS LAST
"""
_CONDITIONAL_SUMMARY = """
    SELECT COUNT(CASE WHEN quantity = ? THEN 1 END) AS items_at_threshold,
           SUM(CASE WHEN quantity > ? THEN quantity ELSE 0 END) AS units_above_threshold,
           AVG(CASE WHEN quantity > ? THEN quantity END) AS average_above_threshold
    FROM inventory
"""
_OUTER_CATEGORY_TOTALS = """
    SELECT c.id AS category_id, c.name AS category_name,
           COUNT(*) AS joined_row_count, COUNT(i.id) AS item_count,
           SUM(i.quantity) AS total_units, AVG(i.quantity) AS average_quantity
    FROM categories AS c LEFT JOIN inventory AS i ON i.category_id = c.id
    GROUP BY c.id, c.name
    ORDER BY c.id
"""
_JOINED_SUPPLY_TOTALS = """
    SELECT COUNT(*) AS joined_row_count, SUM(i.quantity) AS total_units
    FROM inventory AS i INNER JOIN item_suppliers AS link ON link.item_id = i.id
"""
_SUPPLIED_ITEM_TOTALS = """
    SELECT COUNT(*) AS item_count, SUM(i.quantity) AS total_units
    FROM inventory AS i
    WHERE EXISTS (SELECT 1 FROM item_suppliers AS link WHERE link.item_id = i.id)
"""


def _seed_aggregation_inventory(connection: sqlite3.Connection) -> None:
    _seed_inventory(connection)
    # Hammer and Pliers have the same quantity and both contribute to the total.
    connection.execute(_INSERT_ITEM, (12, "Pliers", 1, 8))
    connection.execute("INSERT INTO item_suppliers (item_id, supplier_id) VALUES (?, ?)", (12, 100))


def main() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        _enable_foreign_keys(connection)
        with connection:
            _create_schema(connection)
            _seed_aggregation_inventory(connection)

        print("Inventory summary columns are rows, categorized rows, distinct categories, sum, avg, min, max.")
        _show_query(connection, "All inventory items", _INVENTORY_SUMMARY, (1, 99))
        _show_query(connection, "Empty input range", _INVENTORY_SUMMARY, (100, 199))
        _show_query(connection, "One item with zero stock", _INVENTORY_SUMMARY, (20, 20))
        _show_query(connection, "Grouped by category and quantity", _BY_CATEGORY_AND_QUANTITY)

        _show_query(connection, "WHERE keeps individual quantities of at least 8", _FILTER_ROWS, (8,))
        _show_query(connection, "HAVING keeps category totals of at least 8", _FILTER_GROUPS, (8,))
        _show_query(
            connection, "CASE counts zero-stock items, sums and averages positive quantities",
            _CONDITIONAL_SUMMARY, (0, 0, 0),
        )
        print("LEFT JOIN contributes one NULL-extended row for an empty category.")
        _show_query(connection, "Category, joined rows, item count, sum and average", _OUTER_CATEGORY_TOTALS)

        _show_query(connection, "Incorrect inventory total counted per supplier link", _JOINED_SUPPLY_TOTALS)
        print("EXISTS keeps one row per supplied item and preserves equal quantities from different items.")
        _show_query(connection, "Correct inventory total counted per supplied item", _SUPPLIED_ITEM_TOTALS)


if __name__ == "__main__":
    main()
