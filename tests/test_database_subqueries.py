import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from exercises.database_testing import subqueries_demo as demo


@pytest.fixture
def inventory() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        demo._enable_foreign_keys(connection)
        with connection:
            demo._create_schema(connection)
            demo._seed_inventory(connection)
        yield connection


def test_noncorrelated_scalar_compares_with_overall_average(inventory: sqlite3.Connection) -> None:
    assert inventory.execute(demo._ABOVE_OVERALL_AVERAGE).fetchall() == [
        (10, "Hammer", 8),
        (30, "Sample kit", 4),
    ]


def test_correlated_scalar_uses_each_assigned_category_average(inventory: sqlite3.Connection) -> None:
    assert inventory.execute(demo._ABOVE_CATEGORY_AVERAGE).fetchall() == [
        (10, "Hammer", 8),
        (21, "Binder", 1),
    ]


def test_from_subquery_filters_aliased_category_averages(inventory: sqlite3.Connection) -> None:
    with closing(inventory.execute(demo._CATEGORY_SUMMARY, (0.5,))) as cursor:
        assert [column[0] for column in cursor.description] == [
            "category_id", "item_count", "average_quantity",
        ]
        assert cursor.fetchall() == [(1, 2, pytest.approx(5.0)), (2, 2, pytest.approx(0.5))]
    assert inventory.execute(demo._CATEGORY_SUMMARY, (1,)).fetchall() == [(1, 2, pytest.approx(5.0))]


def test_scalar_select_uses_ordered_first_row_and_returns_null_for_no_rows(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._ORDERED_ITEM_NAMES, (1,)).fetchall() == [("Wrench",), ("Hammer",)]
    assert inventory.execute(demo._SCALAR_ITEM_NAMES, (1, 1)).fetchall() == [("Wrench", "Wrench")]
    assert inventory.execute(demo._ORDERED_ITEM_NAMES, (3,)).fetchall() == []
    assert inventory.execute(demo._SCALAR_ITEM_NAMES, (3, 3)).fetchall() == [(None, None)]


def test_in_membership_preserves_inventory_cardinality_with_duplicate_link_ids(
    inventory: sqlite3.Connection,
) -> None:
    ordered_links = f"{demo._LINKED_ITEM_IDS} ORDER BY link.item_id"
    assert inventory.execute(ordered_links, (100, 200)).fetchall() == [
        (10,), (10,), (11,), (20,), (30,),
    ]
    assert inventory.execute(demo._ITEMS_FOR_SUPPLIERS, (100, 200)).fetchall() == [
        (10, "Hammer"), (11, "Wrench"), (20, "Notebook"), (30, "Sample kit"),
    ]
    assert inventory.execute(demo._ITEMS_FOR_SUPPLIERS, (300, 999)).fetchall() == []


def test_correlated_existence_checks_handle_nullable_category_ids(inventory: sqlite3.Connection) -> None:
    assert inventory.execute(demo._CATEGORIES_WITH_ITEMS).fetchall() == [
        (1, "Hardware"), (2, "Stationery"),
    ]
    assert inventory.execute(demo._CATEGORIES_WITHOUT_ITEMS_NOT_IN).fetchall() == []
    assert inventory.execute(demo._CATEGORIES_WITHOUT_ITEMS).fetchall() == [(3, "Seasonal")]

    # Assign the previously unassigned item so the NOT IN subquery returns no NULLs.
    assert inventory.execute(
        "UPDATE inventory SET category_id = ? WHERE id = ? AND category_id IS NULL", (1, 30)
    ).rowcount == 1
    assert inventory.execute(demo._CATEGORIES_WITHOUT_ITEMS_NOT_IN).fetchall() == [(3, "Seasonal")]
    assert inventory.execute(demo._CATEGORIES_WITHOUT_ITEMS).fetchall() == [(3, "Seasonal")]


def test_correlated_anti_join_reports_invalid_nonnull_category_references(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._INVALID_CATEGORY_REFERENCES).fetchall() == []

    with closing(sqlite3.connect(":memory:", autocommit=True)) as legacy:
        demo._seed_legacy_inventory(legacy)
        assert legacy.execute(demo._INVALID_CATEGORY_REFERENCES).fetchall() == [
            (99, "Legacy item", 999),
        ]
