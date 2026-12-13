import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from exercises.database_testing import aggregation_demo as demo


@pytest.fixture
def inventory() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        demo._enable_foreign_keys(connection)
        with connection:
            demo._create_schema(connection)
            demo._seed_aggregation_inventory(connection)
        yield connection


def test_count_variants_and_numeric_inventory_summary(inventory: sqlite3.Connection) -> None:
    with closing(inventory.execute(demo._INVENTORY_SUMMARY, (1, 99))) as cursor:
        assert [column[0] for column in cursor.description] == [
            "row_count", "categorized_count", "distinct_category_count",
            "total_units", "average_quantity", "minimum_quantity", "maximum_quantity",
        ]
        assert cursor.fetchall() == [(6, 5, 2, 23, pytest.approx(23 / 6), 0, 8)]


def test_empty_input_and_real_zero_produce_different_numeric_aggregates(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._INVENTORY_SUMMARY, (100, 199)).fetchall() == [
        (0, 0, 0, None, None, None, None),
    ]
    assert inventory.execute(demo._INVENTORY_SUMMARY, (20, 20)).fetchall() == [
        (1, 1, 1, 0, pytest.approx(0.0), 0, 0),
    ]


def test_grouping_by_two_columns_preserves_repeated_quantities_and_null_category(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._BY_CATEGORY_AND_QUANTITY).fetchall() == [
        (1, 2, 1),
        (1, 8, 2),
        (2, 0, 1),
        (2, 1, 1),
        (None, 4, 1),
    ]


def test_where_filters_input_rows_and_having_filters_aggregate_groups(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._FILTER_ROWS, (8,)).fetchall() == [(1, 16)]
    assert inventory.execute(demo._FILTER_GROUPS, (8,)).fetchall() == [(1, 18)]
    assert inventory.execute(demo._FILTER_ROWS, (18,)).fetchall() == []
    assert inventory.execute(demo._FILTER_GROUPS, (18,)).fetchall() == [(1, 18)]
    assert inventory.execute(demo._FILTER_GROUPS, (19,)).fetchall() == []


def test_conditional_count_sum_and_average_handle_null_and_zero_differently(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._CONDITIONAL_SUMMARY, (0, 0, 0)).fetchone() == (
        1, 23, pytest.approx(4.6),
    )
    assert inventory.execute(demo._CONDITIONAL_SUMMARY, (8, 8, 8)).fetchone() == (2, 0, None)


def test_left_join_counts_child_ids_without_counting_null_extended_row_as_an_item(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._OUTER_CATEGORY_TOTALS).fetchall() == [
        (1, "Hardware", 3, 3, 18, pytest.approx(6.0)),
        (2, "Stationery", 2, 2, 1, pytest.approx(0.5)),
        (3, "Seasonal", 1, 0, None, None),
    ]


def test_supplier_join_inflates_total_and_item_level_aggregation_preserves_equal_values(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._JOINED_SUPPLY_TOTALS).fetchone() == (6, 30)
    # Hammer and Pliers each contribute eight units. Deduplicating values would lose one item.
    assert inventory.execute(demo._SUPPLIED_ITEM_TOTALS).fetchone() == (5, 22)
