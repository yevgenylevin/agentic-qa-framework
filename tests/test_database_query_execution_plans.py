import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from exercises.database_testing import query_execution_plans_demo as demo

_DAY = ("2025-02-01 00:00:00", "2025-02-02 00:00:00")
_WAREHOUSE_DAY = (99, *_DAY)
_EXPECTED_DAY_ROWS = [
    (602, "2025-02-01 00:00:00"),
    (605, "2025-02-01 10:00:00"),
    (603, "2025-02-01 12:30:00"),
    (606, "2025-02-01 12:30:00"),
]
_EXPECTED_WAREHOUSE_DAY_ROWS = [
    (602, "2025-02-01 00:00:00"),
    (603, "2025-02-01 12:30:00"),
    (606, "2025-02-01 12:30:00"),
]


@pytest.fixture
def inventory() -> Iterator[sqlite3.Connection]:
    # Fresh EXPLAIN prepares allow the same query to be inspected after schema changes.
    with closing(sqlite3.connect(":memory:", autocommit=False, cached_statements=0)) as connection:
        with connection:
            demo._create_inventory_events(connection)
        yield connection


def _has_order_by_sort(plan: tuple[str, ...]) -> bool:
    return any("TEMP B-TREE" in detail and "ORDER BY" in detail for detail in plan)


def test_single_column_index_changes_table_scan_to_covering_search_and_avoids_sort(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute("SELECT COUNT(*), COUNT(DISTINCT warehouse_id) FROM inventory_events").fetchone() == (606, 13)
    before = demo._explain_plan(inventory, demo._DAY_BY_RANGE, _DAY)
    assert any(detail.startswith("SCAN ") and "INDEX" not in detail for detail in before), before
    assert _has_order_by_sort(before), before
    assert inventory.execute(demo._DAY_BY_RANGE, _DAY).fetchall() == _EXPECTED_DAY_ROWS

    inventory.execute(demo._CREATE_TIMESTAMP_INDEX)
    after = demo._explain_plan(inventory, demo._DAY_BY_RANGE, _DAY)
    assert any(
        detail.startswith("SEARCH ") and "COVERING INDEX idx_inventory_timestamp" in detail
        for detail in after
    ), after
    assert not _has_order_by_sort(after), after
    assert inventory.execute(demo._DAY_BY_RANGE, _DAY).fetchall() == _EXPECTED_DAY_ROWS


def test_index_metadata_and_table_scan_restored_after_drop(inventory: sqlite3.Connection) -> None:
    assert inventory.execute(demo._INDEX_LIST, ("inventory_events",)).fetchall() == []
    inventory.execute(demo._CREATE_TIMESTAMP_INDEX)
    assert inventory.execute(demo._INDEX_LIST, ("inventory_events",)).fetchall() == [
        ("idx_inventory_timestamp", 0),
    ]
    assert inventory.execute(demo._INDEX_COLUMNS, ("idx_inventory_timestamp",)).fetchall() == [
        ("stocked_at",),
    ]
    indexed = demo._explain_plan(inventory, demo._DAY_BY_RANGE, _DAY)
    assert any(detail.startswith("SEARCH ") for detail in indexed), indexed

    inventory.execute(demo._DROP_TIMESTAMP_INDEX)
    assert inventory.execute(demo._INDEX_LIST, ("inventory_events",)).fetchall() == []
    dropped = demo._explain_plan(inventory, demo._DAY_BY_RANGE, _DAY)
    assert any(detail.startswith("SCAN ") and "INDEX" not in detail for detail in dropped), dropped
    assert _has_order_by_sort(dropped), dropped
    assert inventory.execute(demo._DAY_BY_RANGE, _DAY).fetchall() == _EXPECTED_DAY_ROWS


def test_wrapping_timestamp_in_date_scans_the_index_and_preserves_boundary_results(
    inventory: sqlite3.Connection,
) -> None:
    inventory.execute(demo._CREATE_TIMESTAMP_INDEX)
    by_function = demo._explain_plan(inventory, demo._DAY_BY_FUNCTION, ("2025-02-01",))
    assert any(detail.startswith("SCAN ") and "idx_inventory_timestamp" in detail for detail in by_function), by_function
    assert not any(detail.startswith("SEARCH ") for detail in by_function), by_function
    assert not _has_order_by_sort(by_function), by_function
    by_range = demo._explain_plan(inventory, demo._DAY_BY_RANGE, _DAY)
    assert any(detail.startswith("SEARCH ") for detail in by_range), by_range
    assert inventory.execute(demo._DAY_BY_FUNCTION, ("2025-02-01",)).fetchall() == _EXPECTED_DAY_ROWS
    assert inventory.execute(demo._DAY_BY_RANGE, _DAY).fetchall() == _EXPECTED_DAY_ROWS


def test_composite_index_searches_by_leftmost_prefix_and_supports_timestamp_order(
    inventory: sqlite3.Connection,
) -> None:
    baseline = demo._explain_plan(inventory, demo._WAREHOUSE_DAY, _WAREHOUSE_DAY)
    assert _has_order_by_sort(baseline), baseline
    assert inventory.execute(demo._WAREHOUSE_DAY, _WAREHOUSE_DAY).fetchall() == _EXPECTED_WAREHOUSE_DAY_ROWS

    inventory.execute(demo._CREATE_WAREHOUSE_INDEX)
    assert inventory.execute(demo._INDEX_COLUMNS, ("idx_inventory_warehouse_time",)).fetchall() == [
        ("warehouse_id",), ("stocked_at",),
    ]
    combined = demo._explain_plan(inventory, demo._WAREHOUSE_DAY, _WAREHOUSE_DAY)
    assert any(
        detail.startswith("SEARCH ") and "COVERING INDEX idx_inventory_warehouse_time" in detail
        and "warehouse_id" in detail and "stocked_at" in detail
        for detail in combined
    ), combined
    assert not _has_order_by_sort(combined), combined
    assert inventory.execute(demo._WAREHOUSE_DAY, _WAREHOUSE_DAY).fetchall() == _EXPECTED_WAREHOUSE_DAY_ROWS

    prefix = demo._explain_plan(inventory, demo._WAREHOUSE_ONLY, (99,))
    assert any(detail.startswith("SEARCH ") and "idx_inventory_warehouse_time" in detail for detail in prefix), prefix
    assert not _has_order_by_sort(prefix), prefix
    assert inventory.execute(demo._WAREHOUSE_ONLY, (99,)).fetchall() == [
        (601, "2025-01-31 23:59:59"),
        (602, "2025-02-01 00:00:00"),
        (603, "2025-02-01 12:30:00"),
        (606, "2025-02-01 12:30:00"),
        (604, "2025-02-02 00:00:00"),
    ]

    suffix = demo._explain_plan(inventory, demo._DAY_BY_RANGE, _DAY)
    assert any(detail.startswith("SCAN ") for detail in suffix), suffix
    assert not any(detail.startswith("SEARCH ") for detail in suffix), suffix
    assert _has_order_by_sort(suffix), suffix
    assert inventory.execute(demo._DAY_BY_RANGE, _DAY).fetchall() == _EXPECTED_DAY_ROWS


def test_projecting_nonindexed_quantity_preserves_search_but_requires_table_lookup(
    inventory: sqlite3.Connection,
) -> None:
    inventory.execute(demo._CREATE_WAREHOUSE_INDEX)

    plan = demo._explain_plan(inventory, demo._WAREHOUSE_DAY_WITH_QUANTITY, _WAREHOUSE_DAY)
    assert any(detail.startswith("SEARCH ") and "idx_inventory_warehouse_time" in detail for detail in plan), plan
    assert not any("COVERING INDEX" in detail for detail in plan), plan
    assert not _has_order_by_sort(plan), plan
    assert inventory.execute(demo._WAREHOUSE_DAY_WITH_QUANTITY, _WAREHOUSE_DAY).fetchall() == [
        (602, "2025-02-01 00:00:00", 5),
        (603, "2025-02-01 12:30:00", 6),
        (606, "2025-02-01 12:30:00", 9),
    ]
