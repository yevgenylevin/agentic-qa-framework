from collections.abc import Iterator
from threading import Thread

import pytest
import requests
from werkzeug.serving import make_server

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.response_assertions import (
    assert_content_type,
    assert_empty_body,
    assert_status_code,
)
from exercises.api_testing.response_processing import parse_json_response
from exercises.api_testing.service import create_app


@pytest.fixture
def crud_client() -> Iterator[HttpClient]:
    app = create_app()
    server = make_server(
        "127.0.0.1",
        0,
        app,
    )
    server_thread: Thread | None = None
    thread_started = False
    session: requests.Session | None = None
    client: HttpClient | None = None
    try:
        session = requests.Session()
        session.trust_env = False
        client = HttpClient(
            f"http://127.0.0.1:{server.server_port}",
            timeout=(1, 3),
            session_factory=lambda: session,
        )
        server_thread = Thread(
            target=server.serve_forever,
            daemon=True,
        )
        server_thread.start()
        thread_started = True
        yield client
    finally:
        try:
            if client is not None:
                client.close()
            elif session is not None:
                session.close()
        finally:
            try:
                if thread_started:
                    server.shutdown()
            finally:
                try:
                    if thread_started and server_thread is not None:
                        try:
                            server_thread.join(timeout=5)
                        finally:
                            if server_thread.is_alive():
                                raise RuntimeError(
                                    "HTTP server thread failed to terminate"
                                )
                finally:
                    server.server_close()


def _assert_json_response(
    response: requests.Response,
    expected_status: int,
):
    assert_status_code(response, expected_status)
    assert_content_type(response, "application/json")
    return parse_json_response(response)


def _assert_error_response(
    response: requests.Response,
    expected_status: int,
    expected_code: str,
) -> None:
    payload = _assert_json_response(response, expected_status)
    assert isinstance(payload, dict)
    error = payload.get("error")
    assert isinstance(error, dict)
    assert error.get("code") == expected_code
    assert isinstance(error.get("message"), str)
    assert error["message"].strip()


def _create_item(
    client: HttpClient,
    payload: dict[str, object],
) -> dict[str, object]:
    response = client.post("/items", json=payload)
    result = _assert_json_response(response, 201)
    assert isinstance(result, dict)
    assert type(result.get("id")) is int
    assert result["id"] > 0
    return result


def test_complete_crud_lifecycle(crud_client: HttpClient):
    client = crud_client
    assert _assert_json_response(client.get("/items"), 200) == []

    created_payload = {
        "name": "notebook",
        "quantity": 3,
        "status": "draft",
    }
    create_response = client.post("/items", json=created_payload)
    created = _assert_json_response(create_response, 201)
    assert isinstance(created, dict)
    item_id = created["id"]
    assert type(item_id) is int
    assert item_id > 0
    assert created == {"id": item_id, **created_payload}
    assert create_response.headers["Location"] == f"/items/{item_id}"

    fetched = _assert_json_response(
        client.get(f"/items/{item_id}"),
        200,
    )
    assert fetched == created

    replacement_payload = {
        "name": "planner",
        "quantity": 8,
        "status": "ready",
    }
    expected_replacement = {"id": item_id, **replacement_payload}
    replaced = _assert_json_response(
        client.put(
            f"/items/{item_id}",
            json=replacement_payload,
        ),
        200,
    )
    assert replaced == expected_replacement
    assert _assert_json_response(
        client.get(f"/items/{item_id}"),
        200,
    ) == expected_replacement

    patch_payload = {"status": "active"}
    expected_updated = {**expected_replacement, **patch_payload}
    patched = _assert_json_response(
        client.patch(
            f"/items/{item_id}",
            json=patch_payload,
        ),
        200,
    )
    assert patched == expected_updated
    assert patched["name"] == expected_replacement["name"]
    assert patched["quantity"] == expected_replacement["quantity"]
    assert _assert_json_response(
        client.get(f"/items/{item_id}"),
        200,
    ) == expected_updated

    delete_response = client.delete(f"/items/{item_id}")
    assert_status_code(delete_response, 204)
    assert_empty_body(delete_response)

    _assert_error_response(
        client.get(f"/items/{item_id}"),
        404,
        "not_found",
    )
    assert _assert_json_response(client.get("/items"), 200) == []


def test_post_is_non_idempotent(crud_client: HttpClient):
    payload = {
        "name": "notebook",
        "quantity": 3,
        "status": "draft",
    }

    first = _create_item(crud_client, payload)
    second = _create_item(crud_client, payload)

    assert first["id"] != second["id"]
    collection = _assert_json_response(
        crud_client.get("/items"),
        200,
    )
    assert collection == [first, second]


def test_put_replacement_is_idempotent(crud_client: HttpClient):
    original = _create_item(
        crud_client,
        {
            "name": "notebook",
            "quantity": 3,
            "status": "draft",
        },
    )
    item_id = original["id"]
    replacement = {
        "name": "planner",
        "quantity": 8,
        "status": "ready",
    }
    expected = {"id": item_id, **replacement}

    first = _assert_json_response(
        crud_client.put(f"/items/{item_id}", json=replacement),
        200,
    )
    second = _assert_json_response(
        crud_client.put(f"/items/{item_id}", json=replacement),
        200,
    )

    assert first == second == expected
    assert _assert_json_response(
        crud_client.get(f"/items/{item_id}"),
        200,
    ) == expected
    assert len(_assert_json_response(crud_client.get("/items"), 200)) == 1


def test_patch_assignment_is_idempotent(crud_client: HttpClient):
    original = _create_item(
        crud_client,
        {
            "name": "notebook",
            "quantity": 3,
            "status": "draft",
        },
    )
    item_id = original["id"]
    update = {"status": "active"}
    expected = {**original, **update}

    first = _assert_json_response(
        crud_client.patch(f"/items/{item_id}", json=update),
        200,
    )
    second = _assert_json_response(
        crud_client.patch(f"/items/{item_id}", json=update),
        200,
    )

    assert first == second == expected
    assert second["name"] == original["name"]
    assert second["quantity"] == original["quantity"]
    assert _assert_json_response(
        crud_client.get(f"/items/{item_id}"),
        200,
    ) == expected


def test_repeated_delete_returns_not_found_after_first_delete(
    crud_client: HttpClient,
):
    item = _create_item(
        crud_client,
        {
            "name": "notebook",
            "quantity": 3,
            "status": "draft",
        },
    )
    endpoint = f"/items/{item['id']}"

    first = crud_client.delete(endpoint)
    assert_status_code(first, 204)
    assert_empty_body(first)

    _assert_error_response(
        crud_client.delete(endpoint),
        404,
        "not_found",
    )
    _assert_error_response(
        crud_client.get(endpoint),
        404,
        "not_found",
    )


def test_invalid_creation_does_not_change_collection(
    crud_client: HttpClient,
):
    response = crud_client.post(
        "/items",
        json={"name": "notebook", "quantity": 3},
    )

    _assert_error_response(response, 400, "invalid_payload")
    assert _assert_json_response(crud_client.get("/items"), 200) == []


@pytest.mark.parametrize(
    ("method", "payload"),
    [
        pytest.param(
            "put",
            {"name": "planner", "quantity": 8},
            id="put-incomplete-replacement",
        ),
        pytest.param(
            "patch",
            {"quantity": True},
            id="patch-boolean-quantity",
        ),
    ],
)
def test_rejected_updates_preserve_original_resource(
    crud_client: HttpClient,
    method: str,
    payload: dict[str, object],
):
    original = _create_item(
        crud_client,
        {
            "name": "notebook",
            "quantity": 3,
            "status": "draft",
        },
    )

    response = getattr(crud_client, method)(
        f"/items/{original['id']}",
        json=payload,
    )

    _assert_error_response(response, 400, "invalid_payload")
    assert _assert_json_response(
        crud_client.get(f"/items/{original['id']}"),
        200,
    ) == original


@pytest.mark.parametrize(
    ("method", "payload"),
    [
        pytest.param("get", None, id="get"),
        pytest.param(
            "put",
            {
                "name": "planner",
                "quantity": 8,
                "status": "ready",
            },
            id="put-valid-replacement",
        ),
        pytest.param(
            "patch",
            {"status": "active"},
            id="patch-valid-partial-update",
        ),
        pytest.param("delete", None, id="delete"),
    ],
)
def test_missing_resources_return_structured_404(
    crud_client: HttpClient,
    method: str,
    payload: dict[str, object] | None,
):
    endpoint = "/items/987654321"
    operation = getattr(crud_client, method)
    response = (
        operation(endpoint)
        if payload is None
        else operation(endpoint, json=payload)
    )

    _assert_error_response(response, 404, "not_found")
    assert _assert_json_response(crud_client.get("/items"), 200) == []


def test_unsupported_request_media_type_does_not_create_item(
    crud_client: HttpClient,
):
    response = crud_client.post(
        "/items",
        json={
            "name": "notebook",
            "quantity": 3,
            "status": "draft",
        },
        headers={"Content-Type": "text/plain"},
    )

    _assert_error_response(response, 415, "unsupported_media_type")
    assert _assert_json_response(crud_client.get("/items"), 200) == []


def test_resource_changes_are_isolated(crud_client: HttpClient):
    first = _create_item(
        crud_client,
        {
            "name": "notebook",
            "quantity": 3,
            "status": "draft",
        },
    )
    second = _create_item(
        crud_client,
        {
            "name": "folder",
            "quantity": 5,
            "status": "stored",
        },
    )

    updated_first = {**first, "status": "active"}
    _assert_json_response(
        crud_client.patch(
            f"/items/{first['id']}",
            json={"status": "active"},
        ),
        200,
    )
    assert _assert_json_response(
        crud_client.get(f"/items/{first['id']}"),
        200,
    ) == updated_first
    assert _assert_json_response(
        crud_client.get(f"/items/{second['id']}"),
        200,
    ) == second

    deleted = crud_client.delete(f"/items/{first['id']}")
    assert_status_code(deleted, 204)
    assert_empty_body(deleted)
    assert _assert_json_response(
        crud_client.get(f"/items/{second['id']}"),
        200,
    ) == second
    assert _assert_json_response(crud_client.get("/items"), 200) == [
        second,
    ]
