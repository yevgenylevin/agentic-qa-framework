from dataclasses import FrozenInstanceError

import pytest
from werkzeug.serving import make_server

from exercises.api_testing import virtual_service
from exercises.api_testing.virtual_service import (
    Interaction,
    InteractionVerificationError,
    ScriptedResponse,
    VirtualService,
)


@pytest.mark.parametrize(
    ("options", "error"),
    [
        ({"status": True}, "final HTTP status"),
        ({"status": 100}, "final HTTP status"),
        ({"status": 600}, "final HTTP status"),
        ({"status": 204, "json_body": None}, "cannot contain a body"),
        ({"raw_text": 12}, "Raw response text"),
        ({"json_body": None, "raw_text": "other"}, "either a JSON body or raw text"),
        ({"json_body": {1: "non-string key"}}, "JSON-compatible"),
        ({"json_body": {"value": float("nan")}}, "JSON-compatible"),
        ({"headers": {"Content-Type": "bad\r\nvalue"}}, "Invalid HTTP header value"),
    ],
)
def test_invalid_scripted_responses(options, error):
    with pytest.raises(ValueError, match=error):
        ScriptedResponse(**options)


@pytest.mark.parametrize(
    ("overrides", "error"),
    [
        ({"method": "invalid method"}, "Invalid HTTP method"),
        ({"path": "http://example.test/dependency"}, "absolute request path"),
        ({"path": "/dependency?page=1"}, "absolute request path"),
        ({"path": "/dependency#fragment"}, "absolute request path"),
        ({"response": "success"}, "ScriptedResponse"),
        ({"query": [("page", 1)]}, "string key-value pairs"),
        ({"headers": {"X-Client": "one", "x-client": "two"}}, "Duplicate header"),
        ({"headers": {"Bad Name": "value"}}, "Invalid HTTP header name"),
    ],
)
def test_invalid_interactions(overrides, error):
    arguments = {"method": "GET", "path": "/dependency", "response": ScriptedResponse()}
    with pytest.raises(ValueError, match=error):
        Interaction(**{**arguments, **overrides})


def test_virtual_service_requires_interaction_objects():
    with pytest.raises(ValueError, match="Interaction definitions"):
        VirtualService([ScriptedResponse()])


@pytest.mark.parametrize(
    ("method", "path", "query", "headers", "body", "mismatch"),
    [
        ("PUT", "/search", "tag=a&tag=b&mode=x", {"x-client": "Exact"}, {"value": 1}, "method"),
        ("POST", "/search/", "tag=a&tag=b&mode=x", {"x-client": "Exact"}, {"value": 1}, "path"),
        ("POST", "/search", "tag=b&tag=a&mode=x", {"x-client": "Exact"}, {"value": 1}, "query"),
        ("POST", "/search", "tag=a&tag=b&mode=x", {"x-client": "exact"}, {"value": 1}, "selected headers"),
        ("POST", "/search", "tag=a&tag=b&mode=x", {"x-client": "Exact"}, {"value": True}, "JSON body"),
        ("POST", "/search", "tag=a&tag=b&mode=x", {"x-client": "Exact"}, {"value": 1.0}, "JSON body"),
    ],
)
def test_mismatches_are_recorded_and_leave_the_interaction_pending(method, path, query, headers, body, mismatch):
    service = VirtualService([
        Interaction(
            "post", "/search", ScriptedResponse(201),
            query=[("tag", "a"), ("mode", "x"), ("tag", "b")],
            headers={"X-Client": "Exact"}, json_body={"value": 1},
        ),
    ])
    client = service.app.test_client()
    rejected = client.open(path, method=method, query_string=query, headers=headers, json=body)

    assert rejected.status_code == 409
    assert rejected.get_json()["error"]["code"] == "unexpected_request"
    assert service.history[0].mismatches == (mismatch,)
    with pytest.raises(InteractionVerificationError, match="Unconsumed interactions: 1"):
        service.verify()

    # Ordering between different query keys is irrelevant.
    accepted = client.post(
        "/search?mode=x&tag=a&tag=b", headers={"X-CLIENT": "Exact", "X-Other": "ignored"},
        json={"value": 1},
    )
    assert accepted.status_code == 201
    assert service.history[1].mismatches == ()
    with pytest.raises(InteractionVerificationError, match="Unconsumed interactions: 0.*request 1"):
        service.verify()


def test_json_null_is_distinct_from_an_omitted_body_expectation():
    service = VirtualService([
        Interaction("POST", "/dependency", ScriptedResponse(201, json_body=None), json_body=None),
        Interaction("POST", "/dependency", ScriptedResponse(204)),
    ])
    client = service.app.test_client()

    absent = client.post("/dependency")
    malformed = client.post("/dependency", data="{bad", content_type="application/json")
    accepted = client.post("/dependency", data="null", content_type="application/json")
    unchecked = client.post("/dependency", data="text")

    assert [r.status_code for r in (absent, malformed, accepted, unchecked)] == [409, 409, 201, 204]
    assert accepted.data == b"null"
    assert unchecked.data == b""
    assert [record.has_json for record in service.history] == [False, False, True, False]
    assert service.history[2].json_body is None


def test_missing_and_extra_interactions_fail_verification():
    service = VirtualService([
        Interaction("GET", "/dependency", ScriptedResponse(200, raw_text="first")),
        Interaction("GET", "/dependency", ScriptedResponse(204)),
    ])
    client = service.app.test_client()
    assert client.get("/dependency").get_data(as_text=True) == "first"
    with pytest.raises(InteractionVerificationError, match="Unconsumed interactions: 1.*Unexpected requests: 0"):
        service.verify()
    assert client.get("/dependency").status_code == 204
    service.verify()

    extra = client.open("/dependency", method="OPTIONS")
    assert extra.status_code == 409
    with pytest.raises(InteractionVerificationError, match="request 3: sequence exhausted"):
        service.verify()


def test_definitions_and_history_use_independent_snapshots():
    query = [("view", "compact")]
    headers = {"X-Client": "original"}
    request_body = {"nested": {"items": ["original"], "enabled": True}}
    response_body = {"status": ["original"]}
    response_headers = {"X-Result": "original"}
    response = ScriptedResponse(headers=response_headers, json_body=response_body)
    interaction = Interaction("POST", "/dependency", response, query=query, headers=headers, json_body=request_body)
    script = [interaction]
    service = VirtualService(script)

    query.append(("view", "later"))
    headers["X-Client"] = "later"
    request_body["nested"]["items"].append("later")
    response_body["status"].append("later")
    response_headers["X-Result"] = "later"
    script.clear()

    original = {"nested": {"enabled": True, "items": ["original"]}}
    result = service.app.test_client().post(
        "/dependency?view=compact", headers={"X-Client": "original"}, json=original,
    )
    assert result.get_json() == {"status": ["original"]}
    assert result.headers["X-Result"] == "original"
    entry, = service.history
    entry.json_body["nested"]["items"].append("changed")
    assert service.history[0].json_body == original
    assert service.history[0].present_selected_headers == ("x-client",)
    with pytest.raises(FrozenInstanceError):
        entry.path = "/another"
    service.verify()


def test_virtual_services_have_independent_state():
    expected = [Interaction("GET", "/dependency", ScriptedResponse(204))]
    first, second = VirtualService(expected), VirtualService(expected)

    assert first.app.test_client().get("/dependency").status_code == 204
    first.verify()
    assert second.history == ()
    with pytest.raises(InteractionVerificationError, match="Unconsumed interactions: 1"):
        second.verify()
    assert second.app.test_client().get("/dependency").status_code == 204
    second.verify()


def test_loopback_lifecycle_closes_listener_when_test_raises(monkeypatch):
    servers = []

    def capture_server(host, port, *args, **kwargs):
        assert (host, port) == ("127.0.0.1", 0)
        server = make_server(host, port, *args, **kwargs)
        servers.append(server)
        return server

    monkeypatch.setattr(virtual_service, "make_server", capture_server)
    service = VirtualService([])

    with pytest.raises(RuntimeError, match="simulated test failure"):
        with service.serve() as url:
            assert url.startswith("http://127.0.0.1:")
            raise RuntimeError("simulated test failure")

    server, = servers
    assert server.socket.fileno() == -1
