
import pytest

from exercises.structured_data.json_defensive_parsing import (
    ResponseValidationError,
    validate_response,
    validate_payload
)

from exercises.structured_data.json_strict_parsing import (
    parse_json_strict,
    validate_response_strict
)

from exercises.structured_data.json_atomic_write import (
    write_json_atomic,
    read_json
)


@pytest.mark.parametrize(
    "raw_json, expected_status",
    [
        ('{"status": 200, "response_time": 0.85, "success": true}', 200),
        ('{"status": 404, "response_time": 1, "success": false}', 404),
        ('{"status": 200, "response_time": 8.5e-1, "success": true}', 200),
    ]
)
def test_valid_responses(raw_json, expected_status):

    standard_result = validate_response(raw_json)
    strict_result = validate_response_strict(raw_json)

    assert standard_result == strict_result
    assert strict_result["status"] == expected_status


@pytest.mark.parametrize(
    "raw_json, expected_message",
    [
        ('{"id": 1, "id": 2}', "Duplicate JSON key"),
        ('{"id": 1, "id": 1}', "Duplicate JSON key"),
        ('{"nested": {"id": 1, "id": 2}}', "Duplicate JSON key"),
        ('{"value": NaN}', "Non-standard JSON constant"),
        ('{"value": Infinity}', "Non-standard JSON constant"),
        ('{"value": -Infinity}', "Non-standard JSON constant"),
        ('{"value": 1e400}', "Non-finite numeric value"),
        ('{"value": 1,}', "Invalid JSON syntax"),
    ]
)
def test_strict_parser_rejections(raw_json, expected_message):

    with pytest.raises(
        ResponseValidationError,
        match=expected_message
    ):
        parse_json_strict(raw_json)


@pytest.mark.parametrize(
    "payload, expected_message",
    [
        (
            [],
            "Response must be a JSON object"
        ),
        (
            {"status": 200, "success": True},
            "Missing required field"
        ),
        (
            {"status": True, "response_time": 1, "success": True},
            "Invalid type for field: status"
        ),
        (
            {"status": 700, "response_time": 1, "success": True},
            "HTTP status must be between"
        ),
        (
            {"status": 200, "response_time": -1, "success": True},
            "Response time cannot be negative"
        ),
        (
            {"status": 200, "response_time": True, "success": True},
            "Invalid type for field: response_time"
        ),
        (
            {"status": 200, "response_time": float("nan"), "success": True},
            "Response time must be finite"
        ),
    ]
)
def test_payload_rejections(payload, expected_message):

    with pytest.raises(
        ResponseValidationError,
        match=expected_message
    ):
        validate_payload(payload)


def test_atomic_initial_write(tmp_path):

    destination = tmp_path / "report.json"
    data = {"execution_id": "RUN-001"}

    write_json_atomic(destination, data)

    assert destination.exists()
    assert read_json(destination) == data
    assert not list(tmp_path.glob("*.tmp"))


def test_atomic_successful_update(tmp_path):

    destination = tmp_path / "report.json"

    write_json_atomic(destination, {"status": "FAILED"})
    write_json_atomic(destination, {"status": "PASSED"})

    assert read_json(destination) == {"status": "PASSED"}
    assert not list(tmp_path.glob("*.tmp"))


def test_atomic_failed_update(tmp_path):

    destination = tmp_path / "report.json"

    write_json_atomic(destination, {"status": "PASSED"})

    original_bytes = destination.read_bytes()

    with pytest.raises(TypeError):
        write_json_atomic(
            destination,
            {"unsupported": {200, 404}}
        )

    assert destination.read_bytes() == original_bytes
    assert not list(tmp_path.glob("*.tmp"))


def test_atomic_failed_initial_write(tmp_path):

    destination = tmp_path / "report.json"

    with pytest.raises(TypeError):
        write_json_atomic(
            destination,
            {"unsupported": {200, 404}}
        )

    assert not destination.exists()
    assert not list(tmp_path.glob("*.tmp"))
