import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from exercises.database_testing import parameterized_queries_demo as demo

_READ_INVENTORY = "SELECT id, name, quantity FROM inventory ORDER BY id"
_READ_SCHEMA = "SELECT type, name, sql FROM sqlite_schema ORDER BY type, name"
_EXPECTED_INVENTORY = [
    (1, "Artist's brush", 5),
    (2, 'Café "fine" brush', 5),
    (3, "", 0),
    (4, "SELECT name FROM inventory; -- sample label", 3),
    (5, "Meter 50%_A!", 7),
    (6, "Meter 50X_A!", 7),
    (7, "Meter 50%XA!", 2),
    (8, "Meter 50%_A", 4),
]


@pytest.fixture
def inventory() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        with connection:
            demo._create_inventory(connection)
        yield connection


def test_single_and_batch_inserts_preserve_values_and_strict_schema(
    inventory: sqlite3.Connection,
) -> None:
    assert inventory.execute("SELECT strict FROM pragma_table_list(?)", ("inventory",)).fetchall() == [(1,)]
    assert inventory.execute(_READ_INVENTORY).fetchall() == _EXPECTED_INVENTORY
    assert inventory.execute(demo._ITEM_BY_ID, (1,)).fetchall() == [(1, "Artist's brush", 5)]


def test_named_lookup_treats_sql_like_text_as_a_literal(inventory: sqlite3.Connection) -> None:
    name = "SELECT name FROM inventory; -- sample label"
    assert inventory.execute(demo._ITEM_BY_NAME, {"name": name}).fetchall() == [(4, name, 3)]
    assert inventory.execute(demo._ITEM_BY_NAME, {"name": "SELECT name FROM inventory"}).fetchall() == []
    assert inventory.execute(_READ_INVENTORY).fetchall() == _EXPECTED_INVENTORY


@pytest.mark.parametrize(
    ("names", "expected_rows"),
    [
        pytest.param((), [], id="empty-collection"),
        pytest.param(("",), [(3, "", 0)], id="single-empty-name"),
        pytest.param(
            ('Café "fine" brush', "missing", "Artist's brush"),
            [(1, "Artist's brush", 5), (2, 'Café "fine" brush', 5)],
            id="multiple-names-and-a-nonmatch",
        ),
    ],
)
def test_in_filter_binds_each_value_and_handles_empty_collections(
    inventory: sqlite3.Connection, names: tuple[str, ...], expected_rows: list[tuple[int, str, int]]
) -> None:
    assert demo._find_names(inventory, names) == expected_rows


@pytest.mark.parametrize(
    ("column", "direction", "expected_ids"),
    [
        pytest.param("quantity", "desc", [5, 6, 1, 2, 8, 4, 7, 3], id="quantity-descending"),
        # SQLite's default BINARY collation sorts X before underscore.
        pytest.param("name", "asc", [3, 1, 2, 7, 8, 5, 6, 4], id="name-ascending"),
    ],
)
def test_sort_uses_allowlisted_fragments_and_stable_tie_breaker(
    inventory: sqlite3.Connection, column: str, direction: str, expected_ids: list[int]
) -> None:
    assert [row[0] for row in demo._sort_inventory(inventory, column, direction)] == expected_ids


@pytest.mark.parametrize(
    ("column", "direction", "message"),
    [
        pytest.param("quantity + quantity", "asc", "sort column", id="column-expression"),
        pytest.param("quantity", "asc, name", "sort direction", id="direction-with-extra-sort"),
    ],
)
def test_rejected_sort_inputs_execute_no_sql_and_preserve_inventory(
    inventory: sqlite3.Connection, column: str, direction: str, message: str
) -> None:
    schema_before = inventory.execute(_READ_SCHEMA).fetchall()
    statements: list[str] = []
    inventory.set_trace_callback(statements.append)
    try:
        with pytest.raises(ValueError, match=message):
            demo._sort_inventory(inventory, column, direction)
    finally:
        inventory.set_trace_callback(None)

    assert statements == []
    assert inventory.execute(_READ_SCHEMA).fetchall() == schema_before
    assert inventory.execute(_READ_INVENTORY).fetchall() == _EXPECTED_INVENTORY


@pytest.mark.parametrize(
    ("search", "expected_ids"),
    [
        pytest.param("50%", [5, 7, 8], id="literal-percent"),
        pytest.param("_A", [5, 6, 8], id="literal-underscore"),
        pytest.param("!", [5, 6, 7], id="literal-escape-character"),
        pytest.param("50%_A!", [5], id="combined-special-characters"),
    ],
)
def test_like_matches_wildcards_and_escape_character_literally(
    inventory: sqlite3.Connection, search: str, expected_ids: list[int]
) -> None:
    assert [row[0] for row in demo._find_literal_substring(inventory, search)] == expected_ids


@pytest.mark.parametrize(
    ("sql", "parameters", "message"),
    [
        pytest.param(demo._INSERT_ITEM, (9, "Unstored item"), "Incorrect number of bindings", id="too-few"),
        pytest.param(demo._INSERT_ITEM, (9, "Unstored item", 1, 0),
                     "Incorrect number of bindings", id="too-many"),
        pytest.param(demo._ITEM_BY_NAME, {"other": "Artist's brush"},
                     "binding parameter :name", id="missing-named-parameter"),
    ],
)
def test_bad_bindings_raise_programming_error_and_preserve_inventory(
    inventory: sqlite3.Connection,
    sql: str,
    parameters: tuple[object, ...] | dict[str, object],
    message: str,
) -> None:
    schema_before = inventory.execute(_READ_SCHEMA).fetchall()
    with pytest.raises(sqlite3.ProgrammingError, match=message):
        inventory.execute(sql, parameters)

    assert inventory.execute(_READ_SCHEMA).fetchall() == schema_before
    assert inventory.execute(_READ_INVENTORY).fetchall() == _EXPECTED_INVENTORY
