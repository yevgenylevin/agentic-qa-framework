"""Exercise the configured database client on a disposable inventory workflow."""

import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from exercises.database_testing.data_reconciliation import reconcile_inventory
from exercises.database_testing.database_client import DatabaseClient, QueryResult
from exercises.database_testing.database_client_factory import create_database_client
from exercises.database_testing.database_errors import DatabaseOperation, diagnose_database_error
from exercises.file_handling.unified_configuration_loader import load_unified_configuration

_READ_INVENTORY = "SELECT item_code, quantity FROM actual_inventory ORDER BY item_code"
_INSERT_ITEM = """
    INSERT INTO actual_inventory (item_code, name, quantity, status, category_id)
    VALUES (?, ?, ?, ?, ?)
"""
_RESTOCK_ITEM = "UPDATE actual_inventory SET quantity = quantity + :units WHERE item_code = :code"


def _configured_inventory_client(path: Path, *, create_if_missing: bool = False) -> DatabaseClient:
    configuration = load_unified_configuration(
        "development",
        env_path=path.parent / ".env",
        process_environment={},
        runtime_overrides={"database": {
            "path": str(path), "timeout": 0.25, "create_if_missing": create_if_missing,
        }},
    )
    return create_database_client(configuration)


def _initialize_inventory(client: DatabaseClient) -> None:
    with client.transaction():
        client.execute("CREATE TABLE categories (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE) STRICT")
        client.execute("""
            CREATE TABLE actual_inventory (
                item_code TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity >= 0),
                status TEXT NOT NULL CHECK (status IN ('active', 'discontinued')),
                category_id INTEGER REFERENCES categories (id)
            ) STRICT
        """)
        client.execute("""
            CREATE TABLE expected_inventory (
                item_code TEXT PRIMARY KEY, name TEXT NOT NULL, quantity INTEGER NOT NULL,
                status TEXT NOT NULL, category_id INTEGER
            ) STRICT
        """)
        client.execute_many("INSERT INTO categories (id, name) VALUES (?, ?)", [(1, "Tools"), (2, "Paper goods")])
        client.execute_many(_INSERT_ITEM, [
            ("SKU-10", "Brush", 3, "active", 1),
            ("SKU-20", "Notebook", 5, "active", 2),
        ])
        # The expected snapshot represents the independently planned restock.
        client.execute_many("INSERT INTO expected_inventory VALUES (?, ?, ?, ?, ?)", [
            ("SKU-10", "Brush", 4, "active", 1),
            ("SKU-20", "Notebook", 5, "active", 2),
        ])


def _attempt_failed_restock(client: DatabaseClient) -> None:
    with client.transaction():
        client.execute(_RESTOCK_ITEM, {"units": 50, "code": "SKU-10"})
        client.execute(_INSERT_ITEM, ("SKU-20", "Duplicate notebook", 1, "active", 2))


def main() -> None:
    initial = QueryResult(("item_code", "quantity"), (("SKU-10", 3), ("SKU-20", 5)))
    final = QueryResult(("item_code", "quantity"), (("SKU-10", 4), ("SKU-20", 5)))
    with TemporaryDirectory() as directory:
        path = Path(directory) / "inventory.sqlite3"
        with _configured_inventory_client(path, create_if_missing=True) as writer:
            _initialize_inventory(writer)
            with _configured_inventory_client(path) as observer:
                if observer.query(_READ_INVENTORY) != initial:
                    raise AssertionError("Observer did not see the expected committed inventory")
                print(f"Committed inventory visible to an independent client -> {initial.rows}")

                try:
                    _attempt_failed_restock(writer)
                except sqlite3.IntegrityError as error:
                    print(f"Failed restock -> {diagnose_database_error(DatabaseOperation.EXECUTE, error)}")
                else:
                    raise AssertionError("Expected the duplicate code to fail")
                if writer.in_transaction or writer.query(_READ_INVENTORY) != initial:
                    raise AssertionError("Failed restock left changes or an open transaction")

                with writer.transaction():
                    writer.execute(_RESTOCK_ITEM, {"units": 1, "code": "SKU-10"})
                    if writer.query(_READ_INVENTORY) != final or observer.query(_READ_INVENTORY) != initial:
                        raise AssertionError("Unexpected inventory visibility during the restock")
                if observer.query(_READ_INVENTORY) != final:
                    raise AssertionError("Observer did not see the committed restock")
                print(f"Recovered restock committed -> {final.rows}")

        with _configured_inventory_client(path) as reopened:
            if reopened.query(_READ_INVENTORY) != final:
                raise AssertionError("Reopened inventory differs from the expected rows")
            reconciliation = reconcile_inventory(reopened.connection)
            if not reconciliation.is_valid:
                raise AssertionError("Reopened inventory did not reconcile with the expected snapshot")
            print(f"Reopened inventory reconciled (findings={reconciliation.finding_count}).")
        if any(client.is_open for client in (writer, observer, reopened)):
            raise AssertionError("An inventory client stayed open after its context")
        print("All inventory clients closed.")


if __name__ == "__main__":
    main()
