import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from exercises.database_testing.schema_types_demo import _create_tables


@pytest.fixture
def database() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        _create_tables(connection)
        yield connection


def test_table_info_reports_declared_types(database: sqlite3.Connection) -> None:
    assert database.execute("PRAGMA table_info(bound_values)").fetchall() == [
        (0, "value", "", 0, None, 0),
    ]
    assert database.execute("PRAGMA table_info(ordinary_values)").fetchall() == [
        (0, "value", "INTEGER", 0, None, 0),
    ]
    assert database.execute("PRAGMA table_info(strict_values)").fetchall() == [
        (0, "value", "INTEGER", 0, None, 0),
    ]


@pytest.mark.parametrize(
    ("bound_value", "expected_value", "expected_class"),
    [
        pytest.param(None, None, "null", id="null"),
        pytest.param(0, 0, "integer", id="zero"),
        pytest.param(2.5, 2.5, "real", id="float"),
        pytest.param("42", "42", "text", id="numeric-text"),
        pytest.param("", "", "text", id="empty-text"),
        pytest.param(b"\x00\xff", b"\x00\xff", "blob", id="bytes"),
        pytest.param(False, 0, "integer", id="false"),
        pytest.param(True, 1, "integer", id="true"),
    ],
)
def test_python_bindings_in_column_without_declared_type(
    database: sqlite3.Connection,
    bound_value: object,
    expected_value: object,
    expected_class: str,
) -> None:
    database.execute("INSERT INTO bound_values VALUES (?)", (bound_value,))

    stored, storage_class = database.execute(
        "SELECT value, typeof(value) FROM bound_values"
    ).fetchone()
    assert stored == expected_value
    assert type(stored) is type(expected_value)
    assert storage_class == expected_class


@pytest.mark.parametrize(
    ("bound_value", "expected_value"),
    [
        pytest.param("42", 42, id="numeric-string"),
        pytest.param(42.0, 42, id="whole-float"),
        pytest.param("9223372036854775807", 2**63 - 1, id="largest-signed-integer"),
    ],
)
def test_both_integer_columns_convert_values_losslessly(
    database: sqlite3.Connection, bound_value: str | float, expected_value: int
) -> None:
    database.execute("INSERT INTO ordinary_values VALUES (?)", (bound_value,))
    database.execute("INSERT INTO strict_values VALUES (?)", (bound_value,))

    assert database.execute(
        "SELECT value, typeof(value) FROM ordinary_values"
    ).fetchall() == [(expected_value, "integer")]
    assert database.execute(
        "SELECT value, typeof(value) FROM strict_values"
    ).fetchall() == [(expected_value, "integer")]


@pytest.mark.parametrize(
    ("bound_value", "ordinary_value", "ordinary_class"),
    [
        pytest.param("hello", "hello", "text", id="nonnumeric-text"),
        pytest.param(2.5, 2.5, "real", id="fractional-real"),
        pytest.param("9223372036854775808", float(2**63), "real", id="out-of-range"),
    ],
)
def test_strict_integer_rejects_values_ordinary_integer_accepts(
    database: sqlite3.Connection,
    bound_value: str | float,
    ordinary_value: str | float,
    ordinary_class: str,
) -> None:
    database.execute("INSERT INTO ordinary_values VALUES (?)", (bound_value,))
    assert database.execute(
        "SELECT value, typeof(value) FROM ordinary_values"
    ).fetchall() == [(ordinary_value, ordinary_class)]

    with pytest.raises(sqlite3.IntegrityError, match=r"cannot store \w+ value in INTEGER column"):
        database.execute("INSERT INTO strict_values VALUES (?)", (bound_value,))

    assert database.execute("SELECT value FROM strict_values").fetchall() == []
