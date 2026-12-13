"""Demonstrate SQLite transactions, persistence, and connection cleanup."""

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def _demonstrate_in_memory_isolation() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as first:
        first.execute("CREATE TABLE samples (id INTEGER PRIMARY KEY)")
        first.execute("INSERT INTO samples (id) VALUES (1)")
        first.commit()
        if first.execute("SELECT id FROM samples").fetchall() != [(1,)]:
            raise AssertionError("The in-memory connection did not retain its row")

        with closing(sqlite3.connect(":memory:", autocommit=False)) as second:
            table = second.execute(
                "SELECT name FROM sqlite_schema WHERE type = 'table' AND name = 'samples'"
            ).fetchone()
            if table is not None:
                raise AssertionError("Independent in-memory connections shared a table")

    print("In-memory SQLite kept the table and row private to the first connection.")


def _demonstrate_file_transactions(database_path: Path) -> None:
    with closing(sqlite3.connect(database_path, autocommit=False)) as connection:
        connection.execute("CREATE TABLE samples (id INTEGER PRIMARY KEY)")
        connection.execute("INSERT INTO samples (id) VALUES (1)")
        connection.commit()

        connection.execute("INSERT INTO samples (id) VALUES (2)")
        connection.rollback()

        with connection:
            connection.execute("INSERT INTO samples (id) VALUES (3)")

        try:
            with connection:
                connection.execute("INSERT INTO samples (id) VALUES (4)")
                connection.execute("INSERT INTO samples (id) VALUES (3)")
        except sqlite3.IntegrityError:
            print("Duplicate primary key raised IntegrityError inside the transaction.")
        else:
            raise AssertionError("SQLite accepted a duplicate primary key")

        # Both transaction blocks have exited, and the same connection still works.
        rows = connection.execute("SELECT id FROM samples ORDER BY id").fetchall()
        if rows != [(1,), (3,)]:
            raise AssertionError(f"Unexpected rows after commit and rollback: {rows}")
        print("The connection stayed open after both transaction blocks.")

    try:
        connection.execute("SELECT 1")
    except sqlite3.ProgrammingError:
        print("The closed connection rejected a query with ProgrammingError.")
    else:
        raise AssertionError("The closed connection accepted a query")

    with closing(sqlite3.connect(database_path, autocommit=False)) as reopened:
        persisted_rows = reopened.execute("SELECT id FROM samples ORDER BY id").fetchall()
        if persisted_rows != rows:
            raise AssertionError(f"Unexpected rows after reopening: {persisted_rows}")

    print("Reopened file retained IDs 1 (explicit commit) and 3 (context commit).")
    print("IDs 2 (explicit rollback) and 4 (context rollback) were discarded.")


def main() -> None:
    _demonstrate_in_memory_isolation()
    with TemporaryDirectory() as directory:
        _demonstrate_file_transactions(Path(directory) / "lifecycle.sqlite3")
    print("Temporary database directory removed.")


if __name__ == "__main__":
    main()
