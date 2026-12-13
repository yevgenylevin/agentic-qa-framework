import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from exercises.database_testing import query_filtering_demo as demo


@pytest.fixture
def inventory() -> Iterator[sqlite3.Cursor]:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        demo._create_inventory(connection)
        with closing(connection.cursor()) as cursor:
            yield cursor


def test_between_includes_boundaries_and_combines_with_in(inventory: sqlite3.Cursor) -> None:
    assert inventory.execute(demo._RANGE_FILTER, (5, 10, "stationery", "")).fetchall() == [
        (2, 5, "stationery"),
        (3, 5, ""),
        (4, 10, "stationery"),
    ]
    assert inventory.execute(demo._RANGE_FILTER, (5, 10, "stationery", "tools")).fetchall() == [
        (2, 5, "stationery"),
        (4, 10, "stationery"),
    ]


def test_logical_operator_precedence_and_parentheses(inventory: sqlite3.Cursor) -> None:
    parameters = ("stationery", 5, "pen%")
    assert inventory.execute(demo._DEFAULT_PRECEDENCE, parameters).fetchall() == [
        (1,), (2,), (4,), (5,), (6,),
    ]
    assert inventory.execute(demo._GROUPED_FILTER, parameters).fetchall() == [(4,), (5,), (6,)]


@pytest.mark.parametrize(
    ("pattern", "expected"),
    [
        pytest.param("pen%", [(1, "Pen"), (2, "PEN1"), (3, "pen22")], id="percent-and-ascii-case"),
        pytest.param("pen_", [(2, "PEN1")], id="underscore-exactly-one"),
        pytest.param("é%", [(5, "éraser")], id="non-ascii-case"),
    ],
)
def test_like_wildcards_and_default_case_handling(
    inventory: sqlite3.Cursor, pattern: str, expected: list[tuple[int, str]]
) -> None:
    assert inventory.execute(demo._NAME_PATTERN, (pattern,)).fetchall() == expected


def test_sort_directions_tie_breaker_and_explicit_null_placement(inventory: sqlite3.Cursor) -> None:
    assert inventory.execute(demo._ASCENDING).fetchall() == [
        (1, 0), (3, 5), (2, 5), (4, 10), (5, 12), (7, None), (6, None),
    ]
    assert inventory.execute(demo._DESCENDING).fetchall() == [
        (7, None), (6, None), (5, 12), (4, 10), (3, 5), (2, 5), (1, 0),
    ]


def test_pagination_splits_ties_and_handles_end_of_results(inventory: sqlite3.Cursor) -> None:
    assert inventory.execute(demo._PAGE, (2, 0)).fetchall() == [(1, 0), (3, 5)]
    assert inventory.execute(demo._PAGE, (2, 2)).fetchall() == [(2, 5), (4, 10)]
    assert inventory.execute(demo._PAGE, (2, 6)).fetchall() == [(6, None)]
    assert inventory.execute(demo._PAGE, (2, 9)).fetchall() == []


def test_null_comparisons_and_three_valued_logic(inventory: sqlite3.Cursor) -> None:
    truth_values = {"unknown": None, "false": False, "true": True}
    assert inventory.execute(demo._TRUTH_VALUES, truth_values).fetchone() == (0, None, None, 1, None)
    assert inventory.execute(demo._EQUAL_QUANTITY, (None,)).fetchall() == []
    assert inventory.execute(demo._NOT_EQUAL_QUANTITY, (None,)).fetchall() == []
    assert inventory.execute(demo._MISSING_QUANTITY).fetchall() == [(6,), (7,)]
    assert inventory.execute(demo._KNOWN_QUANTITY).fetchall() == [(1,), (2,), (3,), (4,), (5,)]
    assert inventory.execute(demo._EQUAL_QUANTITY, (0,)).fetchall() == [(1,)]
    assert inventory.execute(demo._NOT_EQUAL_QUANTITY, (0,)).fetchall() == [(2,), (3,), (4,), (5,)]


def test_not_in_with_null_filters_out_nonmatches(inventory: sqlite3.Cursor) -> None:
    assert inventory.execute(demo._NOT_IN_CATEGORY, ("stationery", "tools")).fetchall() == [(3,)]
    assert inventory.execute(demo._NOT_IN_CATEGORY, ("stationery", None)).fetchall() == []


def test_coalesce_preserves_stored_null_zero_and_empty_text(inventory: sqlite3.Cursor) -> None:
    assert inventory.execute(demo._DISPLAY_VALUES, (-1, "uncategorized")).fetchall() == [
        (1, 0, 0, "stationery", "stationery"),
        (2, 5, 5, "stationery", "stationery"),
        (3, 5, 5, "", ""),
        (4, 10, 10, "stationery", "stationery"),
        (5, 12, 12, None, "uncategorized"),
        (6, None, -1, "stationery", "stationery"),
        (7, None, -1, None, "uncategorized"),
    ]
    stored_rows = inventory.execute("SELECT id, quantity, category FROM inventory ORDER BY id").fetchall()
    assert stored_rows == [
        (1, 0, "stationery"),
        (2, 5, "stationery"),
        (3, 5, ""),
        (4, 10, "stationery"),
        (5, 12, None),
        (6, None, "stationery"),
        (7, None, None),
    ]
