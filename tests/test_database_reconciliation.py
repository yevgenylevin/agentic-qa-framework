import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from exercises.database_testing.data_reconciliation import InventoryFinding, reconcile_inventory
from exercises.database_testing.data_reconciliation_demo import _create_snapshot_schema


@pytest.fixture
def inventory() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        with connection:
            _create_snapshot_schema(connection)
            connection.executemany("INSERT INTO categories (id) VALUES (?)", [(1,), (2,)])
        yield connection


def test_matching_valid_snapshots_allow_optional_values_and_zero(inventory: sqlite3.Connection) -> None:
    rows = [("A", "", 0, "active", 1), ("B", None, None, "discontinued", None)]
    inventory.executemany("INSERT INTO expected_inventory VALUES (?, ?, ?, ?, ?)", rows)
    inventory.executemany("INSERT INTO actual_inventory VALUES (?, ?, ?, ?, ?)", reversed(rows))

    result = reconcile_inventory(inventory)

    assert result.is_valid
    assert result.findings == ()
    assert result.finding_counts == {}
    assert result.finding_count == 0
    assert (result.expected_quantity_total, result.actual_quantity_total) == (0, 0)


def test_empty_snapshots_match_but_empty_and_zero_quantity_have_different_totals(
    inventory: sqlite3.Connection,
) -> None:
    empty = reconcile_inventory(inventory)
    assert empty.is_valid
    assert (empty.expected_quantity_total, empty.actual_quantity_total) == (None, None)

    inventory.execute("INSERT INTO actual_inventory VALUES (?, ?, ?, ?, ?)", ("Z", "Tape", 0, "active", None))
    result = reconcile_inventory(inventory)
    assert result.findings == (
        InventoryFinding("quantity_total_mismatch", None, "quantity", None, 0),
        InventoryFinding("unexpected_record", "Z", "record_count", 0, 1),
    )


def test_missing_and_unexpected_records_are_compared_by_exact_business_code(
    inventory: sqlite3.Connection,
) -> None:
    inventory.execute("INSERT INTO expected_inventory VALUES (?, ?, ?, ?, ?)", ("SKU-A", "Brush", 2, "active", 1))
    inventory.execute("INSERT INTO actual_inventory VALUES (?, ?, ?, ?, ?)", ("sku-a", "Brush", 2, "active", 1))

    result = reconcile_inventory(inventory)

    assert not result.is_valid
    assert result.findings == (
        InventoryFinding("missing_record", "SKU-A", "record_count", 1, 0),
        InventoryFinding("unexpected_record", "sku-a", "record_count", 0, 1),
    )


def test_equal_quantity_totals_preserve_field_mismatches_and_null_distinctions(
    inventory: sqlite3.Connection,
) -> None:
    inventory.executemany(
        "INSERT INTO expected_inventory VALUES (?, ?, ?, ?, ?)",
        [("A", None, 4, "active", None), ("B", "Wrench", 0, "active", 1), ("C", "Tape", None, "active", None)],
    )
    inventory.executemany(
        "INSERT INTO actual_inventory VALUES (?, ?, ?, ?, ?)",
        [("C", "Tape", 0, "active", None), ("B", "Wrench", 4, "discontinued", 1), ("A", "", 0, "active", 1)],
    )

    result = reconcile_inventory(inventory)

    assert not result.is_valid
    assert (result.expected_quantity_total, result.actual_quantity_total) == (4, 4)
    assert result.findings == (
        InventoryFinding("field_mismatch", "A", "category_id", None, 1),
        InventoryFinding("field_mismatch", "A", "name", None, ""),
        InventoryFinding("field_mismatch", "A", "quantity", 4, 0),
        InventoryFinding("field_mismatch", "B", "quantity", 0, 4),
        InventoryFinding("field_mismatch", "B", "status", "active", "discontinued"),
        InventoryFinding("field_mismatch", "C", "quantity", None, 0),
    )
    assert result.finding_counts == {"field_mismatch": 6}


def test_duplicate_codes_report_both_counts_without_arbitrary_field_comparisons(
    inventory: sqlite3.Connection,
) -> None:
    inventory.executemany(
        "INSERT INTO expected_inventory VALUES (?, ?, ?, ?, ?)",
        [("A", "Brush", 4, "active", 1), ("B", "File", 0, "active", None), ("B", "File", 0, "active", None)],
    )
    inventory.executemany(
        "INSERT INTO actual_inventory VALUES (?, ?, ?, ?, ?)",
        [
            ("A", "Brush", 1, "active", 1), ("A", "Brush changed", 3, "active", 1),
            ("B", "File", 0, "active", None), ("B", "File", 0, "active", None),
        ],
    )

    result = reconcile_inventory(inventory)

    assert result.findings == (
        InventoryFinding("duplicate_identifier", "A", "record_count", 1, 2),
        InventoryFinding("duplicate_identifier", "B", "record_count", 2, 2),
    )
    assert result.finding_counts == {"duplicate_identifier": 2}


def test_integrity_checks_group_distinct_violations_on_both_sides(inventory: sqlite3.Connection) -> None:
    inventory.executemany(
        "INSERT INTO expected_inventory VALUES (?, ?, ?, ?, ?)",
        [("X", "Wrench", 1, "active", 1), ("Y", "File", 0, "unknown", None)],
    )
    inventory.executemany(
        "INSERT INTO actual_inventory VALUES (?, ?, ?, ?, ?)",
        [
            ("X", "Wrench", -2, "bogus", 99), ("X", "Wrench", -2, "bogus", 99),
            ("X", "Wrench", -4, None, 98), ("Y", "File", 0, "unknown", None),
            ("Z", "Tape", 0, "active", None),
        ],
    )

    result = reconcile_inventory(inventory)

    assert not result.is_valid
    assert result.findings == (
        InventoryFinding("duplicate_identifier", "X", "record_count", 1, 3),
        InventoryFinding("invalid_category_reference", "X", "category_id", "an existing category ID or NULL", (98, 99), "actual"),
        InventoryFinding("negative_quantity", "X", "quantity", "a nonnegative quantity or NULL", (-4, -2), "actual"),
        InventoryFinding("quantity_total_mismatch", None, "quantity", 1, -8),
        InventoryFinding("unexpected_record", "Z", "record_count", 0, 1),
        InventoryFinding("unsupported_status", "X", "status", ("active", "discontinued"), (None, "bogus"), "actual"),
        InventoryFinding("unsupported_status", "Y", "status", ("active", "discontinued"), ("unknown",), "actual"),
        InventoryFinding("unsupported_status", "Y", "status", ("active", "discontinued"), ("unknown",), "expected"),
    )
    assert result.finding_count == 8
    assert result.finding_counts == {
        "duplicate_identifier": 1, "invalid_category_reference": 1, "negative_quantity": 1,
        "quantity_total_mismatch": 1, "unexpected_record": 1, "unsupported_status": 3,
    }


def test_reconciliation_succeeds_with_query_only_and_leaves_pending_changes_uncommitted(
    inventory: sqlite3.Connection,
) -> None:
    inventory.execute("INSERT INTO actual_inventory VALUES (?, ?, ?, ?, ?)", ("A", "Brush", 3, "active", 1))
    inventory.execute("PRAGMA query_only = ON")
    inventory.row_factory = sqlite3.Row
    try:
        first = reconcile_inventory(inventory)
        assert first == reconcile_inventory(inventory)
        assert first.findings == (
            InventoryFinding("quantity_total_mismatch", None, "quantity", None, 3),
            InventoryFinding("unexpected_record", "A", "record_count", 0, 1),
        )
        assert inventory.row_factory is sqlite3.Row
        row = inventory.execute("SELECT * FROM actual_inventory").fetchone()
        assert tuple(row) == ("A", "Brush", 3, "active", 1)
    finally:
        inventory.execute("PRAGMA query_only = OFF")

    inventory.rollback()
    assert inventory.execute("SELECT * FROM actual_inventory").fetchall() == []
