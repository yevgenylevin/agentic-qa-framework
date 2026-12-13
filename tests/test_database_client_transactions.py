import sqlite3
from collections.abc import Iterator
from pathlib import Path

import pytest

from exercises.database_testing.database_client import DatabaseClient, ExecutionResult

_INSERT = "INSERT INTO stock (name) VALUES (?)"
_READ_STOCK = "SELECT name FROM stock ORDER BY name"


@pytest.fixture
def database_path(tmp_path: Path) -> Path:
    return tmp_path / "stock.sqlite3"


@pytest.fixture
def client(database_path: Path) -> Iterator[DatabaseClient]:
    with DatabaseClient(database_path, create_if_missing=True) as opened:
        opened.execute("CREATE TABLE stock (name TEXT PRIMARY KEY)")
        yield opened


def test_transaction_commits_all_operations_after_hiding_pending_rows_from_observer(
    client: DatabaseClient, database_path: Path,
) -> None:
    assert not client.in_transaction
    with DatabaseClient(database_path) as observer:
        with client.transaction() as scoped:
            assert scoped is client
            assert client.in_transaction
            client.execute(_INSERT, ("Brush",))
            assert client.execute_many(_INSERT, [("Tape",), ("Ruler",)]) == ExecutionResult(2)
            assert client.query(_READ_STOCK).rows == (("Brush",), ("Ruler",), ("Tape",))
            assert observer.query(_READ_STOCK).rows == ()

        assert observer.query(_READ_STOCK).rows == (("Brush",), ("Ruler",), ("Tape",))
    assert not client.in_transaction
    assert client.connection.autocommit is True


def test_base_exception_rolls_back_and_preserves_the_original_exception(client: DatabaseClient) -> None:
    interruption = KeyboardInterrupt("interrupted body")
    with pytest.raises(KeyboardInterrupt) as caught:
        with client.transaction():
            client.execute(_INSERT, ("Discarded",))
            raise interruption

    assert caught.value is interruption
    assert not client.in_transaction
    assert client.query(_READ_STOCK).rows == ()
    with client.transaction():
        client.execute(_INSERT, ("Recovered",))
    assert client.query(_READ_STOCK).rows == (("Recovered",),)


def test_integrity_error_rolls_back_an_earlier_successful_operation(client: DatabaseClient) -> None:
    client.execute(_INSERT, ("Existing",))
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE constraint failed"):
        with client.transaction():
            client.execute(_INSERT, ("New",))
            client.execute(_INSERT, ("Existing",))

    assert not client.in_transaction
    assert client.query(_READ_STOCK).rows == (("Existing",),)


def test_failing_batch_rolls_back_earlier_batch_rows_and_statements(client: DatabaseClient) -> None:
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE constraint failed"):
        with client.transaction():
            client.execute(_INSERT, ("Before batch",))
            client.execute_many(_INSERT, [("Batch row",), ("Batch row",), ("Unreached",)])

    assert not client.in_transaction
    assert client.query(_READ_STOCK).rows == ()


def test_nested_entry_and_close_rejections_preserve_the_outer_scope(client: DatabaseClient) -> None:
    with client.transaction():
        client.execute(_INSERT, ("Outer",))
        with pytest.raises(RuntimeError, match="Nested managed transactions"):
            with client.transaction():
                pytest.fail("Nested transaction entered")
        with pytest.raises(RuntimeError, match="Cannot close.*managed transaction"):
            client.close()
        assert client.in_transaction
        assert client.query(_READ_STOCK).rows == (("Outer",),)

    assert not client.in_transaction
    assert client.query(_READ_STOCK).rows == (("Outer",),)


def test_rejected_managed_entry_leaves_caller_owned_transaction_intact(client: DatabaseClient) -> None:
    client.connection.execute("BEGIN")
    try:
        client.execute(_INSERT, ("Caller pending",))
        with pytest.raises(RuntimeError, match="caller-owned transaction is active"):
            with client.transaction():
                pytest.fail("Managed scope took over caller transaction")
        assert client.in_transaction
        assert client.query(_READ_STOCK).rows == (("Caller pending",),)
    finally:
        if client.in_transaction:
            client.connection.execute("ROLLBACK")

    assert client.query(_READ_STOCK).rows == ()


def test_close_discards_uncommitted_caller_work(client: DatabaseClient, database_path: Path) -> None:
    client.connection.execute("BEGIN")
    client.execute(_INSERT, ("Uncommitted",))
    assert client.in_transaction

    client.close()

    assert not client.is_open
    assert not client.in_transaction
    with DatabaseClient(database_path) as observer:
        assert observer.query(_READ_STOCK).rows == ()


def test_closed_client_rejects_transaction_entry() -> None:
    client = DatabaseClient()
    assert not client.in_transaction
    with pytest.raises(RuntimeError, match="Database client is closed"):
        with client.transaction():
            pytest.fail("Closed client entered a transaction")


def test_deferred_foreign_key_failure_rolls_back_at_commit_and_allows_reuse(client: DatabaseClient) -> None:
    client.execute("""
        CREATE TABLE audit (item TEXT REFERENCES stock (name) DEFERRABLE INITIALLY DEFERRED)
    """)
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY constraint failed"):
        with client.transaction():
            client.execute(_INSERT, ("Other",))
            client.execute("INSERT INTO audit VALUES (?)", ("Missing",))
            assert client.query("SELECT item FROM audit").rows == (("Missing",),)
            assert client.in_transaction

    assert not client.in_transaction
    assert client.query(_READ_STOCK).rows == ()
    assert client.query("SELECT item FROM audit").rows == ()
    with client.transaction():
        client.execute("INSERT INTO audit VALUES (?)", ("Valid",))
        client.execute(_INSERT, ("Valid",))
    assert client.query("SELECT item FROM audit").rows == (("Valid",),)


def test_automatic_sqlite_rollback_preserves_the_native_error(client: DatabaseClient) -> None:
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE constraint failed") as caught:
        with client.transaction():
            client.execute(_INSERT, ("Repeat",))
            client.execute("INSERT OR ROLLBACK INTO stock VALUES (?)", ("Repeat",))

    assert not getattr(caught.value, "__notes__", ())
    assert not client.in_transaction
    assert client.query(_READ_STOCK).rows == ()


def test_caught_automatic_rollback_blocks_more_operations_and_prevents_success(client: DatabaseClient) -> None:
    with pytest.raises(RuntimeError, match="Managed transaction ended unexpectedly"):
        with client.transaction():
            client.execute(_INSERT, ("Repeat",))
            with pytest.raises(sqlite3.IntegrityError):
                client.execute("INSERT OR ROLLBACK INTO stock VALUES (?)", ("Repeat",))
            assert not client.in_transaction
            with pytest.raises(RuntimeError, match="Managed transaction ended unexpectedly"):
                client.execute(_INSERT, ("Must not autocommit",))

    assert client.query(_READ_STOCK).rows == ()


def test_rollback_failure_discards_the_handle_and_preserves_the_body_exception(
    client: DatabaseClient, database_path: Path,
) -> None:
    def deny_explicit_rollback(action: int, operation: str | None, *args: object) -> int:
        if action == sqlite3.SQLITE_TRANSACTION and operation == "ROLLBACK":
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    client.connection.set_authorizer(deny_explicit_rollback)
    failure = ValueError("body failed")
    with pytest.raises(ValueError) as caught:
        with client.transaction():
            client.execute(_INSERT, ("Discard",))
            raise failure

    assert caught.value is failure
    assert any("Managed transaction rollback failed" in note for note in caught.value.__notes__)
    assert not client.is_open
    with DatabaseClient(database_path) as observer:
        assert observer.query(_READ_STOCK).rows == ()
