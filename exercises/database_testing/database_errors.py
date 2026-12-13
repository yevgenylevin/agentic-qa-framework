"""Classify database failures without copying native exception messages.

Generate diagnostics from a fixed operation label and exception metadata.
Native exceptions remain available to callers and can contain sensitive data.
"""

import sqlite3
from dataclasses import dataclass
from enum import StrEnum


class DatabaseOperation(StrEnum):
    OPEN = "open"
    CLOSE = "close"
    QUERY = "query"
    EXECUTE = "execute"
    EXECUTE_MANY = "execute_many"
    BEGIN = "begin"
    COMMIT = "commit"
    ROLLBACK = "rollback"


class DatabaseFailureCategory(StrEnum):
    INTEGRITY = "integrity"
    PROGRAMMING = "programming"
    CONNECTION = "connection"
    LOCK_CONTENTION = "lock_contention"
    OPERATIONAL = "operational"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class DatabaseDiagnostic:
    """Allowlisted diagnostic data from diagnose_database_error()."""

    operation: DatabaseOperation
    category: DatabaseFailureCategory
    sqlite_errorcode: int | None = None
    sqlite_primary_code: int | None = None
    sqlite_errorname: str | None = None

    def __str__(self) -> str:
        return (
            f"operation={self.operation.value}, category={self.category.value}, "
            f"sqlite_errorcode={self.sqlite_errorcode}, sqlite_primary_code={self.sqlite_primary_code}, "
            f"sqlite_errorname={self.sqlite_errorname}"
        )


# Copy only constant names known to the sqlite3 module, never arbitrary metadata strings.
_SQLITE_CONSTANTS = {
    name: value for name, value in vars(sqlite3).items()
    if name.startswith("SQLITE_") and type(value) is int
}


def _classify(
    operation: DatabaseOperation, error: BaseException, primary_code: int | None
) -> DatabaseFailureCategory:
    if primary_code in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
        return DatabaseFailureCategory.LOCK_CONTENTION
    if primary_code == sqlite3.SQLITE_CONSTRAINT or isinstance(error, sqlite3.IntegrityError):
        return DatabaseFailureCategory.INTEGRITY
    if primary_code in (sqlite3.SQLITE_MISUSE, sqlite3.SQLITE_RANGE) or isinstance(
        error, (sqlite3.ProgrammingError, sqlite3.InterfaceError)
    ):
        return DatabaseFailureCategory.PROGRAMMING
    if primary_code == sqlite3.SQLITE_CANTOPEN or operation in (DatabaseOperation.OPEN, DatabaseOperation.CLOSE):
        return DatabaseFailureCategory.CONNECTION
    if isinstance(error, sqlite3.Error):
        return DatabaseFailureCategory.OPERATIONAL
    return DatabaseFailureCategory.UNKNOWN


def diagnose_database_error(operation: DatabaseOperation, error: BaseException) -> DatabaseDiagnostic:
    """Return a safe summary of a failed operation without changing the exception.

    Extended codes are reported intact and classified by their low byte. When
    metadata is unavailable, use the exception class and operation. Generic
    SQLITE_ERROR remains operational because it can represent a syntax error
    or other execution failures.
    """
    if not isinstance(operation, DatabaseOperation):
        raise TypeError("operation must be a DatabaseOperation")

    code, primary, name = None, None, None
    if isinstance(error, sqlite3.Error):
        raw_code = getattr(error, "sqlite_errorcode", None)
        if type(raw_code) is int and 0 <= raw_code <= 2**31 - 1:
            code = raw_code
            primary = code & 0xFF

        raw_name = getattr(error, "sqlite_errorname", None)
        if type(raw_name) is str:
            known_code = _SQLITE_CONSTANTS.get(raw_name)
            if known_code is not None and (code is None or known_code == code):
                name = raw_name
                if primary is None:
                    primary = known_code & 0xFF

    return DatabaseDiagnostic(operation, _classify(operation, error, primary), code, primary, name)
