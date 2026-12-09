from unittest.mock import call, patch

import pytest
import requests

from exercises.api_testing.http_client import HttpClient


@pytest.fixture
def mock_session():

    with patch(
        "exercises.api_testing.http_client.requests.Session",
        autospec=True,
    ) as session_factory:

        yield session_factory


@pytest.mark.parametrize(
    "base_url, endpoint, expected_url",
    [
        (
            "http://localhost:5000",
            "health",
            "http://localhost:5000/health",
        ),
        (
            "http://localhost:5000/",
            "health",
            "http://localhost:5000/health",
        ),
        (
            "http://localhost:5000",
            "/health",
            "http://localhost:5000/health",
        ),
        (
            "http://localhost:5000/",
            "/health",
            "http://localhost:5000/health",
        ),
        (
            "http://localhost:5000///",
            "///health",
            "http://localhost:5000/health",
        ),
    ],
)

def test_get_url_normalization(
    mock_session,
    base_url,
    endpoint,
    expected_url,
):

    with HttpClient(base_url) as client:
        client.get(endpoint)

    mock_session.return_value.get.assert_called_once_with(
        expected_url,
        timeout=5.0,
    )


def test_get_uses_default_timeout(mock_session):

    with HttpClient("http://localhost:5000") as client:
        client.get("/health")

    mock_session.return_value.get.assert_called_once_with(
        "http://localhost:5000/health",
        timeout=5.0,
    )


def test_get_uses_custom_timeout(mock_session):

    with HttpClient(
        "http://localhost:5000",
        timeout=12.5,
    ) as client:

        client.get("/health")

    mock_session.return_value.get.assert_called_once_with(
        "http://localhost:5000/health",
        timeout=12.5,
    )


@pytest.mark.parametrize(
    "status_code",
    [200, 400, 404, 500],
)
def test_get_returns_original_response(
    mock_session,
    status_code,
):

    expected_response = requests.Response()
    expected_response.status_code = status_code

    mock_session.return_value.get.return_value = (
        expected_response
    )

    with HttpClient("http://localhost:5000") as client:
        actual_response = client.get("/health")

    assert actual_response is expected_response
    assert actual_response.status_code == status_code

    mock_session.return_value.get.assert_called_once()

def test_multiple_requests_reuse_single_session(
    mock_session,
):

    with HttpClient("http://localhost:5000") as client:

        client.get("/health")
        client.get("/users/1")
        client.get("/nonexistent")

    mock_session.assert_called_once_with()

    assert mock_session.return_value.get.call_args_list == [
        call(
            "http://localhost:5000/health",
            timeout=5.0,
        ),
        call(
            "http://localhost:5000/users/1",
            timeout=5.0,
        ),
        call(
            "http://localhost:5000/nonexistent",
            timeout=5.0,
        ),
    ]

    mock_session.return_value.close.assert_called_once_with()

def test_close_releases_session(mock_session):

    client = HttpClient("http://localhost:5000")

    client.close()

    mock_session.return_value.close.assert_called_once_with()


def test_close_is_idempotent(mock_session):

    client = HttpClient("http://localhost:5000")

    client.close()
    client.close()
    client.close()

    mock_session.return_value.close.assert_called_once_with()


def test_get_after_close_is_rejected(mock_session):

    client = HttpClient("http://localhost:5000")

    client.close()

    with pytest.raises(
        RuntimeError,
        match="HTTP client is closed",
    ):
        client.get("/health")

    mock_session.return_value.get.assert_not_called()


def test_closed_client_cannot_reenter_context(
    mock_session,
):

    client = HttpClient("http://localhost:5000")

    client.close()

    with pytest.raises(
        RuntimeError,
        match="HTTP client is closed",
    ):
        with client:
            pass

    mock_session.return_value.close.assert_called_once_with()


def test_context_manager_closes_session_on_exception(
    mock_session,
):

    expected_error = ValueError("Simulated test failure")

    with pytest.raises(ValueError) as exc_info:

        with HttpClient(
            "http://localhost:5000"
        ) as client:

            client.get("/health")

            raise expected_error

    assert exc_info.value is expected_error

    mock_session.return_value.close.assert_called_once_with()

@pytest.mark.parametrize(
    "base_url, endpoint, expected_url",
    [
        (
            "https://example.com/api/v1",
            "/users",
            "https://example.com/api/v1/users",
        ),
        (
            "https://example.com/api/v1/",
            "users/42",
            "https://example.com/api/v1/users/42",
        ),
        (
            "https://example.com/api/v1",
            "/users?active=true",
            "https://example.com/api/v1/users?active=true",
        ),
    ],
)
def test_get_preserves_api_prefix(
    mock_session,
    base_url,
    endpoint,
    expected_url,
):

    with HttpClient(base_url) as client:
        client.get(endpoint)

    mock_session.return_value.get.assert_called_once_with(
        expected_url,
        timeout=5.0,
    )

@pytest.mark.parametrize(
    "endpoint",
    [
        "",
        "/",
        "https://other.com/users",
        "//other.com/users",
        "../health",
        "users/../health",
        "/users#fragment",
        "   ",
    ],
)
def test_invalid_endpoint_is_rejected(
    mock_session,
    endpoint,
):

    with HttpClient("https://example.com/api/v1") as client:

        with pytest.raises(ValueError):
            client.get(endpoint)

        mock_session.return_value.get.assert_not_called()

@pytest.mark.parametrize(
    "base_url",
    [
        "example.com",
        "ftp://example.com",
        "https://",
        "https://user:password@example.com",
        "https://example.com?active=true",
        "https://example.com#fragment",
        "https://example.com:99999",
    ],
)
def test_invalid_base_url_is_rejected(
    mock_session,
    base_url,
):

    with pytest.raises(ValueError):
        HttpClient(base_url)

    mock_session.assert_not_called()

@pytest.mark.parametrize(
    "base_url",
    [
        "",
        "   ",
        "https://example .com",
        "https://example.com:abc",
        "https://example.com:0",
        "https://example.com?",
        "https://example.com#",
    ],
)
def test_base_url_edge_cases(
    mock_session,
    base_url,
):

    with pytest.raises(ValueError):
        HttpClient(base_url)

    mock_session.assert_not_called()

@pytest.mark.parametrize(
    "endpoint",
    [
        "///",
        "?active=true",
        "/?active=true",
        "/users#",
        "/users name",
        "./users",
        "/users/%2E%2E/health",
        "/users/%2e%2e/health",
        "/users%2F..%2Fhealth",
    ],
)
def test_endpoint_edge_cases(
    mock_session,
    endpoint,
):

    with HttpClient("https://example.com/api/v1") as client:

        with pytest.raises(ValueError):
            client.get(endpoint)

        mock_session.return_value.get.assert_not_called()

@pytest.mark.parametrize(
    "endpoint, expected_url",
    [
        (
            "/users/john%20doe",
            "https://example.com/api/v1/users/john%20doe",
        ),
        (
            "/users?search=john%20doe",
            "https://example.com/api/v1/users?search=john%20doe",
        ),
        (
            "/files/report.json",
            "https://example.com/api/v1/files/report.json",
        ),
        (
            "/users?redirect=https://other.com",
            "https://example.com/api/v1/users?redirect=https://other.com",
        ),
        (
            "/users?search=../health",
            "https://example.com/api/v1/users?search=../health",
        ),
    ],
)
def test_valid_endpoint_edge_cases(
    mock_session,
    endpoint,
    expected_url,
):

    with HttpClient("https://example.com/api/v1") as client:
        client.get(endpoint)

    mock_session.return_value.get.assert_called_once_with(
        expected_url,
        timeout=5.0,
    )