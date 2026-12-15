import traceback
from unittest.mock import Mock, patch

import pytest
import requests

from exercises.api_testing.authentication import (
    ApiKeyAuthStrategy,
    BasicAuthStrategy,
    BearerTokenAuthStrategy,
)
from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import (
    HttpConnectionError,
    HttpConnectTimeoutError,
    HttpReadTimeoutError,
    HttpSSLError,
    HttpTimeoutError,
    HttpTransportError,
)
from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
)
from exercises.file_handling.secret_value import SecretValue
from exercises.file_handling.unified_configuration_loader import (
    load_unified_configuration,
)
from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
)


@pytest.fixture(autouse=True)
def isolate_authentication_test_environment(monkeypatch):
    def reject_real_transport(*args, **kwargs):
        pytest.fail(
            "Unexpected real HTTP transport in authentication test",
            pytrace=False,
        )

    monkeypatch.setattr(
        "requests.adapters.HTTPAdapter.send",
        reject_real_transport,
    )

    monkeypatch.setattr(
        "requests.sessions.get_netrc_auth",
        lambda *args, **kwargs: None,
    )


@pytest.fixture
def prepared_sends():
    with patch(
        "requests.sessions.Session.send",
        autospec=True,
        return_value=requests.Response(),
    ) as send:
        yield send


def prepared_request(send_mock, index: int = 0):
    return send_mock.call_args_list[index].args[1]


@pytest.mark.parametrize(
    "strategy, expected_header, expected_value",
    [
        pytest.param(
            BasicAuthStrategy(
                SecretValue("qa-user"),
                SecretValue("synthetic-password"),
            ),
            "Authorization",
            "Basic cWEtdXNlcjpzeW50aGV0aWMtcGFzc3dvcmQ=",
            id="basic",
        ),
        pytest.param(
            ApiKeyAuthStrategy(
                SecretValue("synthetic-api-key"),
                header_name="X-Client-Key",
            ),
            "X-Client-Key",
            "synthetic-api-key",
            id="api-key",
        ),
        pytest.param(
            BearerTokenAuthStrategy(
                SecretValue("synthetic-bearer-token")
            ),
            "Authorization",
            "Bearer synthetic-bearer-token",
            id="bearer",
        ),
    ],
)
def test_injected_strategy_authenticates_request(
    prepared_sends,
    strategy,
    expected_header,
    expected_value,
):
    with HttpClient(
        "https://example.test",
        authentication_strategy=strategy,
    ) as client:
        client.get("/resource", params={"page": 2})

    request = prepared_request(prepared_sends)
    assert request.url == "https://example.test/resource?page=2"
    assert request.headers[expected_header] == expected_value
    assert prepared_sends.call_args.kwargs["allow_redirects"] is False
    assert prepared_sends.call_args.kwargs["verify"] is True


@pytest.mark.parametrize(
    "strategy, headers",
    [
        pytest.param(
            BearerTokenAuthStrategy(SecretValue("synthetic-token")),
            {"aUtHoRiZaTiOn": "manual"},
            id="authorization-case-insensitive",
        ),
        pytest.param(
            ApiKeyAuthStrategy(
                SecretValue("synthetic-key"),
                header_name="X-Api-Key",
            ),
            {"x-API-key": "manual"},
            id="api-key-case-insensitive",
        ),
    ],
)
def test_strategy_header_collisions_are_rejected(
    prepared_sends,
    strategy,
    headers,
):
    with HttpClient(
        "https://example.test",
        authentication_strategy=strategy,
    ) as client:
        original_headers = headers.copy()
        with pytest.raises(ValueError, match="conflicts"):
            client.get("/resource", headers=headers)

    assert headers == original_headers
    prepared_sends.assert_not_called()


def test_default_strategy_header_collision_rejected_before_session_creation():
    session_factory = Mock()
    strategy = BearerTokenAuthStrategy(
        SecretValue("synthetic-token")
    )

    with pytest.raises(ValueError, match="conflicts"):
        HttpClient(
            "https://example.test",
            default_headers={"AUTHORIZATION": "manual"},
            authentication_strategy=strategy,
            session_factory=session_factory,
        )

    session_factory.assert_not_called()


def test_session_auth_is_overridden_without_netrc_lookup(
    prepared_sends,
    monkeypatch,
):
    ambient_auth = requests.auth.HTTPBasicAuth(
        "ambient-user",
        "ambient-password",
    )
    session = requests.Session()
    session.auth = ambient_auth

    def reject_netrc(*args, **kwargs):
        pytest.fail(
            f"Configured authentication attempted netrc lookup: "
            f"{args!r}, {kwargs!r}"
        )

    monkeypatch.setattr(
        "requests.sessions.get_netrc_auth",
        reject_netrc,
    )
    strategy = BearerTokenAuthStrategy(
        SecretValue("synthetic-configured-token")
    )

    with HttpClient(
        "https://example.test",
        authentication_strategy=strategy,
        session_factory=lambda: session,
    ) as client:
        client.get("/resource")

    request = prepared_request(prepared_sends)
    assert request.headers["Authorization"] == (
        "Bearer synthetic-configured-token"
    )
    assert "ambient-user" not in request.headers["Authorization"]


def test_ambient_session_authorization_header_is_rejected_and_closed():
    session = requests.Session()
    session.headers["authorization"] = "Basic ambient"
    close_session = Mock(wraps=session.close)
    session.close = close_session

    with pytest.raises(ValueError, match="conflicts"):
        HttpClient(
            "https://example.test",
            authentication_strategy=ApiKeyAuthStrategy(
                SecretValue("synthetic-key")
            ),
            session_factory=lambda: session,
        )

    close_session.assert_called_once()


def test_api_key_strategy_suppresses_ambient_session_auth(
    prepared_sends,
):
    session = requests.Session()
    session.auth = requests.auth.HTTPBasicAuth(
        "ambient-user",
        "ambient-password",
    )

    with HttpClient(
        "https://example.test",
        authentication_strategy=ApiKeyAuthStrategy(
            SecretValue("synthetic-api-key")
        ),
        session_factory=lambda: session,
    ) as client:
        client.get("/resource")

    request = prepared_request(prepared_sends)
    assert request.headers["X-API-Key"] == "synthetic-api-key"
    assert "Authorization" not in request.headers


def test_authentication_headers_do_not_persist_in_session_defaults(
    prepared_sends,
):
    session = requests.Session()
    strategy = ApiKeyAuthStrategy(
        SecretValue("synthetic-api-key"),
    )

    with HttpClient(
        "https://example.test",
        authentication_strategy=strategy,
        session_factory=lambda: session,
    ) as client:
        client.get("/first")
        client.get("/second")

        assert "X-API-Key" not in session.headers

    assert prepared_request(prepared_sends, 0).headers["X-API-Key"] == (
        "synthetic-api-key"
    )
    assert prepared_request(prepared_sends, 1).headers["X-API-Key"] == (
        "synthetic-api-key"
    )


def test_authentication_is_isolated_between_client_instances(
    prepared_sends,
):
    with HttpClient(
        "https://example.test",
        authentication_strategy=BearerTokenAuthStrategy(
            SecretValue("synthetic-first-token")
        ),
    ) as first:
        first.get("/resource")

    with HttpClient("https://example.test") as unauthenticated:
        unauthenticated.get("/resource")

    first_request = prepared_request(prepared_sends, 0)
    unauthenticated_request = prepared_request(prepared_sends, 1)

    assert first_request.headers["Authorization"] == (
        "Bearer synthetic-first-token"
    )
    assert "Authorization" not in unauthenticated_request.headers
    assert prepared_sends.call_args_list[1].kwargs["allow_redirects"] is True


def api_configuration():
    return {
        "api": {
            "base_url": "https://example.test/api",
            "timeout": 12,
            "verify_ssl": True,
        },
    }


@pytest.mark.parametrize(
    "authentication, expected_header, expected_value",
    [
        pytest.param(
            {
                "mode": "basic",
                "username_credential_name": "QA_USERNAME",
                "password_credential_name": "QA_PASSWORD",
            },
            "Authorization",
            "Basic cWEtdXNlcjpzeW50aGV0aWMtcGFzc3dvcmQ=",
            id="basic",
        ),
        pytest.param(
            {
                "mode": "api_key",
                "credential_name": "QA_API_KEY",
                "header_name": "X-API-Key",
            },
            "X-API-Key",
            "synthetic-api-key",
            id="api-key",
        ),
        pytest.param(
            {
                "mode": "bearer",
                "credential_name": "QA_BEARER_TOKEN",
            },
            "Authorization",
            "Bearer synthetic-bearer-token",
            id="bearer",
        ),
    ],
)
def test_from_configuration_selects_authentication_strategy(
    prepared_sends,
    tmp_path,
    authentication,
    expected_header,
    expected_value,
):
    credentials = {
        "QA_USERNAME": "qa-user",
        "QA_PASSWORD": "synthetic-password",
        "QA_API_KEY": "synthetic-api-key",
        "QA_BEARER_TOKEN": "synthetic-bearer-token",
    }
    configuration = api_configuration()
    configuration["api"]["authentication"] = authentication

    with HttpClient.from_configuration(
        configuration,
        env_path=tmp_path / ".env",
        process_environment=credentials,
    ) as client:
        client.get("/resource")

    request = prepared_request(prepared_sends)
    assert request.url == "https://example.test/api/resource"
    assert request.headers[expected_header] == expected_value
    assert prepared_sends.call_args.kwargs["allow_redirects"] is False


@pytest.mark.parametrize(
    "authentication",
    [
        {"mode": "none"},
        None,
    ],
)
def test_configuration_supports_no_authentication(
    prepared_sends,
    authentication,
):
    configuration = api_configuration()
    if authentication is not None:
        configuration["api"]["authentication"] = authentication

    with HttpClient.from_configuration(configuration) as client:
        client.get("/resource")

    assert "Authorization" not in prepared_request(
        prepared_sends
    ).headers
    assert "X-API-Key" not in prepared_request(
        prepared_sends
    ).headers
    assert prepared_sends.call_args.kwargs["allow_redirects"] is True


def test_unified_configuration_accepts_authentication_override(
    prepared_sends,
    tmp_path,
):
    env_path = tmp_path / ".env"
    environment = {"QA_BEARER_TOKEN": "synthetic-unified-token"}
    configuration = load_unified_configuration(
        "staging",
        env_path=env_path,
        process_environment=environment,
        runtime_overrides={
            "api": {
                "authentication": {
                    "mode": "bearer",
                    "credential_name": "QA_BEARER_TOKEN",
                },
            },
        },
    )

    with HttpClient.from_configuration(
        configuration,
        env_path=env_path,
        process_environment=environment,
    ) as client:
        client.get("/resource")

    assert prepared_request(prepared_sends).headers["Authorization"] == (
        "Bearer synthetic-unified-token"
    )


@pytest.mark.parametrize(
    "dotenv_value, process_environment, expected",
    [
        ("synthetic-file-key", {"QA_API_KEY": "synthetic-process-key"},
         "synthetic-process-key"),
        ("synthetic-file-key", {}, "synthetic-file-key"),
    ],
)
def test_authentication_uses_existing_credential_precedence(
    prepared_sends,
    tmp_path,
    dotenv_value,
    process_environment,
    expected,
):
    env_path = tmp_path / ".env"
    env_path.write_text(
        f"QA_API_KEY={dotenv_value}\n",
        encoding="utf-8",
    )
    configuration = api_configuration()
    configuration["api"]["authentication"] = {
        "mode": "api_key",
        "credential_name": "QA_API_KEY",
    }

    with HttpClient.from_configuration(
        configuration,
        env_path=env_path,
        process_environment=process_environment,
    ) as client:
        client.get("/resource")

    assert prepared_request(prepared_sends).headers["X-API-Key"] == (
        expected
    )


def test_missing_configured_credential_fails_before_session_creation(
    tmp_path,
):
    session_factory = Mock()
    configuration = api_configuration()
    configuration["api"]["authentication"] = {
        "mode": "bearer",
        "credential_name": "QA_MISSING_TOKEN",
    }

    with pytest.raises(EnvironmentVariableError, match="is missing"):
        HttpClient.from_configuration(
            configuration,
            session_factory=session_factory,
            env_path=tmp_path / ".env",
            process_environment={},
        )

    session_factory.assert_not_called()


@pytest.mark.parametrize(
    "authentication",
    [
        {"mode": "oauth"},
        {"mode": "bearer", "token": "synthetic-plaintext-token"},
        {"mode": "api_key", "credential_name": "bad-name"},
        {
            "mode": "basic",
            "username_credential_name": "QA_USER",
        },
    ],
)
def test_invalid_authentication_configuration_is_rejected(
    authentication,
    tmp_path,
):
    configuration = api_configuration()
    configuration["api"]["authentication"] = authentication

    with pytest.raises(ConfigurationError):
        HttpClient.from_configuration(
            configuration,
            env_path=tmp_path / ".env",
            process_environment={},
        )


def test_unsupported_mode_error_does_not_echo_mode_value():
    sensitive_value = "synthetic-secret"
    configuration = api_configuration()
    configuration["api"]["authentication"] = {
        "mode": sensitive_value,
    }

    with pytest.raises(ConfigurationError) as exc_info:
        HttpClient.from_configuration(configuration)

    assert sensitive_value not in str(exc_info.value)


def test_malformed_configured_credential_is_redacted(
    tmp_path,
):
    secret = "synthetic malformed token"
    configuration = api_configuration()
    configuration["api"]["authentication"] = {
        "mode": "bearer",
        "credential_name": "QA_BEARER_TOKEN",
    }
    env_path = tmp_path / ".env"
    env_path.write_text(
        f"QA_BEARER_TOKEN={secret}\n",
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError) as exc_info:
        HttpClient.from_configuration(
            configuration,
            env_path=env_path,
            process_environment={},
        )

    assert secret not in str(exc_info.value)
    assert exc_info.value.__suppress_context__


def test_manual_headers_are_not_mutated_with_strategy(
    prepared_sends,
):
    defaults = {"X-Environment": "test"}
    request_headers = {"X-Request-ID": "req-1"}
    original_defaults = defaults.copy()
    original_request_headers = request_headers.copy()

    with HttpClient(
        "https://example.test",
        default_headers=defaults,
        authentication_strategy=BearerTokenAuthStrategy(
            SecretValue("synthetic-token")
        ),
    ) as client:
        client.get("/resource", headers=request_headers)

    assert defaults == original_defaults
    assert request_headers == original_request_headers
    prepared_sends.assert_called_once()


@pytest.fixture
def bearer_strategy():
    return BearerTokenAuthStrategy(SecretValue("synthetic-transport-token"))


@pytest.mark.parametrize(
    ("url", "options", "error_type", "message"),
    [
        ("http://example.test", {}, ValueError, "requires HTTPS"),
        ("http://127.0.0.1", {}, ValueError, "requires HTTPS"),
        ("http://192.0.2.10", {"allow_insecure_loopback": True}, ValueError, "requires HTTPS"),
        ("http://localhost", {"allow_insecure_loopback": True}, ValueError, "requires HTTPS"),
        (
            "http://127.0.0.1.example.test", {"allow_insecure_loopback": True},
            ValueError, "requires HTTPS",
        ),
        ("https://example.test", {"verify_ssl": False}, ValueError, "verify_ssl=True"),
        (
            "http://127.0.0.1", {"allow_insecure_loopback": True, "verify_ssl": False},
            ValueError, "verify_ssl=True",
        ),
        ("https://example.test", {"allow_insecure_loopback": 1}, TypeError, "must be a Boolean"),
    ],
)
def test_authenticated_transport_policy_rejects_before_session_creation(
    bearer_strategy, url, options, error_type, message
):
    factory = Mock()
    with pytest.raises(error_type, match=message):
        HttpClient(url, authentication_strategy=bearer_strategy, session_factory=factory, **options)
    factory.assert_not_called()


def test_authenticated_client_rejects_malformed_ipv6_url_before_session_creation(bearer_strategy):
    factory = Mock()
    # Python versions may reject this authority during URL parsing or transport validation.
    with pytest.raises(ValueError):
        HttpClient(
            "http://[::1]extra",
            authentication_strategy=bearer_strategy,
            allow_insecure_loopback=True,
            session_factory=factory,
        )
    factory.assert_not_called()


@pytest.mark.parametrize("host", ["127.0.0.2", "[::1]"])
def test_explicit_loopback_exception_accepts_literal_ipv4_and_ipv6(
    prepared_sends, bearer_strategy, host
):
    with HttpClient(
        f"http://{host}:8080",
        authentication_strategy=bearer_strategy,
        allow_insecure_loopback=True,
    ) as client:
        client.get("/resource")

    assert prepared_request(prepared_sends).url == f"http://{host}:8080/resource"
    assert prepared_sends.call_args.kwargs["verify"] is True


@pytest.mark.parametrize(
    ("settings", "message"),
    [
        ({"base_url": "http://example.test", "allow_insecure_loopback": True}, "requires HTTPS"),
        ({"base_url": "http://127.0.0.1"}, "requires HTTPS"),
        ({"verify_ssl": False}, "verify_ssl=True"),
        ({"allow_insecure_loopback": "true"}, "api.allow_insecure_loopback must be bool"),
    ],
)
def test_both_configuration_paths_reject_insecure_authentication(settings, message, tmp_path):
    api = {
        **api_configuration()["api"],
        "authentication": {"mode": "bearer", "credential_name": "QA_BEARER_TOKEN"},
        **settings,
    }
    factory = Mock()
    env_path = tmp_path / ".env"
    with pytest.raises(ConfigurationError, match=message):
        load_unified_configuration(
            "staging", env_path=env_path, process_environment={},
            runtime_overrides={"api": api},
        )
    with pytest.raises(ConfigurationError, match=message):
        HttpClient.from_configuration(
            {"api": api}, env_path=env_path, process_environment={},
            session_factory=factory,
        )
    factory.assert_not_called()


def test_unified_configuration_enables_explicit_loopback_exception(prepared_sends, tmp_path):
    env_path = tmp_path / ".env"
    environment = {"QA_BEARER_TOKEN": "synthetic-loopback-config-token"}
    configuration = load_unified_configuration(
        "staging", env_path=env_path, process_environment=environment,
        runtime_overrides={"api": {
            "base_url": "http://127.0.0.1:8080",
            "allow_insecure_loopback": True,
            "authentication": {"mode": "bearer", "credential_name": "QA_BEARER_TOKEN"},
        }},
    )
    with HttpClient.from_configuration(
        configuration, env_path=env_path, process_environment=environment
    ) as client:
        client.get("/resource")

    assert prepared_request(prepared_sends).url == "http://127.0.0.1:8080/resource"
    assert prepared_sends.call_args.kwargs["verify"] is True


def test_authenticated_client_ignores_environment_proxies_and_ca_bundle(
    prepared_sends, monkeypatch, bearer_strategy
):
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy.example.test:8080")
    monkeypatch.setenv("ALL_PROXY", "http://proxy.example.test:8080")
    monkeypatch.setenv("NO_PROXY", "")
    monkeypatch.setenv("REQUESTS_CA_BUNDLE", "synthetic-untrusted-ca.pem")

    with HttpClient("https://example.test", authentication_strategy=bearer_strategy) as client:
        client.get("/resource")
    with HttpClient("https://example.test") as client:
        client.get("/resource")

    authenticated, legacy = prepared_sends.call_args_list
    assert authenticated.kwargs["proxies"] == {}
    assert authenticated.kwargs["verify"] is True
    assert legacy.kwargs["proxies"]["https"] == "http://proxy.example.test:8080"
    assert legacy.kwargs["verify"] == "synthetic-untrusted-ca.pem"


def test_explicit_session_proxy_is_rejected_and_session_is_closed(bearer_strategy):
    session = requests.Session()
    session.proxies["https"] = "http://proxy.example.test:8080"
    with patch.object(session, "close", wraps=session.close) as close:
        with pytest.raises(ValueError, match="does not allow session proxies"):
            HttpClient(
                "https://example.test", authentication_strategy=bearer_strategy,
                session_factory=lambda: session,
            )
        close.assert_called_once()


def test_later_session_proxy_is_rejected_before_sending(prepared_sends, bearer_strategy):
    session = requests.Session()
    with HttpClient(
        "https://example.test", authentication_strategy=bearer_strategy,
        session_factory=lambda: session,
    ) as client:
        session.proxies["https"] = "http://proxy.example.test:8080"
        with pytest.raises(ValueError, match="does not allow session proxies"):
            client.get("/resource")
    prepared_sends.assert_not_called()


@pytest.mark.parametrize(
    "header", ["hOsT", "pRoXy-AuThOrIzAtIoN", "FoRwArDeD", "X-API-KEY"]
)
def test_authenticated_request_rejects_routing_and_credential_header_conflicts(
    prepared_sends, bearer_strategy, header
):
    with HttpClient("https://example.test", authentication_strategy=bearer_strategy) as client:
        with pytest.raises(ValueError, match="conflicts"):
            client.get("/resource", headers={header: "synthetic-header-value"})
    prepared_sends.assert_not_called()


def test_cross_origin_redirect_does_not_send_or_retain_strategy_credentials(monkeypatch):
    origin = "https://origin.example.test"
    destination = "https://other.example.test/resource"
    marker = "synthetic-redirect-api-key"
    netrc_lookup = Mock()
    monkeypatch.setattr(requests.sessions, "get_netrc_auth", netrc_lookup)

    def redirect(_adapter, request, **kwargs):
        response = requests.Response()
        response.status_code = 302
        response.headers["Location"] = destination
        response.request = request
        response.url = request.url
        response._content = b""
        return response

    strategy = ApiKeyAuthStrategy(SecretValue(marker), header_name="X-Client-Key")
    with patch.object(
        requests.adapters.HTTPAdapter, "send", autospec=True, side_effect=redirect
    ) as adapter_send:
        with HttpClient(origin, authentication_strategy=strategy) as client:
            response = client.get("/resource")

    adapter_send.assert_called_once()
    netrc_lookup.assert_not_called()
    original = adapter_send.call_args.args[1]
    assert original.url == f"{origin}/resource"
    if original.headers.get("X-Client-Key") != marker:
        pytest.fail("The API key was missing from the original request", pytrace=False)
    assert response.status_code == 302
    assert response.history == []
    follow_up = response.next
    assert follow_up is not None
    assert follow_up.url == destination
    if "X-Client-Key" in follow_up.headers:
        pytest.fail("The prepared redirect retained the API key", pytrace=False)


@pytest.mark.parametrize(
    ("native_type", "expected_type", "message"),
    [
        (requests.exceptions.ConnectTimeout, HttpConnectTimeoutError, "HTTP connection timed out"),
        (requests.exceptions.ReadTimeout, HttpReadTimeoutError, "HTTP read timed out"),
        (requests.exceptions.SSLError, HttpSSLError, "HTTP SSL/TLS failure"),
        (requests.exceptions.ProxyError, HttpConnectionError, "HTTP connection failed"),
        (requests.exceptions.Timeout, HttpTimeoutError, "HTTP request timed out"),
        (requests.exceptions.ChunkedEncodingError, HttpTransportError, "HTTP request failed"),
    ],
)
def test_authenticated_transport_error_omits_native_message_and_chain(
    monkeypatch, bearer_strategy, native_type, expected_type, message
):
    marker = "synthetic-underlying-transport-secret"
    monkeypatch.setattr(requests.Session, "send", Mock(side_effect=native_type(marker)))

    with HttpClient("https://example.test", authentication_strategy=bearer_strategy) as client:
        with pytest.raises(expected_type) as raised:
            client.get("/resource")

    error = raised.value
    presentation = (str(error), repr(error), *traceback.format_exception(error))
    if any(marker in part for part in presentation):
        pytest.fail("Authenticated error output exposed the native message", pytrace=False)
    assert type(error) is expected_type
    assert str(error) == message
    assert error.__cause__ is None
    assert error.__context__ is None
