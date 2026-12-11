from unittest.mock import Mock

import pytest
import requests

from exercises.api_testing.http_client import HttpClient


@pytest.fixture
def session():
    mock_session = Mock()
    mock_session.headers = {}
    return mock_session


@pytest.fixture
def client(session):
    http_client = HttpClient(
        "https://example.test/api",
        session_factory=lambda: session,
    )
    yield http_client
    http_client.close()


@pytest.mark.parametrize(
    "method",
    ["GET", "POST", "PUT", "PATCH", "DELETE"],
)
def test_request_dispatches_supported_methods(
    client,
    session,
    method,
):
    expected_response = requests.Response()
    session.request.return_value = expected_response

    response = client.request(method, "/items")

    assert response is expected_response
    session.request.assert_called_once_with(
        method,
        "https://example.test/api/items",
        timeout=5.0,
    )


@pytest.mark.parametrize(
    "method, expected_method",
    [
        pytest.param("get", "GET", id="lowercase"),
        pytest.param("pOsT", "POST", id="mixed-case"),
    ],
)
def test_request_normalizes_method_case(
    client,
    session,
    method,
    expected_method,
):
    client.request(method, "/items")

    session.request.assert_called_once_with(
        expected_method,
        "https://example.test/api/items",
        timeout=5.0,
    )


@pytest.mark.parametrize(
    "method",
    [
        pytest.param(None, id="none"),
        pytest.param(1, id="integer"),
        pytest.param(True, id="boolean"),
        pytest.param([], id="list"),
        pytest.param(object(), id="other-object"),
    ],
)
def test_request_rejects_non_string_methods_before_transport(
    client,
    session,
    method,
):
    with pytest.raises(TypeError):
        client.request(method, "/items")

    session.request.assert_not_called()


@pytest.mark.parametrize(
    "method",
    [
        pytest.param("", id="empty"),
        pytest.param(" ", id="space-only"),
        pytest.param("\t\n", id="whitespace-only"),
        pytest.param(" GET", id="leading-whitespace"),
        pytest.param("GET ", id="trailing-whitespace"),
        pytest.param(" GET ", id="surrounding-whitespace"),
    ],
)
def test_request_rejects_empty_or_whitespace_methods_before_transport(
    client,
    session,
    method,
):
    with pytest.raises(ValueError):
        client.request(method, "/items")

    session.request.assert_not_called()


@pytest.mark.parametrize(
    "method",
    [
        pytest.param("TRACE", id="trace"),
        pytest.param("OPTIONS", id="options"),
        pytest.param("CONNECT", id="connect"),
    ],
)
def test_request_rejects_unsupported_methods_before_transport(
    client,
    session,
    method,
):
    with pytest.raises(ValueError):
        client.request(method, "/items")

    session.request.assert_not_called()


@pytest.mark.parametrize(
    "method",
    [
        pytest.param("pöst", id="non-ascii-character"),
        pytest.param("poſt", id="unicode-normalizes-to-supported-method"),
        pytest.param("ＰＯＳＴ", id="full-width-letters"),
    ],
)
def test_request_rejects_non_ascii_methods_before_transport(
    client,
    session,
    method,
):
    with pytest.raises(ValueError):
        client.request(method, "/items")

    session.request.assert_not_called()


def test_request_forwards_default_timeout(client, session):
    client.request("GET", "/items")

    session.request.assert_called_once_with(
        "GET",
        "https://example.test/api/items",
        timeout=5.0,
    )


def test_request_forwards_per_request_timeout_override(
    client,
    session,
):
    timeout = (1, 2.5)

    client.request("GET", "/items", timeout=timeout)

    session.request.assert_called_once_with(
        "GET",
        "https://example.test/api/items",
        timeout=timeout,
    )


@pytest.mark.parametrize(
    "headers, expected_kwargs",
    [
        pytest.param(
            None,
            {"timeout": 5.0},
            id="headers-omitted",
        ),
        pytest.param(
            {},
            {"timeout": 5.0, "headers": {}},
            id="headers-explicitly-empty",
        ),
    ],
)
def test_request_preserves_omitted_and_empty_headers(
    client,
    session,
    headers,
    expected_kwargs,
):
    client.request("GET", "/items", headers=headers)

    session.request.assert_called_once_with(
        "GET",
        "https://example.test/api/items",
        **expected_kwargs,
    )


def test_request_forwards_explicit_headers(client, session):
    headers = {"X-Request-ID": "request-001"}

    client.request("GET", "/items", headers=headers)

    session.request.assert_called_once_with(
        "GET",
        "https://example.test/api/items",
        timeout=5.0,
        headers=headers,
    )


def test_request_returns_original_response_object(client, session):
    expected_response = requests.Response()
    session.request.return_value = expected_response

    response = client.request("GET", "/items")

    assert response is expected_response


def test_request_rejects_closed_client_before_other_request_checks(
    client,
    session,
):
    client.close()

    with pytest.raises(RuntimeError, match="HTTP client is closed"):
        client.request("INVALID", " ")

    session.request.assert_not_called()


def test_get_delegates_to_generic_request_execution_path(
    client,
    monkeypatch,
):
    expected_response = requests.Response()
    request = Mock(return_value=expected_response)
    monkeypatch.setattr(client, "request", request, raising=False)

    response = client.get("/items")

    assert response is expected_response
    request.assert_called_once_with(
        "GET",
        "/items",
        headers=None,
        timeout=None,
    )
