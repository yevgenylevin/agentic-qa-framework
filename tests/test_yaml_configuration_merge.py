from copy import deepcopy

import pytest

from exercises.file_handling.yaml_configuration_merge import (
    merge_configurations
)

from exercises.file_handling.yaml_file_operations import (
    CONFIG_PATH
)

from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
    parse_configuration
)

from exercises.file_handling.yaml_configuration_validator import (
    validate_configuration
)

@pytest.mark.parametrize(
    "base,override,expected",
    [
        (
            {"timeout": 30},
            {"timeout": 60},
            {"timeout": 60}
        ),
        (
            {"headless": True},
            {"headless": False},
            {"headless": False}
        ),
        (
            {"retries": 3},
            {"retries": 0},
            {"retries": 0}
        ),
        (
            {"browser": "chromium"},
            {"browser": "firefox"},
            {"browser": "firefox"}
        ),
        (
            {"proxy": "localhost"},
            {"proxy": None},
            {"proxy": None}
        ),
        (
            {"formats": ["json", "csv"]},
            {"formats": ["json"]},
            {"formats": ["json"]}
        ),
        (
            {"formats": ["json"]},
            {"formats": []},
            {"formats": []}
        ),
        (
            {"timeout": 30},
            {},
            {"timeout": 30}
        ),
        (
            {},
            {"timeout": 30},
            {"timeout": 30}
        ),
        (
            {"timeout": 30},
            {"retries": 2},
            {"timeout": 30, "retries": 2}
        ),
        (
            {"browser": {"name": "chromium", "timeout": 30}},
            {"browser": {"timeout": 60}},
            {"browser": {"name": "chromium", "timeout": 60}}
        ),
        (
            {"browser": {"name": "chromium"}},
            {"browser": {}},
            {"browser": {"name": "chromium"}}
        ),
        (
            {"browser": {"name": "chromium"}},
            {"browser": None},
            {"browser": None}
        ),
        (
            {"browser": None},
            {"browser": {"name": "chromium"}},
            {"browser": {"name": "chromium"}}
        ),
        (
            {"a": {"b": {"c": 1, "d": 2}}},
            {"a": {"b": {"c": 3}}},
            {"a": {"b": {"c": 3, "d": 2}}}
        )
    ],
    ids=[
        "integer-replacement",
        "boolean-replacement",
        "zero-value-replacement",
        "string-replacement",
        "null-replacement",
        "list-replacement",
        "empty-list-replacement",
        "empty-override",
        "empty-base",
        "new-field",
        "nested-merge",
        "empty-nested-override",
        "mapping-to-null",
        "null-to-mapping",
        "deeply-nested-merge"
    ]
)
def test_configuration_merge(
    base,
    override,
    expected
):

    original_base = deepcopy(base)
    original_override = deepcopy(override)

    result = merge_configurations(base, override)

    assert result == expected

    assert base == original_base
    assert override == original_override

    assert result is not base
    assert result is not override

def test_merged_configuration_isolated_from_base():

    base = {
        "browser": {
            "name": "chromium",
            "supported": ["chromium", "firefox"]
        }
    }

    result = merge_configurations(base, {})

    result["browser"]["name"] = "webkit"
    result["browser"]["supported"].append("webkit")

    assert base["browser"]["name"] == "chromium"

    assert base["browser"]["supported"] == [
        "chromium",
        "firefox"
    ]


def test_merged_configuration_isolated_from_override():

    base = {
        "reporting": {
            "formats": ["json"]
        }
    }

    override = {
        "reporting": {
            "formats": ["csv"]
        }
    }

    result = merge_configurations(base, override)

    result["reporting"]["formats"].append("json")

    assert override["reporting"]["formats"] == ["csv"]

    assert base["reporting"]["formats"] == ["json"]


def test_new_nested_field_isolation():

    base = {}

    override = {
        "browser": {
            "name": "chromium"
        }
    }

    result = merge_configurations(base, override)

    result["browser"]["name"] = "firefox"

    assert override["browser"]["name"] == "chromium"

    assert base == {}


def test_independent_merge_executions():

    base = {
        "browser": {
            "name": "chromium",
            "timeout": 30
        }
    }

    first = merge_configurations(base, {})
    second = merge_configurations(base, {})

    first["browser"]["timeout"] = 60

    assert second["browser"]["timeout"] == 30
    assert base["browser"]["timeout"] == 30

def test_multiple_configuration_layers():

    base = {
        "browser": {
            "name": "chromium",
            "headless": True,
            "timeout": 30000
        }
    }

    environment = {
        "browser": {
            "headless": False,
            "timeout": 60000
        }
    }

    runtime = {
        "browser": {
            "name": "firefox",
            "timeout": 10000
        }
    }

    environment_configuration = merge_configurations(
        base,
        environment
    )

    final_configuration = merge_configurations(
        environment_configuration,
        runtime
    )

    assert final_configuration == {
        "browser": {
            "name": "firefox",
            "headless": False,
            "timeout": 10000
        }
    }

@pytest.mark.parametrize(
    "override,expected_error",
    [
        (
            {"browser": {"timeout": -100}},
            "browser.timeout must be at least 1"
        ),
        (
            {"browser": {"timeout": True}},
            "browser.timeout must be int"
        ),
        (
            {"browser": {"timout": 60000}},
            "browser: unexpected fields"
        ),
        (
            {"browser": None},
            "browser must be a mapping"
        ),
        (
            {"reporting": {"formats": []}},
            "reporting.formats must not be empty"
        ),
        (
            {"environment": "unknown"},
            "environment has unsupported value"
        ),
        (
            {"api": {"base_url": "ftp://example.com"}},
            "api.base_url must use HTTP or HTTPS"
        ),
        (
            {"unexpected_section": {}},
            "configuration: unexpected fields"
        )
    ],
    ids=[
        "negative-timeout-override",
        "boolean-timeout-override",
        "misspelled-nested-field",
        "null-section-override",
        "empty-report-formats",
        "unsupported-environment",
        "invalid-api-url-override",
        "unexpected-root-section"
    ]
)
def test_invalid_merged_configuration(
    override,
    expected_error
):

    base = parse_configuration(
        CONFIG_PATH.read_text(encoding="utf-8")
    )

    validate_configuration(base)

    original_base = deepcopy(base)
    original_override = deepcopy(override)

    merged = merge_configurations(
        base,
        override
    )

    with pytest.raises(ConfigurationError) as error:
        validate_configuration(merged)

    assert expected_error in str(error.value)

    assert base == original_base
    assert override == original_override

    validate_configuration(base)