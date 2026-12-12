from unittest.mock import Mock, patch

import pytest
import requests

from exercises.api_testing.authentication import (
    ApiKeyAuthStrategy,
    BasicAuthStrategy,
    BearerTokenAuthStrategy,
)
from exercises.api_testing.http_client import HttpClient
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
        client.get("/resource")

    request = prepared_request(prepared_sends)
    assert request.headers[expected_header] == expected_value
    assert prepared_sends.call_args.kwargs["allow_redirects"] is False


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
