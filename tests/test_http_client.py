import traceback
from copy import deepcopy
from typing import Any
from unittest.mock import Mock, call, patch

import pytest
import requests

from exercises.file_handling.unified_configuration_loader import (
    load_unified_configuration,
)
from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
)
from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import (
    HttpTransportError,
    HttpTimeoutError,
    HttpConnectionError,
    HttpConnectTimeoutError,
    HttpReadTimeoutError,
    HttpSSLError,
)

@pytest.fixture
def mock_session():

    with patch(
        "exercises.api_testing.http_client.requests.Session",
        autospec=True,
    ) as session_factory:

        session_factory.return_value.verify = True

        yield session_factory


@pytest.fixture
def mock_session_send():

    with patch(
        "requests.sessions.Session.send",
        autospec=True,
        return_value=requests.Response(),
    ) as send:

        yield send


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

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        expected_url,
        timeout=5.0,
    )


def test_get_uses_default_timeout(mock_session):

    with HttpClient("http://localhost:5000") as client:
        client.get("/health")

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "http://localhost:5000/health",
        timeout=5.0,
    )


def test_request_forwards_query_parameters_with_other_options(mock_session):
    params = {"category": ["draft", "active"], "limit": 10}
    original = deepcopy(params)
    headers = {"X-Request-ID": "pagination-test"}

    with HttpClient("https://example.test") as client:
        client.request("GET", "/items", params=params, headers=headers, timeout=(1, 3))

    mock_session.return_value.request.assert_called_once_with(
        "GET", "https://example.test/items", params=params, headers=headers, timeout=(1, 3)
    )
    assert params == original


@pytest.mark.parametrize("params", [None, {}], ids=["none", "empty-mapping"])
def test_query_transport_option_is_omitted_only_for_none(mock_session, params):
    with HttpClient("https://example.test") as client:
        client.get("/items", params=params)

    options = mock_session.return_value.request.call_args.kwargs
    assert ("params" in options) == (params is not None)


def test_get_uses_requests_encoding_and_retains_ordered_query_values(mock_session_send):
    params = [("tag", "a b&c"), ("tag", "caf\u00e9"), ("page", 2)]
    original = params.copy()

    with HttpClient("https://example.test") as client:
        client.get("/items?existing=1", params=params)

    request = mock_session_send.call_args.args[1]
    assert request.url == "https://example.test/items?existing=1&tag=a+b%26c&tag=caf%C3%A9&page=2"
    assert params == original
    mock_session_send.assert_called_once()


def test_get_uses_custom_timeout(mock_session):

    with HttpClient(
        "http://localhost:5000",
        timeout=12.5,
    ) as client:

        client.get("/health")

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "http://localhost:5000/health",
        timeout=12.5,
    )


def test_tuple_timeout_is_forwarded(mock_session):

    with HttpClient(
        "http://example.com",
        timeout=(2, 10),
    ) as client:

        client.get("/health")

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "http://example.com/health",
        timeout=(2, 10),
    )


def test_fractional_tuple_timeout_is_forwarded(mock_session):

    with HttpClient(
        "http://example.com",
        timeout=(0.5, 2.5),
    ) as client:

        client.get("/health")

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "http://example.com/health",
        timeout=(0.5, 2.5),
    )


@pytest.mark.parametrize(
    "timeout",
    [
        pytest.param((2, 2.5), id="integer-connect-fractional-read"),
        pytest.param((0.5, 2), id="fractional-connect-integer-read"),
    ],
)
def test_mixed_tuple_timeout_components_are_forwarded(
    mock_session,
    timeout,
):

    with HttpClient(
        "http://example.com",
        timeout=timeout,
    ) as client:

        client.get("/health")

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "http://example.com/health",
        timeout=timeout,
    )
    assert (
        mock_session.return_value.request.call_args.kwargs["timeout"]
        is timeout
    )


def test_per_request_scalar_timeout_override(mock_session):

    with HttpClient(
        "http://example.com",
        timeout=5,
    ) as client:

        client.get("/health", timeout=1.5)

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "http://example.com/health",
        timeout=1.5,
    )


def test_per_request_tuple_timeout_override(mock_session):

    with HttpClient(
        "http://example.com",
        timeout=5,
    ) as client:

        client.get("/health", timeout=(1, 3))

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "http://example.com/health",
        timeout=(1, 3),
    )


def test_timeout_override_does_not_modify_default(
    mock_session,
):

    with HttpClient(
        "http://example.com",
        timeout=5,
    ) as client:

        client.get("/health", timeout=1.5)
        client.get("/health")
        client.get("/health", timeout=None)

    assert mock_session.return_value.request.call_args_list == [
        call(
            "GET",
            "http://example.com/health",
            timeout=1.5,
        ),
        call(
            "GET",
            "http://example.com/health",
            timeout=5,
        ),
        call(
            "GET",
            "http://example.com/health",
            timeout=5,
        ),
    ]


def test_invalid_tuple_timeout_is_rejected(mock_session):

    with pytest.raises(
        ValueError,
        match="timeout must be a positive finite number",
    ):
        HttpClient(
            "http://example.com",
            timeout=(0, 5),
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "timeout",
    [
        pytest.param((), id="zero-elements"),
        pytest.param((5,), id="one-element"),
        pytest.param((1, 2, 3), id="three-elements"),
    ],
)
def test_invalid_timeout_tuple_length_is_rejected_before_session_allocation(
    mock_session,
    timeout,
):

    with pytest.raises(
        ValueError,
        match="timeout tuple must contain exactly two values",
    ):
        HttpClient(
            "http://example.com",
            timeout=timeout,
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "timeout",
    [
        pytest.param((True, 5), id="boolean-connect"),
        pytest.param((5, False), id="boolean-read"),
        pytest.param(("1", 5), id="string-connect"),
        pytest.param((5, "1"), id="string-read"),
        pytest.param((None, 5), id="none-connect"),
        pytest.param((5, None), id="none-read"),
        pytest.param(((1, 2), 5), id="nested-connect"),
        pytest.param((5, (1, 2)), id="nested-read"),
    ],
)
def test_invalid_timeout_tuple_component_types_are_rejected_before_session_allocation(
    mock_session,
    timeout,
):

    with pytest.raises(
        TypeError,
        match="timeout must be an integer or float",
    ):
        HttpClient(
            "http://example.com",
            timeout=timeout,
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "timeout",
    [
        pytest.param((5, 0), id="zero-read"),
        pytest.param((-1, 5), id="negative-connect"),
        pytest.param((5, -1), id="negative-read"),
        pytest.param((float("nan"), 5), id="nan-connect"),
        pytest.param((5, float("nan")), id="nan-read"),
        pytest.param((float("inf"), 5), id="positive-infinity-connect"),
        pytest.param((5, float("inf")), id="positive-infinity-read"),
        pytest.param((float("-inf"), 5), id="negative-infinity-connect"),
        pytest.param((5, float("-inf")), id="negative-infinity-read"),
    ],
)
def test_invalid_timeout_tuple_component_values_are_rejected_before_session_allocation(
    mock_session,
    timeout,
):

    with pytest.raises(
        ValueError,
        match="timeout must be a positive finite number",
    ):
        HttpClient(
            "http://example.com",
            timeout=timeout,
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "timeout, error_type, message",
    [
        pytest.param(
            0,
            ValueError,
            "timeout must be a positive finite number",
            id="zero",
        ),
        pytest.param(
            -1,
            ValueError,
            "timeout must be a positive finite number",
            id="negative",
        ),
        pytest.param(
            False,
            TypeError,
            "timeout must be an integer or float",
            id="boolean",
        ),
        pytest.param(
            "1",
            TypeError,
            "timeout must be an integer or float",
            id="string",
        ),
        pytest.param(
            float("nan"),
            ValueError,
            "timeout must be a positive finite number",
            id="nan",
        ),
        pytest.param(
            float("inf"),
            ValueError,
            "timeout must be a positive finite number",
            id="positive-infinity",
        ),
        pytest.param(
            float("-inf"),
            ValueError,
            "timeout must be a positive finite number",
            id="negative-infinity",
        ),
    ],
)
def test_invalid_per_request_scalar_timeout_is_rejected_before_get(
    mock_session,
    timeout,
    error_type,
    message,
):

    with HttpClient("http://example.com") as client:

        with pytest.raises(error_type, match=message):
            client.get("/health", timeout=timeout)

    mock_session.return_value.request.assert_not_called()


@pytest.mark.parametrize(
    "timeout, error_type, message",
    [
        pytest.param(
            (),
            ValueError,
            "timeout tuple must contain exactly two values",
            id="empty-tuple",
        ),
        pytest.param(
            (1, 2, 3),
            ValueError,
            "timeout tuple must contain exactly two values",
            id="three-elements",
        ),
        pytest.param(
            (0, 5),
            ValueError,
            "timeout must be a positive finite number",
            id="zero-connect",
        ),
        pytest.param(
            (5, 0),
            ValueError,
            "timeout must be a positive finite number",
            id="zero-read",
        ),
        pytest.param(
            (5, False),
            TypeError,
            "timeout must be an integer or float",
            id="boolean-read",
        ),
    ],
)
def test_invalid_per_request_tuple_timeout_is_rejected_before_get(
    mock_session,
    timeout,
    error_type,
    message,
):

    with HttpClient("http://example.com") as client:

        with pytest.raises(error_type, match=message):
            client.get("/health", timeout=timeout)

    mock_session.return_value.request.assert_not_called()


@pytest.mark.parametrize(
    "invalid_timeout, message",
    [
        pytest.param(
            0,
            "timeout must be a positive finite number",
            id="zero-scalar",
        ),
        pytest.param(
            (0, 5),
            "timeout must be a positive finite number",
            id="zero-connect-tuple",
        ),
        pytest.param(
            (),
            "timeout tuple must contain exactly two values",
            id="empty-tuple",
        ),
    ],
)
def test_default_timeout_is_preserved_after_rejected_override(
    mock_session,
    invalid_timeout,
    message,
):

    with HttpClient(
        "http://example.com",
        timeout=(2, 10),
    ) as client:

        with pytest.raises(ValueError, match=message):
            client.get("/health", timeout=invalid_timeout)

        client.get("/health")

    assert mock_session.return_value.request.call_args_list == [
        call(
            "GET",
            "http://example.com/health",
            timeout=(2, 10),
        ),
    ]


@pytest.mark.parametrize(
    "timeout",
    [
        pytest.param(1.5, id="scalar-override"),
        pytest.param((0.5, 2.5), id="tuple-override"),
    ],
)
def test_timeout_override_with_tuple_default(
    mock_session,
    timeout,
):

    with HttpClient(
        "http://example.com",
        timeout=(2, 10),
    ) as client:

        client.get("/health", timeout=timeout)

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "http://example.com/health",
        timeout=timeout,
    )


@pytest.mark.parametrize(
    "timeout",
    [
        pytest.param(1.5, id="scalar-timeout"),
        pytest.param((1, 3), id="tuple-timeout"),
    ],
)
def test_per_request_headers_and_timeout_are_forwarded_together(
    mock_session,
    timeout,
):

    headers = {"X-Request-ID": "timeout-test"}

    with HttpClient("http://example.com") as client:
        client.get(
            "/health",
            headers=headers,
            timeout=timeout,
        )

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "http://example.com/health",
        timeout=timeout,
        headers=headers,
    )


def test_closed_client_rejects_timeout_override(mock_session):

    mock_session.return_value.request.side_effect = (
        requests.exceptions.ConnectTimeout(
            "simulated transport failure"
        )
    )
    client = HttpClient("http://example.com")
    client.close()

    with pytest.raises(
        RuntimeError,
        match="HTTP client is closed",
    ):
        client.get("/health", timeout=(1, 3))

    mock_session.return_value.request.assert_not_called()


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

    mock_session.return_value.request.return_value = (
        expected_response
    )

    with HttpClient("http://localhost:5000") as client:
        actual_response = client.get("/health")

    assert actual_response is expected_response
    assert actual_response.status_code == status_code

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "http://localhost:5000/health",
        timeout=5.0,
    )

def test_multiple_requests_reuse_single_session(
    mock_session,
):

    with HttpClient("http://localhost:5000") as client:

        client.get("/health")
        client.get("/users/1")
        client.get("/nonexistent")

    mock_session.assert_called_once_with()

    assert mock_session.return_value.request.call_args_list == [
        call(
            "GET",
            "http://localhost:5000/health",
            timeout=5.0,
        ),
        call(
            "GET",
            "http://localhost:5000/users/1",
            timeout=5.0,
        ),
        call(
            "GET",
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

    mock_session.return_value.request.assert_not_called()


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

    mock_session.return_value.request.assert_called_once_with(
        "GET",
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
    mock_session.return_value.request.side_effect = (
        requests.exceptions.ConnectTimeout(
            "simulated transport failure"
        )
    )

    with HttpClient("https://example.com/api/v1") as client:

        with pytest.raises(ValueError):
            client.get(endpoint)

        mock_session.return_value.request.assert_not_called()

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

        mock_session.return_value.request.assert_not_called()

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

    mock_session.return_value.request.assert_called_once_with(
        "GET",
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

    mock_session.return_value.request.assert_called_once_with(
        "GET",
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

    mock_session.return_value.request.assert_called_once_with(
        "GET",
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
    mock_session.return_value.request.assert_called_once_with(
        "GET",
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

    mock_session.return_value.request.assert_called_once_with(
        "GET",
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


def test_tuple_configured_timeout_remains_invalid_before_session_allocation(
    mock_session,
    valid_api_configuration,
):

    valid_api_configuration["api"]["timeout"] = (1, 3)

    with pytest.raises(
        ConfigurationError,
        match=r"api\.timeout must be int, got tuple",
    ):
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


def test_request_headers_override_session_defaults(
    mock_session_send,
):

    with HttpClient(
        "https://example.com",
        default_headers={
            "Accept": "application/json",
            "X-Environment": "staging",
        },
    ) as client:

        client.get(
            "/users",
            headers={
                "accept": "application/xml",
                "X-Request-ID": "test-001",
            },
        )

    prepared_request = mock_session_send.call_args.args[1]

    assert prepared_request.url == (
        "https://example.com/users"
    )
    assert (
        prepared_request.headers["Accept"]
        == "application/xml"
    )
    assert (
        prepared_request.headers["X-Environment"]
        == "staging"
    )
    assert (
        prepared_request.headers["X-Request-ID"]
        == "test-001"
    )

    mock_session_send.assert_called_once()


@pytest.mark.parametrize(
    "header_name",
    [
        pytest.param("X Test", id="space"),
        pytest.param("", id="empty"),
        pytest.param("X:Test", id="colon"),
        pytest.param("X\nTest", id="newline"),
    ],
)
def test_invalid_default_header_name_rejected(
    mock_session,
    header_name,
):

    mock_session.return_value.headers = (
        requests.structures.CaseInsensitiveDict()
    )

    with pytest.raises(ValueError):
        HttpClient(
            "https://example.com",
            default_headers={header_name: "value"},
        )

    mock_session.assert_not_called()


def test_duplicate_default_headers_rejected(mock_session):

    mock_session.return_value.headers = (
        requests.structures.CaseInsensitiveDict()
    )

    with pytest.raises(ValueError):
        HttpClient(
            "https://example.com",
            default_headers={
                "Accept": "application/json",
                "accept": "text/plain",
            },
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "header_value",
    [
        pytest.param(123, id="integer"),
        pytest.param(None, id="none"),
        pytest.param(True, id="boolean"),
    ],
)
def test_invalid_request_header_value_rejected(
    mock_session,
    header_value,
):

    with HttpClient("https://example.com") as client:

        with pytest.raises(TypeError):
            client.get(
                "/users",
                headers={"X-Test": header_value},
            )

    mock_session.return_value.request.assert_not_called()


def test_native_header_validation_error_is_converted(
    mock_session,
):

    sensitive_value = "synthetic-" + "token"

    with pytest.raises(ValueError) as exc_info:
        HttpClient(
            "https://example.com",
            default_headers={
                "Authorization": " " + sensitive_value,
            },
        )

    assert type(exc_info.value) is ValueError
    assert exc_info.value.__suppress_context__ is True
    assert exc_info.value.__cause__ is None
    assert sensitive_value not in str(exc_info.value)
    formatted_traceback = "".join(
        traceback.format_exception(
            type(exc_info.value),
            exc_info.value,
            exc_info.value.__traceback__,
        )
    )
    assert sensitive_value not in formatted_traceback

    mock_session.assert_not_called()


def test_header_encoding_error_suppresses_context(
    mock_session,
):

    sensitive_value = "synthetic-" + "token-\u2603"

    with pytest.raises(ValueError) as exc_info:
        HttpClient(
            "https://example.com",
            default_headers={
                "Authorization": sensitive_value,
            },
        )

    assert exc_info.value.__suppress_context__ is True
    assert exc_info.value.__cause__ is None
    assert sensitive_value not in str(exc_info.value)
    formatted_traceback = "".join(
        traceback.format_exception(
            type(exc_info.value),
            exc_info.value,
            exc_info.value.__traceback__,
        )
    )
    assert sensitive_value not in formatted_traceback

    mock_session.assert_not_called()


def test_native_requests_default_headers_are_preserved(
    mock_session_send,
):

    with requests.Session() as native_session:
        expected_headers = dict(native_session.headers)

    with HttpClient("https://example.com") as client:
        client.get("/health")

    prepared_request = mock_session_send.call_args.args[1]

    assert dict(prepared_request.headers) == expected_headers
    mock_session_send.assert_called_once()


def test_per_request_headers_work_without_custom_session_defaults(
    mock_session_send,
):

    with HttpClient("https://example.com") as client:
        client.get(
            "/health",
            headers={"X-Request-ID": "request-only"},
        )

    prepared_request = mock_session_send.call_args.args[1]

    assert prepared_request.headers["X-Request-ID"] == (
        "request-only"
    )
    assert prepared_request.headers["Accept"] == "*/*"
    assert "X-Environment" not in prepared_request.headers
    mock_session_send.assert_called_once()


def test_per_request_headers_do_not_persist_between_requests(
    mock_session_send,
):

    with HttpClient(
        "https://example.com",
        default_headers={"X-Environment": "staging"},
    ) as client:

        client.get(
            "/first",
            headers={"X-Request-ID": "first-request"},
        )
        client.get("/second")

    first_request = mock_session_send.call_args_list[0].args[1]
    second_request = mock_session_send.call_args_list[1].args[1]

    assert (
        first_request.headers["X-Request-ID"]
        == "first-request"
    )
    assert "X-Request-ID" not in second_request.headers
    assert (
        second_request.headers["X-Environment"]
        == "staging"
    )
    assert mock_session_send.call_count == 2


def test_headers_are_isolated_between_client_instances(
    mock_session_send,
):

    with HttpClient(
        "https://example.com",
        default_headers={"X-Client": "first"},
    ) as first_client:

        first_client.get(
            "/health",
            headers={"X-Request-ID": "first-only"},
        )

    with HttpClient(
        "https://example.com",
        default_headers={"X-Client": "second"},
    ) as second_client:

        second_client.get("/health")

    first_request = mock_session_send.call_args_list[0].args[1]
    second_request = mock_session_send.call_args_list[1].args[1]

    assert first_request.headers["X-Client"] == "first"
    assert second_request.headers["X-Client"] == "second"
    assert "X-Request-ID" not in second_request.headers
    assert mock_session_send.call_count == 2


def test_caller_header_dictionaries_remain_unchanged(
    mock_session_send,
):

    default_headers = {
        "X-Environment": "staging",
    }
    request_headers = {
        "X-Request-ID": "request-001",
    }
    original_default_headers = default_headers.copy()
    original_request_headers = request_headers.copy()

    with HttpClient(
        "https://example.com",
        default_headers=default_headers,
    ) as client:

        client.get("/health", headers=request_headers)

    assert default_headers == original_default_headers
    assert request_headers == original_request_headers
    mock_session_send.assert_called_once()


def test_default_headers_are_copied_at_client_creation(
    mock_session_send,
):

    default_headers = {
        "X-Environment": "staging",
    }

    with HttpClient(
        "https://example.com",
        default_headers=default_headers,
    ) as client:

        default_headers["X-Environment"] = "production"
        default_headers["X-New-Header"] = "late"
        client.get("/health")

    prepared_request = mock_session_send.call_args.args[1]

    assert prepared_request.headers["X-Environment"] == (
        "staging"
    )
    assert "X-New-Header" not in prepared_request.headers
    mock_session_send.assert_called_once()


def test_empty_default_and_request_headers_are_supported(
    mock_session,
):

    mock_session.return_value.headers = (
        requests.structures.CaseInsensitiveDict()
    )

    with HttpClient(
        "https://example.com",
        default_headers={},
    ) as client:

        client.get("/health", headers={})

    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "https://example.com/health",
        timeout=5.0,
        headers={},
    )


def test_valid_empty_latin1_and_internal_tab_values_are_prepared(
    mock_session_send,
):

    with HttpClient("https://example.com") as client:
        client.get(
            "/health",
            headers={
                "X-Empty": "",
                "X-Latin1": "caf\u00e9",
                "X-Tab": "left\tright",
            },
        )

    prepared_request = mock_session_send.call_args.args[1]

    assert prepared_request.headers["X-Empty"] == ""
    assert prepared_request.headers["X-Latin1"] == "caf\u00e9"
    assert prepared_request.headers["X-Tab"] == "left\tright"
    mock_session_send.assert_called_once()


@pytest.mark.parametrize(
    "headers",
    [
        pytest.param([], id="empty-list"),
        pytest.param((), id="empty-tuple"),
        pytest.param("", id="empty-string"),
        pytest.param("headers", id="string"),
        pytest.param(0, id="zero"),
        pytest.param(False, id="false"),
        pytest.param(set(), id="empty-set"),
    ],
)
def test_invalid_default_header_containers_are_rejected(
    mock_session,
    headers,
):

    with pytest.raises(TypeError):
        HttpClient(
            "https://example.com",
            default_headers=headers,
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "headers",
    [
        pytest.param([], id="empty-list"),
        pytest.param((), id="empty-tuple"),
        pytest.param("", id="empty-string"),
        pytest.param("headers", id="string"),
        pytest.param(0, id="zero"),
        pytest.param(False, id="false"),
        pytest.param(set(), id="empty-set"),
    ],
)
def test_invalid_request_header_containers_are_rejected(
    mock_session,
    headers,
):

    with HttpClient("https://example.com") as client:

        with pytest.raises(TypeError):
            client.get("/health", headers=headers)

    mock_session.return_value.request.assert_not_called()


@pytest.mark.parametrize(
    "header_name",
    [
        pytest.param(None, id="none"),
        pytest.param(123, id="integer"),
        pytest.param(True, id="boolean"),
    ],
)
def test_invalid_default_header_name_types_are_rejected(
    mock_session,
    header_name,
):

    with pytest.raises(TypeError):
        HttpClient(
            "https://example.com",
            default_headers={header_name: "value"},
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "headers",
    [
        pytest.param(
            {"X-Test": 123},
            id="integer-value",
        ),
        pytest.param(
            {"X-Test": None},
            id="none-value",
        ),
    ],
)
def test_invalid_default_header_value_types_are_rejected(
    mock_session,
    headers,
):

    with pytest.raises(TypeError):
        HttpClient(
            "https://example.com",
            default_headers=headers,
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "header_name",
    [
        pytest.param(None, id="none"),
        pytest.param(123, id="integer"),
        pytest.param(True, id="boolean"),
    ],
)
def test_invalid_request_header_name_types_are_rejected(
    mock_session,
    header_name,
):

    with HttpClient("https://example.com") as client:

        with pytest.raises(TypeError):
            client.get(
                "/health",
                headers={header_name: "value"},
            )

    mock_session.return_value.request.assert_not_called()


@pytest.mark.parametrize(
    "header_name",
    [
        pytest.param("X Test", id="space"),
        pytest.param("", id="empty"),
        pytest.param("X:Test", id="colon"),
        pytest.param("X\nTest", id="newline"),
    ],
)
def test_invalid_request_header_names_are_rejected_before_get(
    mock_session,
    header_name,
):

    with HttpClient("https://example.com") as client:

        with pytest.raises(ValueError):
            client.get(
                "/health",
                headers={header_name: "value"},
            )

    mock_session.return_value.request.assert_not_called()


@pytest.mark.parametrize(
    "header_value",
    [
        pytest.param("\x00", id="null"),
        pytest.param("\x01", id="start-of-heading"),
        pytest.param("\x1f", id="unit-separator"),
        pytest.param("\r", id="carriage-return"),
        pytest.param("\n", id="line-feed"),
        pytest.param("\x7f", id="delete"),
    ],
)
def test_prohibited_default_header_controls_are_rejected(
    mock_session,
    header_value,
):

    with pytest.raises(ValueError):
        HttpClient(
            "https://example.com",
            default_headers={"X-Test": header_value},
        )

    mock_session.assert_not_called()


@pytest.mark.parametrize(
    "header_value",
    [
        pytest.param("\x00", id="null"),
        pytest.param("\x01", id="start-of-heading"),
        pytest.param("\x1f", id="unit-separator"),
        pytest.param("\r", id="carriage-return"),
        pytest.param("\n", id="line-feed"),
        pytest.param("\x7f", id="delete"),
    ],
)
def test_prohibited_request_header_controls_are_rejected_before_get(
    mock_session,
    header_value,
):

    with HttpClient("https://example.com") as client:

        with pytest.raises(ValueError):
            client.get(
                "/health",
                headers={"X-Test": header_value},
            )

    mock_session.return_value.request.assert_not_called()


def test_invalid_request_header_encoding_is_rejected_before_get(
    mock_session,
):

    with HttpClient("https://example.com") as client:

        with pytest.raises(ValueError):
            client.get(
                "/health",
                headers={"X-Test": "unsupported-\u2603"},
            )

    mock_session.return_value.request.assert_not_called()


def test_duplicate_request_headers_are_rejected_before_get(
    mock_session,
):

    with HttpClient("https://example.com") as client:

        with pytest.raises(ValueError):
            client.get(
                "/health",
                headers={
                    "Accept": "application/json",
                    "accept": "text/plain",
                },
            )

    mock_session.return_value.request.assert_not_called()


@pytest.mark.parametrize(
    "native_exception, framework_exception, expected_message",
    [
        pytest.param(
            requests.exceptions.ConnectTimeout,
            HttpConnectTimeoutError,
            "HTTP connection timed out",
            id="connect-timeout",
        ),
        pytest.param(
            requests.exceptions.ReadTimeout,
            HttpReadTimeoutError,
            "HTTP read timed out",
            id="read-timeout",
        ),
        pytest.param(
            requests.exceptions.SSLError,
            HttpSSLError,
            "HTTP SSL/TLS failure",
            id="ssl-error",
        ),
        pytest.param(
            requests.exceptions.ConnectionError,
            HttpConnectionError,
            "HTTP connection failed",
            id="connection-error",
        ),
        pytest.param(
            requests.exceptions.Timeout,
            HttpTimeoutError,
            "HTTP request timed out",
            id="timeout",
        ),
    ],
)
def test_transport_exception_is_translated(
    mock_session,
    native_exception,
    framework_exception,
    expected_message,
):
    original_error = native_exception(
        "https://user:simulated-password@example.test/path"
        "?access_token=simulated-secret-token"
    )
    mock_session.return_value.request.side_effect = original_error

    with HttpClient("https://example.com") as client:
        with pytest.raises(framework_exception) as exc_info:
            client.get("/health")

    assert type(exc_info.value) is framework_exception
    assert str(exc_info.value) == expected_message
    assert exc_info.value.__cause__ is original_error
    mock_session.return_value.request.assert_called_once()


@pytest.mark.parametrize(
    "native_exception",
    [
        pytest.param(
            requests.exceptions.HTTPError,
            id="http-error",
        ),
        pytest.param(
            requests.exceptions.RequestException,
            id="request-exception",
        ),
        pytest.param(
            requests.exceptions.InvalidURL,
            id="invalid-url",
        ),
        pytest.param(
            requests.exceptions.TooManyRedirects,
            id="too-many-redirects",
        ),
        pytest.param(
            requests.exceptions.ChunkedEncodingError,
            id="chunked-encoding-error",
        ),
    ],
)
def test_unsupported_request_exception_is_not_translated(
    mock_session,
    native_exception,
):
    original_error = native_exception("simulated unsupported diagnostic")
    mock_session.return_value.request.side_effect = original_error

    with HttpClient("https://example.com") as client:
        with pytest.raises(native_exception) as exc_info:
            client.get("/health")

    assert exc_info.value is original_error
    mock_session.return_value.request.assert_called_once()


@pytest.mark.parametrize(
    "child, parent, expected",
    [
        pytest.param(
            HttpTransportError,
            Exception,
            True,
            id="transport-error-is-exception",
        ),
        pytest.param(
            HttpTimeoutError,
            HttpTransportError,
            True,
            id="timeout-is-transport-error",
        ),
        pytest.param(
            HttpConnectionError,
            HttpTransportError,
            True,
            id="connection-is-transport-error",
        ),
        pytest.param(
            HttpConnectTimeoutError,
            HttpTimeoutError,
            True,
            id="connect-timeout-is-timeout",
        ),
        pytest.param(
            HttpReadTimeoutError,
            HttpTimeoutError,
            True,
            id="read-timeout-is-timeout",
        ),
        pytest.param(
            HttpSSLError,
            HttpConnectionError,
            True,
            id="ssl-is-connection-error",
        ),
        pytest.param(
            HttpConnectTimeoutError,
            HttpConnectionError,
            False,
            id="connect-timeout-is-not-connection-error",
        ),
        pytest.param(
            HttpReadTimeoutError,
            HttpConnectionError,
            False,
            id="read-timeout-is-not-connection-error",
        ),
        pytest.param(
            HttpSSLError,
            HttpTimeoutError,
            False,
            id="ssl-is-not-timeout",
        ),
    ],
)
def test_framework_exception_inheritance(
    child,
    parent,
    expected,
):
    assert issubclass(child, parent) is expected


@pytest.mark.parametrize(
    "native_exception, framework_exception, expected_message, request_options, expected_kwargs",
    [
        pytest.param(
            requests.exceptions.ReadTimeout,
            HttpReadTimeoutError,
            "HTTP read timed out",
            {"headers": {"X-Request-ID": "lesson-3-2-7"}},
            {
                "timeout": 5.0,
                "headers": {"X-Request-ID": "lesson-3-2-7"},
            },
            id="with-per-request-headers",
        ),
        pytest.param(
            requests.exceptions.ConnectTimeout,
            HttpConnectTimeoutError,
            "HTTP connection timed out",
            {"timeout": (1, 3)},
            {"timeout": (1, 3)},
            id="with-timeout-override",
        ),
    ],
)
def test_transport_exception_is_translated_with_request_options(
    mock_session,
    native_exception,
    framework_exception,
    expected_message,
    request_options,
    expected_kwargs,
):
    original_error = native_exception(
        "https://user:simulated-password@example.test/path"
        "?access_token=simulated-secret-token"
    )
    mock_session.return_value.request.side_effect = original_error

    with HttpClient("https://example.com") as client:
        with pytest.raises(framework_exception) as exc_info:
            client.get("/health", **request_options)

    assert type(exc_info.value) is framework_exception
    assert str(exc_info.value) == expected_message
    assert exc_info.value.__cause__ is original_error
    mock_session.return_value.request.assert_called_once_with(
        "GET",
        "https://example.com/health",
        **expected_kwargs,
    )


@pytest.mark.parametrize(
    "native_exception, framework_exception, expected_message",
    [
        pytest.param(
            requests.exceptions.ConnectTimeout,
            HttpConnectTimeoutError,
            "HTTP connection timed out",
            id="connect-timeout",
        ),
        pytest.param(
            requests.exceptions.ReadTimeout,
            HttpReadTimeoutError,
            "HTTP read timed out",
            id="read-timeout",
        ),
        pytest.param(
            requests.exceptions.SSLError,
            HttpSSLError,
            "HTTP SSL/TLS failure",
            id="ssl-error",
        ),
        pytest.param(
            requests.exceptions.ConnectionError,
            HttpConnectionError,
            "HTTP connection failed",
            id="connection-error",
        ),
        pytest.param(
            requests.exceptions.Timeout,
            HttpTimeoutError,
            "HTTP request timed out",
            id="timeout",
        ),
    ],
)
def test_client_recovers_after_transport_failure_without_retry_or_early_close(
    mock_session,
    native_exception,
    framework_exception,
    expected_message,
):
    original_error = native_exception("simulated transport failure")
    expected_response = requests.Response()
    mock_session.return_value.request.side_effect = [
        original_error,
        expected_response,
    ]

    with HttpClient("https://example.com") as client:
        with pytest.raises(framework_exception) as exc_info:
            client.get("/health")

        assert type(exc_info.value) is framework_exception
        assert str(exc_info.value) == expected_message
        assert exc_info.value.__cause__ is original_error
        mock_session.return_value.request.assert_called_once()
        mock_session.return_value.close.assert_not_called()

        response = client.get("/health")
        assert response is expected_response
        assert mock_session.return_value.request.call_count == 2

    mock_session.return_value.close.assert_called_once_with()


def test_context_manager_closes_after_translated_exception_escapes(
    mock_session,
):
    original_error = requests.exceptions.ReadTimeout(
        "simulated transport failure"
    )
    mock_session.return_value.request.side_effect = original_error

    with pytest.raises(HttpReadTimeoutError) as exc_info:
        with HttpClient("https://example.com") as client:
            client.get("/health")

    assert type(exc_info.value) is HttpReadTimeoutError
    assert str(exc_info.value) == "HTTP read timed out"
    assert exc_info.value.__cause__ is original_error
    mock_session.return_value.request.assert_called_once()
    mock_session.return_value.close.assert_called_once_with()


@pytest.mark.parametrize(
    "native_exception",
    [
        pytest.param(ValueError, id="value-error"),
        pytest.param(RuntimeError, id="runtime-error"),
    ],
)
def test_unexpected_non_requests_exception_propagates_unchanged(
    mock_session,
    native_exception,
):
    original_error = native_exception("simulated unexpected failure")
    mock_session.return_value.request.side_effect = original_error

    with HttpClient("https://example.com") as client:
        with pytest.raises(native_exception) as exc_info:
            client.get("/health")

    assert exc_info.value is original_error
    mock_session.return_value.request.assert_called_once()


def test_default_session_factory_is_resolved_at_construction(
    monkeypatch,
):

    session = Mock()
    session.headers = Mock()
    session_factory = Mock(return_value=session)
    monkeypatch.setattr(
        "exercises.api_testing.http_client.requests.Session",
        session_factory,
    )

    with HttpClient("https://example.com") as client:
        assert isinstance(client, HttpClient)

    session_factory.assert_called_once_with()
    session.close.assert_called_once_with()


def test_injected_mock_session_factory_needs_no_session_patch():

    session = Mock()
    session.headers = Mock()
    session_factory = Mock(return_value=session)

    with HttpClient(
        "https://example.com",
        session_factory=session_factory,
    ) as client:
        assert isinstance(client, HttpClient)

    session_factory.assert_called_once_with()
    session.close.assert_called_once_with()


def test_session_factory_is_invoked_once_per_client():

    session = Mock()
    session.headers = Mock()
    session_factory = Mock(return_value=session)

    client = HttpClient(
        "https://example.com",
        session_factory=session_factory,
    )

    session_factory.assert_called_once_with()
    client.close()


def test_falsey_callable_session_factory_is_used():

    session = Mock()
    session.headers = Mock()

    class FalseyFactory:

        def __call__(self):
            return session

        def __bool__(self):
            return False

    session_factory = FalseyFactory()
    client = HttpClient(
        "https://example.com",
        session_factory=session_factory,
    )

    assert client._session is session
    client.close()
    session.close.assert_called_once_with()


def test_non_callable_session_factory_is_rejected():

    session_constructor = Mock()
    invalid_factory: Any = object()

    with patch(
        "exercises.api_testing.http_client.requests.Session",
        session_constructor,
    ):
        with pytest.raises(
            TypeError,
            match="session_factory must be callable",
        ):
            HttpClient(
                "https://example.com",
                session_factory=invalid_factory,
            )

    session_constructor.assert_not_called()


@pytest.mark.parametrize(
    "base_url, options, error_type, message",
    [
        pytest.param(
            "ftp://example.com",
            {},
            ValueError,
            "Base URL must use HTTP or HTTPS",
            id="base-url",
        ),
        pytest.param(
            "https://example.com",
            {"timeout": 0},
            ValueError,
            "timeout must be a positive finite number",
            id="timeout",
        ),
        pytest.param(
            "https://example.com",
            {"verify_ssl": 1},
            TypeError,
            "verify_ssl must be a Boolean",
            id="verify-ssl",
        ),
        pytest.param(
            "https://example.com",
            {"default_headers": {"Bad Header": "value"}},
            ValueError,
            "Invalid HTTP header name",
            id="default-headers",
        ),
    ],
)
def test_configuration_validation_precedes_session_factory(
    base_url,
    options,
    error_type,
    message,
):

    session_factory = Mock()

    with pytest.raises(error_type, match=message):
        HttpClient(
            base_url,
            session_factory=session_factory,
            **options,
        )

    session_factory.assert_not_called()


def test_session_factory_exception_propagates_unchanged():

    expected_error = RuntimeError("session creation failed")
    session_factory = Mock(side_effect=expected_error)

    with pytest.raises(RuntimeError) as exc_info:
        HttpClient(
            "https://example.com",
            session_factory=session_factory,
        )

    assert exc_info.value is expected_error
    session_factory.assert_called_once_with()


def test_injected_session_receives_request_options():

    session = Mock()
    session.headers = Mock()
    session_factory = Mock(return_value=session)

    with HttpClient(
        "https://example.com/api",
        timeout=7,
        session_factory=session_factory,
    ) as client:
        client.get(
            "/health",
            headers={"X-Request-ID": "injected"},
            timeout=(1, 2),
        )

    session.request.assert_called_once_with(
        "GET",
        "https://example.com/api/health",
        timeout=(1, 2),
        headers={"X-Request-ID": "injected"},
    )


def test_injected_session_transport_exception_is_translated():

    session = Mock()
    session.headers = Mock()
    original_error = requests.exceptions.ReadTimeout(
        "simulated read timeout"
    )
    session.request.side_effect = original_error

    with HttpClient(
        "https://example.com",
        session_factory=lambda: session,
    ) as client:
        with pytest.raises(HttpReadTimeoutError) as exc_info:
            client.get("/health")

    assert exc_info.value.__cause__ is original_error
    session.close.assert_called_once_with()


def test_injected_session_context_manager_closes_on_exit():

    session = Mock()
    session.headers = Mock()
    client = HttpClient(
        "https://example.com",
        session_factory=lambda: session,
    )

    with client:
        pass

    session.close.assert_called_once_with()


def test_injected_session_close_is_idempotent():

    session = Mock()
    session.headers = Mock()
    client = HttpClient(
        "https://example.com",
        session_factory=lambda: session,
    )

    client.close()
    client.close()

    session.close.assert_called_once_with()


def test_from_configuration_forwards_session_factory(
    valid_api_configuration,
):

    session = Mock()
    session.headers = Mock()
    session_factory = Mock(return_value=session)

    with HttpClient.from_configuration(
        valid_api_configuration,
        session_factory=session_factory,
    ) as client:
        assert isinstance(client, HttpClient)

    session_factory.assert_called_once_with()
    session.close.assert_called_once_with()


def test_real_sessions_created_by_factory_are_isolated():

    sessions = []

    def create_session():
        session = requests.Session()
        sessions.append(session)
        return session

    first_client = HttpClient(
        "https://example.com",
        default_headers={"X-Client": "first"},
        session_factory=create_session,
    )
    second_client = HttpClient(
        "https://example.com",
        default_headers={"X-Client": "second"},
        session_factory=create_session,
    )

    try:
        first_session, second_session = sessions
        assert first_session is not second_session

        first_session.cookies.set("client", "first")
        second_session.cookies.set("client", "second")

        first_request = first_session.prepare_request(
            requests.Request("GET", "https://example.com/")
        )
        second_request = second_session.prepare_request(
            requests.Request("GET", "https://example.com/")
        )

        assert first_request.headers["X-Client"] == "first"
        assert second_request.headers["X-Client"] == "second"
        assert first_request.headers["Cookie"] == "client=first"
        assert second_request.headers["Cookie"] == "client=second"
    finally:
        first_client.close()
        second_client.close()
