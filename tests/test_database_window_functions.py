import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from exercises.database_testing import window_functions_demo as demo


@pytest.fixture
def inventory() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        demo._enable_foreign_keys(connection)
        with connection:
            demo._create_schema(connection)
            demo._seed_aggregation_inventory(connection)
            demo._create_inventory_events(connection)
        yield connection


def test_ranking_preserves_quantity_ties_and_resets_by_category(inventory: sqlite3.Connection) -> None:
    with closing(inventory.execute(demo._STOCK_RANKING)) as cursor:
        assert [column[0] for column in cursor.description] == [
            "category_id", "item_id", "item_name", "quantity",
            "row_position", "stock_rank", "dense_stock_rank",
        ]
        assert cursor.fetchall() == [
            (1, 12, "Pliers", 8, 1, 1, 1),
            (1, 10, "Hammer", 8, 2, 1, 1),
            (1, 11, "Wrench", 2, 3, 3, 2),
            (2, 21, "Binder", 1, 1, 1, 1),
            (2, 20, "Notebook", 0, 2, 2, 2),
            (None, 30, "Sample kit", 4, 1, 1, 1),
        ]


def test_event_running_totals_and_moving_averages_respect_window_frames(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._EVENT_TOTALS).fetchall() == [
        (10, 101, 10, 5, 5, 5, pytest.approx(5.0)),
        (10, 102, 20, 0, 5, 8, pytest.approx(2.5)),
        (10, 103, 20, 3, 8, 8, pytest.approx(8 / 3)),
        (10, 104, 30, -2, 6, 4, pytest.approx(1 / 3)),
        (10, 105, 30, -2, 4, 4, pytest.approx(-1 / 3)),
        (20, 204, 10, 7, 7, 7, pytest.approx(7.0)),
        (20, 202, 25, -7, 0, 4, pytest.approx(0.0)),
        (20, 203, 25, 4, 4, 4, pytest.approx(4 / 3)),
        (30, 301, 10, 0, 0, 0, pytest.approx(0.0)),
    ]


def test_lag_and_lead_distinguish_zero_deltas_from_missing_neighbors(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._EVENT_NEIGHBORS).fetchall() == [
        (10, 101, 5, None, 0),
        (10, 102, 0, 5, 3),
        (10, 103, 3, 0, -2),
        (10, 104, -2, 3, -2),
        (10, 105, -2, -2, None),
        (20, 204, 7, None, -7),
        (20, 202, -7, 7, 4),
        (20, 203, 4, -7, None),
        (30, 301, 0, None, None),
    ]


def test_duplicate_detection_uses_item_and_source_reference(inventory: sqlite3.Connection) -> None:
    # Distinct references at the same minute and references reused across items stay valid.
    assert inventory.execute(demo._DUPLICATE_EVENTS).fetchall() == [(10, 105, "issue-1", 2)]


def test_latest_event_per_item_uses_event_time_then_id_with_inclusive_cutoff(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute(demo._LATEST_EVENTS, (30,)).fetchall() == [
        (10, 105, 30, -2),
        (20, 203, 25, 4),
        (30, 301, 10, 0),
    ]
    assert inventory.execute(demo._LATEST_EVENTS, (20,)).fetchall() == [
        (10, 103, 20, 3),
        (20, 204, 10, 7),
        (30, 301, 10, 0),
    ]
    assert inventory.execute(demo._LATEST_EVENTS, (9,)).fetchall() == []
