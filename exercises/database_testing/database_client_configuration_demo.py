"""Build a DatabaseClient from unified settings and validate synthetic stock."""

from pathlib import Path
from tempfile import TemporaryDirectory

from exercises.database_testing.database_client_factory import create_database_client
from exercises.file_handling.unified_configuration_loader import load_unified_configuration


def main() -> None:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        local_env = root / ".env"
        local_env.write_text("QA_DATABASE_TIMEOUT=0.25\n", encoding="utf-8")
        configuration = load_unified_configuration(
            "development",
            env_path=local_env,
            process_environment={},
            runtime_overrides={"database": {
                "path": str(root / "inventory.sqlite3"), "create_if_missing": True,
            }},
        )

        client = create_database_client(configuration)
        print(f"Configured client starts closed (is_open={client.is_open}).")
        with client:
            client.execute("CREATE TABLE stock (name TEXT PRIMARY KEY, quantity INTEGER NOT NULL)")
            with client.transaction():
                client.execute_many("INSERT INTO stock VALUES (?, ?)", [("Brush", 3), ("Notebook", 5)])
            result = client.query("SELECT name, quantity FROM stock WHERE quantity >= ? ORDER BY name", (3,))
            expected = (("Brush", 3), ("Notebook", 5))
            if result.rows != expected:
                raise AssertionError("Configured database returned unexpected inventory")
            (timeout_ms,) = client.connection.execute("PRAGMA busy_timeout").fetchone()
            print(f"Busy timeout (ms) -> {timeout_ms}")
            print(f"Validated inventory ({result.row_count} rows) -> {result.rows}")
        print(f"Context teardown closed the client (is_open={client.is_open}).")


if __name__ == "__main__":
    main()
