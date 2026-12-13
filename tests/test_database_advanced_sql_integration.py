import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

from exercises.database_testing import advanced_sql_integration_demo as demo
from exercises.database_testing.data_reconciliation import InventoryFinding


@pytest.fixture
def inventory(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(tmp_path / "source.sqlite3", autocommit=True, cached_statements=0)) as connection:
        demo._enable_foreign_keys(connection)
        with connection:
            demo._create_source_data(connection)
        yield connection


def test_reconciliation_matches_snapshot_derived_from_opening_stock_and_movements(
    inventory: sqlite3.Connection,
) -> None:
    result = demo.validate_inventory_at(inventory, 20)

    assert result.is_valid
    assert result.reconciliation.findings == ()
    assert result.duplicate_events == ()
    assert result.reconciliation.expected_quantity_total == result.reconciliation.actual_quantity_total == 21


def test_workflow_reports_simultaneous_snapshot_and_integrity_discrepancies(
    inventory: sqlite3.Connection,
) -> None:
    with inventory:
        inventory.execute("UPDATE actual_inventory SET quantity = ? WHERE item_code = ?", (9, "SKU-10"))
        inventory.execute("DELETE FROM actual_inventory WHERE item_code = ?", ("SKU-20",))
        inventory.execute(demo._INSERT_ACTUAL, ("SKU-999", "Unknown item", 2, "unknown", 99))

    result = demo.validate_inventory_at(inventory, 20)

    assert not result.is_valid
    assert result.duplicate_events == ()
    assert result.reconciliation.findings == (
        InventoryFinding("field_mismatch", "SKU-10", "quantity", 11, 9),
        InventoryFinding(
            "invalid_category_reference", "SKU-999", "category_id",
            "an existing category ID or NULL", (99,), "actual",
        ),
        InventoryFinding("missing_record", "SKU-20", "record_count", 1, 0),
        InventoryFinding("quantity_total_mismatch", None, "quantity", 21, 18),
        InventoryFinding("unexpected_record", "SKU-999", "record_count", 0, 1),
        InventoryFinding(
            "unsupported_status", "SKU-999", "status", ("active", "discontinued"), ("unknown",), "actual",
        ),
    )


def test_conflicting_duplicate_is_excluded_from_stock_and_status_but_fails_verdict(
    inventory: sqlite3.Connection,
) -> None:
    with inventory:
        inventory.executemany(demo._INSERT_MOVEMENT, [
            (105, 10, 20, "hammer-receipt", 50, "active"),
            (106, 10, 21, "hammer-receipt", 70, "active"),
        ])

    result = demo.validate_inventory_at(inventory, 20)

    assert not result.is_valid
    assert result.reconciliation.is_valid
    assert result.reconciliation.expected_quantity_total == 21
    assert result.duplicate_events == (demo.DuplicateSourceEvent("SKU-10", "hammer-receipt", 101, 105),)


def test_historical_cutoff_and_latest_status_respect_timestamps_then_event_ids(
    inventory: sqlite3.Connection,
) -> None:
    before_cutoff = demo.validate_inventory_at(inventory, 19)
    assert before_cutoff.reconciliation.findings == (
        InventoryFinding("field_mismatch", "SKU-10", "quantity", 13, 11),
        InventoryFinding("field_mismatch", "SKU-10", "status", "active", "discontinued"),
        InventoryFinding("field_mismatch", "SKU-20", "quantity", 4, 3),
        InventoryFinding("field_mismatch", "SKU-20", "status", "discontinued", "active"),
        InventoryFinding("quantity_total_mismatch", None, "quantity", 24, 21),
    )
    assert demo.validate_inventory_at(inventory, 20).is_valid
    assert demo.validate_inventory_at(inventory, 21).reconciliation.findings == (
        InventoryFinding("field_mismatch", "SKU-10", "quantity", 15, 11),
        InventoryFinding("field_mismatch", "SKU-10", "status", "active", "discontinued"),
        InventoryFinding("quantity_total_mismatch", None, "quantity", 25, 21),
    )


def test_movement_index_changes_access_plan_without_changing_validation(inventory: sqlite3.Connection) -> None:
    # The earlier cutoff produces findings, so this checks preservation of more than a passing verdict.
    before = demo.validate_inventory_at(inventory, 19)
    before_plan = demo._movement_access_plan(inventory, 19)
    assert any(detail.startswith("SCAN ") for detail in before_plan), before_plan

    with inventory:
        inventory.execute(demo._CREATE_MOVEMENT_INDEX)

    after_plan = demo._movement_access_plan(inventory, 19)
    assert any(
        detail.startswith("SEARCH ") and "idx_stock_movements_minute" in detail for detail in after_plan
    ), after_plan
    assert demo.validate_inventory_at(inventory, 19) == before


def test_read_only_workflow_sees_pending_source_data_without_committing_it(
    inventory: sqlite3.Connection, tmp_path: Path,
) -> None:
    # The fixture has committed its setup, and foreign-key setup left autocommit off.
    inventory.autocommit = True
    inventory.execute("BEGIN")
    try:
        inventory.execute("UPDATE actual_inventory SET quantity = ? WHERE item_code = ?", (10, "SKU-10"))
        inventory.execute("PRAGMA query_only = ON")
        original_changes = inventory.total_changes
        result = demo.validate_inventory_at(inventory, 20)
        assert inventory.total_changes == original_changes
        assert inventory.autocommit is True
        assert inventory.in_transaction
        assert result.reconciliation.findings == (
            InventoryFinding("field_mismatch", "SKU-10", "quantity", 11, 10),
            InventoryFinding("quantity_total_mismatch", None, "quantity", 21, 20),
        )
        with closing(sqlite3.connect(tmp_path / "source.sqlite3", autocommit=True)) as observer:
            assert observer.execute(
                "SELECT quantity FROM actual_inventory WHERE item_code = ?", ("SKU-10",)
            ).fetchone() == (11,)
    finally:
        try:
            inventory.execute("PRAGMA query_only = OFF")
        finally:
            if inventory.in_transaction:
                inventory.execute("ROLLBACK")

    assert not inventory.in_transaction
    assert inventory.execute(
        "SELECT quantity FROM actual_inventory WHERE item_code = ?", ("SKU-10",)
    ).fetchone() == (11,)
    assert demo.validate_inventory_at(inventory, 20).is_valid
