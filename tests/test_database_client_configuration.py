import sqlite3
from pathlib import Path
from shutil import copytree

import pytest

from exercises.database_testing.database_client_factory import create_database_client
from exercises.file_handling.environment_validator import EnvironmentVariableError
from exercises.file_handling.unified_configuration_loader import load_unified_configuration
from exercises.file_handling.yaml_configuration_loader import BASE_CONFIG_PATH, load_configuration
from exercises.file_handling.yaml_strict_parser import ConfigurationError


@pytest.fixture
def config_path(tmp_path: Path) -> Path:
    config_directory = tmp_path / "config"
    copytree(BASE_CONFIG_PATH.parent, config_directory)
    return config_directory / BASE_CONFIG_PATH.name


def test_legacy_configuration_defaults_to_independent_private_databases(
    config_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    configuration = load_unified_configuration(
        "staging", base_path=config_path, env_path=config_path.parent / ".env", process_environment={},
    )
    assert "database" not in configuration
    assert configuration["api"]["base_url"] == "https://staging.example.com"

    connect = sqlite3.connect
    opened: list[str] = []

    def track_connect(database: str, **kwargs) -> sqlite3.Connection:
        opened.append(database)
        return connect(database, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", track_connect)
    first = create_database_client(configuration)
    second = create_database_client(configuration)
    assert opened == []
    assert not first.is_open and not second.is_open

    with first, second:
        assert opened == [":memory:", ":memory:"]
        assert first.connection.execute("PRAGMA busy_timeout").fetchone() == (5000,)
        assert first.connection.execute("PRAGMA foreign_keys").fetchone() == (1,)
        assert first.connection.autocommit is True
        first.execute("CREATE TABLE stock (id INTEGER PRIMARY KEY)")
        assert second.query("SELECT name FROM sqlite_schema WHERE name = ?", ("stock",)).rows == ()


def test_database_settings_follow_unified_precedence_and_preserve_other_settings(
    config_path: Path, tmp_path: Path,
) -> None:
    with config_path.open("a", encoding="utf-8") as base:
        base.write("\ndatabase:\n  path: base.sqlite3\n  timeout: 4\n  create_if_missing: false\n")
    development = config_path.parent / "environments" / "development.yaml"
    with development.open("a", encoding="utf-8") as overlay:
        overlay.write("\ndatabase:\n  path: overlay.sqlite3\n  timeout: 3\n")
    env_path = tmp_path / ".env"
    env_path.write_text(
        "QA_DATABASE_PATH=dotenv.sqlite3\nQA_DATABASE_TIMEOUT=0.25\nQA_DATABASE_CREATE_IF_MISSING=yes\n",
        encoding="utf-8",
    )
    process = {"QA_DATABASE_PATH": "process.sqlite3", "QA_DATABASE_TIMEOUT": "0.5"}
    overrides = {"database": {"path": "runtime.sqlite3", "timeout": 0, "create_if_missing": False}}

    assert load_configuration("staging", base_path=config_path)["database"] == {
        "path": str(config_path.parent / "base.sqlite3"), "timeout": 4, "create_if_missing": False,
    }
    assert load_configuration("development", base_path=config_path)["database"] == {
        "path": str(config_path.parent / "overlay.sqlite3"), "timeout": 3, "create_if_missing": False,
    }
    assert load_unified_configuration(
        "development", base_path=config_path, env_path=env_path, process_environment={},
    )["database"] == {
        "path": str(config_path.parent / "dotenv.sqlite3"), "timeout": 0.25, "create_if_missing": True,
    }
    assert load_unified_configuration(
        "development", base_path=config_path, env_path=env_path, process_environment=process,
    )["database"] == {
        "path": str(config_path.parent / "process.sqlite3"), "timeout": 0.5, "create_if_missing": True,
    }
    configuration = load_unified_configuration(
        "development", base_path=config_path, env_path=env_path,
        process_environment=process, runtime_overrides=overrides,
    )
    assert configuration["database"] == {
        "path": str(config_path.parent / "runtime.sqlite3"), "timeout": 0, "create_if_missing": False,
    }
    assert configuration["browser"]["timeout"] == 60000
    assert overrides["database"]["path"] == "runtime.sqlite3"
    assert list(tmp_path.rglob("*.sqlite3")) == []


def test_relative_path_stays_anchored_and_file_creation_requires_opt_in(
    config_path: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    expected = config_path.parent / "inventory.sqlite3"
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    configuration = load_unified_configuration(
        "staging", base_path=config_path, env_path=tmp_path / ".env", process_environment={},
        runtime_overrides={"database": {"path": "inventory.sqlite3", "timeout": 0}},
    )
    monkeypatch.chdir(elsewhere)
    client = create_database_client(configuration)
    with pytest.raises(sqlite3.OperationalError, match="unable to open database file"):
        client.open()
    assert not expected.exists()
    assert not client.is_open

    creator = create_database_client(
        {"database": {"path": "inventory.sqlite3", "create_if_missing": True}},
        base_directory=config_path.parent,
    )
    assert not expected.exists()
    with creator:
        creator.execute("CREATE TABLE stock (quantity INTEGER)")
        creator.execute("INSERT INTO stock VALUES (?)", (7,))
    assert expected.is_file()
    assert list(elsewhere.iterdir()) == []
    with client:
        assert client.query("SELECT quantity FROM stock").rows == ((7,),)
        assert client.connection.execute("PRAGMA busy_timeout").fetchone() == (0,)


@pytest.mark.parametrize(
    ("settings", "message"),
    [
        pytest.param(None, "database must be a mapping", id="explicit-null-section"),
        pytest.param({"path": False}, r"database\.path", id="nontext-path"),
        pytest.param({"path": "file:stock.sqlite3?mode=rwc"}, "filesystem path", id="sqlite-uri"),
        pytest.param({"timeout": True}, r"database\.timeout", id="boolean-timeout"),
        pytest.param({"timeout": float("inf")}, r"database\.timeout", id="infinite-timeout"),
        pytest.param({"create_if_missing": 1}, r"database\.create_if_missing", id="nonboolean-creation-policy"),
        pytest.param({"create_if_missing": True}, "only to file-backed", id="memory-creation-policy"),
        pytest.param({"driver": "other"}, "unexpected fields", id="unknown-key"),
    ],
)
def test_invalid_database_settings_fail_in_loader_and_factory(
    config_path: Path, settings: object, message: str,
) -> None:
    invalid = {"database": settings}
    with pytest.raises(ConfigurationError, match=message):
        load_unified_configuration(
            "staging", base_path=config_path, env_path=config_path.parent / ".env",
            process_environment={}, runtime_overrides=invalid,
        )
    with pytest.raises(ConfigurationError, match=message):
        create_database_client(invalid, base_directory=config_path.parent)


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("QA_DATABASE_PATH", " "),
        ("QA_DATABASE_TIMEOUT", "-1"),
        ("QA_DATABASE_TIMEOUT", "fast"),
        ("QA_DATABASE_CREATE_IF_MISSING", "sometimes"),
    ],
)
def test_invalid_environment_values_cannot_be_hidden_by_a_later_override(
    config_path: Path, name: str, value: str,
) -> None:
    with pytest.raises(EnvironmentVariableError, match=name):
        load_unified_configuration(
            "staging", base_path=config_path, env_path=config_path.parent / ".env",
            process_environment={name: value},
            runtime_overrides={"database": {"path": ":memory:", "timeout": 0, "create_if_missing": False}},
        )


@pytest.mark.parametrize("fixture_name", ["memory_database_client", "file_database_client"])
def test_database_fixtures_isolate_and_close_their_connections(
    request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fixture_name: str,
) -> None:
    ignored_path = tmp_path / "ambient.sqlite3"
    monkeypatch.setenv("QA_DATABASE_PATH", str(ignored_path))
    monkeypatch.setenv("QA_DATABASE_CREATE_IF_MISSING", "true")
    file_backed = fixture_name == "file_database_client"
    expected_path = tmp_path / "inventory.sqlite3"
    client = None
    handle = None

    def verify_teardown() -> None:
        if client is None or handle is None:
            return
        assert not client.is_open
        with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
            handle.execute("SELECT 1")
        assert not ignored_path.exists()
        if file_backed:
            with create_database_client({"database": {"path": str(expected_path)}}) as observer:
                assert observer.query("SELECT quantity FROM stock").rows == ((2,),)

    # Register the check before fixture setup so pytest closes the fixture first.
    request.addfinalizer(verify_teardown)
    client = request.getfixturevalue(fixture_name)
    handle = client.connection
    main_path = handle.execute("PRAGMA database_list").fetchone()[2]
    if file_backed:
        assert Path(main_path) == expected_path
    else:
        assert main_path == ""
    assert client.query("SELECT name FROM sqlite_schema WHERE name = ?", ("stock",)).rows == ()
    client.execute("CREATE TABLE stock (quantity INTEGER)")
    client.execute("INSERT INTO stock VALUES (?)", (2,))

    with pytest.raises(ValueError, match="fixture consumer failed"):
        with client.transaction():
            client.execute("INSERT INTO stock VALUES (?)", (8,))
            raise ValueError("fixture consumer failed")
    assert client.query("SELECT quantity FROM stock").rows == ((2,),)

    handle.execute("BEGIN")
    client.execute("INSERT INTO stock VALUES (?)", (9,))
    assert client.in_transaction
