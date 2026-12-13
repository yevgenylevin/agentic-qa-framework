import sqlite3
from pathlib import Path

import pytest

from exercises.database_testing import database_client_integration_demo as demo
from exercises.database_testing.data_reconciliation import InventoryFinding, reconcile_inventory
from exercises.database_testing.database_client import DatabaseClient, QueryResult
from exercises.database_testing.database_errors import (
    DatabaseFailureCategory,
    DatabaseOperation,
    diagnose_database_error,
)

_INITIAL = QueryResult(("item_code", "quantity"), (("SKU-10", 3), ("SKU-20", 5)))
_FINAL = QueryResult(("item_code", "quantity"), (("SKU-10", 4), ("SKU-20", 5)))


def test_configured_inventory_is_visible_after_commit_and_persists_after_reopening(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = tmp_path / "inventory.sqlite3"
    ambient_path = tmp_path / "ambient.sqlite3"
    monkeypatch.setenv("QA_DATABASE_PATH", str(ambient_path))
    monkeypatch.setenv("QA_DATABASE_TIMEOUT", "99")
    writer = demo._configured_inventory_client(path, create_if_missing=True)
    assert not writer.is_open
    assert not path.exists()

    with writer:
        handle = writer.connection
        assert handle.autocommit is True
        assert handle.execute("PRAGMA busy_timeout").fetchone() == (250,)
        demo._initialize_inventory(writer)

        with demo._configured_inventory_client(path) as observer:
            assert observer.query(demo._READ_INVENTORY) == _INITIAL
            with writer.transaction():
                writer.execute(demo._RESTOCK_ITEM, {"units": 1, "code": "SKU-10"})
                assert writer.query(demo._READ_INVENTORY) == _FINAL
                assert observer.query(demo._READ_INVENTORY) == _INITIAL
            assert observer.query(demo._READ_INVENTORY) == _FINAL
        assert not observer.is_open

    assert not writer.is_open
    with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
        handle.execute("SELECT 1")
    assert not ambient_path.exists()
    with demo._configured_inventory_client(path) as reopened:
        assert reopened.query(demo._READ_INVENTORY) == _FINAL
    assert not reopened.is_open


def test_failed_restock_produces_safe_diagnostic_and_can_be_reconciled_after_recovery(
    tmp_path: Path,
) -> None:
    path = tmp_path / "inventory.sqlite3"
    with demo._configured_inventory_client(path, create_if_missing=True) as writer:
        demo._initialize_inventory(writer)
        with pytest.raises(sqlite3.IntegrityError) as caught:
            demo._attempt_failed_restock(writer)

        diagnostic = diagnose_database_error(DatabaseOperation.EXECUTE, caught.value)
        assert diagnostic.category is DatabaseFailureCategory.INTEGRITY
        assert diagnostic.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY
        assert diagnostic.sqlite_primary_code == sqlite3.SQLITE_CONSTRAINT
        assert diagnostic.sqlite_errorname == "SQLITE_CONSTRAINT_PRIMARYKEY"
        for text in ("INSERT INTO", "actual_inventory", "SKU-20", "Duplicate notebook", str(path)):
            assert text not in str(diagnostic)

        assert not writer.in_transaction
        assert writer.query(demo._READ_INVENTORY) == _INITIAL
        before_restock = reconcile_inventory(writer.connection)
        assert before_restock.findings == (
            InventoryFinding("field_mismatch", "SKU-10", "quantity", 4, 3),
            InventoryFinding("quantity_total_mismatch", None, "quantity", 9, 8),
        )

        with writer.transaction():
            writer.execute(demo._RESTOCK_ITEM, {"units": 1, "code": "SKU-10"})

    with demo._configured_inventory_client(path) as reopened:
        assert reopened.query(demo._READ_INVENTORY) == _FINAL
        result = reconcile_inventory(reopened.connection)
        assert result.is_valid
        assert result.findings == ()
        assert (result.expected_quantity_total, result.actual_quantity_total) == (9, 9)


def test_function_scoped_clients_run_the_same_workflow_with_isolated_state(
    memory_database_client: DatabaseClient, file_database_client: DatabaseClient,
) -> None:
    demo._initialize_inventory(file_database_client)
    assert memory_database_client.query(
        "SELECT name FROM sqlite_schema WHERE name = ?", ("actual_inventory",)
    ).rows == ()

    demo._initialize_inventory(memory_database_client)
    with memory_database_client.transaction():
        memory_database_client.execute(demo._RESTOCK_ITEM, {"units": 1, "code": "SKU-10"})

    assert memory_database_client.query(demo._READ_INVENTORY) == _FINAL
    assert reconcile_inventory(memory_database_client.connection).is_valid
    assert file_database_client.query(demo._READ_INVENTORY) == _INITIAL
    assert reconcile_inventory(file_database_client.connection).finding_counts == {
        "field_mismatch": 1, "quantity_total_mismatch": 1,
    }
