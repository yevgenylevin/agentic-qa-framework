from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event, Thread

import pytest
import requests
from flask import request as flask_request
from werkzeug.serving import make_server

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.service import create_app


ITEM = {"name": "Notebook", "quantity": 3, "status": "draft"}


@pytest.fixture
def threaded_creation_api(request):
    app = create_app()
    overlap = Event()
    barrier = Barrier(request.param, action=overlap.set, timeout=5)

    @app.before_request
    def synchronize_creates():
        if flask_request.method == "POST" and flask_request.path == "/items":
            barrier.wait()

    with make_server("127.0.0.1", 0, app, threaded=True) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}", overlap
        finally:
            barrier.abort()
            server.shutdown()
            thread.join(timeout=5)
            assert not thread.is_alive()


def _client(base_url):
    session = requests.Session()
    session.trust_env = False
    return HttpClient(base_url, timeout=(2, 10), session_factory=lambda: session)


def _create_concurrently(base_url, submissions):
    def create(key, payload):
        headers = {"Idempotency-Key": key} if key is not None else None
        with _client(base_url) as client:
            return client.post("/items", json=payload, headers=headers)

    with ThreadPoolExecutor(max_workers=len(submissions)) as executor:
        futures = [executor.submit(create, key, payload) for key, payload in submissions]
        return [future.result(timeout=15) for future in futures]


def _list_items(base_url):
    with _client(base_url) as client:
        response = client.get("/items")
    assert response.status_code == 200
    return response.json()


@pytest.mark.parametrize(
    ("threaded_creation_api", "keys", "expected_ids"),
    [
        pytest.param(6, ["shared"] * 6, [1] * 6, id="same-key-equivalent-payload"),
        pytest.param(6, [f"key-{index}" for index in range(6)], list(range(1, 7)), id="distinct-keys"),
        pytest.param(6, [None] * 6, list(range(1, 7)), id="unkeyed"),
    ],
    indirect=["threaded_creation_api"],
)
def test_simultaneous_creates_allocate_expected_resources(threaded_creation_api, keys, expected_ids):
    base_url, overlap = threaded_creation_api
    responses = _create_concurrently(base_url, [(key, ITEM) for key in keys])

    assert overlap.is_set(), "All create requests must overlap on the threaded server"
    actual_ids = []
    for response in responses:
        assert response.status_code == 201
        item = response.json()
        assert type(item["id"]) is int
        actual_ids.append(item["id"])
        assert item == {"id": item["id"], **ITEM}
        assert response.headers["Location"] == f"/items/{item['id']}"
    assert sorted(actual_ids) == expected_ids
    assert _list_items(base_url) == [{"id": item_id, **ITEM} for item_id in sorted(set(expected_ids))]


@pytest.mark.parametrize("threaded_creation_api", [2], indirect=True)
def test_simultaneous_competing_payloads_have_one_winner(threaded_creation_api):
    base_url, overlap = threaded_creation_api
    payloads = [ITEM, {**ITEM, "name": "Planner"}]
    responses = _create_concurrently(base_url, [("contested", payload) for payload in payloads])

    assert overlap.is_set(), "Both create requests must overlap on the threaded server"
    assert sorted(response.status_code for response in responses) == [201, 409]
    winner_index = next(index for index, response in enumerate(responses) if response.status_code == 201)
    expected = {"id": 1, **payloads[winner_index]}
    assert responses[winner_index].json() == expected
    assert responses[winner_index].headers["Location"] == "/items/1"
    rejected = responses[1 - winner_index]
    assert rejected.json()["error"]["code"] == "idempotency_conflict"
    assert "Location" not in rejected.headers
    assert _list_items(base_url) == [expected]
