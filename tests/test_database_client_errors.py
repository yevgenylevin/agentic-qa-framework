import sqlite3
from collections.abc import Iterator
from contextlib import closing
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from exercises.database_testing import database_client
from exercises.database_testing.database_client import DatabaseClient
from exercises.database_testing.database_errors import (
    DatabaseDiagnostic,
    DatabaseFailureCategory,
    DatabaseOperation,
    diagnose_database_error,
)

_INSERT = "INSERT INTO items (name, category_id) VALUES (?, ?)"
_SENSITIVE = "private_sql_bound_value_password_path_marker"


@pytest.fixture
def client() -> Iterator[DatabaseClient]:
    with DatabaseClient() as opened:
        opened.execute("CREATE TABLE categories (id INTEGER PRIMARY KEY)")
        opened.execute("CREATE TABLE items (name TEXT NOT NULL UNIQUE, category_id REFERENCES categories (id))")
        opened.execute("INSERT INTO categories VALUES (?)", (1,))
        opened.execute(_INSERT, ("Existing", 1))
        yield opened


@pytest.mark.parametrize(
    ("parameters", "code", "name"),
    [
        pytest.param(("Existing", 1), sqlite3.SQLITE_CONSTRAINT_UNIQUE, "SQLITE_CONSTRAINT_UNIQUE", id="unique"),
        pytest.param((None, 1), sqlite3.SQLITE_CONSTRAINT_NOTNULL, "SQLITE_CONSTRAINT_NOTNULL", id="not-null"),
        pytest.param(("Orphan", 99), sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY, "SQLITE_CONSTRAINT_FOREIGNKEY", id="foreign-key"),
    ],
)
def test_integrity_errors_keep_native_type_and_extended_metadata(
    client: DatabaseClient, parameters: tuple[str | None, int], code: int, name: str,
) -> None:
    with pytest.raises(sqlite3.IntegrityError) as caught:
        client.execute(_INSERT, parameters)

    diagnostic = diagnose_database_error(DatabaseOperation.EXECUTE, caught.value)
    assert diagnostic == DatabaseDiagnostic(
        DatabaseOperation.EXECUTE, DatabaseFailureCategory.INTEGRITY, code, sqlite3.SQLITE_CONSTRAINT, name,
    )
    with pytest.raises(FrozenInstanceError):
        diagnostic.sqlite_errorcode = None
    assert client.query("SELECT name FROM items").rows == (("Existing",),)
    client.execute(_INSERT, ("Valid", 1))


def test_syntax_and_binding_errors_keep_native_types_and_client_remains_usable(client: DatabaseClient) -> None:
    with pytest.raises(sqlite3.OperationalError) as syntax:
        client.query("SELECT FROM items")
    assert diagnose_database_error(DatabaseOperation.QUERY, syntax.value) == DatabaseDiagnostic(
        DatabaseOperation.QUERY, DatabaseFailureCategory.OPERATIONAL,
        sqlite3.SQLITE_ERROR, sqlite3.SQLITE_ERROR, "SQLITE_ERROR",
    )

    with pytest.raises(sqlite3.ProgrammingError) as binding:
        client.execute(_INSERT, ("Missing ID",))
    assert diagnose_database_error(DatabaseOperation.EXECUTE, binding.value) == DatabaseDiagnostic(
        DatabaseOperation.EXECUTE, DatabaseFailureCategory.PROGRAMMING,
    )
    assert client.query("SELECT COUNT(*) FROM items").rows == ((1,),)


def test_missing_database_reports_connection_failure_without_the_path(tmp_path: Path) -> None:
    path = tmp_path / f"{_SENSITIVE}.sqlite3"
    client = DatabaseClient(path)
    with pytest.raises(sqlite3.OperationalError) as caught:
        client.open()

    diagnostic = diagnose_database_error(DatabaseOperation.OPEN, caught.value)
    assert diagnostic.category is DatabaseFailureCategory.CONNECTION
    assert diagnostic.sqlite_primary_code == sqlite3.SQLITE_CANTOPEN
    assert _SENSITIVE not in repr(diagnostic)
    assert not path.exists()
    assert not client.is_open
    assert not client.is_compromised


def test_sqlite_busy_from_independent_writers_with_zero_busy_timeout(tmp_path: Path) -> None:
    path = tmp_path / "stock.sqlite3"
    with DatabaseClient(path, create_if_missing=True) as writer, DatabaseClient(path, timeout=0) as contender:
        writer.execute("CREATE TABLE items (name TEXT NOT NULL)")
        assert contender.connection.execute("PRAGMA busy_timeout").fetchone() == (0,)
        with writer.transaction():
            writer.execute("INSERT INTO items VALUES (?)", ("Pending",))
            with pytest.raises(sqlite3.OperationalError) as caught:
                contender.execute("INSERT INTO items VALUES (?)", ("Blocked",))
            diagnostic = diagnose_database_error(DatabaseOperation.EXECUTE, caught.value)
            assert diagnostic.category is DatabaseFailureCategory.LOCK_CONTENTION
            assert diagnostic.sqlite_primary_code == sqlite3.SQLITE_BUSY
            assert contender.query("SELECT name FROM items").rows == ()

        assert contender.connection.autocommit is True
        contender.execute("INSERT INTO items VALUES (?)", ("Recovered",))
        assert contender.query("SELECT name FROM items ORDER BY name").rows == (("Pending",), ("Recovered",))


def test_sqlite_locked_from_a_pending_read_on_the_same_connection(client: DatabaseClient) -> None:
    client.execute(_INSERT, ("Second", 1))
    with closing(client.connection.cursor()) as reader:
        reader.execute("SELECT name FROM items")
        assert reader.fetchone() is not None
        with pytest.raises(sqlite3.OperationalError) as caught:
            client.execute("DROP TABLE items")
        diagnostic = diagnose_database_error(DatabaseOperation.EXECUTE, caught.value)
        assert diagnostic.category is DatabaseFailureCategory.LOCK_CONTENTION
        assert diagnostic.sqlite_primary_code == sqlite3.SQLITE_LOCKED

    client.execute("DROP TABLE items")


def test_extended_lock_codes_are_classified_by_primary_code() -> None:
    for code, name, primary in (
        (sqlite3.SQLITE_BUSY_SNAPSHOT, "SQLITE_BUSY_SNAPSHOT", sqlite3.SQLITE_BUSY),
        (sqlite3.SQLITE_LOCKED_SHAREDCACHE, "SQLITE_LOCKED_SHAREDCACHE", sqlite3.SQLITE_LOCKED),
    ):
        error = sqlite3.OperationalError(_SENSITIVE)
        error.sqlite_errorcode = code
        error.sqlite_errorname = name
        assert diagnose_database_error(DatabaseOperation.QUERY, error) == DatabaseDiagnostic(
            DatabaseOperation.QUERY, DatabaseFailureCategory.LOCK_CONTENTION, code, primary, name,
        )


def test_missing_and_untrusted_metadata_use_safe_fallbacks(client: DatabaseClient) -> None:
    assert diagnose_database_error(DatabaseOperation.COMMIT, sqlite3.IntegrityError(_SENSITIVE)) == DatabaseDiagnostic(
        DatabaseOperation.COMMIT, DatabaseFailureCategory.INTEGRITY,
    )
    assert diagnose_database_error(DatabaseOperation.OPEN, sqlite3.OperationalError(_SENSITIVE)) == DatabaseDiagnostic(
        DatabaseOperation.OPEN, DatabaseFailureCategory.CONNECTION,
    )
    assert diagnose_database_error(DatabaseOperation.ROLLBACK, RuntimeError(_SENSITIVE)).category is DatabaseFailureCategory.UNKNOWN

    with pytest.raises(sqlite3.OperationalError) as caught:
        client.query(f"SELECT {_SENSITIVE} FROM items")
    assert _SENSITIVE in str(caught.value)
    caught.value.sqlite_errorname = f"SQLITE_{_SENSITIVE}"
    diagnostic = diagnose_database_error(DatabaseOperation.QUERY, caught.value)
    assert diagnostic.sqlite_errorname is None
    assert diagnostic.sqlite_errorcode == sqlite3.SQLITE_ERROR
    assert _SENSITIVE not in str(diagnostic)
    assert _SENSITIVE not in repr(diagnostic)
    with pytest.raises(TypeError, match="DatabaseOperation") as invalid_operation:
        diagnose_database_error(_SENSITIVE, caught.value)
    assert _SENSITIVE not in str(invalid_operation.value)


class CleanupFaultCursor(sqlite3.Cursor):
    def execute(self, sql: str, parameters: tuple[object, ...] = (), /) -> sqlite3.Cursor:
        if sql == "ROLLBACK" and self.connection.fail_rollback:
            raise sqlite3.OperationalError(_SENSITIVE)
        return super().execute(sql, parameters)


class CleanupFaultConnection(sqlite3.Connection):
    fail_rollback = False
    fail_close = False

    def cursor(self) -> sqlite3.Cursor:
        return super().cursor(factory=CleanupFaultCursor)

    def close(self) -> None:
        if self.fail_close:
            raise sqlite3.OperationalError(_SENSITIVE)
        super().close()


@pytest.fixture
def fault_handles(monkeypatch: pytest.MonkeyPatch) -> Iterator[list[CleanupFaultConnection]]:
    connect = sqlite3.connect
    handles: list[CleanupFaultConnection] = []

    def connect_with_faults(*args, **kwargs) -> CleanupFaultConnection:
        connection = connect(*args, **kwargs, factory=CleanupFaultConnection)
        handles.append(connection)
        return connection

    monkeypatch.setattr(database_client.sqlite3, "connect", connect_with_faults)
    try:
        yield handles
    finally:
        for handle in handles:
            sqlite3.Connection.close(handle)


def test_simultaneous_rollback_and_close_failures_quarantine_until_explicit_disposal(
    tmp_path: Path, fault_handles: list[CleanupFaultConnection],
) -> None:
    path = tmp_path / "stock.sqlite3"
    client = DatabaseClient(path, create_if_missing=True)
    client.open()
    handle = fault_handles[0]
    client.execute("CREATE TABLE items (name TEXT UNIQUE)")
    client.execute("INSERT INTO items VALUES (?)", ("Existing",))
    handle.fail_rollback = handle.fail_close = True

    with pytest.raises(sqlite3.IntegrityError) as caught:
        with client.transaction():
            client.execute("INSERT INTO items VALUES (?)", ("Pending",))
            try:
                client.execute("INSERT INTO items VALUES (?)", ("Existing",))
            except sqlite3.IntegrityError as error:
                original = error
                raise

    assert caught.value is original
    assert len(caught.value.__notes__) == 2
    assert "operation=rollback, category=operational" in caught.value.__notes__[0]
    assert "operation=close, category=connection" in caught.value.__notes__[1]
    assert all(_SENSITIVE not in note for note in caught.value.__notes__)
    assert client.is_compromised
    assert not client.is_open

    for operation in (
        client.open, lambda: client.connection, lambda: client.in_transaction,
        lambda: client.query("SELECT 1"), lambda: client.execute("DELETE FROM items"),
        lambda: client.execute_many("INSERT INTO items VALUES (?)", [("Blocked",)]),
    ):
        with pytest.raises(RuntimeError, match="Database connection is compromised"):
            operation()
    with pytest.raises(RuntimeError, match="Database connection is compromised"):
        with client.transaction():
            pytest.fail("Compromised client started a transaction")
    with pytest.raises(RuntimeError, match="Database connection is compromised"):
        with client:
            pytest.fail("Compromised client reopened")
    assert len(fault_handles) == 1

    with pytest.raises(sqlite3.OperationalError):
        client.close()
    assert client.is_compromised
    handle.fail_close = False
    client.close()
    assert not client.is_compromised
    assert not client.is_open
    with client:
        assert client.connection is not handle
        assert client.connection.autocommit is True
        assert client.query("SELECT name FROM items").rows == (("Existing",),)


def test_context_close_failure_does_not_replace_body_exception(
    fault_handles: list[CleanupFaultConnection],
) -> None:
    client = DatabaseClient()
    body_failure = ValueError("body failure")
    with pytest.raises(ValueError) as caught:
        with client:
            fault_handles[0].fail_close = True
            raise body_failure

    assert caught.value is body_failure
    assert "operation=close" in body_failure.__notes__[0]
    assert _SENSITIVE not in body_failure.__notes__[0]
    assert client.is_compromised
    fault_handles[0].fail_close = False
    client.close()
    assert not client.is_compromised
