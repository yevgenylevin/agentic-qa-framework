"""Explore declared types, affinity, and stored values in SQLite."""

import sqlite3
from contextlib import closing


def _create_tables(connection: sqlite3.Connection) -> None:
    connection.execute("CREATE TABLE bound_values (value)")
    connection.execute("CREATE TABLE ordinary_values (value INTEGER)")
    connection.execute("CREATE TABLE strict_values (value INTEGER) STRICT")


def _show_python_bindings(connection: sqlite3.Connection) -> None:
    print("Python bindings in a column with no declared type or affinity conversion:")
    for value in (None, 42, 2.5, "42", b"\x00\xff", "", 0, False, True):
        stored, storage_class = connection.execute(
            "INSERT INTO bound_values VALUES (?) RETURNING value, typeof(value)",
            (value,),
        ).fetchone()
        print(f"  {type(value).__name__} {value!r} -> {stored!r} ({storage_class})")

    print("NULL, empty text, and integer zero are distinct values.")
    print("SQLite represents Boolean values with the integer storage class (0 or 1).")


def _show_integer_affinity(connection: sqlite3.Connection) -> None:
    print("PRAGMA table_info reports the declared type for each column:")
    for table in ("ordinary_values", "strict_values"):
        for column, declared_type in connection.execute(
            "SELECT name, type FROM pragma_table_info(?)", (table,)
        ):
            print(f"  {table}.{column} is declared {declared_type}")

    print("An INTEGER declaration gives the column INTEGER affinity, which guides conversion.")
    print("typeof(value) reports the storage class of each stored value:")
    for value in ("42", "hello", 2.5):
        stored, storage_class = connection.execute(
            "INSERT INTO ordinary_values VALUES (?) RETURNING value, typeof(value)",
            (value,),
        ).fetchone()
        print(f"  Ordinary INTEGER accepted {value!r} as {stored!r} ({storage_class})")

    print("STRICT INTEGER allows lossless conversions and rejects incompatible values:")
    for value in ("42", "hello", 2.5):
        try:
            stored, storage_class = connection.execute(
                "INSERT INTO strict_values VALUES (?) RETURNING value, typeof(value)",
                (value,),
            ).fetchone()
        except sqlite3.IntegrityError:
            print(f"  STRICT INTEGER rejected {value!r} with IntegrityError")
        else:
            print(f"  STRICT INTEGER accepted {value!r} as {stored!r} ({storage_class})")


def main() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        with connection:
            _create_tables(connection)
            _show_python_bindings(connection)
            _show_integer_affinity(connection)


if __name__ == "__main__":
    main()
