import sqlite3
from collections.abc import Iterator
from dataclasses import FrozenInstanceError

import pytest

from exercises.database_testing import database_client
from exercises.database_testing.database_client import DatabaseClient, ExecutionResult, QueryResult

_SCHEMA = "CREATE TABLE stock (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, quantity INTEGER NOT NULL)"
_INSERT = "INSERT INTO stock (name, quantity) VALUES (?, ?)"
_SELECT = "SELECT id, name, quantity FROM stock ORDER BY id"


@pytest.fixture
def client() -> Iterator[DatabaseClient]:
    with DatabaseClient() as opened:
        opened.execute(_SCHEMA)
        yield opened


def test_crud_binds_parameters_and_preserves_columns_on_empty_result(client: DatabaseClient) -> None:
    inserted = client.execute(_INSERT, ("Brush", 3))
    assert inserted == ExecutionResult(1, 1)
    with pytest.raises(FrozenInstanceError):
        inserted.affected_rows = 2

    assert client.query(
        "SELECT name, quantity FROM stock WHERE id = :id", {"id": 1}
    ) == QueryResult(("name", "quantity"), (("Brush", 3),))
    assert client.execute(
        "UPDATE stock SET quantity = :quantity WHERE id = :id", {"quantity": 4, "id": 1}
    ) == ExecutionResult(1)
    assert client.query(_SELECT).rows == ((1, "Brush", 4),)
    assert client.execute("DELETE FROM stock WHERE id = ?", (1,)) == ExecutionResult(1)
    assert client.execute("DELETE FROM stock WHERE id = ?", (1,)) == ExecutionResult(0)
    empty = client.query(_SELECT)
    assert empty == QueryResult(("id", "name", "quantity"), ())
    assert empty.row_count == 0


def test_query_preserves_types_column_order_and_duplicate_labels(client: DatabaseClient) -> None:
    rows = client.query(
        'SELECT ? AS value, ? AS value, ? AS real_value, ? AS text_value, ? AS blob_value',
        (None, 0, 1.25, "Café", b"\x00\xff"),
    )

    assert rows.columns == ("value", "value", "real_value", "text_value", "blob_value")
    assert rows.rows == ((None, 0, 1.25, "Café", b"\x00\xff"),)
    assert tuple(type(value) for value in rows.rows[0]) == (type(None), int, float, str, bytes)
    assert rows.row_count == 1
    with pytest.raises(FrozenInstanceError):
        rows.columns = ()


def test_sql_like_payload_stays_literal_through_insert_and_lookup(client: DatabaseClient) -> None:
    payload = "marker'; SELECT 'fixture only'; --"
    client.execute_many(_INSERT, [("Unrelated", 7), (payload, 2)])

    assert client.query(
        "SELECT name FROM stock WHERE name = :name", {"name": payload}
    ).rows == ((payload,),)
    assert client.query(_SELECT).rows == ((1, "Unrelated", 7), (2, payload, 2))


def test_batch_execution_accepts_iterables_and_reports_zero_for_empty_batch(client: DatabaseClient) -> None:
    values = iter(({"name": "Notebook", "quantity": 2}, {"name": "Ruler", "quantity": 0}))
    assert client.execute_many(
        "INSERT INTO stock (name, quantity) VALUES (:name, :quantity)", values
    ) == ExecutionResult(2)
    assert client.execute_many("UPDATE stock SET quantity = ? WHERE id = ?", [(3, 1), (8, 99)]) == ExecutionResult(1)
    assert client.execute_many(_INSERT, iter(())) == ExecutionResult(0)
    result = client.query(_SELECT)
    assert result.rows == ((1, "Notebook", 3), (2, "Ruler", 0))
    assert result.row_count == 2


def test_autocommit_batch_failure_preserves_previously_successful_rows(client: DatabaseClient) -> None:
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE constraint failed"):
        client.execute_many(_INSERT, [("Brush", 2), ("Brush", 9), ("Never attempted", 1)])

    assert client.connection.autocommit is True
    assert not client.connection.in_transaction
    assert client.query(_SELECT).rows == ((1, "Brush", 2),)
    assert client.execute(_INSERT, ("Ruler", 1)) == ExecutionResult(1, 2)


def test_execution_metadata_avoids_stale_or_unavailable_insert_ids(client: DatabaseClient) -> None:
    assert client.execute("CREATE TABLE labels (name TEXT PRIMARY KEY) WITHOUT ROWID") == ExecutionResult(None)
    assert client.execute(_INSERT, ("Brush", 3)) == ExecutionResult(1, 1)
    assert client.execute("INSERT OR IGNORE INTO stock VALUES (?, ?, ?)", (8, "Brush", 1)) == ExecutionResult(0)
    assert client.execute(
        "INSERT INTO stock (name, quantity) VALUES (?, ?) ON CONFLICT(name) DO UPDATE SET quantity=excluded.quantity",
        ("Brush", 5),
    ) == ExecutionResult(1)
    assert client.execute("INSERT INTO labels (name) VALUES (?)", ("label",)) == ExecutionResult(1)
    assert client.execute("REPLACE INTO stock (id, name, quantity) VALUES (?, ?, ?)", (1, "Brush", 8)) == ExecutionResult(1)
    assert client.query(_SELECT).rows == ((1, "Brush", 8),)


def test_returning_requires_query_and_rejected_calls_leave_rows_unchanged(client: DatabaseClient) -> None:
    returning = "/* note */ WITH supplied(name) AS (VALUES (?)) INSERT INTO stock SELECT 3, name, 5 FROM supplied RETURNING id"
    with pytest.raises(sqlite3.ProgrammingError, match="non-row-returning"):
        client.execute(returning, ("Brush",))
    with pytest.raises(sqlite3.ProgrammingError, match="non-returning"):
        client.execute_many(_INSERT + " RETURNING id", [("Brush", 5)])
    with pytest.raises(sqlite3.ProgrammingError, match=r"query\(\) requires"):
        client.query(_INSERT, ("Brush", 5))
    with pytest.raises(sqlite3.ProgrammingError, match="non-row-returning"):
        client.execute(_SELECT)
    assert client.query(_SELECT).rows == ()

    assert client.query(returning, ("Brush",)) == QueryResult(("id",), ((3,),))
    assert client.execute(
        "INSERT INTO stock (name, quantity) VALUES (:returning, 1) /* RETURNING */",
        {"returning": "RETURNING"},
    ) == ExecutionResult(1, 4)

    for sql, parameters in (
        ("UPDATE stock SET quantity = 0x1RETURNING id", ()),
        ("UPDATE stock SET quantity = ?1RETURNING id", {"1": 9}),
        ("UPDATE stock SET quantity = (9)\ufeffRETURNING id", ()),
    ):
        with pytest.raises(sqlite3.ProgrammingError, match="non-row-returning"):
            client.execute(sql, parameters)
    assert client.query(_SELECT).rows == ((3, "Brush", 5), (4, "RETURNING", 1))


def test_execution_leaves_caller_transaction_open(client: DatabaseClient) -> None:
    client.connection.execute("BEGIN")
    try:
        client.execute(_INSERT, ("Pending", 1))
        assert client.query(_SELECT).rows == ((1, "Pending", 1),)
        assert client.connection.in_transaction
        assert client.connection.autocommit is True
    finally:
        if client.connection.in_transaction:
            client.connection.execute("ROLLBACK")
    assert client.query(_SELECT).rows == ()


def test_execution_errors_remain_native_and_owned_cursors_are_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    cursors: list[sqlite3.Cursor] = []

    class TrackedConnection(sqlite3.Connection):
        def cursor(self) -> sqlite3.Cursor:
            cursor = super().cursor()
            cursors.append(cursor)
            return cursor

    connect = sqlite3.connect

    def connect_tracked(*args, **kwargs) -> sqlite3.Connection:
        return connect(*args, factory=TrackedConnection, **kwargs)

    monkeypatch.setattr(database_client.sqlite3, "connect", connect_tracked)
    with DatabaseClient() as client:
        client.execute(_SCHEMA)
        client.execute_many(_INSERT, [("Brush", 3), ("Paper", 4)])
        with pytest.raises(sqlite3.OperationalError, match="syntax error"):
            client.query("SELECT FROM stock")
        with pytest.raises(sqlite3.ProgrammingError, match="Incorrect number of bindings"):
            client.execute(_INSERT, ("Missing quantity",))
        with pytest.raises(sqlite3.ProgrammingError, match="binding parameter :id"):
            client.query("SELECT name FROM stock WHERE id = :id", {})

        def fail_on_second_row(item_id: int) -> int:
            if item_id == 2:
                raise ValueError("fetch failure")
            return item_id

        client.connection.create_function("fail_on_second_row", 1, fail_on_second_row)
        with pytest.raises(sqlite3.OperationalError, match="user-defined function raised exception"):
            client.query("SELECT fail_on_second_row(id) FROM stock ORDER BY id")

        assert client.query(_SELECT).rows == ((1, "Brush", 3), (2, "Paper", 4))
        assert len(cursors) == 8
        for cursor in cursors:
            with pytest.raises(sqlite3.ProgrammingError, match="closed cursor"):
                cursor.execute("SELECT 1")


def test_all_query_operations_reject_a_closed_client() -> None:
    client = DatabaseClient()
    with pytest.raises(RuntimeError, match="Database client is closed"):
        client.query("SELECT 1")
    with pytest.raises(RuntimeError, match="Database client is closed"):
        client.execute(_INSERT, ("Brush", 1))
    with pytest.raises(RuntimeError, match="Database client is closed"):
        client.execute_many(_INSERT, ())
