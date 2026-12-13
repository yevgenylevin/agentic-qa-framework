"""Own and configure one SQLite connection at a time."""

import re
import sqlite3
from collections.abc import Iterable, Iterator, Sequence
from contextlib import closing, contextmanager
from dataclasses import dataclass
from itertools import takewhile
from os import PathLike, fspath
from pathlib import Path
from types import TracebackType
from typing import Self

from exercises.database_testing.database_errors import DatabaseOperation, diagnose_database_error

# sqlite3_busy_timeout represents the wait in signed integer milliseconds.
_MAX_TIMEOUT_SECONDS = (2**31 - 1) / 1000

type SQLiteValue = int | float | str | bytes | None
type Parameters = Sequence[object] | dict[str, object]

_DML = frozenset({"INSERT", "REPLACE", "UPDATE", "DELETE"})
_SCHEMA_STATEMENTS = frozenset({"CREATE", "ALTER", "DROP"})
_ROW_STATEMENTS = frozenset({"SELECT", "VALUES"})
_CTE_STATEMENTS = _DML | _ROW_STATEMENTS
_SQL_TOKENS = re.compile(
    r"""(?P<trivia>[\t\n\r\f\v \ufeff]+|--[^\n]*|/\*[\s\S]*?(?:\*/|\Z))
       | '(?:[^']|'')*' | "(?:[^"]|"")*" | `(?:[^`]|``)*` | \[[^\]]*\]
       | [:@$][\w$]+(?:::[\w$]+)*(?:\([^\s)]*\))?
       | \?[0-9]* | 0[xX][0-9A-Fa-f]+(?:_[0-9A-Fa-f]+)*
       | [\w$\x80-\U0010ffff]+ | .
    """,
    re.VERBOSE,
)


@dataclass(frozen=True, slots=True)
class QueryResult:
    """Column labels and fully materialized rows in SQLite's returned order."""

    columns: tuple[str, ...]
    rows: tuple[tuple[SQLiteValue, ...], ...]

    @property
    def row_count(self) -> int:
        return len(self.rows)


@dataclass(frozen=True, slots=True)
class ExecutionResult:
    """SQLite's affected-row count and a verifiable single-statement insert ID.

    An unavailable count is None. An insert ID is reported only when a single
    INSERT or REPLACE changes SQLite's last-insert rowid register. This avoids
    reporting stale IDs for ignored inserts, UPSERT updates, or WITHOUT ROWID
    tables. An insert that leaves the same ID in the register also returns None.
    Batches never report an insert ID.
    """

    affected_rows: int | None
    last_insert_id: int | None = None


def _top_level_tokens(sql: str) -> Iterator[str]:
    depth = 0
    for match in _SQL_TOKENS.finditer(sql):
        if match.lastgroup == "trivia":
            continue
        token = match.group()
        if token == ")":
            depth -= 1
        if depth == 0:
            yield token.upper()
        if token == "(":
            depth += 1


def _statement_shape(sql: str) -> tuple[str, bool, bool]:
    """Route the supported statement forms. SQLite validates SQL and bindings."""
    tokens = _top_level_tokens(sql)
    kind = next((token for token in tokens if token != ";"), "")
    has_cte = kind == "WITH"
    if has_cte:
        previous = kind
        for token in tokens:
            if previous == ")" and token in _CTE_STATEMENTS:
                kind = token
                break
            previous = token

    returning = kind in _DML and "RETURNING" in takewhile(lambda token: token != ";", tokens)
    return kind, has_cte, kind in _ROW_STATEMENTS or returning


def _run_transaction_sql(connection: sqlite3.Connection, sql: str) -> None:
    with closing(connection.cursor()) as cursor:
        cursor.execute(sql)


class DatabaseClient:
    """Open a private in-memory database or a local SQLite file.

    Construction validates settings and defers connecting until open() or context
    entry. Paths are anchored at construction. File opens require an existing
    file unless create_if_missing=True. The timeout is in seconds and may be zero.

    open() is idempotent while open. close() is safe to repeat, and a subsequent
    open() acquires a fresh connection. Context entry requires a closed client
    so each context owns its connection for its entire scope.

    Use the client on one thread. The connection property lends the handle to
    callers while the client owns it. Leave connection closure and connection
    settings to the client. Each open uses autocommit=True with foreign keys on.
    The client context controls the connection lifetime. A failed close marks
    the handle as compromised. Discard any borrowed references and retry close()
    on the owning thread before explicitly opening a new connection.
    """

    def __init__(
        self,
        database: str | PathLike[str] = ":memory:",
        *,
        timeout: int | float = 5.0,
        create_if_missing: bool = False,
    ) -> None:
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
            raise TypeError("timeout must be an integer or float")
        if not 0 <= timeout <= _MAX_TIMEOUT_SECONDS:
            raise ValueError(f"timeout must be between 0 and {_MAX_TIMEOUT_SECONDS} seconds")
        if type(create_if_missing) is not bool:
            raise TypeError("create_if_missing must be a Boolean")

        path = fspath(database)
        if not isinstance(path, str):
            raise TypeError("database must be a text path or ':memory:'")
        if not path.strip() or "\x00" in path:
            raise ValueError("database must be a nonempty path without NUL characters")
        if path.lower().startswith("file:"):
            raise ValueError("database must be a filesystem path; pass creation policy separately")

        self._use_uri = path != ":memory:"
        if self._use_uri:
            mode = "rwc" if create_if_missing else "rw"
            self._target = f"{Path(path).absolute().as_uri()}?mode={mode}"
        else:
            if create_if_missing:
                raise ValueError("create_if_missing applies only to file-backed databases")
            self._target = path

        self._timeout = timeout
        self._connection: sqlite3.Connection | None = None
        self._in_managed_scope = False
        self._is_compromised = False

    @property
    def is_open(self) -> bool:
        """Report whether the client has a usable open connection."""
        return self._connection is not None and not self._is_compromised

    @property
    def is_compromised(self) -> bool:
        """Report whether an unusable handle still requires disposal by close()."""
        return self._is_compromised

    @property
    def connection(self) -> sqlite3.Connection:
        """Borrow the open handle. Close the client to release it."""
        self._require_uncompromised_connection()
        if self._connection is None:
            raise RuntimeError("Database client is closed; call open() or use a with block")
        return self._connection

    @property
    def in_transaction(self) -> bool:
        """Report SQLite's live transaction state, including caller-owned scopes."""
        self._require_uncompromised_connection()
        return self._connection is not None and self._connection.in_transaction

    def _require_uncompromised_connection(self) -> None:
        if self._is_compromised:
            raise RuntimeError("Database connection is compromised; retry close() before reopening")

    def open(self) -> None:
        self._require_uncompromised_connection()
        if self._connection is not None:
            return

        connection = sqlite3.connect(
            self._target, timeout=self._timeout, uri=self._use_uri, autocommit=True
        )
        try:
            with closing(connection.cursor()) as cursor:
                cursor.execute("PRAGMA foreign_keys = ON")
                if cursor.execute("PRAGMA foreign_keys").fetchone() != (1,):
                    raise RuntimeError("Could not enable SQLite foreign-key enforcement")
        except BaseException as failure:
            self._close_after_failure(connection, failure)
            raise
        self._connection = connection

    def close(self) -> None:
        """Close the handle, discarding uncommitted work in a caller-owned transaction.

        A managed scope must exit before the client can be closed. After a
        failed close, call this method explicitly to retry disposal.
        """
        if self._in_managed_scope:
            raise RuntimeError("Cannot close the database client inside a managed transaction")
        if self._connection is not None:
            self._dispose_connection(self._connection)

    def _dispose_connection(self, connection: sqlite3.Connection) -> None:
        try:
            connection.close()
        except BaseException:
            self._connection = connection
            self._is_compromised = True
            raise
        self._connection = None
        self._is_compromised = False

    def _close_after_failure(self, connection: sqlite3.Connection, failure: BaseException) -> None:
        try:
            self._dispose_connection(connection)
        except BaseException as close_error:
            diagnostic = diagnose_database_error(DatabaseOperation.CLOSE, close_error)
            failure.add_note(f"Closing the database connection also failed. {diagnostic}")

    @contextmanager
    def transaction(self) -> Iterator[Self]:
        """Yield this client in a deferred transaction owned by the scope.

        A normal exit commits. An escaping exception or failed commit rolls back
        an active transaction. If rollback fails, cleanup attempts to close the
        connection and adds safe diagnostics to the original exception.

        Let database exceptions escape when the entire unit must be atomic.
        A caught statement error can leave earlier changes pending for commit.
        Reserve transaction control on the borrowed connection for use outside
        this scope. If SQLite ends the transaction early, managed execution and
        a normal scope exit raise rather than continuing in autocommit mode.
        """
        connection = self.connection
        if self._in_managed_scope:
            raise RuntimeError("Nested managed transactions are not supported")
        if connection.in_transaction:
            raise RuntimeError("Cannot start a managed transaction while a caller-owned transaction is active")
        if connection.autocommit is not True:
            raise RuntimeError("Managed transactions require autocommit=True")

        self._in_managed_scope = True
        try:
            _run_transaction_sql(connection, "BEGIN")
            if not connection.in_transaction:
                raise RuntimeError("SQLite did not begin the managed transaction")
            yield self
            self._execution_connection()
            _run_transaction_sql(connection, "COMMIT")
            if connection.in_transaction:
                raise RuntimeError("SQLite did not commit the managed transaction")
        except BaseException as failure:
            self._rollback_managed_transaction(connection, failure)
            raise
        finally:
            self._in_managed_scope = False

    def _rollback_managed_transaction(
        self, connection: sqlite3.Connection, failure: BaseException
    ) -> None:
        try:
            if connection.in_transaction:
                _run_transaction_sql(connection, "ROLLBACK")
                if connection.in_transaction:
                    raise RuntimeError("SQLite left the managed transaction active after ROLLBACK")
        except BaseException as cleanup_error:
            diagnostic = diagnose_database_error(DatabaseOperation.ROLLBACK, cleanup_error)
            failure.add_note(f"Managed transaction rollback failed. {diagnostic}")
            self._close_after_failure(connection, failure)

    def _execution_connection(self) -> sqlite3.Connection:
        connection = self.connection
        if self._in_managed_scope and not connection.in_transaction:
            raise RuntimeError("Managed transaction ended unexpectedly")
        return connection

    def query(self, sql: str, parameters: Parameters = ()) -> QueryResult:
        """Run SELECT, VALUES, or DML with RETURNING, including WITH forms.

        Supply trusted SQL and bind values through a positional sequence or a
        named dictionary. RETURNING statements perform their normal writes.
        Duplicate column labels stay in the result alongside positional rows.
        """
        connection = self._execution_connection()
        _, _, returns_rows = _statement_shape(sql)
        if not returns_rows:
            raise sqlite3.ProgrammingError("query() requires SELECT, VALUES, or DML with RETURNING")

        with closing(connection.cursor()) as cursor:
            cursor.row_factory = None
            cursor.execute(sql, parameters)
            columns = tuple(column[0] for column in cursor.description)
            return QueryResult(columns, tuple(cursor.fetchall()))

    def execute(self, sql: str, parameters: Parameters = ()) -> ExecutionResult:
        """Run one non-returning INSERT, REPLACE, UPDATE, DELETE, CREATE, ALTER, or DROP.

        Use query() for RETURNING. Connection PRAGMAs and transaction statements
        are outside this execution interface.
        """
        connection = self._execution_connection()
        kind, _, returns_rows = _statement_shape(sql)
        if returns_rows or kind not in _DML | _SCHEMA_STATEMENTS:
            raise sqlite3.ProgrammingError("execute() requires non-row-returning DML or schema SQL")

        with closing(connection.cursor()) as cursor:
            previous_id = None
            if kind in {"INSERT", "REPLACE"}:
                cursor.row_factory = None
                (previous_id,) = cursor.execute("SELECT last_insert_rowid()").fetchone()
            cursor.execute(sql, parameters)
            affected_rows = cursor.rowcount if cursor.rowcount >= 0 else None
            insert_id = None
            if kind in {"INSERT", "REPLACE"} and affected_rows != 0 and cursor.lastrowid != previous_id:
                insert_id = cursor.lastrowid
            return ExecutionResult(affected_rows, insert_id)

    def execute_many(self, sql: str, parameter_sets: Iterable[Parameters]) -> ExecutionResult:
        """Run ordinary non-returning DML for each parameter set using executemany().

        Empty batches affect zero rows. WITH-prefixed statements are outside the
        batch interface. Under autocommit, successful rows before a failing
        parameter set may already be committed. No batch insert ID is reported.
        """
        connection = self._execution_connection()
        kind, has_cte, returns_rows = _statement_shape(sql)
        if returns_rows or has_cte or kind not in _DML:
            raise sqlite3.ProgrammingError("execute_many() requires non-returning DML without WITH")

        with closing(connection.cursor()) as cursor:
            cursor.executemany(sql, parameter_sets)
            affected_rows = cursor.rowcount if cursor.rowcount >= 0 else None
            return ExecutionResult(affected_rows)

    def __enter__(self) -> Self:
        if self.is_open:
            raise RuntimeError("Database client context entry requires a closed client")
        self.open()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if exc_value is None:
            self.close()
        else:
            try:
                self.close()
            except BaseException as close_error:
                diagnostic = diagnose_database_error(DatabaseOperation.CLOSE, close_error)
                exc_value.add_note(f"Closing the database connection also failed. {diagnostic}")
