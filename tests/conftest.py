from collections.abc import Iterator
from threading import Thread

import pytest
import requests
from werkzeug.serving import make_server

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.service import create_app


@pytest.fixture
def crud_client() -> Iterator[HttpClient]:
    app = create_app()
    server = make_server(
        "127.0.0.1",
        0,
        app,
    )
    server_thread: Thread | None = None
    thread_started = False
    session: requests.Session | None = None
    client: HttpClient | None = None
    try:
        session = requests.Session()
        session.trust_env = False
        client = HttpClient(
            f"http://127.0.0.1:{server.server_port}",
            timeout=(1, 3),
            session_factory=lambda: session,
        )
        server_thread = Thread(
            target=server.serve_forever,
            daemon=True,
        )
        server_thread.start()
        thread_started = True
        yield client
    finally:
        try:
            if client is not None:
                client.close()
            elif session is not None:
                session.close()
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
