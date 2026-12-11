import json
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
    "explicit_none",
    [
        pytest.param(False, id="json-omitted"),
        pytest.param(True, id="json-explicitly-none"),
    ],
)
def test_request_omits_json_for_none_payload(
    client,
    session,
    explicit_none,
):
    if explicit_none:
        client.request("POST", "/items", json=None)
    else:
        client.request("POST", "/items")

    session.request.assert_called_once_with(
        "POST",
        "https://example.test/api/items",
        timeout=5.0,
    )


@pytest.mark.parametrize(
    "payload",
    [
        pytest.param(
            {"user": {"name": "qa", "roles": ["tester", "viewer"]}},
            id="nested-dictionary",
        ),
        pytest.param(
            [{"id": 1}, ["first", "second"]],
            id="nested-list",
        ),
        pytest.param({}, id="empty-dictionary"),
        pytest.param([], id="empty-list"),
        pytest.param(False, id="false"),
        pytest.param(0, id="zero"),
        pytest.param("", id="empty-string"),
    ],
)
def test_request_forwards_non_none_json_payload_unchanged(
    client,
    session,
    payload,
):
    client.request("POST", "/items", json=payload)

    session.request.assert_called_once_with(
        "POST",
        "https://example.test/api/items",
        timeout=5.0,
        json=payload,
    )
    assert session.request.call_args.kwargs["json"] is payload


def test_request_forwards_json_with_headers_and_timeout(
    client,
    session,
):
    payload = {"item": {"name": "widget", "tags": ["qa"]}}
    headers = {"X-Request-ID": "json-001"}
    timeout = (1, 2.5)

    client.request(
        "POST",
        "/items",
        json=payload,
        headers=headers,
        timeout=timeout,
    )

    session.request.assert_called_once_with(
        "POST",
        "https://example.test/api/items",
        timeout=timeout,
        headers=headers,
        json=payload,
    )


@pytest.mark.parametrize(
    "method",
    [
        pytest.param("PUT", id="put"),
        pytest.param("PATCH", id="patch"),
        pytest.param("DELETE", id="delete"),
    ],
)
def test_request_forwards_json_for_put_patch_and_delete(
    client,
    session,
    method,
):
    payload = {"item": {"active": False}}

    client.request(method, "/items/1", json=payload)

    session.request.assert_called_once_with(
        method,
        "https://example.test/api/items/1",
        timeout=5.0,
        json=payload,
    )
    assert session.request.call_args.kwargs["json"] is payload


def test_post_delegates_json_and_returns_original_response(
    client,
    monkeypatch,
):
    payload = {"item": {"name": "widget"}}
    headers = {"X-Request-ID": "post-001"}
    timeout = (1, 3)
    expected_response = requests.Response()
    request = Mock(return_value=expected_response)
    monkeypatch.setattr(client, "request", request, raising=False)

    response = client.post(
        "/items",
        json=payload,
        headers=headers,
        timeout=timeout,
    )

    assert response is expected_response
    request.assert_called_once_with(
        "POST",
        "/items",
        json=payload,
        headers=headers,
        timeout=timeout,
    )


@pytest.mark.parametrize(
    "method, headers, timeout, error_type, expected_message",
    [
        pytest.param(
            "TRACE",
            {"X-Request-ID": "invalid-method"},
            2,
            ValueError,
            "Unsupported HTTP method: 'TRACE'",
            id="unsupported-method",
        ),
        pytest.param(
            "POST",
            [],
            2,
            TypeError,
            "headers must be a dictionary",
            id="invalid-headers",
        ),
        pytest.param(
            "POST",
            {"X-Request-ID": "invalid-timeout"},
            0,
            ValueError,
            "timeout must be a positive finite number",
            id="invalid-timeout",
        ),
    ],
)
def test_invalid_request_options_with_json_do_not_reach_transport(
    client,
    session,
    method,
    headers,
    timeout,
    error_type,
    expected_message,
):
    with pytest.raises(error_type, match=expected_message):
        client.request(
            method,
            "/items",
            json={"name": "widget"},
            headers=headers,
            timeout=timeout,
        )

    session.request.assert_not_called()


def test_closed_client_rejects_json_request_before_other_checks(
    client,
    session,
):
    client.close()

    with pytest.raises(RuntimeError, match="HTTP client is closed"):
        client.request(
            "POST",
            " ",
            json={"name": "widget"},
        )

    session.request.assert_not_called()


def test_request_does_not_mutate_json_payload_or_headers(
    client,
    session,
):
    payload = {
        "item": {
            "name": "widget",
            "labels": ["qa", {"priority": 1}],
        },
    }
    headers = {"X-Request-ID": "immutable"}
    original_payload = deepcopy(payload)
    original_headers = headers.copy()

    client.request(
        "POST",
        "/items",
        json=payload,
        headers=headers,
    )

    session.request.assert_called_once_with(
        "POST",
        "https://example.test/api/items",
        timeout=5.0,
        headers=headers,
        json=payload,
    )
    assert payload == original_payload
    assert headers == original_headers
    assert session.request.call_args.kwargs["json"] is payload
    assert session.request.call_args.kwargs["headers"] is headers


@pytest.fixture
def real_session_transport(monkeypatch):
    session = requests.Session()
    send = Mock(return_value=requests.Response())
    monkeypatch.setattr(session, "send", send)
    client = HttpClient(
        "https://example.test/api",
        session_factory=lambda: session,
    )

    try:
        yield client, send
    finally:
        client.close()


def test_post_prepares_nested_json_body_and_headers(real_session_transport):
    client, send = real_session_transport
    payload = {
        "name": "widget",
        "quantity": 3,
        "active": True,
        "metadata": {
            "optional": None,
            "labels": ["qa", {"verified": False}],
        },
    }

    client.post("/items", json=payload)

    send.assert_called_once()
    prepared_request = send.call_args.args[0]
    assert json.loads(prepared_request.body) == payload
    assert prepared_request.headers["Content-Type"] == "application/json"
    assert prepared_request.headers["Content-Length"] == str(
        len(prepared_request.body)
    )


@pytest.mark.parametrize(
    "payload",
    [
        pytest.param({}, id="empty-dictionary"),
        pytest.param([], id="empty-list"),
        pytest.param(False, id="false"),
        pytest.param(0, id="zero"),
        pytest.param("", id="empty-string"),
    ],
)
def test_post_prepares_json_falsey_payloads(
    real_session_transport,
    payload,
):
    client, send = real_session_transport

    client.post("/items", json=payload)

    send.assert_called_once()
    prepared_request = send.call_args.args[0]
    decoded_body = json.loads(prepared_request.body)

    assert type(decoded_body) is type(payload)
    assert decoded_body == payload
    assert prepared_request.headers["Content-Type"] == "application/json"
    assert prepared_request.headers["Content-Length"] == str(
        len(prepared_request.body)
    )


@pytest.mark.parametrize(
    "explicit_none",
    [
        pytest.param(False, id="json-omitted"),
        pytest.param(True, id="json-explicitly-none"),
    ],
)
def test_post_none_payload_prepares_no_json_body_or_content_type(
    real_session_transport,
    explicit_none,
):
    client, send = real_session_transport

    if explicit_none:
        client.post("/items", json=None)
    else:
        client.post("/items")

    send.assert_called_once()
    prepared_request = send.call_args.args[0]

    assert prepared_request.body is None
    assert "Content-Type" not in prepared_request.headers


def test_post_preserves_custom_headers_with_json_content_type(
    real_session_transport,
):
    client, send = real_session_transport
    headers = {
        "X-Request-ID": "prepared-001",
        "X-Environment": "test",
    }

    client.post("/items", json={"name": "widget"}, headers=headers)

    send.assert_called_once()
    prepared_request = send.call_args.args[0]

    assert prepared_request.headers["X-Request-ID"] == "prepared-001"
    assert prepared_request.headers["X-Environment"] == "test"
    assert prepared_request.headers["Content-Type"] == "application/json"


def test_post_preserves_explicit_content_type_for_json_body(
    real_session_transport,
):
    client, send = real_session_transport
    content_type = "application/vnd.example.item+json"

    client.post(
        "/items",
        json={"name": "widget"},
        headers={"Content-Type": content_type},
    )

    send.assert_called_once()
    prepared_request = send.call_args.args[0]

    assert prepared_request.headers["Content-Type"] == content_type
    assert json.loads(prepared_request.body) == {"name": "widget"}


@pytest.mark.parametrize(
    "payload, exception_type",
    [
        pytest.param(
            object(),
            TypeError,
            id="non-serializable-object",
        ),
        pytest.param(
            float("nan"),
            requests.exceptions.InvalidJSONError,
            id="non-finite-float",
        ),
    ],
)
def test_post_preserves_requests_json_serialization_errors(
    real_session_transport,
    payload,
    exception_type,
):
    client, send = real_session_transport

    with pytest.raises(exception_type):
        client.post("/items", json=payload)

    send.assert_not_called()
