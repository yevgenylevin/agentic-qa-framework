from pathlib import Path

import pytest

from exercises.api_testing.api_dataset import ApiScenario, assert_api_scenario, load_api_dataset


DATASET_PATH = Path(__file__).resolve().parent / "data" / "paginated_item_cases.yaml"
SCENARIOS = load_api_dataset(DATASET_PATH)


@pytest.fixture
def seeded_collection(crud_client):
    records = (
        ("Desk Lamp", 5, "active"),
        ("Laptop stand", 16, "active"),
        ("Desk mat", 12, "active"),
        ("Travel pouch", 0, "discontinued"),
        ("Desk shelf", 12, "active"),
    )
    for item_id, (name, quantity, status) in enumerate(records, start=1):
        fields = {"name": name, "quantity": quantity, "status": status}
        response = crud_client.post("/items", json=fields)
        assert response.status_code == 201
        assert response.json()["id"] == item_id
    return crud_client


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario.id)
def test_paginated_api_dataset(scenario: ApiScenario, seeded_collection, openapi_validator):
    assert_api_scenario(scenario, seeded_collection, openapi_validator)
