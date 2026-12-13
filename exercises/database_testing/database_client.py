"""Own and configure one SQLite connection at a time."""

import sqlite3
from contextlib import closing
from os import PathLike, fspath
from pathlib import Path
from types import TracebackType
from typing import Self

# sqlite3_busy_timeout represents the wait in signed integer milliseconds.
_MAX_TIMEOUT_SECONDS = (2**31 - 1) / 1000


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
    The client context controls the connection lifetime.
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

    @property
    def is_open(self) -> bool:
        return self._connection is not None

    @property
    def connection(self) -> sqlite3.Connection:
        """Borrow the open handle. Close the client to release it."""
        if self._connection is None:
            raise RuntimeError("Database client is closed; call open() or use a with block")
        return self._connection

    def open(self) -> None:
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
        except BaseException:
            connection.close()
            raise
        self._connection = connection

    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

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
        self.close()
