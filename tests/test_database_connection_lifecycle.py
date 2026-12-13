import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

import pytest

from exercises.database_testing.connection_lifecycle_demo import main


def test_independent_in_memory_connections_have_separate_tables() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as first:
        first.execute("CREATE TABLE samples (id INTEGER PRIMARY KEY)")
        first.execute("INSERT INTO samples (id) VALUES (1)")
        first.commit()

        with closing(sqlite3.connect(":memory:", autocommit=False)) as second:
            with pytest.raises(sqlite3.OperationalError, match="no such table: samples"):
                second.execute("SELECT id FROM samples")

        assert first.execute("SELECT id FROM samples").fetchall() == [(1,)]


def test_reopening_file_preserves_committed_rows_only(tmp_path: Path) -> None:
    database_path = tmp_path / "lifecycle.sqlite3"
    with closing(sqlite3.connect(database_path, autocommit=False)) as connection:
        connection.execute("CREATE TABLE samples (id INTEGER PRIMARY KEY)")
        connection.execute("INSERT INTO samples (id) VALUES (1)")
        connection.commit()

        connection.execute("INSERT INTO samples (id) VALUES (2)")
        connection.rollback()
        assert connection.execute("SELECT id FROM samples").fetchall() == [(1,)]

        connection.execute("INSERT INTO samples (id) VALUES (3)")

    with closing(sqlite3.connect(database_path, autocommit=False)) as reopened:
        assert reopened.execute("SELECT id FROM samples").fetchall() == [(1,)]


def test_transaction_context_commits_or_rolls_back_and_leaves_connection_open(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "transactions.sqlite3"
    with closing(sqlite3.connect(database_path, autocommit=False)) as connection:
        with connection:
            connection.execute("CREATE TABLE samples (id INTEGER PRIMARY KEY)")
            connection.execute("INSERT INTO samples (id) VALUES (1)")

        assert connection.execute("SELECT id FROM samples").fetchall() == [(1,)]

        with pytest.raises(sqlite3.IntegrityError):
            with connection:
                connection.execute("INSERT INTO samples (id) VALUES (2)")
                connection.execute("INSERT INTO samples (id) VALUES (1)")

        assert connection.execute("SELECT id FROM samples").fetchall() == [(1,)]

    with closing(sqlite3.connect(database_path, autocommit=False)) as reopened:
        assert reopened.execute("SELECT id FROM samples").fetchall() == [(1,)]


def test_closed_connection_rejects_queries() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        assert connection.execute("SELECT 1").fetchone() == (1,)

    with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
        connection.execute("SELECT 1")


def test_demo_reports_results_and_removes_temporary_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))

    main()

    output = capsys.readouterr().out
    assert "kept the table and row private" in output
    assert "retained IDs 1 (explicit commit) and 3 (context commit)" in output
    assert "IDs 2 (explicit rollback) and 4 (context rollback) were discarded" in output
    assert list(tmp_path.iterdir()) == []
