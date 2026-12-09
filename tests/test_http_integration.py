from threading import Thread

import pytest
import requests

from werkzeug.serving import make_server

from exercises.api_testing.service import app

from exercises.api_testing.response_assertions import (
    assert_status_code,
    assert_content_type,
    assert_empty_body,
)

from exercises.api_testing.response_processing import (
    parse_json_response,
    UnexpectedContentTypeError,
    InvalidJsonError,
)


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