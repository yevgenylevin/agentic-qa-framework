from pathlib import Path

import pytest

from exercises.api_testing.api_dataset import ApiScenario, assert_api_scenario, load_api_dataset


DATASET_PATH = Path(__file__).resolve().parent / "data" / "paginated_item_cases.yaml"
SCENARIOS = load_api_dataset(DATASET_PATH)


def _read_inventory(client, validator):
    with client.get("/items") as response:
        return validator.assert_response(
            response,
            path="/items",
            method="GET",
            expected_status=200,
        )


def _prepare_seeded_collection(client, validator, records):
    assert _read_inventory(client, validator) == [], (
        "Inventory must be empty before seeding"
    )

    expected_records = [dict(record) for record in records]

    for expected in expected_records:
        fields = {
            key: value
            for key, value in expected.items()
            if key != "id"
        }

        with client.post("/items", json=fields) as response:
            actual = validator.assert_response(
                response,
                path="/items",
                method="POST",
                expected_status=201,
            )
            assert actual == expected
            assert response.headers["Location"] == f"/items/{expected['id']}"

    assert _read_inventory(client, validator) == expected_records, (
        "Inventory seed does not match expected records"
    )


@pytest.fixture
def seeded_collection(crud_client, openapi_validator, pagination_seed_records):
    _prepare_seeded_collection(
        crud_client, openapi_validator, pagination_seed_records
    )
    return crud_client


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario.id)
def test_paginated_api_dataset(scenario: ApiScenario, seeded_collection, openapi_validator):
    assert_api_scenario(scenario, seeded_collection, openapi_validator)


def test_seed_preparation_rejects_nonempty_inventory(
    crud_client, openapi_validator, pagination_seed_records
):
    with crud_client.post(
        "/items",
        json={"name": "Existing item", "quantity": 1, "status": "active"},
    ) as response:
        assert response.status_code == 201

    original = _read_inventory(crud_client, openapi_validator)

    with pytest.raises(AssertionError, match="Inventory must be empty"):
        _prepare_seeded_collection(
            crud_client, openapi_validator, pagination_seed_records
        )

    assert _read_inventory(crud_client, openapi_validator) == original


def test_seed_preparation_detects_persisted_state_mismatch(
    crud_client, openapi_validator, pagination_seed_records, monkeypatch
):
    original_post = crud_client.post

    def post_with_mutation(*args, **kwargs):
        response = original_post(*args, **kwargs)

        if response.status_code == 201 and response.json()["id"] == 1:
            with crud_client.patch("/items/1", json={"quantity": 999}) as changed:
                assert changed.status_code == 200

        return response

    monkeypatch.setattr(crud_client, "post", post_with_mutation)

    with pytest.raises(AssertionError, match="Inventory seed does not match"):
        _prepare_seeded_collection(
            crud_client, openapi_validator, pagination_seed_records
        )
