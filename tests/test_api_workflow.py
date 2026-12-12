import json
from copy import deepcopy
from unittest.mock import Mock, call

import pytest
import requests

from exercises.api_testing.api_workflow import (
    WorkflowDatasetError,
    WorkflowExecutionError,
    assert_api_workflow,
    load_api_workflows,
)
from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import HttpConnectionError
from exercises.api_testing.openapi_response_validator import OpenApiResponseValidator


@pytest.fixture
def definition():
    return {
        "id": "read-created-item",
        "description": "Read the item created by the first step.",
        "steps": [
            {
                "id": "create",
                "request": {
                    "method": "POST", "path": "/items",
                    "json": {"name": "Notebook", "quantity": 1, "status": "draft"},
                },
                "expected": {"status": 201, "fields": {"name": "Notebook"}},
                "capture": {"item_id": "id"},
            },
            {
                "id": "read",
                "request": {"method": "GET", "path": "/items/{item_id}"},
                "expected": {"status": 200, "fields": {"quantity": 1}},
            },
        ],
    }


def _write_json(tmp_path, *definitions):
    source = tmp_path / "workflows.json"
    source.write_text(json.dumps({"workflows": definitions}), encoding="utf-8")
    return source


def _response(status, payload=None):
    response = requests.Response()
    response.status_code = status
    response.headers["Content-Type"] = "application/json"
    if status == 201:
        response.headers["Location"] = "/items/17"
    response._content = json.dumps(payload).encode("utf-8") if payload is not None else b""
    return response


def test_yaml_and_json_load_equivalent_immutable_workflows(tmp_path, definition):
    yaml_file = tmp_path / "workflows.yaml"
    yaml_file.write_text("""
workflows:
  - id: read-created-item
    description: Read the item created by the first step.
    steps:
      - id: create
        request: {method: POST, path: /items, json: {status: draft, quantity: 1, name: Notebook}}
        expected: {status: 201, fields: {name: Notebook}}
        capture: {item_id: id}
      - id: read
        request: {method: GET, path: "/items/{item_id}"}
        expected: {status: 200, fields: {quantity: 1}}
""", encoding="utf-8")

    yaml_workflow, = load_api_workflows(yaml_file)
    json_workflow, = load_api_workflows(_write_json(tmp_path, definition))

    assert yaml_workflow == json_workflow
    assert tuple(step.id for step in yaml_workflow.steps) == ("create", "read")
    assert yaml_workflow.steps[0].capture_item_id is True


@pytest.mark.parametrize(
    ("suffix", "content", "reason"),
    [
        ("yaml", "workflows: [", "Invalid YAML"),
        ("json", '{"workflows":}', "Invalid JSON syntax"),
        ("yaml", "workflows: [{id: one, id: two}]", "Duplicate configuration key.*id"),
        ("json", '{"workflows":[{"id":"one","id":"two"}]}', "Duplicate JSON key.*id"),
        ("json", '{"workflows":[]}', "must contain at least one workflow"),
        ("json", '{"workflows":{}}', "workflows must be list"),
    ],
)
def test_invalid_workflow_files_are_rejected(tmp_path, suffix, content, reason):
    source = tmp_path / f"workflows.{suffix}"
    source.write_text(content, encoding="utf-8")
    with pytest.raises(WorkflowDatasetError, match=reason):
        load_api_workflows(source)


@pytest.mark.parametrize(
    ("step_index", "field_path", "value", "reason"),
    [
        (0, ("extra",), True, "unexpected fields.*extra"),
        (0, ("request",), {"method": "POST"}, "request: missing fields.*path"),
        (0, ("request", "method"), "HEAD", "method is unsupported"),
        (0, ("request", "path"), "https://outside.test/items", "path must be /items"),
        (1, ("request", "path"), "/items/{other_id}", "path must be /items"),
        (1, ("request", "path"), "/items/17", "path must be /items"),
        (1, ("request", "path"), "/items/{item_id}?extra=1", "path must be /items"),
        (1, ("request", "headers"), {}, "request: unexpected fields.*headers"),
        (1, ("request", "json"), {}, "json is unsupported for GET"),
        (0, ("request", "json", "name"), "Notebook {item_id}", "json.name must not contain a placeholder"),
        (0, ("capture",), {"item_id": "name"}, "capture must capture id"),
        (0, ("capture",), {"other_id": "id"}, "capture: missing fields.*item_id"),
        (1, ("capture",), {"item_id": "id"}, "capture must capture id from a successful creation"),
        (0, ("expected",), {"status": 400, "error_code": "invalid_payload"}, "capture must capture id"),
        (0, ("expected", "status"), True, "status must be int"),
        (0, ("expected", "status"), 404, "status is undocumented for POST"),
        (1, ("expected",), {"status": 404, "fields": {}}, "fields requires a successful JSON object"),
        (1, ("expected", "error_code"), "invalid_payload", "error_code requires an error response"),
        (1, ("expected", "fields", "name"), "{item_id}", "fields.name must not contain a placeholder"),
    ],
)
def test_invalid_steps_identify_workflow_and_step(tmp_path, definition, step_index, field_path, value, reason):
    target = definition["steps"][step_index]
    step_id = target["id"]
    for name in field_path[:-1]:
        target = target[name]
    target[field_path[-1]] = value

    with pytest.raises(WorkflowDatasetError, match=rf"read-created-item.*{step_id}.*{reason}"):
        load_api_workflows(_write_json(tmp_path, definition))


def test_workflow_requires_steps_and_a_unique_workflow_id(tmp_path, definition):
    with pytest.raises(WorkflowDatasetError, match=r"workflows\[1\].*duplicates an earlier workflow ID"):
        load_api_workflows(_write_json(tmp_path, definition, definition))

    definition["steps"] = []
    with pytest.raises(WorkflowDatasetError, match="steps must contain at least one step"):
        load_api_workflows(_write_json(tmp_path, definition))


def test_forward_reference_is_rejected_before_execution(tmp_path, definition):
    definition["steps"].reverse()
    with pytest.raises(WorkflowDatasetError, match="read.*references item_id before capture"):
        load_api_workflows(_write_json(tmp_path, definition))


def test_step_ids_and_captures_cannot_be_redeclared(tmp_path, definition):
    extra_step = deepcopy(definition["steps"][0])
    definition["steps"].append(extra_step)
    with pytest.raises(WorkflowDatasetError, match="create.*duplicates an earlier step ID"):
        load_api_workflows(_write_json(tmp_path, definition))

    extra_step["id"] = "create-again"
    with pytest.raises(WorkflowDatasetError, match="create-again.*redefines item_id"):
        load_api_workflows(_write_json(tmp_path, definition))


@pytest.mark.parametrize("extra", [{"expected": {"status": 204, "fields": {}}}, {"capture": {"item_id": "id"}}])
def test_empty_response_disallows_fields_and_captures(tmp_path, definition, extra):
    definition["steps"][1] = {
        "id": "delete", "request": {"method": "DELETE", "path": "/items/{item_id}"},
        "expected": {"status": 204}, **extra,
    }
    with pytest.raises(WorkflowDatasetError, match="delete.*(fields requires|capture must capture)"):
        load_api_workflows(_write_json(tmp_path, definition))


def test_ordered_requests_use_fresh_capture_context_and_documented_paths(tmp_path, definition):
    workflow, = load_api_workflows(_write_json(tmp_path, definition))
    client = Mock(spec=HttpClient)
    validator = Mock(spec=OpenApiResponseValidator)
    body = definition["steps"][0]["request"]["json"]
    calls = []

    def send(method, path, **options):
        calls.append((method, path, deepcopy(options)))
        if method == "POST":
            options["json"]["name"] = "Modified by injected client"
        return Mock()

    client.request.side_effect = send
    validator.assert_response.side_effect = [
        {"id": 17, **body}, {"id": 17, **body}, {"id": 93, **body}, {"id": 93, **body},
    ]

    assert_api_workflow(workflow, client, validator)
    assert_api_workflow(workflow, client, validator)

    assert calls == [
        ("POST", "/items", {"json": body}), ("GET", "/items/17", {}),
        ("POST", "/items", {"json": body}), ("GET", "/items/93", {}),
    ]
    assert [entry.kwargs for entry in validator.assert_response.call_args_list] == [
        {"path": "/items", "method": "POST", "expected_status": 201},
        {"path": "/items/{item_id}", "method": "GET", "expected_status": 200},
    ] * 2
    client.close.assert_not_called()


@pytest.mark.parametrize("invalid_id", [True, 0, -1, None])
def test_invalid_capture_stops_before_dependent_request(tmp_path, definition, invalid_id):
    workflow, = load_api_workflows(_write_json(tmp_path, definition))
    client = Mock(spec=HttpClient)
    validator = Mock(spec=OpenApiResponseValidator)
    validator.assert_response.return_value = {"id": invalid_id, "name": "Notebook"}

    with pytest.raises(WorkflowExecutionError, match="read-created-item.*create.*positive integer id"):
        assert_api_workflow(workflow, client, validator)

    client.request.assert_called_once()
    client.close.assert_not_called()


@pytest.mark.parametrize(
    ("failure", "message"),
    [
        ("status", "expected HTTP 201, got 400"),
        ("malformed-response", "response failed OpenAPI validation"),
        ("assertion", "response field 'quantity' did not match"),
        ("transport", "transport failed.*HttpConnectionError"),
    ],
)
def test_first_step_failure_stops_before_dependent_request(
    tmp_path, definition, openapi_validator, failure, message
):
    client = Mock(spec=HttpClient)
    if failure == "status":
        client.request.return_value = _response(400)
    elif failure == "malformed-response":
        client.request.return_value = _response(201)
    elif failure == "assertion":
        definition["steps"][0]["expected"]["fields"]["quantity"] = True
        client.request.return_value = _response(201, {
            "id": 17, "name": "Notebook", "quantity": 1, "status": "draft",
        })
    else:
        client.request.side_effect = HttpConnectionError("sensitive-request-sentinel")
    workflow, = load_api_workflows(_write_json(tmp_path, definition))

    with pytest.raises(WorkflowExecutionError, match=rf"read-created-item.*create.*{message}") as raised:
        assert_api_workflow(workflow, client, openapi_validator)

    assert "sensitive-request-sentinel" not in str(raised.value)
    client.request.assert_called_once()
    client.close.assert_not_called()


def test_error_code_mismatch_stops_without_sending_cleanup(tmp_path, definition, openapi_validator):
    definition["steps"][1]["expected"] = {"status": 404, "error_code": "wrong_code"}
    definition["steps"].append({
        "id": "delete", "request": {"method": "DELETE", "path": "/items/{item_id}"},
        "expected": {"status": 204},
    })
    workflow, = load_api_workflows(_write_json(tmp_path, definition))
    client = Mock(spec=HttpClient)
    client.request.side_effect = [
        _response(201, {"id": 17, "name": "Notebook", "quantity": 1, "status": "draft"}),
        _response(404, {"error": {"code": "not_found", "message": "Item resource was not found."}}),
    ]

    with pytest.raises(WorkflowExecutionError, match="read-created-item.*read.*expected error code"):
        assert_api_workflow(workflow, client, openapi_validator)

    assert client.request.call_args_list == [
        call("POST", "/items", json=definition["steps"][0]["request"]["json"]),
        call("GET", "/items/17"),
    ]
    client.close.assert_not_called()
