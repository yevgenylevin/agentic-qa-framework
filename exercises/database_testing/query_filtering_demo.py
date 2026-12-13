"""Demonstrate filtering, stable ordering, and NULL handling with SQLite."""

import sqlite3
from contextlib import closing

_RANGE_FILTER = """
    SELECT id, quantity, category FROM inventory
    WHERE quantity BETWEEN ? AND ? AND category IN (?, ?)
    ORDER BY id
"""
_DEFAULT_PRECEDENCE = """
    SELECT id FROM inventory
    WHERE category = ? OR quantity >= ? AND NOT name LIKE ?
    ORDER BY id
"""
_GROUPED_FILTER = """
    SELECT id FROM inventory
    WHERE (category = ? OR quantity >= ?) AND NOT name LIKE ?
    ORDER BY id
"""
_NAME_PATTERN = "SELECT id, name FROM inventory WHERE name LIKE ? ORDER BY id"

_ASCENDING = "SELECT id, quantity FROM inventory ORDER BY quantity ASC NULLS LAST, id DESC"
_DESCENDING = "SELECT id, quantity FROM inventory ORDER BY quantity DESC NULLS FIRST, id DESC"
_PAGE = _ASCENDING + " LIMIT ? OFFSET ?"

_EQUAL_QUANTITY = "SELECT id FROM inventory WHERE quantity = ? ORDER BY id"
_NOT_EQUAL_QUANTITY = "SELECT id FROM inventory WHERE quantity <> ? ORDER BY id"
_MISSING_QUANTITY = "SELECT id FROM inventory WHERE quantity IS NULL ORDER BY id"
_KNOWN_QUANTITY = "SELECT id FROM inventory WHERE quantity IS NOT NULL ORDER BY id"
_NOT_IN_CATEGORY = "SELECT id FROM inventory WHERE category NOT IN (?, ?) ORDER BY id"
_TRUTH_VALUES = """
    SELECT :unknown AND :false, :unknown AND :true,
           :unknown OR :false, :unknown OR :true, NOT :unknown
"""
_DISPLAY_VALUES = """
    SELECT id, quantity, COALESCE(quantity, ?), category, COALESCE(category, ?)
    FROM inventory ORDER BY id
"""


def _create_inventory(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE inventory (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            quantity INTEGER,
            category TEXT
        ) STRICT
        """
    )
    connection.executemany(
        "INSERT INTO inventory (id, name, quantity, category) VALUES (?, ?, ?, ?)",
        [
            (1, "Pen", 0, "stationery"),
            (2, "PEN1", 5, "stationery"),
            (3, "pen22", 5, ""),
            (4, "Éraser", 10, "stationery"),
            (5, "éraser", 12, None),
            (6, "Ruler", None, "stationery"),
            (7, "Tape", None, None),
        ],
    )


def _show(
    connection: sqlite3.Connection,
    label: str,
    sql: str,
    parameters: tuple[object, ...] | dict[str, object] = (),
) -> None:
    with closing(connection.execute(sql, parameters)) as cursor:
        print(f"{label} -> {cursor.fetchall()}")


def _show_filters(connection: sqlite3.Connection) -> None:
    _show(
        connection,
        "BETWEEN 5 and 10 (inclusive) and category IN ('stationery', '') (ID, quantity, category)",
        _RANGE_FILTER,
        (5, 10, "stationery", ""),
    )

    print("NOT binds before AND, and AND binds before OR. Parentheses change the grouping.")
    parameters = ("stationery", 5, "pen%")
    _show(connection, "A OR B AND NOT C (IDs)", _DEFAULT_PRECEDENCE, parameters)
    _show(connection, "(A OR B) AND NOT C (IDs)", _GROUPED_FILTER, parameters)

    print("LIKE ignores ASCII case by default and compares non-ASCII characters case-sensitively.")
    print("A percent matches zero or more characters. An underscore matches one character.")
    for pattern in ("pen%", "pen_", "é%"):
        _show(connection, f"LIKE {pattern!r} (ID, name)", _NAME_PATTERN, (pattern,))


def _show_ordering(connection: sqlite3.Connection) -> None:
    print("Unique IDs break quantity ties in descending ID order.")
    _show(connection, "Ascending quantity, NULLS LAST (ID, quantity)", _ASCENDING)
    _show(connection, "Descending quantity, NULLS FIRST (ID, quantity)", _DESCENDING)
    _show(connection, "Stable page 1 (limit 2, offset 0)", _PAGE, (2, 0))
    _show(connection, "Stable page 2 (limit 2, offset 2)", _PAGE, (2, 2))


def _show_null_handling(connection: sqlite3.Connection) -> None:
    print("SQL predicates can be true (1), false (0), or unknown (NULL, read as None).")
    _show(
        connection,
        "Unknown AND false, AND true, OR false, OR true, then NOT unknown",
        _TRUTH_VALUES,
        {"unknown": None, "false": False, "true": True},
    )
    print("WHERE keeps only rows whose predicate evaluates to true.")
    _show(connection, "Quantity = NULL (IDs)", _EQUAL_QUANTITY, (None,))
    _show(connection, "Quantity <> NULL (IDs)", _NOT_EQUAL_QUANTITY, (None,))
    _show(connection, "Quantity IS NULL (IDs)", _MISSING_QUANTITY)
    _show(connection, "Quantity IS NOT NULL (IDs)", _KNOWN_QUANTITY)
    _show(connection, "Quantity = 0 (IDs)", _EQUAL_QUANTITY, (0,))
    _show(connection, "Quantity <> 0 excludes unknown quantities (IDs)", _NOT_EQUAL_QUANTITY, (0,))
    _show(
        connection, "Category NOT IN ('stationery', 'tools') (IDs)",
        _NOT_IN_CATEGORY, ("stationery", "tools"),
    )
    print("With NULL in the NOT IN list, a nonmatch gives unknown.")
    _show(
        connection, "Category NOT IN ('stationery', NULL) (IDs)",
        _NOT_IN_CATEGORY, ("stationery", None),
    )
    _show(
        connection,
        "COALESCE supplies display values (ID, stored quantity, display quantity, "
        "stored category, display category)",
        _DISPLAY_VALUES,
        (-1, "uncategorized"),
    )


def main() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        with connection:
            _create_inventory(connection)
        _show_filters(connection)
        _show_ordering(connection)
        _show_null_handling(connection)


if __name__ == "__main__":
    main()
