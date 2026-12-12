"""Load and execute declarative workflows for the local item CRUD API."""

import json
import re
from dataclasses import dataclass, field
from math import isfinite
from pathlib import Path
from typing import Any

from requests.exceptions import RequestException

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import HttpTransportError
from exercises.api_testing.openapi_response_validator import (
    OpenApiResponseConfigurationError,
    OpenApiResponseValidator,
)
from exercises.api_testing.response_processing import ResponseProcessingError
from exercises.file_handling.yaml_configuration_validator import require_fields, require_text, require_type
from exercises.file_handling.yaml_strict_parser import ConfigurationError, parse_configuration
from exercises.structured_data.json_defensive_parsing import ResponseValidationError
from exercises.structured_data.json_strict_parsing import parse_json_strict


_ITEM_PATH = "/items/{item_id}"
_OPERATIONS = {
    "POST": ("/items", {201, 400, 415}),
    "GET": (_ITEM_PATH, {200, 404}),
    "PUT": (_ITEM_PATH, {200, 400, 404, 415}),
    "PATCH": (_ITEM_PATH, {200, 400, 404, 415}),
    "DELETE": (_ITEM_PATH, {204, 404}),
}
_JSON_METHODS = {"POST", "PUT", "PATCH"}
_PLACEHOLDER = re.compile(r"\{[^{}]+\}")
_PARSERS = {".json": parse_json_strict, ".yaml": parse_configuration, ".yml": parse_configuration}


class WorkflowDatasetError(ValueError):
    """Raised when a workflow dataset cannot be read or validated."""


class WorkflowExecutionError(AssertionError):
    """Raised with workflow and step context when execution stops."""


@dataclass(frozen=True, slots=True)
class WorkflowRequest:
    method: str
    path: str
    body_json: str | None = field(repr=False)


@dataclass(frozen=True, slots=True)
class WorkflowExpectation:
    status: int
    fields_json: str | None = field(repr=False)
    error_code: str | None


@dataclass(frozen=True, slots=True)
class WorkflowStep:
    id: str
    request: WorkflowRequest
    expected: WorkflowExpectation
    capture_item_id: bool


@dataclass(frozen=True, slots=True)
class ApiWorkflow:
    id: str
    description: str
    steps: tuple[WorkflowStep, ...]


def load_api_workflows(path: Path | str) -> tuple[ApiWorkflow, ...]:
    """Parse and validate the entire workflow dataset without sending requests."""
    source = Path(path)
    parser = _PARSERS.get(source.suffix.lower())
    if parser is None:
        raise WorkflowDatasetError(f"{source}: expected a YAML or JSON workflow dataset")
    try:
        content = source.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        raise WorkflowDatasetError(f"{source}: cannot read workflow dataset ({type(error).__name__})") from None

    try:
        return _validate_dataset(parser(content))
    except (ConfigurationError, ResponseValidationError) as error:
        summary = str(error).partition("\n")[0]
        raise WorkflowDatasetError(f"{source}: {summary}") from None
    except (ValueError, RecursionError):
        raise WorkflowDatasetError(f"{source}: invalid numeric value or excessive nesting") from None


def _validate_dataset(document: Any) -> tuple[ApiWorkflow, ...]:
    require_fields(document, {"workflows"}, "dataset")
    entries = document["workflows"]
    require_type(entries, list, "workflows")
    if not entries:
        raise ConfigurationError("workflows must contain at least one workflow")

    workflows = []
    seen_ids: set[str] = set()
    for index, entry in enumerate(entries):
        location = _entry_location(entry, f"workflows[{index}]")
        require_fields(entry, {"id", "description", "steps"}, location)
        workflow_id = entry["id"]
        require_text(workflow_id, f"{location}.id")
        require_text(entry["description"], f"{location}.description")
        if workflow_id in seen_ids:
            raise ConfigurationError(f"{location}.id duplicates an earlier workflow ID")
        seen_ids.add(workflow_id)
        workflows.append(ApiWorkflow(
            workflow_id, entry["description"], _validate_steps(entry["steps"], location)
        ))
    return tuple(workflows)


def _entry_location(entry: Any, location: str) -> str:
    require_type(entry, dict, location)
    entry_id = entry.get("id")
    if isinstance(entry_id, str) and entry_id.strip():
        return f"{location} ({entry_id!r})"
    return location


def _validate_steps(entries: Any, workflow_location: str) -> tuple[WorkflowStep, ...]:
    location = f"{workflow_location}.steps"
    require_type(entries, list, location)
    if not entries:
        raise ConfigurationError(f"{location} must contain at least one step")

    steps = []
    seen_ids: set[str] = set()
    item_id_declared = False
    for index, entry in enumerate(entries):
        step_location = _entry_location(entry, f"{location}[{index}]")
        require_fields(entry, {"id", "request", "expected"}, step_location, optional_fields={"capture"})
        step_id = entry["id"]
        require_text(step_id, f"{step_location}.id")
        if step_id in seen_ids:
            raise ConfigurationError(f"{step_location}.id duplicates an earlier step ID")
        seen_ids.add(step_id)

        request = _validate_request(entry["request"], f"{step_location}.request")
        if request.path == _ITEM_PATH and not item_id_declared:
            raise ConfigurationError(f"{step_location}.request.path references item_id before capture")
        expected = _validate_expected(entry["expected"], request.method, f"{step_location}.expected")

        capture_item_id = "capture" in entry
        if capture_item_id:
            capture_location = f"{step_location}.capture"
            require_fields(entry["capture"], {"item_id"}, capture_location)
            if entry["capture"]["item_id"] != "id" or request.method != "POST" or expected.status != 201:
                raise ConfigurationError(f"{capture_location} must capture id from a successful creation")
            if item_id_declared:
                raise ConfigurationError(f"{capture_location} redefines item_id")
            item_id_declared = True

        steps.append(WorkflowStep(step_id, request, expected, capture_item_id))
    return tuple(steps)


def _validate_request(data: Any, location: str) -> WorkflowRequest:
    require_fields(data, {"method", "path"}, location, optional_fields={"json"})
    method = data["method"]
    require_type(method, str, f"{location}.method")
    if method not in _OPERATIONS:
        raise ConfigurationError(f"{location}.method is unsupported")
    path = data["path"]
    allowed_path, _ = _OPERATIONS[method]
    if path != allowed_path:
        raise ConfigurationError(f"{location}.path must be {allowed_path}")

    body = None
    if "json" in data:
        if method not in _JSON_METHODS:
            raise ConfigurationError(f"{location}.json is unsupported for {method}")
        if data["json"] is None:
            raise ConfigurationError(f"{location}.json cannot be top-level null")
        body = _encode_json(data["json"], f"{location}.json")
    return WorkflowRequest(method, path, body)


def _validate_expected(data: Any, method: str, location: str) -> WorkflowExpectation:
    require_fields(data, {"status"}, location, optional_fields={"fields", "error_code"})
    status = data["status"]
    require_type(status, int, f"{location}.status")
    if status not in _OPERATIONS[method][1]:
        raise ConfigurationError(f"{location}.status is undocumented for {method}")

    fields = None
    if "fields" in data:
        if status not in {200, 201}:
            raise ConfigurationError(f"{location}.fields requires a successful JSON object response")
        require_type(data["fields"], dict, f"{location}.fields")
        fields = _encode_json(data["fields"], f"{location}.fields")

    error_code = data.get("error_code")
    if "error_code" in data:
        if status < 400:
            raise ConfigurationError(f"{location}.error_code requires an error response")
        require_text(error_code, f"{location}.error_code")
        _validate_json_value(error_code, f"{location}.error_code")
    return WorkflowExpectation(status, fields, error_code)


def _encode_json(value: Any, location: str) -> str:
    _validate_json_value(value, location)
    return json.dumps(value, sort_keys=True, allow_nan=False)


def _validate_json_value(value: Any, location: str) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            require_type(key, str, f"{location} key")
            _validate_json_value(key, f"{location} key")
            _validate_json_value(child, f"{location}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _validate_json_value(child, f"{location}[{index}]")
    elif isinstance(value, str):
        if _PLACEHOLDER.search(value):
            raise ConfigurationError(f"{location} must not contain a placeholder")
    elif type(value) not in (int, float, bool, type(None)) or (
        isinstance(value, float) and not isfinite(value)
    ):
        raise ConfigurationError(f"{location} must be a JSON value with finite numbers")


def assert_api_workflow(
    workflow: ApiWorkflow, client: HttpClient, validator: OpenApiResponseValidator
) -> None:
    """Execute the validated workflow in order with a fresh capture context."""
    item_id = None
    for step in workflow.steps:
        location = f"Workflow {workflow.id!r}, step {step.id!r}"
        request = step.request
        path = request.path
        if path == _ITEM_PATH:
            if item_id is None:
                raise WorkflowExecutionError(f"{location}: item_id is unavailable")
            path = f"/items/{item_id}"
        options = {} if request.body_json is None else {"json": json.loads(request.body_json)}
        try:
            response = client.request(request.method, path, **options)
        except (HttpTransportError, RequestException) as error:
            raise WorkflowExecutionError(f"{location}: transport failed ({type(error).__name__})") from None

        expected = step.expected
        try:
            payload = validator.assert_response(
                response, path=request.path, method=request.method, expected_status=expected.status
            )
        except (AssertionError, OpenApiResponseConfigurationError, ResponseProcessingError):
            if response.status_code != expected.status:
                raise WorkflowExecutionError(
                    f"{location}: expected HTTP {expected.status}, got {response.status_code}"
                ) from None
            raise WorkflowExecutionError(f"{location}: response failed OpenAPI validation") from None

        _assert_expected_values(payload, expected, location)
        if step.capture_item_id:
            captured = payload.get("id") if isinstance(payload, dict) else None
            if type(captured) is not int or captured <= 0:
                raise WorkflowExecutionError(f"{location}: capture requires a positive integer id")
            item_id = captured


def _assert_expected_values(payload: Any, expected: WorkflowExpectation, location: str) -> None:
    if expected.fields_json is not None:
        for name, value in json.loads(expected.fields_json).items():
            if name not in payload or not _json_values_match(payload[name], value):
                raise WorkflowExecutionError(f"{location}: response field {name!r} did not match")
    if expected.error_code is not None and payload["error"]["code"] != expected.error_code:
        raise WorkflowExecutionError(f"{location}: expected error code {expected.error_code!r}")


def _json_values_match(actual: Any, expected: Any) -> bool:
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(
            _json_values_match(actual[key], value) for key, value in expected.items()
        )
    if isinstance(expected, list):
        return len(actual) == len(expected) and all(
            _json_values_match(actual_item, expected_item)
            for actual_item, expected_item in zip(actual, expected)
        )
    return actual == expected
