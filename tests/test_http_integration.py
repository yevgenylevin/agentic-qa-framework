from http.server import ThreadingHTTPServer
from threading import Thread

import pytest
import requests

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import HttpReadTimeoutError
from exercises.api_testing.response_assertions import (
    assert_content_type,
    assert_status_code,
)
from exercises.api_testing.response_processing import (
    InvalidJsonError,
    UnexpectedContentTypeError,
    parse_json_response,
)
from exercises.api_testing.timeout_experiment import (
    DelayedResponseHandler,
)
from exercises.file_handling.unified_configuration_loader import (
    load_unified_configuration,
)

from werkzeug.serving import make_server

from exercises.api_testing.service import app
from exercises.api_testing.response_assertions import assert_empty_body


@pytest.fixture(scope="module")
def api_base_url():

    server = make_server(
        "127.0.0.1",
        0,
        app,
    )

    thread = Thread(
        target=server.serve_forever,
        daemon=True,
    )

    thread.start()

    try:
        yield f"http://127.0.0.1:{server.server_port}"

    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()

        if thread.is_alive():
            raise RuntimeError(
                "HTTP server thread failed to terminate"
            )


@pytest.mark.parametrize(
    "endpoint, status, media_type, expected_payload",
    [
        (
            "/health",
            200,
            "application/json",
            {
                "status": "healthy",
                "service": "qa-training-api",
            },
        ),
        (
            "/users/1",
            200,
            "application/json",
            {
                "id": 1,
                "username": "qa_user",
                "active": True,
                "roles": ["tester", "viewer"],
            },
        ),
        (
            "/problem",
            400,
            "application/problem+json",
            {
                "title": "Bad Request",
                "status": 400,
            },
        ),
    ],
)
def test_json_http_responses(
    api_base_url,
    endpoint,
    status,
    media_type,
    expected_payload,
):

    response = requests.get(
        f"{api_base_url}{endpoint}",
        timeout=5,
    )

    assert_status_code(response, status)
    assert_content_type(response, media_type)

    payload = parse_json_response(response)

    assert payload == expected_payload


@pytest.mark.parametrize(
    "endpoint, status, media_type",
    [
        ("/plain-text", 200, "text/plain"),
        ("/mislabelled-json", 200, "text/plain"),
        ("/nonexistent", 404, "text/html"),
    ],
)
def test_non_json_http_responses(
    api_base_url,
    endpoint,
    status,
    media_type,
):

    response = requests.get(
        f"{api_base_url}{endpoint}",
        timeout=5,
    )

    assert_status_code(response, status)
    assert_content_type(response, media_type)

    with pytest.raises(UnexpectedContentTypeError):
        parse_json_response(response)


def test_malformed_json_http_response(api_base_url):

    response = requests.get(
        f"{api_base_url}/invalid-json",
        timeout=5,
    )

    assert_status_code(response, 200)
    assert_content_type(response, "application/json")

    with pytest.raises(InvalidJsonError):
        parse_json_response(response)


def test_no_content_http_response(api_base_url):

    response = requests.get(
        f"{api_base_url}/empty",
        timeout=5,
    )

    assert_status_code(response, 204)
    assert_empty_body(response)


def test_http_client_uses_unified_configuration_and_real_factory(
    api_base_url,
    tmp_path,
):

    sessions = []

    def create_session() -> requests.Session:
        session = requests.Session()
        sessions.append(session)
        return session

    configuration = load_unified_configuration(
        "staging",
        env_path=tmp_path / ".env",
        process_environment={},
        runtime_overrides={
            "api": {
                "base_url": api_base_url,
                "timeout": 5,
                "verify_ssl": True,
            },
        },
    )

    assert configuration["api"]["base_url"] == api_base_url

    with HttpClient.from_configuration(
        configuration,
        session_factory=create_session,
    ) as client:
        with client.get("/health") as response:
            assert_status_code(response, 200)
            assert_content_type(response, "application/json")
            assert parse_json_response(response) == {
                "status": "healthy",
                "service": "qa-training-api",
            }

    assert len(sessions) == 1
    assert sessions[0].verify is True


def test_http_client_returns_http_error_response_without_translation(
    api_base_url,
):

    with HttpClient(api_base_url) as client:
        with client.get("/problem") as response:
            assert_status_code(response, 400)
            assert_content_type(
                response,
                "application/problem+json",
            )
            assert parse_json_response(response) == {
                "title": "Bad Request",
                "status": 400,
            }


@pytest.mark.parametrize(
    "endpoint, media_type, processing_error",
    [
        pytest.param(
            "/invalid-json",
            "application/json",
            InvalidJsonError,
            id="malformed-json",
        ),
        pytest.param(
            "/plain-text",
            "text/plain",
            UnexpectedContentTypeError,
            id="plain-text",
        ),
        pytest.param(
            "/mislabelled-json",
            "text/plain",
            UnexpectedContentTypeError,
            id="mislabelled-json",
        ),
    ],
)
def test_http_client_delegates_response_format_errors(
    api_base_url,
    endpoint,
    media_type,
    processing_error,
):

    with HttpClient(api_base_url) as client:
        with client.get(endpoint) as response:
            assert_status_code(response, 200)
            assert_content_type(response, media_type)

            with pytest.raises(processing_error):
                parse_json_response(response)


def test_http_client_transmits_headers_and_isolates_clients(
    api_base_url,
):

    first_defaults = {
        "Accept": "application/json",
        "User-Agent": "QA-Integration-First/1.0",
        "X-Environment": "first-client",
    }

    with HttpClient(
        api_base_url,
        default_headers=first_defaults,
    ) as first_client:
        with first_client.get("/headers") as response:
            assert_status_code(response, 200)
            first_headers = parse_json_response(response)

        assert first_headers["Accept"] == "application/json"
        assert first_headers["User-Agent"] == (
            "QA-Integration-First/1.0"
        )
        assert first_headers["X-Environment"] == "first-client"

        with first_client.get(
            "/headers",
            headers={
                "accept": "application/xml",
                "X-Request-ID": "client-one-request",
            },
        ) as response:
            assert_status_code(response, 200)
            overridden_headers = parse_json_response(response)

        assert overridden_headers["Accept"] == "application/xml"
        assert overridden_headers["X-Request-ID"] == (
            "client-one-request"
        )

        with first_client.get("/headers") as response:
            assert_status_code(response, 200)
            subsequent_headers = parse_json_response(response)

        assert subsequent_headers["Accept"] == "application/json"
        assert "X-Request-ID" not in subsequent_headers

        second_defaults = {
            "Accept": "application/json",
            "User-Agent": "QA-Integration-Second/1.0",
            "X-Environment": "second-client",
        }

        with HttpClient(
            api_base_url,
            default_headers=second_defaults,
        ) as second_client:
            with second_client.get("/headers") as response:
                assert_status_code(response, 200)
                second_headers = parse_json_response(response)

        assert second_headers["User-Agent"] == (
            "QA-Integration-Second/1.0"
        )
        assert second_headers["X-Environment"] == "second-client"
        assert "X-Request-ID" not in second_headers


@pytest.fixture
def delayed_api_base_url():

    server = ThreadingHTTPServer(
        ("127.0.0.1", 0),
        DelayedResponseHandler,
    )
    server.daemon_threads = False
    server.block_on_close = True

    server_thread = Thread(
        target=server.serve_forever,
        daemon=True,
    )
    server_thread.start()

    try:
        yield f"http://127.0.0.1:{server.server_port}"

    finally:
        try:
            server.shutdown()
        finally:
            server_thread.join(timeout=5)
            server.server_close()

            if server_thread.is_alive():
                raise RuntimeError(
                    "Delayed HTTP server thread failed to terminate"
                )


def test_http_client_translates_local_read_timeout_and_recovers(
    delayed_api_base_url,
):

    with HttpClient(
        delayed_api_base_url,
        timeout=(1, 0.2),
    ) as client:
        with pytest.raises(HttpReadTimeoutError) as exc_info:
            client.get("/slow")

        assert isinstance(
            exc_info.value.__cause__,
            requests.exceptions.ReadTimeout,
        )

        with client.get(
            "/health",
            timeout=(1, 3),
        ) as response:
            assert_status_code(response, 200)
