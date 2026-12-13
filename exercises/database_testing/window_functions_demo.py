"""Demonstrate inventory ranking and window functions over stock events."""

import sqlite3
from contextlib import closing

from exercises.database_testing.aggregation_demo import _seed_aggregation_inventory
from exercises.database_testing.constraints_demo import _enable_foreign_keys
from exercises.database_testing.relational_joins_demo import _create_schema, _show_query

_STOCK_RANKING = """
    SELECT category_id AS category_id, id AS item_id, name AS item_name, quantity AS quantity,
           ROW_NUMBER() OVER (
               PARTITION BY category_id ORDER BY quantity DESC, id DESC
           ) AS row_position,
           RANK() OVER (PARTITION BY category_id ORDER BY quantity DESC) AS stock_rank,
           DENSE_RANK() OVER (PARTITION BY category_id ORDER BY quantity DESC) AS dense_stock_rank
    FROM inventory
    ORDER BY category_id ASC NULLS LAST, row_position ASC
"""

_EVENT_TOTALS = """
    SELECT item_id AS item_id, event_id AS event_id, event_minute AS event_minute,
           quantity_delta AS quantity_delta,
           SUM(quantity_delta) OVER (
               PARTITION BY item_id ORDER BY event_minute, event_id
               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
           ) AS row_running_total,
           SUM(quantity_delta) OVER (
               PARTITION BY item_id ORDER BY event_minute
               RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
           ) AS timestamp_running_total,
           AVG(quantity_delta) OVER (
               PARTITION BY item_id ORDER BY event_minute, event_id
               ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
           ) AS moving_average_delta
    FROM inventory_events
    ORDER BY item_id, event_minute, event_id
"""

_EVENT_NEIGHBORS = """
    SELECT item_id AS item_id, event_id AS event_id, quantity_delta AS quantity_delta,
           LAG(quantity_delta) OVER chronology AS previous_delta,
           LEAD(quantity_delta) OVER chronology AS next_delta
    FROM inventory_events
    WINDOW chronology AS (PARTITION BY item_id ORDER BY event_minute, event_id)
    ORDER BY item_id, event_minute, event_id
"""

# A source reference identifies one business event within an item.
_DUPLICATE_EVENTS = """
    WITH numbered_events AS (
        SELECT item_id, event_id, source_ref,
               ROW_NUMBER() OVER (
                   PARTITION BY item_id, source_ref ORDER BY event_minute, event_id
               ) AS occurrence
        FROM inventory_events
    )
    SELECT item_id AS item_id, event_id AS duplicate_event_id, source_ref AS source_ref,
           occurrence AS occurrence
    FROM numbered_events
    WHERE occurrence > 1
    ORDER BY item_id, source_ref, occurrence
"""

_LATEST_EVENTS = """
    WITH latest_candidates AS (
        SELECT item_id, event_id, event_minute, quantity_delta,
               ROW_NUMBER() OVER (
                   PARTITION BY item_id ORDER BY event_minute DESC, event_id DESC
               ) AS newest_position
        FROM inventory_events
        WHERE event_minute <= ?
    )
    SELECT item_id AS item_id, event_id AS latest_event_id, event_minute AS event_minute,
           quantity_delta AS quantity_delta
    FROM latest_candidates
    WHERE newest_position = 1
    ORDER BY item_id
"""


def _create_inventory_events(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE inventory_events (
            event_id INTEGER PRIMARY KEY,
            item_id INTEGER NOT NULL REFERENCES inventory (id),
            event_minute INTEGER NOT NULL,
            source_ref TEXT NOT NULL,
            quantity_delta INTEGER NOT NULL
        ) STRICT
        """
    )
    connection.executemany(
        """
        INSERT INTO inventory_events (event_id, item_id, event_minute, source_ref, quantity_delta)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (101, 10, 10, "receipt-1", 5),
            (102, 10, 20, "adjust-1", 0),
            (103, 10, 20, "receipt-2", 3),
            (104, 10, 30, "issue-1", -2),
            (105, 10, 30, "issue-1", -2),
            (202, 20, 25, "issue-2", -7),
            (203, 20, 25, "receipt-3", 4),
            # This earlier source event arrived after events 202 and 203.
            (204, 20, 10, "receipt-1", 7),
            (301, 30, 10, "initial", 0),
        ],
    )


def main() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        _enable_foreign_keys(connection)
        with connection:
            _create_schema(connection)
            _seed_aggregation_inventory(connection)
            _create_inventory_events(connection)

        print("ROW_NUMBER breaks quantity ties by item ID. RANK and DENSE_RANK preserve them.")
        _show_query(connection, "Stock ranking by category (row number, rank, dense rank)", _STOCK_RANKING)
        print("ROWS advances by individual events. RANGE includes all events at the current minute.")
        _show_query(connection, "Event totals by row and by minute, plus three-event moving average", _EVENT_TOTALS)
        _show_query(connection, "Previous and next event deltas (None means no neighbor)", _EVENT_NEIGHBORS)
        _show_query(connection, "Duplicate source references within each item", _DUPLICATE_EVENTS)
        _show_query(connection, "Latest raw event per item through minute 30", _LATEST_EVENTS, (30,))


if __name__ == "__main__":
    main()
