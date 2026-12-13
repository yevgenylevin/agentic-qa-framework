"""Demonstrate SQLite constraints and per-connection foreign-key enforcement."""

import sqlite3
from contextlib import closing

_INSERT_CATEGORY = "INSERT INTO categories (id, name, code) VALUES (?, ?, ?)"
_INSERT_WITH_DEFAULTS = "INSERT INTO inventory (id, category_id, name) VALUES (?, ?, ?)"
_INSERT_ITEM = """
    INSERT INTO inventory (id, category_id, name, quantity, status) VALUES (?, ?, ?, ?, ?)
"""
_DELETE_CATEGORY = "DELETE FROM categories WHERE id = ?"
_CHECK_ONLY_SCHEMA = "CREATE TABLE quantity_probe (quantity INTEGER CHECK (quantity >= 0)) STRICT"


def _enable_foreign_keys(connection: sqlite3.Connection) -> None:
    connection.execute("PRAGMA foreign_keys = ON")
    if connection.execute("PRAGMA foreign_keys").fetchone() != (1,):
        raise RuntimeError("Could not enable foreign keys outside a transaction")
    connection.autocommit = False


def _create_schema(connection: sqlite3.Connection, *, cascade: bool = False) -> None:
    connection.execute(
        """
        CREATE TABLE categories (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            code TEXT UNIQUE
        ) STRICT
        """
    )
    # SQLite expects a keyword here. Both choices are fixed SQL tokens.
    delete_action = "CASCADE" if cascade else "RESTRICT"
    connection.execute(
        f"""
        CREATE TABLE inventory (
            id INTEGER PRIMARY KEY,
            category_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
            status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'discontinued')),
            FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE {delete_action}
        ) STRICT
        """
    )


def _seed_inventory(connection: sqlite3.Connection) -> None:
    connection.executemany(_INSERT_CATEGORY, [(1, "Stationery", None), (2, "Tools", None)])
    connection.execute(_INSERT_WITH_DEFAULTS, (10, 1, "Pen"))
    connection.executemany(
        _INSERT_ITEM, [(11, 1, "Paper", 4, "discontinued"), (20, 2, "Hammer", 6, "active")]
    )


def _show_metadata(connection: sqlite3.Connection) -> None:
    columns = connection.execute(
        'SELECT name, "notnull", dflt_value, pk FROM pragma_table_info(?)', ("inventory",)
    ).fetchall()
    print(f"table_info (column, NOT NULL flag, default SQL, primary-key flag) -> {columns}")

    unique_columns = []
    for (index_name,) in connection.execute(
        "SELECT name FROM pragma_index_list(?) WHERE origin = ?", ("categories", "u")
    ):
        (column,) = connection.execute(
            "SELECT name FROM pragma_index_info(?)", (index_name,)
        ).fetchone()
        unique_columns.append(column)
    print(f"Category UNIQUE columns from index PRAGMAs -> {sorted(unique_columns)}")

    foreign_keys = connection.execute(
        '''SELECT "from", "table", "to", on_delete FROM pragma_foreign_key_list(?)''',
        ("inventory",),
    ).fetchall()
    print(f"foreign_key_list (child column, parent table, parent column, action) -> {foreign_keys}")


def _show_rejection(
    connection: sqlite3.Connection, label: str, sql: str, parameters: tuple[object, ...]
) -> None:
    try:
        connection.execute(sql, parameters)
    except sqlite3.IntegrityError as error:
        print(f"{label} rejected ({error.sqlite_errorname}).")
    else:
        raise AssertionError(f"Expected SQLite to reject {label}")


def _show_restrict_example(connection: sqlite3.Connection) -> None:
    with connection:
        _create_schema(connection)
        _seed_inventory(connection)
        connection.execute(_CHECK_ONLY_SCHEMA)
        connection.execute("INSERT INTO quantity_probe (quantity) VALUES (?)", (None,))

    _show_metadata(connection)
    defaults = connection.execute(
        "SELECT quantity, status FROM inventory WHERE id = ?", (10,)
    ).fetchone()
    print(f"Omitted quantity and status on a valid child received defaults {defaults}.")
    _show_rejection(connection, "Explicit NULL quantity", _INSERT_ITEM, (30, 1, "Ink", None, "active"))
    _show_rejection(connection, "Negative quantity", _INSERT_ITEM, (30, 1, "Ink", -1, "active"))
    _show_rejection(connection, "Unknown status", _INSERT_ITEM, (30, 1, "Ink", 0, "unknown"))
    quantity = connection.execute("SELECT quantity FROM quantity_probe").fetchone()
    print(f"CHECK (quantity >= 0) alone accepted NULL -> {quantity}.")
    codes = connection.execute("SELECT code FROM categories ORDER BY id").fetchall()
    print(f"Nullable UNIQUE category codes allow multiple NULLs -> {codes}.")

    _show_rejection(connection, "Duplicate category ID", _INSERT_CATEGORY, (1, "Art", "ART"))
    _show_rejection(connection, "Duplicate category name", _INSERT_CATEGORY, (3, "Tools", "TLS"))
    _show_rejection(connection, "Orphan inventory item", _INSERT_WITH_DEFAULTS, (30, 99, "Ink"))
    _show_rejection(connection, "RESTRICT parent deletion", _DELETE_CATEGORY, (1,))
    print(f"RESTRICT foreign_key_check -> {connection.execute('PRAGMA foreign_key_check').fetchall()}")


def _show_cascade_example(connection: sqlite3.Connection) -> None:
    with connection:
        _create_schema(connection, cascade=True)
        _seed_inventory(connection)
    with connection:
        connection.execute(_DELETE_CATEGORY, (1,))

    categories = connection.execute("SELECT id, name, code FROM categories ORDER BY id").fetchall()
    inventory = connection.execute(
        "SELECT id, category_id, name, quantity, status FROM inventory ORDER BY id"
    ).fetchall()
    if categories != [(2, "Tools", None)] or inventory != [(20, 2, "Hammer", 6, "active")]:
        raise AssertionError(f"Unexpected CASCADE survivors: {categories!r}, {inventory!r}")
    print(f"CASCADE removed category 1 and its children. Survivors -> {categories}, {inventory}")
    print(f"CASCADE foreign_key_check -> {connection.execute('PRAGMA foreign_key_check').fetchall()}")


def _show_late_enable_pitfall(connection: sqlite3.Connection) -> None:
    # Explicitly start with enforcement off, independent of SQLite's build defaults.
    connection.execute("PRAGMA foreign_keys = OFF")
    connection.autocommit = False
    connection.execute("PRAGMA foreign_keys = ON")
    if connection.execute("PRAGMA foreign_keys").fetchone() != (0,):
        raise AssertionError("Expected foreign keys to stay off inside the transaction")
    _create_schema(connection)
    connection.execute(_INSERT_WITH_DEFAULTS, (30, 99, "Orphan"))
    violations = connection.execute("PRAGMA foreign_key_check").fetchall()
    print("Enabling foreign keys inside an active transaction left enforcement off (0).")
    print(f"foreign_key_check found the admitted orphan -> {violations}")


def main() -> None:
    with closing(sqlite3.connect(":memory:", autocommit=True)) as restrict_db:
        _enable_foreign_keys(restrict_db)
        print("Foreign keys enabled and verified before switching to transactional mode.")
        _show_restrict_example(restrict_db)
    with closing(sqlite3.connect(":memory:", autocommit=True)) as cascade_db:
        _enable_foreign_keys(cascade_db)
        _show_cascade_example(cascade_db)
    with closing(sqlite3.connect(":memory:", autocommit=True)) as disposable_db:
        _show_late_enable_pitfall(disposable_db)


if __name__ == "__main__":
    main()
