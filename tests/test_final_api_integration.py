from pathlib import Path
from unittest.mock import Mock

import pytest
import requests

from exercises.api_testing.api_dataset import assert_api_scenario, load_api_dataset
from exercises.api_testing.api_workflow import assert_api_workflow
from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.response_processing import parse_json_response
from exercises.api_testing.retry_policy import RetryPolicy
from exercises.api_testing.virtual_service import (
    Interaction,
    InteractionVerificationError,
    ScriptedResponse,
    VirtualService,
)
from exercises.file_handling.unified_configuration_loader import load_unified_configuration


DATA_DIRECTORY = Path(__file__).resolve().parent / "data"
ITEM_PATH = "/items/{item_id}"
PAGINATED_PATH = "/items/paginated"


def _assert_created(response, openapi_validator, expected):
    assert openapi_validator.assert_response(
        response, path="/items", method="POST", expected_status=201,
    ) == expected
    assert response.headers["Location"] == f"/items/{expected['id']}"


def test_inventory_write_replays_and_filtered_pages_agree(crud_client, openapi_validator):
    lamp = {"name": "Desk lamp", "quantity": 4, "status": "active"}
    mat = {"name": "Desk mat", "quantity": 2, "status": "draft"}
    shelf = {"name": "Desk shelf", "quantity": 9, "status": "active"}
    pouch = {"name": "Travel pouch", "quantity": 7, "status": "active"}
    clock = {"name": "Desk clock", "quantity": 8, "status": "draft"}
    key = {"Idempotency-Key": "inventory-desk-mat"}
    original_mat = {"id": 2, **mat}

    _assert_created(crud_client.post("/items", json=lamp), openapi_validator, {"id": 1, **lamp})
    created = crud_client.post("/items", json=mat, headers=key)
    _assert_created(created, openapi_validator, original_mat)
    replay = crud_client.post("/items", json=mat, headers=key)
    _assert_created(replay, openapi_validator, original_mat)
    assert replay.content == created.content

    conflict = crud_client.post("/items", json={**mat, "quantity": 9}, headers=key)
    assert openapi_validator.assert_response(
        conflict, path="/items", method="POST", expected_status=409,
    )["error"]["code"] == "idempotency_conflict"
    assert "Location" not in conflict.headers

    for item_id, payload in ((3, shelf), (4, pouch), (5, clock)):
        _assert_created(
            crud_client.post("/items", json=payload), openapi_validator, {"id": item_id, **payload},
        )

    changes = {"quantity": 9, "status": "active"}
    updated_mat = {**original_mat, **changes}
    assert openapi_validator.assert_response(
        crud_client.patch("/items/2", json=changes), path=ITEM_PATH, method="PATCH", expected_status=200,
    ) == updated_mat

    revised_shelf = {**shelf, "name": "Desk wall shelf"}
    assert openapi_validator.assert_response(
        crud_client.put("/items/3", json=revised_shelf), path=ITEM_PATH, method="PUT", expected_status=200,
    ) == {"id": 3, **revised_shelf}

    filters = {"status": "active", "name": "DESK", "sort": "quantity", "order": "desc", "limit": 2}
    for page, expected_items, has_next, has_previous in (
        (1, [updated_mat, {"id": 3, **revised_shelf}], True, False),
        (2, [{"id": 1, **lamp}], False, True),
    ):
        response = crud_client.get(PAGINATED_PATH, params={**filters, "page": page})
        assert openapi_validator.assert_response(
            response, path=PAGINATED_PATH, method="GET", expected_status=200,
        ) == {
            "items": expected_items, "page": page, "limit": 2, "total": 3, "total_pages": 2,
            "has_next": has_next, "has_previous": has_previous,
        }

    assert openapi_validator.assert_response(
        crud_client.delete("/items/2"), path=ITEM_PATH, method="DELETE", expected_status=204,
    ) is None
    replay_after_delete = crud_client.post("/items", json=mat, headers=key)
    _assert_created(replay_after_delete, openapi_validator, original_mat)
    assert replay_after_delete.content == created.content
    assert openapi_validator.assert_response(
        crud_client.get("/items/2"), path=ITEM_PATH, method="GET", expected_status=404,
    )["error"]["code"] == "not_found"
    assert openapi_validator.assert_response(
        crud_client.get("/items"), path="/items", method="GET", expected_status=200,
    ) == [{"id": 1, **lamp}, {"id": 3, **revised_shelf}, {"id": 4, **pouch}, {"id": 5, **clock}]


def test_workflow_state_is_visible_to_existing_dataset_cases(
    crud_client, openapi_validator, pagination_seed_workflow, pagination_seed_records
):
    cases = {case.id: case for case in load_api_dataset(DATA_DIRECTORY / "paginated_item_cases.yaml")}

    with crud_client.get("/items") as response:
        assert openapi_validator.assert_response(
            response, path="/items", method="GET", expected_status=200,
        ) == []

    assert_api_workflow(pagination_seed_workflow, crud_client, openapi_validator)

    with crud_client.get("/items") as response:
        assert openapi_validator.assert_response(
            response, path="/items", method="GET", expected_status=200,
        ) == [dict(record) for record in pagination_seed_records]

    for case_id in (
        "default-order-second-page", "filtered-quantity-tie-second-page", "inclusive-quantity-window",
    ):
        assert_api_scenario(cases[case_id], crud_client, openapi_validator)


def _local_session():
    session = requests.Session()
    session.trust_env = False
    return session


def test_configured_authenticated_dependency_recovers_with_same_request(tmp_path, caplog):
    credential = "synthetic-integration-key-27"
    credential_name = "QA_INTEGRATION_DEPENDENCY_KEY"
    env_path = tmp_path / ".env"
    env_path.write_text(f"{credential_name}={credential}\n", encoding="utf-8")
    headers = {"X-Dependency-Key": credential, "X-Request-ID": "integration-report-27"}
    query = [("field", "id"), ("field", "name")]
    service = VirtualService([
        Interaction("GET", "/reports", response, query=query, headers=headers)
        for response in (ScriptedResponse(503), ScriptedResponse(200, json_body={"status": "ready"}))
    ])

    with pytest.raises(InteractionVerificationError, match="Unconsumed interactions: 2") as pending:
        service.verify()

    with service.serve() as base_url:
        configuration = load_unified_configuration(
            "staging", env_path=env_path, process_environment={},
            runtime_overrides={"api": {
                "base_url": base_url,
                "timeout": 2,
                "allow_insecure_loopback": True,
                "authentication": {
                    "mode": "api_key", "credential_name": credential_name, "header_name": "X-Dependency-Key",
                },
                "retry_policy": {"max_retries": 1, "base_delay": 0, "max_delay": 0},
            }},
        )
        with HttpClient.from_configuration(
            configuration, env_path=env_path, process_environment={}, session_factory=_local_session,
        ) as client:
            response = client.get(
                "/reports", params=query, headers={"X-Request-ID": "integration-report-27"},
            )

    service.verify()
    assert response.status_code == 200
    assert parse_json_response(response) == {"status": "ready"}
    assert [(attempt.method, attempt.path, attempt.query) for attempt in service.history] == [
        ("GET", "/reports", (("field", ("id", "name")),)),
        ("GET", "/reports", (("field", ("id", "name")),)),
    ]
    diagnostics = str(pending.value) + repr(service.history) + caplog.text
    if credential in diagnostics:
        pytest.fail("Dependency verification exposed the credential", pytrace=False)


def test_dependency_retry_exhaustion_returns_final_parseable_problem_response():
    final_problem = {"title": "Upstream report timed out", "status": 504}
    service = VirtualService([
        Interaction("GET", "/reports", ScriptedResponse(503, json_body={"error": "temporarily unavailable"})),
        Interaction("GET", "/reports", ScriptedResponse(
            504, headers={"Content-Type": "application/problem+json"}, json_body=final_problem,
        )),
    ])
    sleep = Mock()
    policy = RetryPolicy(max_retries=1, base_delay=0, sleep=sleep)

    with service.serve() as base_url, HttpClient(
        base_url, timeout=(1, 3), session_factory=_local_session, retry_policy=policy,
    ) as client:
        response = client.get("/reports")

    service.verify()
    assert len(service.history) == 2
    sleep.assert_not_called()
    assert response.status_code == 504
    assert response.headers["Content-Type"] == "application/problem+json"
    assert parse_json_response(response) == final_problem
