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