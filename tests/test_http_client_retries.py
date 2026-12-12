import traceback
from copy import deepcopy
from threading import Thread
from unittest.mock import Mock, call

import pytest
import requests
from flask import Flask
from werkzeug.serving import make_server

from exercises.api_testing.authentication import BearerTokenAuthStrategy
from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import (
    HttpConnectionError,
    HttpConnectTimeoutError,
    HttpReadTimeoutError,
    HttpSSLError,
    HttpTimeoutError,
)
from exercises.api_testing.retry_policy import RetryPolicy
from exercises.file_handling.secret_value import SecretValue
from exercises.file_handling.unified_configuration_loader import load_unified_configuration
from exercises.file_handling.yaml_configuration_loader import BASE_CONFIG_PATH
from exercises.file_handling.yaml_strict_parser import ConfigurationError


def _response(status, retry_after=None):
    response = Mock(spec=requests.Response, status_code=status, headers={}, next=None)
    if retry_after is not None:
        response.headers["Retry-After"] = retry_after
    return response


@pytest.fixture
def transport():
    return Mock()


@pytest.fixture
def auth_strategy():
    return BearerTokenAuthStrategy(SecretValue("synthetic-retry-credential"))


@pytest.mark.parametrize("status", [429, 502, 503, 504])
def test_get_recovers_after_one_retryable_response(transport, status):
    failed, success = _response(status), _response(200)
    transport.request.side_effect = [failed, success]

    def wait(_delay):
        failed.close.assert_called_once()
        assert transport.request.call_count == 1

    sleep = Mock(side_effect=wait)
    with HttpClient(
        "https://example.test", session_factory=lambda: transport,
        retry_policy=RetryPolicy(max_retries=1, sleep=sleep),
    ) as client:
        assert client.get("/items") is success

    assert transport.request.call_count == 2
    sleep.assert_called_once_with(0.5)
    success.close.assert_not_called()
    transport.close.assert_called_once()


@pytest.mark.parametrize("status", [200, 302, 400, 401, 403, 408, 500])
def test_non_retryable_http_status_returns_first_response(transport, status):
    first = transport.request.return_value = _response(status)
    sleep = Mock()
    with HttpClient(
        "https://example.test", session_factory=lambda: transport,
        retry_policy=RetryPolicy(max_retries=2, sleep=sleep),
    ) as client:
        assert client.get("/items") is first

    transport.request.assert_called_once()
    sleep.assert_not_called()
    first.close.assert_not_called()


def test_http_exhaustion_returns_open_final_response_and_does_not_sleep(transport):
    responses = [_response(503, "2"), _response(502), _response(504, "5")]
    transport.request.side_effect = responses
    sleep = Mock()
    with HttpClient(
        "https://example.test", session_factory=lambda: transport,
        retry_policy=RetryPolicy(max_retries=2, sleep=sleep),
    ) as client:
        assert client.get("/items") is responses[-1]

    assert transport.request.call_count == 3
    assert sleep.call_args_list == [call(2), call(1)]
    for response in responses[:-1]:
        response.close.assert_called_once()
    responses[-1].close.assert_not_called()


def test_excessive_retry_after_keeps_current_response_open(transport):
    failed = transport.request.return_value = _response(429, "9" * 5000)
    sleep = Mock()
    with HttpClient(
        "https://example.test", session_factory=lambda: transport,
        retry_policy=RetryPolicy(max_retries=5, sleep=sleep),
    ) as client:
        assert client.get("/items") is failed

    transport.request.assert_called_once()
    sleep.assert_not_called()
    failed.close.assert_not_called()


def test_get_recovers_from_native_connect_and_read_timeouts(transport):
    success = _response(200)
    transport.request.side_effect = [
        requests.exceptions.ConnectTimeout(), requests.exceptions.ReadTimeout(), success,
    ]
    sleep = Mock()
    with HttpClient(
        "https://example.test", session_factory=lambda: transport,
        retry_policy=RetryPolicy(max_retries=2, sleep=sleep),
    ) as client:
        assert client.get("/items") is success

    assert transport.request.call_count == 3
    assert sleep.call_args_list == [call(0.5), call(1)]


@pytest.mark.parametrize("authenticated", [False, True])
@pytest.mark.parametrize(
    ("failure", "expected"),
    [
        (requests.exceptions.ConnectTimeout, HttpConnectTimeoutError),
        (requests.exceptions.ReadTimeout, HttpReadTimeoutError),
    ],
)
def test_timeout_exhaustion_preserves_type_and_exception_chain(auth_strategy, authenticated, failure, expected):
    session = requests.Session()
    marker = "synthetic-native-retry-error"
    last = failure(marker)
    session.request = Mock(side_effect=[failure(), last])
    sleep = Mock()
    with HttpClient(
        "https://example.test", session_factory=lambda: session,
        authentication_strategy=auth_strategy if authenticated else None,
        retry_policy=RetryPolicy(max_retries=1, sleep=sleep),
    ) as client:
        with pytest.raises(expected) as raised:
            client.get("/items")

    assert type(raised.value) is expected
    assert session.request.call_count == 2
    sleep.assert_called_once_with(0.5)
    if authenticated:
        assert raised.value.__cause__ is None
        assert raised.value.__context__ is None
        assert marker not in "".join(traceback.format_exception(raised.value))
    else:
        assert raised.value.__cause__ is last


@pytest.mark.parametrize(
    ("failure", "expected"),
    [
        (requests.exceptions.ConnectionError, HttpConnectionError),
        (requests.exceptions.SSLError, HttpSSLError),
        (requests.exceptions.Timeout, HttpTimeoutError),
        (requests.exceptions.InvalidURL, requests.exceptions.InvalidURL),
    ],
)
def test_other_transport_errors_are_not_retried(transport, failure, expected):
    transport.request.side_effect = failure()
    sleep = Mock()
    with HttpClient(
        "https://example.test", session_factory=lambda: transport,
        retry_policy=RetryPolicy(max_retries=2, sleep=sleep),
    ) as client:
        with pytest.raises(expected):
            client.get("/items")

    transport.request.assert_called_once()
    sleep.assert_not_called()


@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH", "DELETE", "GET"])
def test_state_changing_methods_and_get_with_json_are_not_retried(transport, method):
    first = transport.request.return_value = _response(503)
    sleep = Mock()
    body = {"name": "Notebook"} if method != "DELETE" else None
    with HttpClient(
        "https://example.test", session_factory=lambda: transport,
        retry_policy=RetryPolicy(max_retries=2, sleep=sleep),
    ) as client:
        assert client.request(method, "/items", json=body) is first

    transport.request.assert_called_once()
    sleep.assert_not_called()
    first.close.assert_not_called()


def test_idempotency_key_does_not_enable_automatic_post_retry(transport):
    first = transport.request.return_value = _response(503)
    sleep = Mock()
    headers = {"Idempotency-Key": "training-create-1"}
    body = {"name": "Notebook", "quantity": 3, "status": "draft"}
    with HttpClient(
        "https://example.test", session_factory=lambda: transport,
        retry_policy=RetryPolicy(max_retries=2, sleep=sleep),
    ) as client:
        assert client.post("/items", json=body, headers=headers) is first

    transport.request.assert_called_once_with(
        "POST", "https://example.test/items", timeout=5.0, headers=headers, json=body
    )
    sleep.assert_not_called()
    first.close.assert_not_called()


def test_retry_preserves_timeout_and_snapshots_query_and_headers(transport):
    failed, success = _response(503), _response(200)
    params = [("status", ["draft", "active"]), ("page", 2)]
    headers = {"X-Request-ID": "original"}
    original_params, original_headers = deepcopy(params), headers.copy()
    transport.request.side_effect = [failed, success]

    def change_caller_inputs(_delay):
        params[0][1].append("later")
        headers["X-Request-ID"] = "later"

    with HttpClient(
        "https://example.test", session_factory=lambda: transport,
        retry_policy=RetryPolicy(max_retries=1, sleep=change_caller_inputs),
    ) as client:
        assert client.get("/items", params=params, headers=headers, timeout=(1, 3)) is success

    expected_call = call(
        "GET", "https://example.test/items", params=original_params, headers=original_headers, timeout=(1, 3)
    )
    assert transport.request.call_args_list == [expected_call, expected_call]


@pytest.mark.parametrize("nested", [False, True])
def test_one_shot_query_parameters_are_left_for_a_single_transport_attempt(transport, nested):
    first = _response(503)
    values = iter([1, 2]) if nested else iter([("page", 1), ("page", 2)])
    params = {"page": values} if nested else values
    sleep = Mock()

    def send(*_args, **options):
        assert options["params"] is params
        supplied = options["params"]["page"] if nested else options["params"]
        assert list(supplied) == ([1, 2] if nested else [("page", 1), ("page", 2)])
        return first

    transport.request.side_effect = send
    with HttpClient(
        "https://example.test", session_factory=lambda: transport,
        retry_policy=RetryPolicy(max_retries=2, sleep=sleep),
    ) as client:
        assert client.get("/items", params=params) is first

    transport.request.assert_called_once()
    sleep.assert_not_called()


def test_default_policy_leaves_existing_adapter_configuration_alone():
    session = requests.Session()
    adapter = requests.adapters.HTTPAdapter(max_retries=2)
    session.mount("https://", adapter)
    first = _response(503)
    session.request = Mock(return_value=first)
    with HttpClient("https://example.test", session_factory=lambda: session) as client:
        assert client.get("/items") is first

    session.request.assert_called_once()
    assert adapter.max_retries.total == 2
    first.close.assert_not_called()


def test_retry_enabled_adapter_is_rejected_on_session_creation():
    session = requests.Session()
    session.mount("https://", requests.adapters.HTTPAdapter(max_retries=1))
    session.close = Mock(wraps=session.close)
    with pytest.raises(ValueError, match="mounted adapters with retries disabled"):
        HttpClient(
            "https://example.test", session_factory=lambda: session, retry_policy=RetryPolicy(max_retries=1)
        )
    session.close.assert_called_once()


def test_authentication_security_and_redirect_cleanup_apply_across_attempts(auth_strategy):
    session = requests.Session()
    failed, final = _response(503), _response(302)
    final.next = Mock(headers=requests.structures.CaseInsensitiveDict({"Authorization": "placeholder"}))

    def send(*_args, **options):
        assert session.trust_env is False
        assert options["verify"] is True
        assert options["allow_redirects"] is False
        assert options["auth"] is auth_strategy
        return failed if session.request.call_count == 1 else final

    def wait(_delay):
        session.trust_env = True

    session.request = Mock(side_effect=send)
    with HttpClient(
        "https://example.test", session_factory=lambda: session, authentication_strategy=auth_strategy,
        retry_policy=RetryPolicy(max_retries=1, sleep=wait),
    ) as client:
        assert client.get("/items") is final

    assert session.request.call_count == 2
    assert "Authorization" not in final.next.headers


@pytest.mark.parametrize("mutation", ["proxy", "header", "adapter"])
def test_session_changes_during_backoff_are_rejected_before_retry(auth_strategy, mutation):
    session = requests.Session()
    session.request = Mock(return_value=_response(503))

    def wait(_delay):
        if mutation == "proxy":
            session.proxies["https"] = "http://proxy.example.test"
        elif mutation == "header":
            session.headers["Authorization"] = "ambient-placeholder"
        else:
            session.mount("https://", requests.adapters.HTTPAdapter(max_retries=1))

    with HttpClient(
        "https://example.test", session_factory=lambda: session, authentication_strategy=auth_strategy,
        retry_policy=RetryPolicy(max_retries=1, sleep=wait),
    ) as client:
        with pytest.raises(ValueError, match="session proxies|header conflicts|mounted adapters"):
            client.get("/items")
    session.request.assert_called_once()


@pytest.mark.parametrize("policy", [None, {"max_retries": True}, {"max_delay": -1}, {"sleep": 0}])
def test_bad_retry_configuration_is_rejected_in_both_configuration_paths(tmp_path, policy):
    options = {"retry_policy": policy}
    with pytest.raises(ConfigurationError, match=r"api\.retry_policy"):
        load_unified_configuration(
            "staging", env_path=tmp_path / ".env", process_environment={},
            runtime_overrides={"api": options},
        )
    factory = Mock()
    configuration = {"api": {
        "base_url": "https://example.test", "timeout": 5, "verify_ssl": True, **options,
    }}
    with pytest.raises(ConfigurationError, match=r"api\.retry_policy"):
        HttpClient.from_configuration(configuration, session_factory=factory)
    factory.assert_not_called()


def test_retry_configuration_merges_independently_of_execution_retries(tmp_path, transport):
    base_path = tmp_path / "qa_config.yaml"
    baseline = BASE_CONFIG_PATH.read_text(encoding="utf-8")
    base_path.write_text(
        baseline.replace("api:\n", "api:\n  retry_policy: {max_retries: 1, base_delay: 0}\n"),
        encoding="utf-8",
    )
    environments = tmp_path / "environments"
    environments.mkdir()
    (environments / "staging.yaml").write_text("environment: staging\n", encoding="utf-8")
    configuration = load_unified_configuration(
        "staging", base_path=base_path, env_path=tmp_path / ".env", process_environment={},
        runtime_overrides={"api": {"retry_policy": {"max_delay": 0}}, "execution": {"retries": 0}},
    )
    assert configuration["api"]["retry_policy"] == {"max_retries": 1, "base_delay": 0, "max_delay": 0}
    assert configuration["execution"]["retries"] == 0
    success = _response(200)
    transport.request.side_effect = [_response(503), success]

    with HttpClient.from_configuration(configuration, session_factory=lambda: transport) as client:
        assert client.get("/items") is success
    assert transport.request.call_count == 2


def test_live_loopback_recovers_without_waiting():
    app = Flask(__name__)
    attempts = []

    @app.get("/transient")
    def transient():
        attempts.append(1)
        if len(attempts) == 1:
            return {"state": "unavailable"}, 503, {"Retry-After": "0"}
        return {"state": "ready"}, 200

    with make_server("127.0.0.1", 0, app) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        sleep = Mock()
        try:
            session = requests.Session()
            session.trust_env = False
            with HttpClient(
                f"http://127.0.0.1:{server.server_port}", session_factory=lambda: session,
                retry_policy=RetryPolicy(max_retries=1, base_delay=0, sleep=sleep),
            ) as client:
                response = client.get("/transient")
                assert response.status_code == 200
                assert response.json() == {"state": "ready"}
        finally:
            server.shutdown()
            thread.join(timeout=5)

    assert attempts == [1, 1]
    assert not thread.is_alive()
    sleep.assert_not_called()
