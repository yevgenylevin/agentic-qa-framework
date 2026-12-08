import pytest

from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
    parse_configuration
)


@pytest.mark.parametrize(
    "content,expected",
    [
        (
            "environment: staging",
            {"environment": "staging"}
        ),
        (
            "browser:\n  name: chromium",
            {"browser": {"name": "chromium"}}
        ),
        (
            "environment: unknown\ntimeout: -100",
            {"environment": "unknown", "timeout": -100}
        )
    ],
    ids=[
        "valid-mapping",
        "valid-nested-mapping",
        "business-validation-separation"
    ]
)
def test_valid_yaml_configuration(content, expected):

    result = parse_configuration(content)

    assert result == expected
    assert isinstance(result, dict)

@pytest.mark.parametrize(
    "content,expected_error",
    [
        (
            "",
            "Configuration root must be a mapping"
        ),
        (
            "# Comment",
            "Configuration root must be a mapping"
        ),
        (
            "{}",
            "Configuration must not be empty"
        ),
        (
            "- chromium\n- firefox",
            "got list"
        ),
        (
            "staging",
            "got str"
        ),
        (
            "123",
            "got int"
        ),
        (
            "true",
            "got bool"
        ),
        (
            "environment: staging\nenvironment: production",
            "Duplicate configuration key: 'environment' at line 2"
        ),
        (
            "browser:\n  name: chromium\n  name: firefox",
            "Duplicate configuration key: 'name' at line 3"
        ),
        (
            "123: value",
            "Configuration keys must be strings"
        ),
        (
            "true: value",
            "Configuration keys must be strings"
        ),
        (
            "browsers: [chromium",
            "Invalid YAML"
        ),
        (
            "value: !unsupported example",
            "Invalid YAML"
        ),
        (
            "defaults: &defaults\n"
            "  timeout: 30\n"
            "browser:\n"
            "  <<: *defaults\n",
            "Invalid YAML"
        ),
        (
            "value: !!python/tuple [1, 2]",
            "Invalid YAML"
        )
    ],
    ids=[
        "empty-document",
        "comment-only-document",
        "empty-mapping",
        "root-list",
        "root-string",
        "root-integer",
        "root-boolean",
        "duplicate-root-key",
        "duplicate-nested-key",
        "integer-key",
        "boolean-key",
        "invalid-syntax",
        "unsupported-tag",
        "unsupported-merge-key",
        "unsafe-python-tag"
    ]
)
def test_invalid_yaml_configuration(
    content,
    expected_error
):

    with pytest.raises(ConfigurationError) as error:
        parse_configuration(content)

    assert expected_error in str(error.value)