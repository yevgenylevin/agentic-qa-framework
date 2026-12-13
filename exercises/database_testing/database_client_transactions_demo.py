"""Demonstrate DatabaseClient transaction ownership and atomic batches."""

import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from exercises.database_testing.database_client import DatabaseClient

_INSERT = "INSERT INTO stock (name) VALUES (?)"
_READ_STOCK = "SELECT name FROM stock ORDER BY name"


def main() -> None:
    with TemporaryDirectory() as directory:
        path = Path(directory) / "stock.sqlite3"
        with DatabaseClient(path, create_if_missing=True) as writer:
            writer.execute("CREATE TABLE stock (name TEXT PRIMARY KEY)")
            with DatabaseClient(path) as observer:
                with writer.transaction():
                    writer.execute(_INSERT, ("Brush",))
                    writer.execute(_INSERT, ("Ruler",))
                    print(f"Writer before commit -> {writer.query(_READ_STOCK).rows}")
                    print(f"Observer before commit -> {observer.query(_READ_STOCK).rows}")
                print(f"Observer after commit -> {observer.query(_READ_STOCK).rows}")

            try:
                with writer.transaction():
                    writer.execute_many(_INSERT, [("Tape",), ("Brush",)])
            except sqlite3.IntegrityError:
                print(f"Failed batch rolled back -> {writer.query(_READ_STOCK).rows}")

            writer.execute("""
                CREATE TABLE audit (
                    item TEXT REFERENCES stock (name) DEFERRABLE INITIALLY DEFERRED
                )
            """)
            try:
                with writer.transaction():
                    writer.execute("INSERT INTO audit VALUES (?)", ("Missing item",))
            except sqlite3.IntegrityError:
                rows = writer.query("SELECT item FROM audit").rows
                print(f"Deferred constraint failed at commit (active={writer.in_transaction}, audit_rows={rows}).")

            with writer.transaction():
                writer.execute("INSERT INTO audit VALUES (?)", ("Brush",))
            print(f"Client reused after rollback -> {writer.query('SELECT item FROM audit').rows}")


if __name__ == "__main__":
    main()
