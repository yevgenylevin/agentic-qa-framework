from collections.abc import Iterator
from contextlib import ExitStack
from pathlib import Path
from threading import Thread

import pytest
import requests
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


@pytest.fixture
def local_api_server() -> Iterator[str]:
    app = create_app()
    server = make_server(
        "127.0.0.1",
        0,
        app,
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
def api_client_factory(local_api_server):
    with ExitStack() as cleanup:
        def create_client(
            authentication_strategy: AuthenticationStrategy | None = None,
        ) -> HttpClient:
            session = requests.Session()
            session.trust_env = False
            try:
                client = HttpClient(
                    local_api_server,
                    timeout=(1, 3),
                    session_factory=lambda: session,
                    authentication_strategy=authentication_strategy,
                    allow_insecure_loopback=True,
                )
            except BaseException:
                session.close()
                raise
            cleanup.callback(client.close)
            return client

        yield create_client


@pytest.fixture
def crud_client(api_client_factory) -> Iterator[HttpClient]:
    yield api_client_factory()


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
