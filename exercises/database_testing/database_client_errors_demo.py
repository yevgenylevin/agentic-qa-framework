"""Show safe database diagnostics and deterministic SQLite lock contention."""

import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from exercises.database_testing.database_client import DatabaseClient
from exercises.database_testing.database_errors import DatabaseOperation, diagnose_database_error

_INSERT = "INSERT INTO items (name) VALUES (?)"


def main() -> None:
    with TemporaryDirectory() as directory:
        path = Path(directory) / "stock.sqlite3"
        with DatabaseClient(path, create_if_missing=True) as writer, DatabaseClient(path, timeout=0) as contender:
            writer.execute("CREATE TABLE items (name TEXT NOT NULL UNIQUE)")
            writer.execute(_INSERT, ("Notebook",))
            (busy_timeout,) = contender.connection.execute("PRAGMA busy_timeout").fetchone()
            print(f"Configured busy timeout (milliseconds) -> {busy_timeout}")
            print("SQLite's busy timeout governs eligible lock waits. Query execution has no deadline here.")

            try:
                writer.execute(_INSERT, ("Notebook",))
            except sqlite3.IntegrityError as error:
                print(f"Unique constraint -> {diagnose_database_error(DatabaseOperation.EXECUTE, error)}")

            with writer.transaction():
                writer.execute(_INSERT, ("Ruler",))
                try:
                    contender.execute(_INSERT, ("Brush",))
                except sqlite3.OperationalError as error:
                    print(f"Contending writer -> {diagnose_database_error(DatabaseOperation.EXECUTE, error)}")

            contender.execute(_INSERT, ("Brush",))
            print(f"A separate write after lock release succeeded -> {contender.query('SELECT COUNT(*) FROM items').rows}")

        try:
            with DatabaseClient(Path(directory) / "missing.sqlite3"):
                raise AssertionError("Existing-only mode unexpectedly opened a missing database")
        except sqlite3.OperationalError as error:
            print(f"Missing file -> {diagnose_database_error(DatabaseOperation.OPEN, error)}")


if __name__ == "__main__":
    main()
