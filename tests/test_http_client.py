from copy import deepcopy
from unittest.mock import call, patch

import pytest
import requests

from exercises.file_handling.unified_configuration_loader import (
    load_unified_configuration,
)
from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
)
from exercises.api_testing.http_client import HttpClient


@pytest.fixture
def mock_session():

    with patch(
        "exercises.api_testing.http_client.requests.Session",
        autospec=True,
    ) as session_factory:

        session_factory.return_value.verify = True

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


@pytest.fixture
def valid_api_configuration():

    return {
        "api": {
            "base_url": "https://example.com/api/v1",
            "timeout": 12,
            "verify_ssl": True,
        },
    }


def test_initializes_from_valid_configuration(
    mock_session,
    valid_api_configuration,
):

    with HttpClient.from_configuration(
        valid_api_configuration
    ) as client:

        assert isinstance(client, HttpClient)

    mock_session.assert_called_once_with()


def test_configuration_preserves_api_base_url_prefix(
    mock_session,
    valid_api_configuration,
):

    with HttpClient.from_configuration(
        valid_api_configuration
    ) as client:

        client.get("/users")

    mock_session.return_value.get.assert_called_once_with(
        "https://example.com/api/v1/users",
        timeout=12,
    )


def test_configuration_sets_timeout_in_seconds(
    mock_session,
    valid_api_configuration,
):

    with HttpClient.from_configuration(
        valid_api_configuration
    ) as client:

        client.get("/health")

    mock_session.return_value.get.assert_called_once_with(
        "https://example.com/api/v1/health",
        timeout=12,
    )


@pytest.mark.parametrize(
    "verify_ssl",
    [True, False],
)
def test_configuration_sets_session_ssl_verification(
    mock_session,
    valid_api_configuration,
    verify_ssl,
):

    valid_api_configuration["api"]["verify_ssl"] = verify_ssl

    client = HttpClient.from_configuration(
        valid_api_configuration
    )

    assert mock_session.return_value.verify is verify_ssl

    client.close()


def test_direct_constructor_enables_ssl_verification_by_default(
    mock_session,
):

    client = HttpClient("https://example.com")

    assert mock_session.return_value.verify is True

    client.close()


@pytest.mark.parametrize(
    "verify_ssl",
    [True, False],
)
def test_direct_constructor_sets_explicit_ssl_verification(
    mock_session,
    verify_ssl,
):

    client = HttpClient(
        "https://example.com",
        verify_ssl=verify_ssl,
    )

    assert mock_session.return_value.verify is verify_ssl

    client.close()


def test_missing_api_configuration_is_rejected_before_session_allocation(
    mock_session,
):

    with pytest.raises(ConfigurationError):
        HttpClient.from_configuration({})

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "missing_field",
    ["base_url", "timeout", "verify_ssl"],
)
def test_missing_api_fields_are_rejected_before_session_allocation(
    mock_session,
    valid_api_configuration,
    missing_field,
):

    valid_api_configuration["api"].pop(missing_field)

    with pytest.raises(ConfigurationError):
        HttpClient.from_configuration(
            valid_api_configuration
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "api_section",
    [
        pytest.param(None, id="none"),
        pytest.param([], id="list"),
        pytest.param("invalid", id="string"),
    ],
)
def test_invalid_api_section_type_is_rejected_before_session_allocation(
    mock_session,
    api_section,
):

    with pytest.raises(ConfigurationError):
        HttpClient.from_configuration(
            {"api": api_section}
        )

    mock_session.assert_not_called()


def test_invalid_configured_base_url_preserves_value_error(
    mock_session,
    valid_api_configuration,
):

    valid_api_configuration["api"]["base_url"] = (
        "ftp://example.com"
    )

    with pytest.raises(ValueError):
        HttpClient.from_configuration(
            valid_api_configuration
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "timeout",
    [
        pytest.param(0, id="zero"),
        pytest.param(-1, id="negative"),
        pytest.param("12", id="string"),
        pytest.param(True, id="boolean"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(float("inf"), id="positive-infinity"),
        pytest.param(float("-inf"), id="negative-infinity"),
    ],
)
def test_invalid_configured_timeout_is_rejected_before_session_allocation(
    mock_session,
    valid_api_configuration,
    timeout,
):

    valid_api_configuration["api"]["timeout"] = timeout

    with pytest.raises(ConfigurationError):
        HttpClient.from_configuration(
            valid_api_configuration
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "verify_ssl",
    [
        pytest.param(1, id="integer"),
        pytest.param("false", id="string"),
        pytest.param(None, id="none"),
    ],
)
def test_invalid_configured_ssl_type_is_rejected_before_session_allocation(
    mock_session,
    valid_api_configuration,
    verify_ssl,
):

    valid_api_configuration["api"]["verify_ssl"] = verify_ssl

    with pytest.raises(ConfigurationError):
        HttpClient.from_configuration(
            valid_api_configuration
        )

    mock_session.assert_not_called()


def test_configuration_is_not_modified(
    mock_session,
    valid_api_configuration,
):

    original_configuration = deepcopy(
        valid_api_configuration
    )

    client = HttpClient.from_configuration(
        valid_api_configuration
    )

    client.close()

    assert valid_api_configuration == original_configuration


def test_initializes_from_unified_configuration_loader(
    mock_session,
    tmp_path,
):

    configuration = load_unified_configuration(
        "staging",
        env_path=tmp_path / ".env",
        process_environment={},
    )

    with HttpClient.from_configuration(
        configuration
    ) as client:

        client.get("/health")

    assert configuration["api"] == {
        "base_url": "https://staging.example.com",
        "timeout": 10,
        "verify_ssl": True,
    }
    mock_session.return_value.get.assert_called_once_with(
        "https://staging.example.com/health",
        timeout=10,
    )
    assert mock_session.return_value.verify is True


def test_runtime_configuration_overrides_reach_http_client(
    mock_session,
    tmp_path,
):

    configuration = load_unified_configuration(
        "staging",
        env_path=tmp_path / ".env",
        process_environment={},
        runtime_overrides={
            "api": {
                "base_url": "https://runtime.example.com/api/v2",
                "timeout": 17,
                "verify_ssl": False,
            },
        },
    )

    with HttpClient.from_configuration(
        configuration
    ) as client:

        client.get("/health")

    mock_session.return_value.get.assert_called_once_with(
        "https://runtime.example.com/api/v2/health",
        timeout=17,
    )
    assert mock_session.return_value.verify is False


@pytest.mark.parametrize(
    "configuration",
    [
        pytest.param(None, id="none"),
        pytest.param([], id="list"),
        pytest.param("invalid", id="string"),
    ],
)
def test_invalid_configuration_root_type_is_rejected_before_session_allocation(
    mock_session,
    configuration,
):

    with pytest.raises(ConfigurationError):
        HttpClient.from_configuration(configuration)

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "base_url",
    [
        pytest.param(None, id="none"),
        pytest.param(123, id="integer"),
        pytest.param(True, id="boolean"),
    ],
)
def test_invalid_configured_base_url_type_is_rejected_before_session_allocation(
    mock_session,
    valid_api_configuration,
    base_url,
):

    valid_api_configuration["api"]["base_url"] = base_url

    with pytest.raises(ConfigurationError):
        HttpClient.from_configuration(
            valid_api_configuration
        )

    mock_session.assert_not_called()


def test_unexpected_api_configuration_field_is_rejected_before_session_allocation(
    mock_session,
    valid_api_configuration,
):

    valid_api_configuration["api"]["unexpected"] = True

    with pytest.raises(ConfigurationError):
        HttpClient.from_configuration(
            valid_api_configuration
        )

    mock_session.assert_not_called()


def test_fractional_configured_timeout_is_rejected_before_session_allocation(
    mock_session,
    valid_api_configuration,
):

    valid_api_configuration["api"]["timeout"] = 1.5

    with pytest.raises(ConfigurationError):
        HttpClient.from_configuration(
            valid_api_configuration
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "timeout, expected_exception",
    [
        pytest.param("5", TypeError, id="string"),
        pytest.param(True, TypeError, id="boolean"),
        pytest.param(None, TypeError, id="none"),
        pytest.param(0, ValueError, id="zero"),
        pytest.param(-1, ValueError, id="negative"),
        pytest.param(float("nan"), ValueError, id="nan"),
        pytest.param(float("inf"), ValueError, id="positive-infinity"),
        pytest.param(float("-inf"), ValueError, id="negative-infinity"),
    ],
)
def test_invalid_direct_timeout_is_rejected_before_session_allocation(
    mock_session,
    timeout,
    expected_exception,
):

    with pytest.raises(expected_exception):
        HttpClient(
            "https://example.com",
            timeout=timeout,
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "verify_ssl",
    [
        pytest.param(1, id="integer"),
        pytest.param("true", id="string"),
        pytest.param(None, id="none"),
    ],
)
def test_invalid_direct_ssl_type_is_rejected_before_session_allocation(
    mock_session,
    verify_ssl,
):

    with pytest.raises(TypeError):
        HttpClient(
            "https://example.com",
            verify_ssl=verify_ssl,
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "base_url",
    [
        pytest.param(None, id="none"),
        pytest.param(123, id="integer"),
        pytest.param(True, id="boolean"),
    ],
)
def test_invalid_direct_base_url_type_is_rejected_before_session_allocation(
    mock_session,
    base_url,
):

    with pytest.raises(TypeError):
        HttpClient(base_url)

    mock_session.assert_not_called()