from pathlib import Path

import pytest

from exercises.api_testing.api_workflow import ApiWorkflow, assert_api_workflow, load_api_workflows


DATASET_PATH = Path(__file__).resolve().parent / "data" / "item_workflows.yaml"
WORKFLOWS = load_api_workflows(DATASET_PATH)


@pytest.mark.parametrize("workflow", WORKFLOWS, ids=lambda workflow: workflow.id)
def test_item_workflow_dataset(workflow: ApiWorkflow, crud_client, openapi_validator):
    initial_items = openapi_validator.assert_response(
        crud_client.get("/items"), path="/items", method="GET", expected_status=200
    )
    assert initial_items == []
    assert_api_workflow(workflow, crud_client, openapi_validator)
