import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from exercises.database_testing import cte_set_operations_demo as demo


@pytest.fixture
def hierarchy() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        demo._enable_foreign_keys(connection)
        with connection:
            demo._create_locations(connection)
        yield connection


@pytest.fixture
def reconciliation() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        with connection:
            demo._create_reconciliation_data(connection)
        yield connection


@pytest.fixture
def mismatched_reconciliation(reconciliation: sqlite3.Connection) -> sqlite3.Connection:
    with reconciliation:
        reconciliation.execute(demo._INSERT_ACTUAL, ("B", None))
        demo._change_actual_records(reconciliation)
    return reconciliation


def test_dependent_ctes_apply_row_and_group_thresholds() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        demo._enable_foreign_keys(connection)
        with connection:
            demo._create_schema(connection)
            demo._seed_inventory(connection)

        with closing(connection.execute(demo._LOW_STOCK_BY_CATEGORY, (4, 1))) as cursor:
            assert [column[0] for column in cursor.description] == [
                "category_id", "category_name", "low_stock_count", "remaining_units",
            ]
            assert cursor.fetchall() == [(1, "Hardware", 1, 2), (2, "Stationery", 2, 1)]
        assert connection.execute(demo._LOW_STOCK_BY_CATEGORY, (2, 2)).fetchall() == [
            (2, "Stationery", 2, 1),
        ]
        assert connection.execute(demo._LOW_STOCK_BY_CATEGORY, (0, 1)).fetchall() == [
            (2, "Stationery", 1, 0),
        ]


def test_recursive_cte_respects_requested_depth_and_excludes_other_roots(
    hierarchy: sqlite3.Connection,
) -> None:
    assert hierarchy.execute(demo._LOCATION_TREE, (1, 0)).fetchall() == [(1, "Warehouse", 0)]
    assert hierarchy.execute(demo._LOCATION_TREE, (1, 2)).fetchall() == [
        (1, "Warehouse", 0),
        (2, "Aisle A", 1),
        (3, "Aisle B", 1),
        (4, "Shelf A1", 2),
    ]
    assert hierarchy.execute(demo._LOCATION_TREE, (1, 8)).fetchall() == [
        (1, "Warehouse", 0),
        (2, "Aisle A", 1),
        (3, "Aisle B", 1),
        (4, "Shelf A1", 2),
        (5, "Bin A1-1", 3),
    ]
    assert hierarchy.execute(demo._LOCATION_TREE, (999, 8)).fetchall() == []


def test_recursive_cte_stops_at_the_fixed_cap_even_with_a_cycle(hierarchy: sqlite3.Connection) -> None:
    hierarchy.execute("UPDATE locations SET parent_id = ? WHERE id = ?", (6, 6))

    # Interrupt the statement if a future change removes the recursion predicate.
    hierarchy.set_progress_handler(lambda: 1, 10_000)
    try:
        rows = hierarchy.execute(demo._LOCATION_TREE, (6, 100)).fetchall()
    finally:
        hierarchy.set_progress_handler(None, 0)
    assert [(location_id, depth) for location_id, _, depth in rows] == [
        (6, 0), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5), (6, 6), (6, 7), (6, 8),
    ]


def test_identical_datasets_match_by_set_and_multiplicity(reconciliation: sqlite3.Connection) -> None:
    assert reconciliation.execute(demo._MISSING_RECORDS).fetchall() == []
    assert reconciliation.execute(demo._UNEXPECTED_RECORDS).fetchall() == []
    assert reconciliation.execute(demo._MULTIPLICITY_DIFFERENCES).fetchall() == []
    assert reconciliation.execute(demo._OVERLAPPING_RECORDS).fetchall() == [
        ("A", 5), ("B", None), ("C", 0), ("D", None),
    ]


def test_duplicate_only_mismatch_is_visible_in_record_counts(reconciliation: sqlite3.Connection) -> None:
    reconciliation.execute(demo._INSERT_ACTUAL, ("B", None))

    assert reconciliation.execute(demo._MISSING_RECORDS).fetchall() == []
    assert reconciliation.execute(demo._UNEXPECTED_RECORDS).fetchall() == []
    assert reconciliation.execute(demo._MULTIPLICITY_DIFFERENCES).fetchall() == [
        ("B", None, 2, 3),
    ]


def test_union_deduplicates_records_but_union_all_retains_every_copy(
    mismatched_reconciliation: sqlite3.Connection,
) -> None:
    assert mismatched_reconciliation.execute(demo._UNION_RECORDS).fetchall() == [
        ("A", 5), ("B", None), ("C", None), ("C", 0), ("D", None),
    ]
    assert mismatched_reconciliation.execute(demo._UNION_ALL_RECORDS).fetchall() == [
        ("A", 5), ("A", 5),
        ("B", None), ("B", None), ("B", None), ("B", None), ("B", None),
        ("C", None), ("C", 0), ("D", None),
    ]


def test_overlap_and_bidirectional_differences_treat_null_and_zero_as_distinct_records(
    mismatched_reconciliation: sqlite3.Connection,
) -> None:
    assert mismatched_reconciliation.execute(demo._OVERLAPPING_RECORDS).fetchall() == [
        ("A", 5), ("B", None),
    ]
    assert mismatched_reconciliation.execute(demo._MISSING_RECORDS).fetchall() == [
        ("C", 0), ("D", None),
    ]
    assert mismatched_reconciliation.execute(demo._UNEXPECTED_RECORDS).fetchall() == [("C", None)]
    assert mismatched_reconciliation.execute(demo._MULTIPLICITY_DIFFERENCES).fetchall() == [
        ("B", None, 2, 3), ("C", None, 0, 1), ("C", 0, 1, 0), ("D", None, 1, 0),
    ]
