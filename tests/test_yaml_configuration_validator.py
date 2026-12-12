from copy import deepcopy
from pathlib import Path

import pytest

from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
    parse_configuration
)

from exercises.file_handling.yaml_configuration_validator import (
    validate_configuration
)


CONFIG_PATH = (
    Path(__file__).resolve().parents[1]
    / "exercises"
    / "file_handling"
    / "config"
    / "qa_config.yaml"
)


@pytest.fixture
def valid_configuration() -> dict:
    return parse_configuration(
        CONFIG_PATH.read_text(encoding="utf-8")
    )


def set_nested_value(
    configuration: dict,
    path: str,
    value: object
) -> None:

    keys = path.split(".")

    current = configuration

    for key in keys[:-1]:
        current = current[key]

    current[keys[-1]] = value

def test_valid_configuration(valid_configuration):

    validate_configuration(valid_configuration)


@pytest.mark.parametrize(
    "authentication",
    [
        {"mode": "none"},
        {
            "mode": "basic",
            "username_credential_name": "QA_USERNAME",
            "password_credential_name": "QA_PASSWORD",
        },
        {
            "mode": "api_key",
            "credential_name": "QA_API_KEY",
        },
        {
            "mode": "api_key",
            "credential_name": "QA_API_KEY",
            "header_name": "X-API-Key",
        },
        {
            "mode": "bearer",
            "credential_name": "QA_BEARER_TOKEN",
        },
    ],
)
def test_valid_api_authentication_configuration(
    valid_configuration,
    authentication,
):
    valid_configuration["api"]["authentication"] = authentication

    validate_configuration(valid_configuration)


@pytest.mark.parametrize(
    "authentication",
    [
        {"mode": "oauth"},
        {"mode": "bearer", "token": "synthetic-plaintext-token"},
        {
            "mode": "api_key",
            "credential_name": "not a credential name",
        },
    ],
)
def test_invalid_api_authentication_configuration_is_rejected(
    valid_configuration,
    authentication,
):
    valid_configuration["api"]["authentication"] = authentication

    with pytest.raises(ConfigurationError) as exc_info:
        validate_configuration(valid_configuration)

    assert "synthetic-plaintext-token" not in str(exc_info.value)


@pytest.mark.parametrize(
    "path,value,expected_error",
    [
        ("project.name", "", "must not be empty"),
        ("project.name", "   ", "must not be empty"),
        ("project.version", 1.0, "must be str"),

        ("environment", "unknown", "unsupported value"),
        ("environment", None, "must be str"),

        ("browser.name", "opera", "unsupported value"),
        ("browser.headless", "true", "must be bool"),
        ("browser.timeout", -100, "must be at least 1"),
        ("browser.timeout", 0, "must be at least 1"),
        ("browser.timeout", True, "must be int"),
        ("browser.timeout", "30000", "must be int"),

        ("api.base_url", "", "must not be empty"),
        ("api.base_url", "ftp://example.com", "HTTP or HTTPS"),
        ("api.base_url", "https://", "must contain a hostname"),
        (
            "api.base_url",
            "https://example.com:99999",
            "contains an invalid URL"
        ),
        ("api.timeout", 0, "must be at least 1"),
        ("api.timeout", False, "must be int"),
        ("api.verify_ssl", 1, "must be bool"),

        ("execution.retries", -1, "must be at least 0"),
        ("execution.retries", True, "must be int"),
        ("execution.parallel", "false", "must be bool"),
        ("execution.max_workers", 0, "must be at least 1"),

        ("reporting.enabled", "true", "must be bool"),
        ("reporting.formats", "json", "must be list"),
        ("reporting.formats", [], "must not be empty"),
        (
            "reporting.formats",
            ["xml"],
            "unsupported value"
        ),
        (
            "reporting.formats",
            ["json", "json"],
            "contains duplicate values"
        ),
        (
            "reporting.formats",
            [123],
            "must be str"
        ),
        (
            "reporting.output_directory",
            "",
            "must not be empty"
        )
    ],
    ids=[
        "empty-project-name",
        "whitespace-project-name",
        "numeric-version",
        "unsupported-environment",
        "null-environment",
        "unsupported-browser",
        "string-headless",
        "negative-browser-timeout",
        "zero-browser-timeout",
        "boolean-browser-timeout",
        "string-browser-timeout",
        "empty-api-url",
        "unsupported-url-scheme",
        "missing-hostname",
        "invalid-url-port",
        "zero-api-timeout",
        "boolean-api-timeout",
        "numeric-ssl-setting",
        "negative-retries",
        "boolean-retries",
        "string-parallel-setting",
        "zero-workers",
        "string-reporting-setting",
        "invalid-formats-type",
        "empty-formats",
        "unsupported-format",
        "duplicate-formats",
        "numeric-format",
        "empty-output-directory"
    ]
)
def test_invalid_configuration_values(
    valid_configuration,
    path,
    value,
    expected_error
):

    set_nested_value(
        valid_configuration,
        path,
        value
    )

    with pytest.raises(ConfigurationError) as error:
        validate_configuration(valid_configuration)

    assert path in str(error.value)
    assert expected_error in str(error.value)

@pytest.mark.parametrize(
    "path,value",
    [
        ("browser.timeout", 1),
        ("api.timeout", 1),
        ("execution.retries", 0),
        ("execution.max_workers", 1),
        ("browser.name", "firefox"),
        ("browser.name", "webkit"),
        ("environment", "development"),
        ("environment", "production"),
        ("browser.headless", False),
        ("reporting.formats", ["json"]),
        ("reporting.formats", ["csv"])
    ]
)
def test_valid_configuration_values(
    valid_configuration,
    path,
    value
):

    set_nested_value(
        valid_configuration,
        path,
        value
    )

    validate_configuration(valid_configuration)

def test_validation_preserves_configuration(
    valid_configuration
):

    original = deepcopy(valid_configuration)

    validate_configuration(valid_configuration)

    assert valid_configuration == original

def get_nested_value(
    configuration: dict,
    path: str
) -> object:

    current = configuration

    if not path:
        return current

    for key in path.split("."):
        current = current[key]

    return current

@pytest.mark.parametrize(
    "section,field",
    [
        ("", "project"),
        ("", "environment"),
        ("", "browser"),
        ("", "api"),
        ("", "execution"),
        ("", "reporting"),

        ("project", "name"),
        ("project", "version"),

        ("browser", "name"),
        ("browser", "headless"),
        ("browser", "timeout"),

        ("api", "base_url"),
        ("api", "timeout"),
        ("api", "verify_ssl"),

        ("execution", "retries"),
        ("execution", "parallel"),
        ("execution", "max_workers"),

        ("reporting", "enabled"),
        ("reporting", "formats"),
        ("reporting", "output_directory")
    ]
)
def test_missing_required_field(
    valid_configuration,
    section,
    field
):

    target = get_nested_value(
        valid_configuration,
        section
    )

    del target[field]

    expected_section = section or "configuration"

    with pytest.raises(ConfigurationError) as error:
        validate_configuration(valid_configuration)

    message = str(error.value)

    assert expected_section in message
    assert "missing fields" in message
    assert repr(field) in message

@pytest.mark.parametrize(
    "section",
    [
        "",
        "project",
        "browser",
        "api",
        "execution",
        "reporting"
    ],
    ids=[
        "root",
        "project",
        "browser",
        "api",
        "execution",
        "reporting"
    ]
)
def test_unexpected_configuration_field(
    valid_configuration,
    section
):

    target = get_nested_value(
        valid_configuration,
        section
    )

    target["unexpected_field"] = True

    expected_section = section or "configuration"

    with pytest.raises(ConfigurationError) as error:
        validate_configuration(valid_configuration)

    message = str(error.value)

    assert expected_section in message
    assert "unexpected fields" in message
    assert "'unexpected_field'" in message

@pytest.mark.parametrize(
    "section",
    [
        "",
        "project",
        "browser",
        "api",
        "execution",
        "reporting"
    ],
    ids=[
        "root",
        "project",
        "browser",
        "api",
        "execution",
        "reporting"
    ]
)
@pytest.mark.parametrize(
    "invalid_value",
    [
        None,
        [],
        "invalid"
    ],
    ids=[
        "null",
        "list",
        "string"
    ]
)
def test_malformed_configuration_section(
    valid_configuration,
    section,
    invalid_value
):

    if section:
        set_nested_value(
            valid_configuration,
            section,
            invalid_value
        )

        candidate = valid_configuration

    else:
        candidate = invalid_value

    expected_section = section or "configuration"

    with pytest.raises(ConfigurationError) as error:
        validate_configuration(candidate)

    message = str(error.value)

    assert expected_section in message
    assert "must be a mapping" in message


@pytest.mark.parametrize(
    "path,value,maximum",
    [
        ("browser.timeout", 300001, 300000),
        ("execution.retries", 6, 5),
    ],
)
def test_reject_values_above_maximum(
    valid_configuration,
    path,
    value,
    maximum,
):
    set_nested_value(
        valid_configuration,
        path,
        value,
    )

    with pytest.raises(ConfigurationError) as error:
        validate_configuration(valid_configuration)

    assert path in str(error.value)
    assert f"must be at most {maximum}" in str(error.value)


@pytest.mark.parametrize(
    "path,value",
    [
        ("browser.timeout", 300000),
        ("execution.retries", 5),
    ],
)
def test_accept_maximum_values(
    valid_configuration,
    path,
    value,
):
    set_nested_value(
        valid_configuration,
        path,
        value,
    )

    validate_configuration(valid_configuration)
