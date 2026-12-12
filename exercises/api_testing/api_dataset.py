"""Load declarative API scenarios and assert individual responses."""

from dataclasses import dataclass, field
from math import isfinite
from pathlib import Path
from typing import Any, ClassVar, Literal

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.openapi_response_validator import OpenApiResponseValidator
from exercises.file_handling.yaml_configuration_validator import (
    require_fields,
    require_integer,
    require_text,
    require_type,
)
from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
    parse_configuration,
)
from exercises.structured_data.json_defensive_parsing import ResponseValidationError
from exercises.structured_data.json_strict_parsing import parse_json_strict


class ApiDatasetError(ValueError):
    """Raised when an API dataset cannot be loaded or violates its schema."""


type QueryValue = str | int | float | bool
type QueryParams = tuple[tuple[str, QueryValue], ...]


@dataclass(frozen=True, slots=True)
class ApiRequest:
    method: ClassVar[Literal["GET"]] = "GET"
    path: ClassVar[Literal["/items/paginated"]] = "/items/paginated"
    params: QueryParams | None = field(default=None, repr=False)


@dataclass(frozen=True, slots=True)
class ExpectedPage:
    status: ClassVar[Literal[200]] = 200
    item_ids: tuple[int, ...]
    total: int


@dataclass(frozen=True, slots=True)
class ExpectedError:
    status: ClassVar[Literal[400]] = 400
    error_code: str


@dataclass(frozen=True, slots=True)
class ApiScenario:
    id: str
    description: str
    request: ApiRequest
    expected: ExpectedPage | ExpectedError


def load_api_dataset(path: Path | str) -> tuple[ApiScenario, ...]:
    """Read and validate all scenarios before returning any of them."""
    source = Path(path)
    suffix = source.suffix.lower()
    parsers = {".yaml": parse_configuration, ".yml": parse_configuration, ".json": parse_json_strict}
    if suffix not in parsers:
        raise ApiDatasetError(f"{source}: expected a YAML or JSON dataset")

    try:
        content = source.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        raise ApiDatasetError(f"{source}: cannot read dataset ({type(error).__name__})") from None

    try:
        document = parsers[suffix](content)
        return _validate_dataset(document)
    except (ConfigurationError, ResponseValidationError) as error:
        # YAML diagnostics may include source excerpts after the first line.
        summary = str(error).partition("\n")[0]
        raise ApiDatasetError(f"{source}: {summary}") from None
    except (ValueError, RecursionError):
        raise ApiDatasetError(f"{source}: invalid numeric value or excessive nesting") from None


def _validate_dataset(document: Any) -> tuple[ApiScenario, ...]:
    require_fields(document, {"cases"}, "dataset")
    cases = document["cases"]
    require_type(cases, list, "cases")
    if not cases:
        raise ConfigurationError("cases must contain at least one scenario")

    scenarios = []
    seen_ids: set[str] = set()
    for index, case in enumerate(cases):
        location = f"cases[{index}]"
        require_type(case, dict, location)
        case_id = case.get("id")
        if isinstance(case_id, str) and case_id.strip():
            location = f"{location} ({case_id!r})"
        require_fields(case, {"id", "description", "request", "expected"}, location)
        require_text(case_id, f"{location}.id")
        require_text(case["description"], f"{location}.description")
        if case_id in seen_ids:
            raise ConfigurationError(f"{location}.id duplicates an earlier scenario ID")

        scenarios.append(ApiScenario(
            id=case_id,
            description=case["description"],
            request=_validate_request(case["request"], f"{location}.request"),
            expected=_validate_expected(case["expected"], f"{location}.expected"),
        ))
        seen_ids.add(case_id)

    return tuple(scenarios)


def _validate_request(data: Any, location: str) -> ApiRequest:
    require_fields(data, {"method", "path"}, location, optional_fields={"params"})
    if data["method"] != ApiRequest.method:
        raise ConfigurationError(f"{location}.method must be GET")
    if data["path"] != ApiRequest.path:
        raise ConfigurationError(f"{location}.path must be /items/paginated")

    params = None
    if "params" in data:
        params = _normalize_params(data["params"], f"{location}.params")
    return ApiRequest(params=params)


def _normalize_params(data: Any, location: str) -> QueryParams:
    if isinstance(data, dict):
        pairs = data.items()
    elif isinstance(data, list):
        pairs = data
    else:
        raise ConfigurationError(f"{location} must be a mapping or a list of key-value pairs")

    normalized = []
    for index, pair in enumerate(pairs):
        pair_location = f"{location}[{index}]"
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ConfigurationError(f"{pair_location} must contain a key and a value")
        key, value = pair
        require_type(key, str, f"{pair_location}.key")
        if type(value) not in (str, int, float, bool) or (
            isinstance(value, float) and not isfinite(value)
        ):
            raise ConfigurationError(
                f"{pair_location}.value for key {key!r} must be a string, "
                "integer, finite float or boolean"
            )
        normalized.append((key, value))

    return tuple(normalized)


def _validate_expected(data: Any, location: str) -> ExpectedPage | ExpectedError:
    require_fields(
        data, {"status"}, location, optional_fields={"item_ids", "total", "error_code"}
    )
    status = data["status"]
    require_type(status, int, f"{location}.status")
    if status == 200:
        require_fields(data, {"status", "item_ids", "total"}, location)
        require_type(data["item_ids"], list, f"{location}.item_ids")
        for index, item_id in enumerate(data["item_ids"]):
            require_integer(item_id, 1, f"{location}.item_ids[{index}]")
        require_integer(data["total"], 0, f"{location}.total")
        return ExpectedPage(item_ids=tuple(data["item_ids"]), total=data["total"])

    if status == 400:
        require_fields(data, {"status", "error_code"}, location)
        require_text(data["error_code"], f"{location}.error_code")
        return ExpectedError(error_code=data["error_code"])

    raise ConfigurationError(f"{location}.status must be 200 or 400")


def assert_api_scenario(
    scenario: ApiScenario, client: HttpClient, validator: OpenApiResponseValidator
) -> None:
    """Execute one validated scenario and verify its contract and expected values."""
    request = scenario.request
    expected = scenario.expected
    response = client.request(request.method, request.path, params=request.params)
    try:
        payload = validator.assert_response(
            response, path=request.path, method=request.method, expected_status=expected.status
        )
    except AssertionError as error:
        raise AssertionError(f"Scenario {scenario.id!r}: {error}") from None

    if isinstance(expected, ExpectedPage):
        actual_ids = tuple(item["id"] for item in payload["items"])
        _assert_expected_value(scenario.id, "ordered item IDs", actual_ids, expected.item_ids)
        _assert_expected_value(scenario.id, "total", payload["total"], expected.total)
    else:
        _assert_expected_value(
            scenario.id, "error code", payload["error"]["code"], expected.error_code
        )


def _assert_expected_value(
    scenario_id: str, field_name: str, actual: object, expected: object
) -> None:
    if actual != expected:
        raise AssertionError(
            f"Scenario {scenario_id!r}: expected {field_name} {expected!r}, got {actual!r}"
        )
