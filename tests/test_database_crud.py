import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

from exercises.database_testing.crud_demo import (
    _DELETE_ITEM,
    _INSERT_ITEM,
    _SELECT_INVENTORY,
    _UPDATE_ITEM,
    _create_inventory,
    _run_demo,
)


@pytest.fixture
def inventory() -> Iterator[sqlite3.Cursor]:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        _create_inventory(connection)
        with closing(connection.cursor()) as cursor:
            yield cursor


def test_inventory_schema_is_strict_with_integer_primary_key(
    inventory: sqlite3.Cursor,
) -> None:
    columns = inventory.execute("PRAGMA table_info(inventory)").fetchall()
    declared_columns = [
        (name, declared_type, primary_key)
        for _, name, declared_type, _, _, primary_key in columns
    ]
    assert declared_columns == [
        ("id", "INTEGER", 1),
        ("name", "TEXT", 0),
        ("quantity", "INTEGER", 0),
        ("status", "TEXT", 0),
    ]
    with pytest.raises(sqlite3.IntegrityError, match="cannot store TEXT value in INTEGER column"):
        inventory.execute(_INSERT_ITEM, ("Stapler", "many", "available"))
    assert inventory.execute(_SELECT_INVENTORY).fetchall() == []


def test_single_and_batch_inserts_and_cursor_exhaustion(inventory: sqlite3.Cursor) -> None:
    inventory.execute(_INSERT_ITEM, ("Artist's brush", 8, "available"))
    assert inventory.rowcount == 1
    assert inventory.lastrowid == 1

    inventory.executemany(
        _INSERT_ITEM,
        [("Paper", 20, "available"), ("Ink", 0, "empty"), ("Tape", 2, "available")],
    )
    assert inventory.rowcount == 3

    inventory.execute(_SELECT_INVENTORY)
    assert inventory.fetchone() == (1, "Artist's brush", 8, "available")
    assert inventory.fetchmany(2) == [(2, "Paper", 20, "available"), (3, "Ink", 0, "empty")]
    assert inventory.fetchall() == [(4, "Tape", 2, "available")]
    assert inventory.fetchone() is None
    assert inventory.fetchmany(2) == []
    assert inventory.fetchall() == []


def test_targeted_and_missing_mutations_preserve_unrelated_rows(
    inventory: sqlite3.Cursor,
) -> None:
    inventory.executemany(
        _INSERT_ITEM,
        [("Brush", 8, "available"), ("Paper", 20, "available"), ("Ink", 2, "available")],
    )

    inventory.execute(_UPDATE_ITEM, (0, "empty", 3))
    assert inventory.rowcount == 1
    assert inventory.execute(_SELECT_INVENTORY).fetchall() == [
        (1, "Brush", 8, "available"),
        (2, "Paper", 20, "available"),
        (3, "Ink", 0, "empty"),
    ]

    inventory.execute(_DELETE_ITEM, (2,))
    assert inventory.rowcount == 1
    expected_survivors = [(1, "Brush", 8, "available"), (3, "Ink", 0, "empty")]
    assert inventory.execute(_SELECT_INVENTORY).fetchall() == expected_survivors

    inventory.execute(_UPDATE_ITEM, (99, "available", 2))
    assert inventory.rowcount == 0
    inventory.execute(_DELETE_ITEM, (2,))
    assert inventory.rowcount == 0
    assert inventory.execute(_SELECT_INVENTORY).fetchall() == expected_survivors


def test_demo_commits_crud_changes_to_disk(tmp_path: Path) -> None:
    database_path = tmp_path / "inventory.sqlite3"
    _run_demo(database_path)

    with closing(sqlite3.connect(database_path, autocommit=False)) as reopened:
        rows = reopened.execute(
            "SELECT id, name, quantity, status FROM inventory ORDER BY id"
        ).fetchall()
        assert rows == [
            (1, "Notebook", 0, "out of stock"),
            (3, "Ruler", 4, "in stock"),
            (4, "Eraser", 0, "out of stock"),
        ]


def test_rollback_discards_insert_update_and_delete(tmp_path: Path) -> None:
    database_path = tmp_path / "inventory.sqlite3"
    with closing(sqlite3.connect(database_path, autocommit=False)) as connection:
        _create_inventory(connection)
        connection.executemany(
            _INSERT_ITEM, [("Brush", 8, "available"), ("Paper", 20, "available")]
        )
        connection.commit()

        connection.execute(_INSERT_ITEM, ("Tape", 2, "available"))
        connection.execute(_UPDATE_ITEM, (0, "empty", 1))
        connection.execute(_DELETE_ITEM, (2,))
        assert connection.execute(_SELECT_INVENTORY).fetchall() == [
            (1, "Brush", 0, "empty"),
            (3, "Tape", 2, "available"),
        ]

        connection.rollback()
        expected_committed = [(1, "Brush", 8, "available"), (2, "Paper", 20, "available")]
        assert connection.execute(_SELECT_INVENTORY).fetchall() == expected_committed

    with closing(sqlite3.connect(database_path, autocommit=False)) as reopened:
        assert reopened.execute(_SELECT_INVENTORY).fetchall() == expected_committed
