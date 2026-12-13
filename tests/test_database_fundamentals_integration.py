import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

import pytest

from exercises.database_testing import constraints_demo as constraints
from exercises.database_testing import parameterized_queries_demo as queries

_READ_CATEGORIES = "SELECT id, name, code FROM categories ORDER BY id"
_READ_RELATED_INVENTORY = "SELECT id, category_id, name, quantity, status FROM inventory ORDER BY id"


@contextmanager
def _open_relational_database(path: Path) -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(path, autocommit=True)) as connection:
        constraints._enable_foreign_keys(connection)
        assert connection.execute("PRAGMA foreign_keys").fetchone() == (1,)
        yield connection


def _assert_relational_state(
    connection: sqlite3.Connection,
    categories: list[tuple[int, str, str | None]],
    inventory: list[tuple[int, int, str, int, str]],
) -> None:
    assert connection.execute(_READ_CATEGORIES).fetchall() == categories
    assert connection.execute(_READ_RELATED_INVENTORY).fetchall() == inventory
    assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


def test_committed_inventory_defaults_and_targeted_update_survive_reopening(tmp_path: Path) -> None:
    database_path = tmp_path / "persistent_inventory.sqlite3"
    with _open_relational_database(database_path) as connection:
        with connection:
            constraints._create_schema(connection)
            connection.executemany(
                constraints._INSERT_CATEGORY, [(1, "Paint", "PNT"), (2, "Tools", None)]
            )
            connection.execute(constraints._INSERT_WITH_DEFAULTS, (10, 1, "Primer"))
            connection.execute(constraints._INSERT_ITEM, (20, 2, "Roller", 2, "active"))
            assert connection.execute(
                "SELECT quantity, status FROM inventory WHERE id = ?", (10,)
            ).fetchone() == (0, "active")

        with connection:
            updated = connection.execute(
                "UPDATE inventory SET quantity = :quantity, status = :status WHERE id = :id",
                {"quantity": "7", "status": "discontinued", "id": 10},
            )
            assert updated.rowcount == 1

    with _open_relational_database(database_path) as reopened:
        _assert_relational_state(
            reopened,
            [(1, "Paint", "PNT"), (2, "Tools", None)],
            [(10, 1, "Primer", 7, "discontinued"), (20, 2, "Roller", 2, "active")],
        )
        assert reopened.execute(
            "SELECT typeof(quantity) FROM inventory WHERE id = ?", (10,)
        ).fetchone() == ("integer",)


def test_foreign_key_failure_rolls_back_prior_mutations_across_tables(tmp_path: Path) -> None:
    database_path = tmp_path / "transaction_integrity.sqlite3"
    expected_categories = [(1, "Books", "BKS"), (2, "Music", "MSC")]
    expected_inventory = [(10, 1, "Atlas", 4, "active"), (20, 2, "Songbook", 8, "active")]

    with _open_relational_database(database_path) as connection:
        with connection:
            constraints._create_schema(connection)
            connection.executemany(
                constraints._INSERT_CATEGORY, [(1, "Books", "BKS"), (2, "Music", "MSC")]
            )
            connection.executemany(
                constraints._INSERT_ITEM,
                [(10, 1, "Atlas", 4, "active"), (20, 2, "Songbook", 8, "active")],
            )

        with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY constraint failed"):
            with connection:
                renamed = connection.execute("UPDATE categories SET name = ? WHERE id = ?", ("Maps", 1))
                assert renamed.rowcount == 1
                deleted = connection.execute("DELETE FROM inventory WHERE id = ?", (20,))
                assert deleted.rowcount == 1
                inserted = connection.execute(constraints._INSERT_WITH_DEFAULTS, (30, 1, "Globe"))
                assert inserted.rowcount == 1
                connection.execute("UPDATE inventory SET category_id = ? WHERE id = ?", (999, 10))

        _assert_relational_state(connection, expected_categories, expected_inventory)

    with _open_relational_database(database_path) as reopened:
        _assert_relational_state(reopened, expected_categories, expected_inventory)


def test_secure_query_workflow_combines_literal_filters_and_allowed_ordering(tmp_path: Path) -> None:
    rows = [
        (21, "Café's 40%_B! filter", 6),
        (11, "SELECT name FROM inventory; -- 40%_B! sample", 6),
        (31, "40%_B! clearance", 2),
        (9, "Café's 40X_B! filter", 8),
        (18, "Café 40%_B! kit", 9),
    ]
    read_rows = "SELECT id, name, quantity FROM inventory ORDER BY id"
    read_schema = "SELECT type, name, tbl_name, sql FROM sqlite_schema ORDER BY type, name"

    with closing(sqlite3.connect(tmp_path / "secure_queries.sqlite3", autocommit=False)) as connection:
        with connection:
            connection.execute(
                """
                CREATE TABLE inventory (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    quantity INTEGER NOT NULL
                ) STRICT
                """
            )
            connection.executemany(queries._INSERT_ITEM, rows)

        original_schema = connection.execute(read_schema).fetchall()
        selected_names = (
            "Café's 40%_B! filter",
            "SELECT name FROM inventory; -- 40%_B! sample",
            "Café's 40X_B! filter",
            "Café 40%_B! kit",
        )
        selected_ids = {row[0] for row in queries._find_names(connection, selected_names)}
        literal_ids = {row[0] for row in queries._find_literal_substring(connection, "40%_B!")}
        matching_ids = selected_ids & literal_ids
        ordered = queries._sort_inventory(connection, "quantity", "desc")
        assert [row for row in ordered if row[0] in matching_ids] == [
            (18, "Café 40%_B! kit", 9),
            (11, "SELECT name FROM inventory; -- 40%_B! sample", 6),
            (21, "Café's 40%_B! filter", 6),
        ]

        with pytest.raises(ValueError, match="sort column"):
            queries._sort_inventory(connection, "quantity + quantity", "desc")
        with pytest.raises(ValueError, match="sort direction"):
            queries._sort_inventory(connection, "quantity", "desc, name")

        assert connection.execute(read_rows).fetchall() == [
            (9, "Café's 40X_B! filter", 8),
            (11, "SELECT name FROM inventory; -- 40%_B! sample", 6),
            (18, "Café 40%_B! kit", 9),
            (21, "Café's 40%_B! filter", 6),
            (31, "40%_B! clearance", 2),
        ]
        assert connection.execute(read_schema).fetchall() == original_schema


def test_committed_parent_deletion_cascades_only_to_its_children(tmp_path: Path) -> None:
    database_path = tmp_path / "cascade_lifecycle.sqlite3"
    with _open_relational_database(database_path) as connection:
        with connection:
            constraints._create_schema(connection, cascade=True)
            connection.executemany(
                constraints._INSERT_CATEGORY,
                [(1, "Seasonal", "SSN"), (2, "Kitchen", "KIT"), (3, "Office", None)],
            )
            connection.executemany(
                constraints._INSERT_ITEM,
                [
                    (11, 1, "Lantern", 3, "active"),
                    (12, 1, "Ribbon", 4, "discontinued"),
                    (21, 2, "Kettle", 5, "active"),
                    (22, 2, "Mug", 0, "discontinued"),
                ],
            )
        with connection:
            assert connection.execute(constraints._DELETE_CATEGORY, (1,)).rowcount == 1

    with _open_relational_database(database_path) as reopened:
        _assert_relational_state(
            reopened,
            [(2, "Kitchen", "KIT"), (3, "Office", None)],
            [(21, 2, "Kettle", 5, "active"), (22, 2, "Mug", 0, "discontinued")],
        )
