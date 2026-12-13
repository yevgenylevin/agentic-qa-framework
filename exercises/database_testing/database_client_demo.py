"""Demonstrate DatabaseClient ownership and file creation policy."""

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from exercises.database_testing.database_client import DatabaseClient


def main() -> None:
    with closing(DatabaseClient(timeout=0.25)) as memory:
        print(f"Memory client starts closed (open={memory.is_open}).")
        memory.open()
        connection = memory.connection
        memory.open()
        foreign_keys = connection.execute("PRAGMA foreign_keys").fetchone()
        timeout_ms = connection.execute("PRAGMA busy_timeout").fetchone()
        print(f"Repeated open reused the connection (same={memory.connection is connection}).")
        print(f"Connection settings (autocommit={connection.autocommit}, foreign_keys={foreign_keys}, timeout_ms={timeout_ms}).")
        memory.close()
        memory.close()
        print(f"Repeated close left the client closed (open={memory.is_open}).")

    with TemporaryDirectory() as directory:
        path = Path(directory) / "inventory.sqlite3"
        existing_only = DatabaseClient(path)
        try:
            with existing_only:
                raise AssertionError("Existing-file mode accepted a missing database")
        except sqlite3.OperationalError:
            print(f"Existing-file mode rejected the missing path (file_exists={path.exists()}).")

        with DatabaseClient(path, create_if_missing=True) as new_database:
            new_database.connection.execute("CREATE TABLE inventory (name TEXT NOT NULL)")
            new_database.connection.execute("INSERT INTO inventory (name) VALUES (?)", ("Notebook",))

        with existing_only:
            rows = existing_only.connection.execute("SELECT name FROM inventory").fetchall()
            print(f"Reopened database contains {rows}.")
        print(f"Leaving the context closed the file connection (open={existing_only.is_open}).")


if __name__ == "__main__":
    main()
