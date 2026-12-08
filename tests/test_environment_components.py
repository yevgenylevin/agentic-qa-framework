import pytest

from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
    get_required_variable,
    get_optional_variable,
    parse_integer,
    parse_float,
    parse_boolean,
)

from exercises.file_handling.environment_configuration_adapter import (
    build_environment_overrides,
)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("training-value", "training-value"),
        ("  training-value  ", "  training-value  "),
    ],
)
def test_required_variable_valid(
    monkeypatch,
    value,
    expected,
):

    monkeypatch.setenv("QA_TEST_VARIABLE", value)

    assert get_required_variable(
        "QA_TEST_VARIABLE"
    ) == expected


@pytest.mark.parametrize(
    "value, message",
    [
        (None, "is missing"),
        ("", "cannot be blank"),
        ("   ", "cannot be blank"),
    ],
)
def test_required_variable_invalid(
    monkeypatch,
    value,
    message,
):

    if value is None:
        monkeypatch.delenv(
            "QA_TEST_VARIABLE",
            raising=False,
        )
    else:
        monkeypatch.setenv(
            "QA_TEST_VARIABLE",
            value,
        )

    with pytest.raises(
        EnvironmentVariableError,
        match=message,
    ):
        get_required_variable("QA_TEST_VARIABLE")


def test_optional_variable_default(monkeypatch):

    monkeypatch.delenv(
        "QA_TEST_VARIABLE",
        raising=False,
    )

    assert get_optional_variable(
        "QA_TEST_VARIABLE",
        "default-value",
    ) == "default-value"


@pytest.mark.parametrize(
    "value",
    ["training-value", "  training-value  "],
)
def test_optional_variable_valid(monkeypatch, value):

    monkeypatch.setenv("QA_TEST_VARIABLE", value)

    assert get_optional_variable(
        "QA_TEST_VARIABLE",
        "default-value",
    ) == value


@pytest.mark.parametrize("value", ["", "   "])
def test_optional_variable_invalid(monkeypatch, value):

    monkeypatch.setenv("QA_TEST_VARIABLE", value)

    with pytest.raises(
        EnvironmentVariableError,
        match="cannot be blank",
    ):
        get_optional_variable(
            "QA_TEST_VARIABLE",
            "default-value",
        )


@pytest.mark.parametrize(
    "parser, raw_value, expected",
    [
        (parse_integer, "30", 30),
        (parse_integer, "-5", -5),
        (parse_float, "1.5", 1.5),
        (parse_float, "30", 30.0),
        (parse_boolean, "true", True),
        (parse_boolean, "false", False),
        (parse_boolean, "  YES  ", True),
        (parse_boolean, "0", False),
    ],
)
def test_valid_type_conversion(
    parser,
    raw_value,
    expected,
):

    result = parser("QA_TEST_VARIABLE", raw_value)

    assert result == expected
    assert type(result) is type(expected)


@pytest.mark.parametrize(
    "parser, raw_value, message",
    [
        (parse_integer, "3.5", "must be an integer"),
        (parse_integer, "invalid", "must be an integer"),
        (parse_float, "nan", "must be finite"),
        (parse_float, "inf", "must be finite"),
        (parse_float, "1e999", "must be finite"),
        (parse_float, "invalid", "must be a number"),
        (parse_boolean, "maybe", "must be a boolean"),
        (parse_boolean, "", "must be a boolean"),
    ],
)
def test_invalid_type_conversion(
    parser,
    raw_value,
    message,
):

    with pytest.raises(
        EnvironmentVariableError,
        match=message,
    ):
        parser("QA_TEST_VARIABLE", raw_value)


def test_environment_adapter_valid():

    source = {
        "QA_BROWSER": "  FIREFOX  ",
        "QA_HEADLESS": "false",
        "QA_TIMEOUT": "60",
        "QA_RETRIES": "0",
        "QA_API_TIMEOUT": "15",
        "QA_VERIFY_SSL": "true",
        "QA_PARALLEL": "false",
        "QA_MAX_WORKERS": "4",
        "QA_API_TOKEN": "dummy-token",
        "UNRELATED_VARIABLE": "ignored",
    }

    original = source.copy()

    result = build_environment_overrides(source)

    assert result == {
        "browser": {
            "name": "firefox",
            "headless": False,
            "timeout": 60000,
        },
        "api": {
            "timeout": 15,
            "verify_ssl": True,
        },
        "execution": {
            "retries": 0,
            "parallel": False,
            "max_workers": 4,
        },
    }

    assert source == original

    assert result["browser"]["headless"] is False
    assert result["execution"]["parallel"] is False
    assert type(result["execution"]["retries"]) is int

    assert "dummy-token" not in repr(result)


@pytest.mark.parametrize(
    "source, message",
    [
        ({"QA_BROWSER": "safari"}, "must be one of"),
        ({"QA_TIMEOUT": "-1"}, "must be at least"),
        ({"QA_TIMEOUT": "301"}, "must be between"),
        ({"QA_HEADLESS": "maybe"}, "must be a boolean"),
        ({"QA_RETRIES": "6"}, "must be between"),
        ({"QA_MAX_WORKERS": "0"}, "must be at least"),
        ({"QA_BROWSER": ""}, "cannot be blank"),
        ({"QA_BROWSER": None}, "cannot be blank"),
    ],
)
def test_environment_adapter_invalid(source, message):

    with pytest.raises(
        EnvironmentVariableError,
        match=message,
    ):
        build_environment_overrides(source)


def test_environment_adapter_empty():

    assert build_environment_overrides({}) == {}