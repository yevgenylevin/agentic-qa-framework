import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from exercises.database_testing import database_client
from exercises.database_testing.database_client import DatabaseClient


def test_explicit_lifecycle_is_idempotent_and_reopening_uses_a_fresh_handle() -> None:
    with closing(DatabaseClient(timeout=0.25)) as client:
        assert not client.is_open
        client.close()
        with pytest.raises(RuntimeError, match="Database client is closed"):
            _ = client.connection

        client.open()
        first = client.connection
        assert client.is_open
        assert first.autocommit is True
        assert not first.in_transaction
        assert first.execute("PRAGMA busy_timeout").fetchone() == (250,)
        client.open()
        assert client.connection is first

        client.close()
        client.close()
        assert not client.is_open
        with pytest.raises(RuntimeError, match="Database client is closed"):
            _ = client.connection
        with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
            first.execute("SELECT 1")

        client.open()
        assert client.connection is not first
        assert client.connection.autocommit is True
        assert client.connection.execute("PRAGMA busy_timeout").fetchone() == (250,)


def test_context_manager_rejects_nested_entry_and_preserves_outer_connection() -> None:
    client = DatabaseClient(timeout=0)
    with client as opened:
        assert opened is client
        connection = client.connection
        with pytest.raises(RuntimeError, match="context entry requires a closed client"):
            with client:
                pytest.fail("Nested context entered")
        assert client.connection is connection
        assert connection.execute("PRAGMA busy_timeout").fetchone() == (0,)

    assert not client.is_open
    with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
        connection.execute("SELECT 1")


def test_exception_leaves_context_and_closes_the_owned_handle() -> None:
    client = DatabaseClient()
    failure = ValueError("example body failure")
    with pytest.raises(ValueError) as caught:
        with client:
            connection = client.connection
            raise failure

    assert caught.value is failure
    assert not client.is_open
    with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
        connection.execute("SELECT 1")
    with client:
        assert client.connection.execute("SELECT 1").fetchone() == (1,)


def test_file_persists_and_each_open_enforces_foreign_keys(tmp_path: Path) -> None:
    # Percent and hash must remain filename characters rather than URI modifiers.
    path = tmp_path / "stock 100% #1.sqlite3"
    creator = DatabaseClient(path, create_if_missing=True)
    assert not path.exists()
    with creator:
        connection = creator.connection
        assert connection.autocommit is True
        assert connection.execute("PRAGMA foreign_keys").fetchone() == (1,)
        connection.execute("CREATE TABLE categories (id INTEGER PRIMARY KEY)")
        connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, category_id REFERENCES categories(id))")
        connection.execute("INSERT INTO categories (id) VALUES (?)", (4,))
        connection.execute("INSERT INTO items (id, category_id) VALUES (?, ?)", (10, 4))
    assert path.is_file()

    with DatabaseClient(str(path)) as reopened:
        connection = reopened.connection
        assert connection.autocommit is True
        assert not connection.in_transaction
        assert connection.execute("PRAGMA foreign_keys").fetchone() == (1,)
        with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY constraint failed"):
            connection.execute("INSERT INTO items (id, category_id) VALUES (?, ?)", (11, 99))
        assert connection.execute("SELECT id, category_id FROM items ORDER BY id").fetchall() == [(10, 4)]


def test_independent_in_memory_clients_and_reopened_memory_do_not_share_records() -> None:
    first = DatabaseClient()
    with first, DatabaseClient() as second:
        first.connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY)")
        first.connection.execute("INSERT INTO items (id) VALUES (?)", (12,))
        with pytest.raises(sqlite3.OperationalError, match="no such table: items"):
            second.connection.execute("SELECT id FROM items")
        assert first.connection.execute("SELECT id FROM items").fetchall() == [(12,)]

    with first:
        with pytest.raises(sqlite3.OperationalError, match="no such table: items"):
            first.connection.execute("SELECT id FROM items")


@pytest.mark.parametrize(
    ("settings", "error", "message"),
    [
        pytest.param({"database": b"stock.sqlite3"}, TypeError, "text path", id="bytes-path"),
        pytest.param({"database": " "}, ValueError, "nonempty path", id="blank-path"),
        pytest.param({"database": "stock\x00.sqlite3"}, ValueError, "NUL", id="nul-in-path"),
        pytest.param({"database": "file:stock.sqlite3?mode=rwc"}, ValueError, "filesystem path", id="caller-uri"),
        pytest.param({"create_if_missing": True}, ValueError, "file-backed", id="memory-creation-flag"),
        pytest.param({"create_if_missing": "yes"}, TypeError, "Boolean", id="nonboolean-policy"),
        pytest.param({"timeout": True}, TypeError, "integer or float", id="boolean-timeout"),
        pytest.param({"timeout": -0.1}, ValueError, "timeout must be between", id="negative-timeout"),
        pytest.param({"timeout": float("nan")}, ValueError, "timeout must be between", id="nan-timeout"),
        pytest.param({"timeout": 3_000_000}, ValueError, "timeout must be between", id="timeout-overflow"),
    ],
)
def test_invalid_settings_are_rejected_during_construction(
    settings: dict[str, object], error: type[Exception], message: str,
) -> None:
    with pytest.raises(error, match=message):
        DatabaseClient(**settings)


def test_missing_database_is_not_created_in_existing_file_mode(tmp_path: Path) -> None:
    path = tmp_path / "missing.sqlite3"
    client = DatabaseClient(path)
    with pytest.raises(sqlite3.OperationalError, match="unable to open database file"):
        with client:
            pytest.fail("Opened a missing file without explicit creation")
    assert not path.exists()
    assert not client.is_open

    with DatabaseClient(path, create_if_missing=True):
        assert path.is_file()
    with client:
        assert client.connection.execute("SELECT 1").fetchone() == (1,)


def test_partial_initialization_closes_connection_and_client_can_retry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    connect = sqlite3.connect
    handles: list[sqlite3.Connection] = []

    def connect_with_ignored_foreign_key_pragma(
        target: str, *, timeout: float, uri: bool, autocommit: bool
    ) -> sqlite3.Connection:
        connection = connect(target, timeout=timeout, uri=uri, autocommit=autocommit)
        handles.append(connection)
        connection.set_authorizer(
            lambda action, pragma, *_: sqlite3.SQLITE_IGNORE
            if action == sqlite3.SQLITE_PRAGMA and pragma == "foreign_keys"
            else sqlite3.SQLITE_OK
        )
        return connection

    with closing(DatabaseClient()) as client:
        try:
            with monkeypatch.context() as patch:
                patch.setattr(database_client.sqlite3, "connect", connect_with_ignored_foreign_key_pragma)
                with pytest.raises(RuntimeError, match="Could not enable SQLite foreign-key enforcement"):
                    client.open()

            assert not client.is_open
            assert len(handles) == 1
            with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
                handles[0].execute("SELECT 1")
        finally:
            for handle in handles:
                handle.close()

        client.open()
        assert client.connection.execute("PRAGMA foreign_keys").fetchone() == (1,)
