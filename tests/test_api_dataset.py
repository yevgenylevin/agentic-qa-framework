import json
import runpy
import traceback
from pathlib import Path
from unittest.mock import Mock

import pytest
import requests

from exercises.api_testing.api_dataset import (
    ApiDatasetError,
    ApiRequest,
    ApiScenario,
    ExpectedError,
    ExpectedPage,
    assert_api_scenario,
    load_api_dataset,
)
from exercises.api_testing.http_client import HttpClient


@pytest.fixture
def valid_case():
    return {
        "id": "desk-page",
        "description": "The first desk page has one matching item.",
        "request": {"method": "GET", "path": "/items/paginated", "params": {"name": "desk", "limit": 1}},
        "expected": {"status": 200, "item_ids": [1], "total": 3},
    }


def _write_json(path, cases):
    path.write_text(json.dumps({"cases": cases}), encoding="utf-8")
    return path


def test_yaml_and_json_normalize_to_equivalent_scenarios(tmp_path, valid_case):
    negative = {
        "id": "bad-query",
        "description": "Preserve negative inputs without applying API query rules.",
        "request": {
            "method": "GET", "path": "/items/paginated",
            "params": [["page", 0], ["page", -1], ["name", ""], ["unknown", True]],
        },
        "expected": {"status": 400, "error_code": "invalid_query"},
    }
    json_file = _write_json(tmp_path / "cases.json", [valid_case, negative])
    yaml_file = tmp_path / "cases.yml"
    yaml_file.write_text("""
cases:
  - id: desk-page
    description: The first desk page has one matching item.
    request:
      method: GET
      path: /items/paginated
      params: {name: desk, limit: 1}
    expected: {status: 200, item_ids: [1], total: 3}
  - id: bad-query
    description: Preserve negative inputs without applying API query rules.
    request:
      method: GET
      path: /items/paginated
      params: [[page, 0], [page, -1], [name, ""], [unknown, true]]
    expected: {status: 400, error_code: invalid_query}
""", encoding="utf-8")

    scenarios = load_api_dataset(yaml_file)

    assert scenarios == load_api_dataset(json_file)
    assert scenarios == (
        ApiScenario(
            id="desk-page", description=valid_case["description"],
            request=ApiRequest(params=(("name", "desk"), ("limit", 1))),
            expected=ExpectedPage(item_ids=(1,), total=3),
        ),
        ApiScenario(
            id="bad-query", description=negative["description"],
            request=ApiRequest(params=(("page", 0), ("page", -1), ("name", ""), ("unknown", True))),
            expected=ExpectedError(error_code="invalid_query"),
        ),
    )


def test_request_can_omit_params(tmp_path, valid_case):
    del valid_case["request"]["params"]

    scenario, = load_api_dataset(_write_json(tmp_path / "cases.json", [valid_case]))

    assert scenario.request == ApiRequest()


def test_missing_dataset_reports_source(tmp_path):
    source = tmp_path / "missing.yaml"

    with pytest.raises(ApiDatasetError, match="missing.yaml.*FileNotFoundError"):
        load_api_dataset(source)


@pytest.mark.parametrize(
    ("filename", "content", "expected_error"),
    [
        ("cases.csv", "cases", "expected a YAML or JSON dataset"),
        ("cases.yaml", "", "root must be a mapping"),
        ("cases.yaml", "cases: [do-not-echo-this-payload", "Invalid YAML"),
        ("cases.json", '{"cases":["do-not-echo-this-payload",]}', "Invalid JSON syntax"),
        ("cases.yaml", "cases:\n  - request: {params: {page: 1, page: 2}}", "Duplicate configuration key.*page"),
        ("cases.json", '{"cases":[{"request":{"params":{"page":1,"page":2}}}]}', "Duplicate JSON key.*page"),
        ("cases.json", "[]", "dataset must be a mapping"),
        ("cases.json", "{}", "missing fields.*cases"),
        ("cases.yaml", "cases: []", "cases must contain at least one scenario"),
        ("cases.json", '{"cases":{}}', "cases must be list"),
        ("cases.yaml", "cases: []\nextra: true", "dataset: unexpected fields.*extra"),
    ],
)
def test_invalid_files_report_file_and_error_without_source_excerpt(
    tmp_path, filename, content, expected_error
):
    source = tmp_path / filename
    source.write_text(content, encoding="utf-8")

    with pytest.raises(ApiDatasetError, match=expected_error) as raised:
        load_api_dataset(source)

    assert filename in str(raised.value)
    assert "do-not-echo-this-payload" not in "".join(traceback.format_exception(raised.value))


@pytest.mark.parametrize(
    ("field_path", "value", "error"),
    [
        (("id",), " \t", r"\.id must not be empty"),
        (("id",), 1, r"\.id must be str"),
        (("description",), "", r"\.description must not be empty"),
        (("unexpected",), True, r"unexpected fields.*unexpected"),
        (("request",), [], r"\.request must be a mapping"),
        (("request", "method"), "POST", r"\.request\.method must be GET"),
        (("request", "headers"), {}, r"\.request: unexpected fields.*headers"),
        (("request", "path"), "/items", r"\.request\.path must be /items/paginated"),
        (("request", "path"), "http://other.test/items/paginated", r"\.request\.path must be /items/paginated"),
        (("request", "path"), "/items/paginated?page=2", r"\.request\.path must be /items/paginated"),
        (("request", "params"), "page=2", r"\.request\.params must be a mapping or a list"),
        (("request", "params"), [["page"]], r"\.params\[0\] must contain a key and a value"),
        (("request", "params"), [[4, 2]], r"\.params\[0\]\.key must be str"),
        (("request", "params"), {"page": {"nested": True}}, r"\.params\[0\]\.value for key 'page' must be"),
        (("expected", "status"), True, r"\.expected\.status must be int"),
        (("expected", "status"), 404, r"\.expected\.status must be 200 or 400"),
        (("expected", "item_ids"), [True], r"\.expected\.item_ids\[0\] must be int"),
        (("expected", "total"), False, r"\.expected\.total must be int"),
        (("expected", "total"), -1, r"\.expected\.total must be at least 0"),
        (("expected", "error_code"), "invalid_query", r"\.expected: unexpected fields.*error_code"),
        (("expected",), {"status": 200, "total": 0}, r"\.expected: missing fields.*item_ids"),
        (("expected",), {"status": 400}, r"\.expected: missing fields.*error_code"),
        (("expected",), {"status": 400, "error_code": " "}, r"\.expected\.error_code must not be empty"),
        (
            ("expected",), {"status": 400, "error_code": "invalid_query", "item_ids": [], "total": 0},
            r"\.expected: unexpected fields.*item_ids.*total",
        ),
    ],
)
def test_invalid_scenarios_report_case_location_and_field(tmp_path, valid_case, field_path, value, error):
    target = valid_case
    for key in field_path[:-1]:
        target = target[key]
    target[field_path[-1]] = value

    source = _write_json(tmp_path / "cases.json", [valid_case])

    with pytest.raises(ApiDatasetError, match=rf"cases\[0\].*{error}") as raised:
        load_api_dataset(source)

    if field_path != ("id",):
        assert "desk-page" in str(raised.value)


def test_duplicate_scenario_id_in_later_case_is_rejected(tmp_path, valid_case):
    source = _write_json(tmp_path / "cases.json", [valid_case, valid_case])

    with pytest.raises(ApiDatasetError, match=r"cases\[1\].*desk-page.*\.id duplicates"):
        load_api_dataset(source)


def test_external_dataset_discovery_during_collection_is_cwd_independent(tmp_path, monkeypatch):
    integration_path = Path(__file__).resolve().with_name("test_api_dataset_integration.py")
    transport = Mock(side_effect=AssertionError("Collection must never send HTTP requests"))
    monkeypatch.setattr(HttpClient, "request", transport)
    monkeypatch.chdir(tmp_path)

    collected = runpy.run_path(str(integration_path))

    assert collected["DATASET_PATH"].is_file()
    assert collected["SCENARIOS"][0].id == "default-order-second-page"
    transport.assert_not_called()


def test_scenario_failure_reports_id_and_order_without_query_values(
    tmp_path, valid_case, openapi_validator
):
    valid_case["request"]["params"] = {"name": "do-not-echo-this-payload"}
    valid_case["expected"]["item_ids"] = [1, 2]
    scenario, = load_api_dataset(_write_json(tmp_path / "cases.json", [valid_case]))
    response = requests.Response()
    response.status_code = 200
    response.headers["Content-Type"] = "application/json"
    response._content = json.dumps({
        "items": [
            {"id": 2, "name": "Desk mat", "quantity": 2, "status": "active"},
            {"id": 1, "name": "Desk lamp", "quantity": 1, "status": "active"},
        ],
        "page": 1, "limit": 10, "total": 3, "total_pages": 1,
        "has_next": False, "has_previous": False,
    }).encode("utf-8")
    client = Mock(spec=HttpClient)
    client.request.return_value = response

    with pytest.raises(AssertionError, match=r"desk-page.*ordered item IDs.*\(1, 2\).*\(2, 1\)") as raised:
        assert_api_scenario(scenario, client, openapi_validator)

    assert "do-not-echo-this-payload" not in str(raised.value)
    client.request.assert_called_once_with("GET", "/items/paginated", params=scenario.request.params)
