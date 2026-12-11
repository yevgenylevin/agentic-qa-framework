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


def test_delete_delegates_options_and_returns_original_response(
    client,
    monkeypatch,
):
    endpoint = "/items/7"
    headers = {"X-Request-ID": "delete-001"}
    timeout = (1, 2.5)
    expected_response = requests.Response()
    request = Mock(return_value=expected_response)
    monkeypatch.setattr(client, "request", request)

    response = getattr(client, "delete")(
        endpoint,
        headers=headers,
        timeout=timeout,
    )

    assert response is expected_response
    request.assert_called_once_with(
        "DELETE",
        endpoint,
        headers=headers,
        timeout=timeout,
    )


def test_delete_forwards_existing_optional_defaults(
    client,
    monkeypatch,
):
    request = Mock(return_value=requests.Response())
    monkeypatch.setattr(client, "request", request)

    getattr(client, "delete")("/items/7")

    request.assert_called_once_with(
        "DELETE",
        "/items/7",
        headers=None,
        timeout=None,
    )


def test_delete_dispatches_headers_without_json_or_mutation(
    client,
    session,
):
    headers = {"X-Request-ID": "unchanged"}
    original_headers = headers.copy()
    timeout = (1, 3)
    expected_response = requests.Response()
    session.request.return_value = expected_response

    response = getattr(client, "delete")(
        "/items/7",
        headers=headers,
        timeout=timeout,
    )

    assert response is expected_response
    session.request.assert_called_once_with(
        "DELETE",
        "https://example.test/api/items/7",
        timeout=timeout,
        headers=headers,
    )
    assert "json" not in session.request.call_args.kwargs
    assert session.request.call_args.kwargs["headers"] is headers
    assert headers == original_headers


def test_closed_client_rejects_delete_without_transport(
    client,
    session,
):
    client.close()

    with pytest.raises(RuntimeError, match="HTTP client is closed"):
        getattr(client, "delete")(
            "/items/7",
            headers={"X-Request-ID": "closed"},
        )

    session.request.assert_not_called()
