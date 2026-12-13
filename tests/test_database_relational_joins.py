import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from exercises.database_testing import relational_joins_demo as demo


@pytest.fixture
def inventory() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        demo._enable_foreign_keys(connection)
        with connection:
            demo._create_schema(connection)
            demo._seed_inventory(connection)
        yield connection


def test_inner_and_left_joins_show_one_to_many_cardinality(inventory: sqlite3.Connection) -> None:
    inner = inventory.execute(demo._INNER_JOIN)
    assert [column[0] for column in inner.description] == [
        "category_id", "category_name", "item_id", "item_name",
    ]
    assert inner.fetchall() == [
        (1, "Hardware", 10, "Hammer"),
        (1, "Hardware", 11, "Wrench"),
        (2, "Stationery", 20, "Notebook"),
        (2, "Stationery", 21, "Binder"),
    ]
    assert inventory.execute(demo._LEFT_JOIN).fetchall() == [
        (1, "Hardware", 10, "Hammer"),
        (1, "Hardware", 11, "Wrench"),
        (2, "Stationery", 20, "Notebook"),
        (2, "Stationery", 21, "Binder"),
        (3, "Seasonal", None, None),
    ]


@pytest.mark.skipif(
    sqlite3.sqlite_version_info < demo._MIN_OUTER_JOIN_VERSION,
    reason="Native RIGHT and FULL OUTER JOIN require SQLite 3.39.0 or later",
)
def test_right_and_full_joins_preserve_the_expected_unmatched_rows(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._RIGHT_JOIN).fetchall() == [
        (1, "Hardware", 10, "Hammer"),
        (1, "Hardware", 11, "Wrench"),
        (2, "Stationery", 20, "Notebook"),
        (2, "Stationery", 21, "Binder"),
        (None, None, 30, "Sample kit"),
    ]
    assert inventory.execute(demo._FULL_JOIN).fetchall() == [
        (1, "Hardware", 10, "Hammer"),
        (1, "Hardware", 11, "Wrench"),
        (2, "Stationery", 20, "Notebook"),
        (2, "Stationery", 21, "Binder"),
        (3, "Seasonal", None, None),
        (None, None, 30, "Sample kit"),
    ]


def test_cross_join_produces_all_nine_category_supplier_pairs(inventory: sqlite3.Connection) -> None:
    assert inventory.execute(demo._CROSS_JOIN).fetchall() == [
        (1, 100), (1, 200), (1, 300),
        (2, 100), (2, 200), (2, 300),
        (3, 100), (3, 200), (3, 300),
    ]


def test_multi_table_join_preserves_many_to_many_links_and_projection_duplicates(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._SUPPLIER_DETAILS).fetchall() == [
        (10, "Hammer", "Hardware", 100, "North Supply"),
        (10, "Hammer", "Hardware", 200, "Metro Supply"),
        (11, "Wrench", "Hardware", 100, "North Supply"),
        (20, "Notebook", "Stationery", 200, "Metro Supply"),
        (30, "Sample kit", None, 200, "Metro Supply"),
    ]
    assert inventory.execute(demo._SUPPLIED_ITEMS).fetchall() == [
        (10, "Hammer"), (10, "Hammer"), (11, "Wrench"), (20, "Notebook"), (30, "Sample kit"),
    ]


def test_outer_join_filter_in_on_retains_categories_removed_by_where(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._FILTER_IN_ON, (5,)).fetchall() == [
        (1, "Hardware", 10, "Hammer"),
        (2, "Stationery", None, None),
        (3, "Seasonal", None, None),
    ]
    assert inventory.execute(demo._FILTER_IN_WHERE, (5,)).fetchall() == [
        (1, "Hardware", 10, "Hammer"),
    ]


def test_missing_supplier_link_is_valid_but_dangling_reference_is_rejected(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute("PRAGMA foreign_keys").fetchone() == (1,)
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY constraint failed"):
        inventory.execute("INSERT INTO item_suppliers (item_id, supplier_id) VALUES (?, ?)", (21, 999))

    assert inventory.execute(demo._ITEMS_WITHOUT_SUPPLIERS).fetchall() == [(21, "Binder")]
    assert inventory.execute(demo._ORPHAN_ITEMS).fetchall() == []
    assert inventory.execute("PRAGMA foreign_key_check").fetchall() == []


def test_orphan_detection_distinguishes_invalid_parent_from_valid_null() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as legacy:
        demo._seed_legacy_inventory(legacy)

        assert legacy.execute("PRAGMA foreign_keys").fetchone() == (1,)
        assert legacy.execute(demo._ORPHAN_ITEMS).fetchall() == [(99, "Legacy item", 999)]
        assert legacy.execute("PRAGMA foreign_key_check").fetchall() == [
            ("inventory", 99, "categories", 0),
        ]
