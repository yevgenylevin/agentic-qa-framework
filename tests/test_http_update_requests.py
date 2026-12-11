from copy import deepcopy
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
    "method_name, http_method",
    [
        pytest.param("put", "PUT", id="put"),
        pytest.param("patch", "PATCH", id="patch"),
    ],
)
def test_update_method_delegates_options_and_returns_original_response(
    client,
    monkeypatch,
    method_name,
    http_method,
):
    endpoint = "/items/7"
    payload = {"item": {"name": "updated", "active": False}}
    headers = {"X-Request-ID": "update-001"}
    timeout = (1, 2.5)
    expected_response = requests.Response()
    request = Mock(return_value=expected_response)
    monkeypatch.setattr(client, "request", request)

    response = getattr(client, method_name)(
        endpoint,
        json=payload,
        headers=headers,
        timeout=timeout,
    )

    assert response is expected_response
    request.assert_called_once_with(
        http_method,
        endpoint,
        json=payload,
        headers=headers,
        timeout=timeout,
    )


@pytest.mark.parametrize(
    "method_name, http_method",
    [
        pytest.param("put", "PUT", id="put"),
        pytest.param("patch", "PATCH", id="patch"),
    ],
)
def test_update_method_forwards_existing_optional_defaults(
    client,
    monkeypatch,
    method_name,
    http_method,
):
    request = Mock(return_value=requests.Response())
    monkeypatch.setattr(client, "request", request)

    getattr(client, method_name)("/items/7")

    request.assert_called_once_with(
        http_method,
        "/items/7",
        json=None,
        headers=None,
        timeout=None,
    )


@pytest.mark.parametrize(
    "method_name, http_method",
    [
        pytest.param("put", "PUT", id="put"),
        pytest.param("patch", "PATCH", id="patch"),
    ],
)
def test_update_method_dispatches_without_mutating_inputs(
    client,
    session,
    method_name,
    http_method,
):
    payload = {"item": {"name": "updated", "tags": ["qa"]}}
    headers = {"X-Request-ID": "unchanged"}
    original_payload = deepcopy(payload)
    original_headers = headers.copy()
    expected_response = requests.Response()
    session.request.return_value = expected_response

    response = getattr(client, method_name)(
        "/items/7",
        json=payload,
        headers=headers,
        timeout=3,
    )

    assert response is expected_response
    session.request.assert_called_once_with(
        http_method,
        "https://example.test/api/items/7",
        timeout=3,
        headers=headers,
        json=payload,
    )
    assert session.request.call_args.kwargs["json"] is payload
    assert session.request.call_args.kwargs["headers"] is headers
    assert payload == original_payload
    assert headers == original_headers


@pytest.mark.parametrize(
    "method_name",
    [
        pytest.param("put", id="put"),
        pytest.param("patch", id="patch"),
    ],
)
def test_closed_client_rejects_update_without_transport(
    client,
    session,
    method_name,
):
    client.close()

    with pytest.raises(RuntimeError, match="HTTP client is closed"):
        getattr(client, method_name)(
            "/items/7",
            json={"name": "updated"},
        )

    session.request.assert_not_called()
