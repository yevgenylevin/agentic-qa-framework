"""Demonstrate inventory CRUD and cursor behavior with SQLite."""

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

_INSERT_ITEM = "INSERT INTO inventory (name, quantity, status) VALUES (?, ?, ?)"
_SELECT_INVENTORY = "SELECT id, name, quantity, status FROM inventory ORDER BY id"
_UPDATE_ITEM = "UPDATE inventory SET quantity = ?, status = ? WHERE id = ?"
_DELETE_ITEM = "DELETE FROM inventory WHERE id = ?"


def _create_inventory(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE inventory (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            status TEXT NOT NULL
        ) STRICT
        """
    )


def _insert_demo_rows(cursor: sqlite3.Cursor) -> int:
    cursor.execute(_INSERT_ITEM, ("Notebook", 5, "in stock"))
    notebook_id = cursor.lastrowid
    if notebook_id is None:
        raise AssertionError("The single INSERT did not report a row ID")
    print(f"INSERT affected {cursor.rowcount} row (lastrowid={notebook_id}).")

    cursor.executemany(
        _INSERT_ITEM,
        [("Pencil", 12, "in stock"), ("Ruler", 4, "in stock"), ("Eraser", 0, "out of stock")],
    )
    print(f"executemany() affected {cursor.rowcount} rows.")
    return notebook_id


def _show_fetches(cursor: sqlite3.Cursor) -> None:
    cursor.execute(_SELECT_INVENTORY)
    print(f"fetchone() returned the first row {cursor.fetchone()!r}.")
    print(f"fetchmany(2) returned the next two rows {cursor.fetchmany(2)!r}.")
    print(f"fetchall() returned the remaining rows {cursor.fetchall()!r}.")
    print(f"After exhaustion, fetchone() returned {cursor.fetchone()!r}.")


def _apply_demo_changes(cursor: sqlite3.Cursor, notebook_id: int) -> None:
    cursor.execute(_UPDATE_ITEM, (0, "out of stock", notebook_id))
    print(f"UPDATE for ID {notebook_id} affected {cursor.rowcount} row.")

    pencil_id = 2  # The second row inserted into this fresh database.
    cursor.execute(_DELETE_ITEM, (pencil_id,))
    print(f"DELETE for ID {pencil_id} affected {cursor.rowcount} row.")

    missing_id = 999
    cursor.execute(_UPDATE_ITEM, (7, "in stock", missing_id))
    updated_count = cursor.rowcount
    cursor.execute(_DELETE_ITEM, (missing_id,))
    print(
        f"UPDATE and DELETE for missing ID {missing_id} ran successfully "
        f"and affected {updated_count} and {cursor.rowcount} rows, respectively."
    )


def _run_demo(database_path: Path) -> None:
    with closing(sqlite3.connect(database_path, autocommit=False)) as connection:
        _create_inventory(connection)
        with closing(connection.cursor()) as cursor:
            notebook_id = _insert_demo_rows(cursor)
            _show_fetches(cursor)
            _apply_demo_changes(cursor, notebook_id)
        connection.commit()

    with closing(sqlite3.connect(database_path, autocommit=False)) as reopened:
        rows = reopened.execute(_SELECT_INVENTORY).fetchall()
        if rows != [
            (notebook_id, "Notebook", 0, "out of stock"),
            (3, "Ruler", 4, "in stock"),
            (4, "Eraser", 0, "out of stock"),
        ]:
            raise AssertionError(f"Unexpected inventory after reopening: {rows!r}")

    print(f"Reopened inventory contains the updated item and unchanged items {rows!r}.")


def main() -> None:
    with TemporaryDirectory() as directory:
        _run_demo(Path(directory) / "inventory.sqlite3")


if __name__ == "__main__":
    main()
