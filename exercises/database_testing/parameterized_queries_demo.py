"""Demonstrate parameter binding and allowlisted SQL with disposable SQLite data."""

import sqlite3
from contextlib import closing

_INSERT_ITEM = "INSERT INTO inventory (id, name, quantity) VALUES (?, ?, ?)"
_ITEM_BY_ID = "SELECT id, name, quantity FROM inventory WHERE id = ?"
_ITEM_BY_NAME = "SELECT id, name, quantity FROM inventory WHERE name = :name ORDER BY id"
_SORT_COLUMNS = {"name": "name", "quantity": "quantity"}
_SORT_DIRECTIONS = {"asc": "ASC", "desc": "DESC"}
_SQL_LIKE_NAME = "SELECT name FROM inventory; -- sample label"

type _InventoryRow = tuple[int, str, int]


def _create_inventory(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE inventory (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL
        ) STRICT
        """
    )
    connection.execute(_INSERT_ITEM, (1, "Artist's brush", 5))
    connection.executemany(
        _INSERT_ITEM,
        [
            (2, 'Café "fine" brush', 5),
            (3, "", 0),
            (4, _SQL_LIKE_NAME, 3),
            (5, "Meter 50%_A!", 7),
            (6, "Meter 50X_A!", 7),
            (7, "Meter 50%XA!", 2),
            (8, "Meter 50%_A", 4),
        ],
    )


def _find_names(connection: sqlite3.Connection, names: tuple[str, ...]) -> list[_InventoryRow]:
    """Find exact names, with an empty collection matching no rows."""
    if not names:
        return []
    placeholders = ", ".join("?" for _ in names)
    sql = f"SELECT id, name, quantity FROM inventory WHERE name IN ({placeholders}) ORDER BY id"
    with closing(connection.execute(sql, names)) as cursor:
        return cursor.fetchall()


def _sort_inventory(
    connection: sqlite3.Connection, column: str, direction: str
) -> list[_InventoryRow]:
    if column not in _SORT_COLUMNS:
        raise ValueError("Unsupported inventory sort column")
    if direction not in _SORT_DIRECTIONS:
        raise ValueError("Unsupported inventory sort direction")

    sql_column = _SORT_COLUMNS[column]
    sql_direction = _SORT_DIRECTIONS[direction]
    sql = f"SELECT id, name, quantity FROM inventory ORDER BY {sql_column} {sql_direction}, id ASC"
    with closing(connection.execute(sql)) as cursor:
        return cursor.fetchall()


def _find_literal_substring(connection: sqlite3.Connection, text: str) -> list[_InventoryRow]:
    # Escape the escape character first, then escape wildcard characters in the input.
    escaped = text.replace("!", "!!").replace("%", "!%").replace("_", "!_")
    sql = "SELECT id, name, quantity FROM inventory WHERE name LIKE ? ESCAPE '!' ORDER BY id"
    with closing(connection.execute(sql, (f"%{escaped}%",))) as cursor:
        return cursor.fetchall()


def _show_rejected_inputs(connection: sqlite3.Connection) -> None:
    for column, direction in (("quantity + quantity", "desc"), ("quantity", "descending")):
        try:
            _sort_inventory(connection, column, direction)
        except ValueError as error:
            print(f"Rejected before executing SQL ({error}).")
        else:
            raise AssertionError(f"The sort accepted {column!r}, {direction!r}")

    try:
        connection.execute(_INSERT_ITEM, (9, "Missing quantity"))
    except sqlite3.ProgrammingError:
        print("An INSERT with too few positional parameters raised ProgrammingError.")
    else:
        raise AssertionError("The INSERT accepted too few parameters")

    try:
        connection.execute(_ITEM_BY_NAME, {})
    except sqlite3.ProgrammingError:
        print("A SELECT missing its named parameter raised ProgrammingError.")
    else:
        raise AssertionError("The SELECT accepted a missing named parameter")


def _snapshot(
    connection: sqlite3.Connection,
) -> tuple[list[_InventoryRow], list[tuple[str, str, str | None]]]:
    rows = connection.execute("SELECT id, name, quantity FROM inventory ORDER BY id").fetchall()
    schema = connection.execute(
        "SELECT type, name, sql FROM sqlite_schema ORDER BY type, name"
    ).fetchall()
    return rows, schema


def main() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        with connection:
            _create_inventory(connection)

        original = _snapshot(connection)
        print(f"Single and batch inserts stored {len(original[0])} rows.")
        single_row = connection.execute(_ITEM_BY_ID, (1,)).fetchone()
        print(f"Positional binding uses the one-element tuple (1,) -> {single_row}")
        literal_row = connection.execute(_ITEM_BY_NAME, {"name": _SQL_LIKE_NAME}).fetchall()
        print(f"Named binding found the SQL-like text as a literal value -> {literal_row}")
        print(f"IN with two values -> {_find_names(connection, (_SQL_LIKE_NAME, ''))}")
        print(f"IN with no values -> {_find_names(connection, ())}")

        print("SQLite parses identifiers and keywords as SQL syntax. Placeholders bind values.")
        print("The sort query takes column identifiers and direction keywords from allowlists.")
        sorted_ids = [row[0] for row in _sort_inventory(connection, "quantity", "desc")]
        print(f"Quantity descending, then ID ascending -> {sorted_ids}")
        print("Parameter binding keeps input separate from SQL syntax. LIKE still interprets wildcards.")
        literal_matches = _find_literal_substring(connection, "50%_A!")
        print(f"Escaping %, _, and ! inside the bound LIKE pattern -> {literal_matches}")

        _show_rejected_inputs(connection)
        if _snapshot(connection) != original:
            raise AssertionError("The inventory rows or schema changed")
        print("Inventory rows and schema stayed intact after the queries and rejected inputs.")


if __name__ == "__main__":
    main()
