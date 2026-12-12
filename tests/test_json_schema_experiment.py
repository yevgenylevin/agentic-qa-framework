
import pytest
from jsonschema import Draft202012Validator

from exercises.api_testing.json_schema_experiment import ITEM_SCHEMA


@pytest.fixture
def validator():
    return Draft202012Validator(ITEM_SCHEMA)


@pytest.fixture
def valid_item():
    return {
        "id": 1,
        "name": "Keyboard",
        "quantity": 5,
        "status": "active",
    }


def test_schema_is_valid():
    Draft202012Validator.check_schema(ITEM_SCHEMA)


def test_valid_item(validator, valid_item):
    assert validator.is_valid(valid_item)


@pytest.mark.parametrize(
    "field,value,expected",
    [
        pytest.param("id", "1", False, id="string-id"),
        pytest.param("id", True, False, id="boolean-id"),
        pytest.param("id", 1.0, True, id="integral-float-id"),
        pytest.param("id", 1.5, False, id="fractional-id"),
        pytest.param("id", 0, False, id="zero-id"),
        pytest.param("name", "", False, id="empty-name"),
        pytest.param("name", "   ", True, id="whitespace-name"),
        pytest.param("name", None, False, id="null-name"),
        pytest.param("quantity", -1, False, id="negative-quantity"),
        pytest.param("quantity", 0, True, id="zero-quantity"),
        pytest.param("quantity", False, False, id="boolean-quantity"),
        pytest.param("quantity", 5.0, True, id="integral-float-quantity"),
        pytest.param("status", "unknown", True, id="unrestricted-status"),
        pytest.param("status", "", False, id="empty-status"),
    ],
)
def test_field_validation(
    validator,
    valid_item,
    field,
    value,
    expected,
):
    payload = {**valid_item, field: value}

    assert validator.is_valid(payload) is expected


@pytest.mark.parametrize(
    "field",
    ["id", "name", "quantity", "status"],
)
def test_missing_required_field(
    validator,
    valid_item,
    field,
):
    del valid_item[field]

    errors = list(validator.iter_errors(valid_item))

    assert len(errors) == 1
    assert errors[0].validator == "required"


def test_unexpected_field(validator, valid_item):
    payload = {**valid_item, "price": 100}

    errors = list(validator.iter_errors(payload))

    assert len(errors) == 1
    assert errors[0].validator == "additionalProperties"


def test_multiple_violations(validator, valid_item):
    payload = {
        **valid_item,
        "id": "1",
        "name": "",
        "quantity": -5,
    }

    errors = list(validator.iter_errors(payload))

    assert len(errors) == 3

    assert {
        tuple(error.absolute_path)
        for error in errors
    } == {
        ("id",),
        ("name",),
        ("quantity",),
    }


@pytest.mark.parametrize(
    "payload",
    [None, [], "item", 42, True],
)
def test_invalid_root_type(validator, payload):
    assert not validator.is_valid(payload)
