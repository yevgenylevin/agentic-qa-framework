from contextlib import contextmanager
from unittest.mock import Mock, call

import pytest
import requests

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.response_processing import InvalidJsonError, parse_json_response
from exercises.api_testing.retry_policy import RetryPolicy
from exercises.api_testing.virtual_service import (
    Interaction,
    InteractionVerificationError,
    ScriptedResponse,
    VirtualService,
)


@contextmanager
def _virtual_client(service, retry_policy=None):
    def session_factory():
        session = requests.Session()
        session.trust_env = False
        return session

    with service.serve() as url:
        with HttpClient(
            url, timeout=(1, 3), session_factory=session_factory, retry_policy=retry_policy,
        ) as client:
            yield client


def test_successful_dependency_call_over_loopback():
    service = VirtualService([
        Interaction(
            "POST", "/reports", ScriptedResponse(201, headers={"Location": "/reports/1"}, json_body={"id": 1}),
            query=[("field", "id"), ("field", "label"), ("view", "compact")],
            headers={"X-Trace-ID": "trace-17"}, json_body={"label": "monthly", "include": ["count"]},
        ),
    ])
    with _virtual_client(service) as client:
        response = client.request(
            "POST", "/reports", params=[("view", "compact"), ("field", "id"), ("field", "label")],
            headers={"x-trace-id": "trace-17"}, json={"include": ["count"], "label": "monthly"},
        )

    assert response.status_code == 201
    assert response.headers["Location"] == "/reports/1"
    assert parse_json_response(response) == {"id": 1}
    recorded, = service.history
    assert (recorded.method, recorded.path) == ("POST", "/reports")
    assert recorded.query == (("field", ("id", "label")), ("view", ("compact",)))
    assert recorded.present_selected_headers == ("x-trace-id",)
    assert recorded.json_body == {"label": "monthly", "include": ["count"]}
    service.verify()


def test_dependency_recovery_over_loopback_obeys_retry_after():
    service = VirtualService([
        Interaction("GET", "/reports", ScriptedResponse(503)),
        Interaction("GET", "/reports", ScriptedResponse(429, headers={"Retry-After": "3"})),
        Interaction("GET", "/reports", ScriptedResponse(200, json_body={"status": "ready"})),
    ])
    sleep = Mock()
    policy = RetryPolicy(max_retries=2, sleep=sleep)

    with _virtual_client(service, policy) as client:
        response = client.get("/reports")

    assert response.status_code == 200
    assert parse_json_response(response) == {"status": "ready"}
    assert len(service.history) == 3
    assert sleep.call_args_list == [call(0.5), call(3)]
    service.verify()


def test_permanent_dependency_failure_over_loopback_is_not_retried():
    service = VirtualService([
        Interaction("GET", "/reports", ScriptedResponse(422, json_body={"error": "unsupported report"})),
    ])
    sleep = Mock()
    with _virtual_client(service, RetryPolicy(max_retries=2, sleep=sleep)) as client:
        response = client.get("/reports")

    assert response.status_code == 422
    assert parse_json_response(response) == {"error": "unsupported report"}
    assert len(service.history) == 1
    sleep.assert_not_called()
    service.verify()


def test_malformed_json_dependency_response_reaches_response_parser():
    service = VirtualService([
        Interaction(
            "GET", "/reports",
            ScriptedResponse(200, headers={"Content-Type": "application/json"}, raw_text='{"report":'),
        ),
    ])
    with _virtual_client(service) as client:
        response = client.get("/reports")

    assert response.status_code == 200
    with pytest.raises(InvalidJsonError, match="invalid JSON"):
        parse_json_response(response)
    service.verify()


def test_unexpected_http_call_remains_a_verification_failure_without_disclosure(caplog):
    expected_header = "synthetic-expected-credential"
    service = VirtualService([
        Interaction(
            "POST", "/reports", ScriptedResponse(204),
            headers={"X-Dependency-Credential": expected_header},
            json_body={"report": "monthly"},
        ),
    ])
    with _virtual_client(service) as client:
        rejected = client.request(
            "POST", "/synthetic-private-path", params={"private": "synthetic-private-query"},
            headers={
                "Authorization": "Bearer synthetic-auth-value",
                "Cookie": "sid=synthetic-cookie-value",
                "X-Dependency-Credential": "synthetic-header-value",
            },
            json={"report": "synthetic-private-body"},
        )
        accepted = client.post(
            "/reports", headers={"X-Dependency-Credential": expected_header}, json={"report": "monthly"},
        )

    assert rejected.status_code == 409
    assert parse_json_response(rejected)["error"]["code"] == "unexpected_request"
    assert accepted.status_code == 204
    with pytest.raises(InteractionVerificationError, match="request 1: path, query, selected headers, JSON body") as failure:
        service.verify()

    diagnostic = str(failure.value) + repr(service.history) + rejected.text + caplog.text
    for value in (
        expected_header, "synthetic-private-path", "synthetic-private-query", "synthetic-auth-value",
        "synthetic-cookie-value", "synthetic-header-value", "synthetic-private-body",
    ):
        if value in diagnostic:
            pytest.fail("A virtual service diagnostic exposed a request value", pytrace=False)
