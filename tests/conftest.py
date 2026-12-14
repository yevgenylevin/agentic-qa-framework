import sqlite3
from collections.abc import Iterator
from contextlib import ExitStack, closing, contextmanager
from pathlib import Path
from threading import Thread

import pytest
import requests
from flask import Flask
from werkzeug.serving import make_server

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.openapi_response_validator import OpenApiResponseValidator
from exercises.api_testing.service import create_app
from exercises.api_testing.authentication import AuthenticationStrategy
from exercises.database_testing.database_client import DatabaseClient
from exercises.database_testing.database_client_factory import create_database_client
from exercises.file_handling.yaml_strict_parser import parse_configuration


@pytest.fixture(scope="module")
def openapi_validator() -> OpenApiResponseValidator:
    specification_path = (
        Path(__file__).resolve().parents[1] / "exercises" / "api_testing" / "openapi.yaml"
    )
    specification = parse_configuration(specification_path.read_text(encoding="utf-8"))
    return OpenApiResponseValidator(specification)


@contextmanager
def _serve_api(app: Flask, *, threaded: bool = False) -> Iterator[str]:
    server = make_server(
        "127.0.0.1",
        0,
        app,
        threaded=threaded,
    )
    server_thread: Thread | None = None
    thread_started = False
    try:
        server_thread = Thread(
            target=server.serve_forever,
            daemon=True,
        )
        server_thread.start()
        thread_started = True
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        try:
            if thread_started:
                server.shutdown()
        finally:
            try:
                if thread_started and server_thread is not None:
                    try:
                        server_thread.join(timeout=5)
                    finally:
                        if server_thread.is_alive():
                            raise RuntimeError(
                                "HTTP server thread failed to terminate"
                            )
            finally:
                server.server_close()


@pytest.fixture
def local_api_server() -> Iterator[str]:
    with _serve_api(create_app()) as base_url:
        yield base_url


def _create_http_client(
    base_url: str,
    authentication_strategy: AuthenticationStrategy | None = None,
) -> HttpClient:
    session = requests.Session()
    session.trust_env = False
    try:
        return HttpClient(
            base_url,
            timeout=(1, 3),
            session_factory=lambda: session,
            authentication_strategy=authentication_strategy,
            allow_insecure_loopback=True,
        )
    except BaseException:
        session.close()
        raise


@pytest.fixture
def api_client_factory(local_api_server):
    with ExitStack() as cleanup:
        def create_client(
            authentication_strategy: AuthenticationStrategy | None = None,
        ) -> HttpClient:
            client = _create_http_client(local_api_server, authentication_strategy)
            cleanup.callback(client.close)
            return client

        yield create_client


@pytest.fixture
def crud_client(api_client_factory) -> Iterator[HttpClient]:
    yield api_client_factory()


@pytest.fixture
def live_api_client():
    """Start a supplied app on loopback and close its client before the server."""
    @contextmanager
    def connect(app: Flask) -> Iterator[HttpClient]:
        with _serve_api(app, threaded=True) as base_url:
            with _create_http_client(base_url) as client:
                yield client

    return connect


@pytest.fixture
def inventory_database_path(tmp_path: Path) -> Path:
    return tmp_path / "api_inventory.sqlite3"


@pytest.fixture
def persistent_inventory_app(inventory_database_path: Path) -> Flask:
    return create_app(inventory_database_path=inventory_database_path)


@pytest.fixture
def persistent_inventory_client(persistent_inventory_app: Flask, live_api_client) -> Iterator[HttpClient]:
    with live_api_client(persistent_inventory_app) as client:
        yield client


@pytest.fixture
def inventory_database_observer(
    persistent_inventory_app: Flask, inventory_database_path: Path
) -> Iterator[sqlite3.Connection]:
    """Read committed rows directly on the test thread, without using app storage."""
    uri = f"{inventory_database_path.as_uri()}?mode=ro"
    with closing(sqlite3.connect(uri, uri=True, autocommit=True)) as connection:
        yield connection


@pytest.fixture
def memory_database_client() -> Iterator[DatabaseClient]:
    """Provide a fresh private database, independent of ambient configuration."""
    with create_database_client({}) as client:
        yield client


@pytest.fixture
def file_database_client(tmp_path: Path) -> Iterator[DatabaseClient]:
    """Create one database under this test's own temporary directory."""
    settings = {"database": {"path": str(tmp_path / "inventory.sqlite3"), "create_if_missing": True}}
    with create_database_client(settings) as client:
        yield client


@pytest.fixture
def live_http_server():
    return _serve_api
