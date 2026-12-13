import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from exercises.database_testing import constraints_demo as demo

_READ_CATEGORIES = "SELECT id, name, code FROM categories ORDER BY id"
_READ_INVENTORY = "SELECT id, category_id, name, quantity, status FROM inventory ORDER BY id"
_EXPECTED_CATEGORIES = [(1, "Stationery", None), (2, "Tools", None)]
_EXPECTED_INVENTORY = [
    (10, 1, "Pen", 0, "active"),
    (11, 1, "Paper", 4, "discontinued"),
    (20, 2, "Hammer", 6, "active"),
]


@pytest.fixture
def inventory() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        demo._enable_foreign_keys(connection)
        with connection:
            demo._create_schema(connection)
            demo._seed_inventory(connection)
        yield connection


def _assert_seed_unchanged(connection: sqlite3.Connection) -> None:
    assert connection.execute(_READ_CATEGORIES).fetchall() == _EXPECTED_CATEGORIES
    assert connection.execute(_READ_INVENTORY).fetchall() == _EXPECTED_INVENTORY
    assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


def test_foreign_keys_enabled_and_strict_schema_declared(inventory: sqlite3.Connection) -> None:
    assert inventory.autocommit is False
    assert inventory.in_transaction
    assert inventory.execute("PRAGMA foreign_keys").fetchone() == (1,)
    for table in ("categories", "inventory"):
        assert inventory.execute("SELECT strict FROM pragma_table_list(?)", (table,)).fetchone() == (1,)
        assert inventory.execute(
            "SELECT name, type FROM pragma_table_info(?) WHERE pk > 0", (table,)
        ).fetchall() == [("id", "INTEGER")]
    assert inventory.execute("PRAGMA foreign_key_list(inventory)").fetchall() == [
        (0, 0, "categories", "category_id", "id", "NO ACTION", "RESTRICT", "NONE")
    ]


def test_defaults_nullable_unique_and_explicit_zero(inventory: sqlite3.Connection) -> None:
    _assert_seed_unchanged(inventory)

    inventory.execute(demo._INSERT_ITEM, (30, 2, "Wrench", 0, "discontinued"))
    assert inventory.execute(_READ_INVENTORY).fetchall() == [
        *_EXPECTED_INVENTORY,
        (30, 2, "Wrench", 0, "discontinued"),
    ]
    assert inventory.execute("PRAGMA foreign_key_check").fetchall() == []


def test_check_without_not_null_accepts_null_but_rejects_negative_values(
    inventory: sqlite3.Connection,
) -> None:
    inventory.execute(demo._CHECK_ONLY_SCHEMA)
    insert = "INSERT INTO quantity_probe (quantity) VALUES (?)"
    inventory.executemany(insert, [(None,), (0,)])
    with pytest.raises(sqlite3.IntegrityError) as exc:
        inventory.execute(insert, (-1,))

    assert exc.value.sqlite_errorname == "SQLITE_CONSTRAINT_CHECK"
    assert inventory.execute("SELECT quantity FROM quantity_probe ORDER BY quantity").fetchall() == [
        (None,), (0,),
    ]


@pytest.mark.parametrize(
    ("sql", "parameters", "error_name"),
    [
        pytest.param(demo._INSERT_CATEGORY, (1, "Art", "ART"),
                     "SQLITE_CONSTRAINT_PRIMARYKEY", id="duplicate-id"),
        pytest.param(demo._INSERT_CATEGORY, (3, "Tools", "TLS"),
                     "SQLITE_CONSTRAINT_UNIQUE", id="duplicate-category-name"),
        pytest.param(demo._INSERT_CATEGORY, (3, None, "ART"),
                     "SQLITE_CONSTRAINT_NOTNULL", id="null-category-name"),
        pytest.param(demo._INSERT_ITEM, (30, 1, "Ink", -1, "active"),
                     "SQLITE_CONSTRAINT_CHECK", id="negative-quantity"),
        pytest.param(demo._INSERT_ITEM, (30, 1, "Ink", 0, "unknown"),
                     "SQLITE_CONSTRAINT_CHECK", id="invalid-status"),
        pytest.param(demo._INSERT_ITEM, (30, 1, "Ink", None, "active"),
                     "SQLITE_CONSTRAINT_NOTNULL", id="explicit-null-quantity"),
        pytest.param(demo._INSERT_ITEM, (30, 1, "Ink", 0, None),
                     "SQLITE_CONSTRAINT_NOTNULL", id="explicit-null-status"),
        pytest.param(demo._INSERT_WITH_DEFAULTS, (30, 99, "Ink"),
                     "SQLITE_CONSTRAINT_FOREIGNKEY", id="orphan"),
    ],
)
def test_rejected_inserts_preserve_existing_data(
    inventory: sqlite3.Connection, sql: str, parameters: tuple[object, ...], error_name: str
) -> None:
    with pytest.raises(sqlite3.IntegrityError) as exc:
        inventory.execute(sql, parameters)

    assert exc.value.sqlite_errorname == error_name
    _assert_seed_unchanged(inventory)


@pytest.mark.parametrize(
    ("sql", "parameters", "error_name"),
    [
        pytest.param("UPDATE inventory SET quantity = ? WHERE id = ?", (-1, 10),
                     "SQLITE_CONSTRAINT_CHECK", id="negative-quantity"),
        pytest.param("UPDATE inventory SET status = ? WHERE id = ?", ("unknown", 10),
                     "SQLITE_CONSTRAINT_CHECK", id="invalid-status"),
        pytest.param("UPDATE inventory SET category_id = ? WHERE id = ?", (99, 10),
                     "SQLITE_CONSTRAINT_FOREIGNKEY", id="orphan"),
        pytest.param("UPDATE categories SET name = ? WHERE id = ?", ("Tools", 1),
                     "SQLITE_CONSTRAINT_UNIQUE", id="duplicate-category-name"),
    ],
)
def test_invalid_updates_preserve_existing_data(
    inventory: sqlite3.Connection, sql: str, parameters: tuple[object, ...], error_name: str
) -> None:
    with pytest.raises(sqlite3.IntegrityError) as exc:
        inventory.execute(sql, parameters)

    assert exc.value.sqlite_errorname == error_name
    _assert_seed_unchanged(inventory)


def test_restrict_rejects_parent_deletion_with_dependents(inventory: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY constraint failed"):
        inventory.execute(demo._DELETE_CATEGORY, (1,))

    _assert_seed_unchanged(inventory)


def test_cascade_deletes_only_the_target_parent_and_its_children() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        demo._enable_foreign_keys(connection)
        with connection:
            demo._create_schema(connection, cascade=True)
            demo._seed_inventory(connection)
        assert connection.execute("PRAGMA foreign_keys").fetchone() == (1,)
        assert connection.execute("PRAGMA foreign_key_list(inventory)").fetchall() == [
            (0, 0, "categories", "category_id", "id", "NO ACTION", "CASCADE", "NONE")
        ]
        _assert_seed_unchanged(connection)

        with connection:
            assert connection.execute(demo._DELETE_CATEGORY, (1,)).rowcount == 1

        assert connection.execute(_READ_CATEGORIES).fetchall() == [(2, "Tools", None)]
        assert connection.execute(_READ_INVENTORY).fetchall() == [(20, 2, "Hammer", 6, "active")]
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


def test_enabling_foreign_keys_in_transaction_is_ignored_and_check_finds_orphan() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as connection:
        demo._show_late_enable_pitfall(connection)

        assert connection.in_transaction
        assert connection.execute("PRAGMA foreign_keys").fetchone() == (0,)
        assert connection.execute(_READ_INVENTORY).fetchall() == [(30, 99, "Orphan", 0, "active")]
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == [
            ("inventory", 30, "categories", 0)
        ]
