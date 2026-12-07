
import json
import math
from typing import Any

from exercises.structured_data.json_defensive_parsing import (
    ResponseValidationError,
    validate_payload
)


def reject_duplicate_keys(
    pairs: list[tuple[str, Any]]
) -> dict[str, Any]:

    result = {}

    for key, value in pairs:

        if key in result:
            raise ResponseValidationError(
                f"Duplicate JSON key: {key}"
            )

        result[key] = value

    return result


def reject_nonstandard_constant(value: str) -> Any:

    raise ResponseValidationError(
        f"Non-standard JSON constant: {value}"
    )


def parse_finite_float(value: str) -> float:

    number = float(value)

    if not math.isfinite(number):
        raise ResponseValidationError(
            f"Non-finite numeric value: {value}"
        )

    return number


def parse_json_strict(raw_json: str) -> Any:

    try:
        return json.loads(
            raw_json,
            object_pairs_hook=reject_duplicate_keys,
            parse_constant=reject_nonstandard_constant,
            parse_float=parse_finite_float
        )

    except json.JSONDecodeError as error:
        raise ResponseValidationError(
            f"Invalid JSON syntax: {error.msg}"
        ) from error


def validate_response_strict(
    raw_response: str
) -> dict[str, Any]:

    response = parse_json_strict(raw_response)

    return validate_payload(response)


def main() -> None:

    scenarios = [
        (
            "Valid response",
            '{"status": 200, "response_time": 0.85, "success": true}'
        ),
        (
            "Duplicate status",
            '{"status": 200, "status": 404, "response_time": 1, "success": true}'
        ),
        (
            "Duplicate identical values",
            '{"status": 200, "status": 200, "response_time": 1, "success": true}'
        ),
        (
            "NaN",
            '{"status": 200, "response_time": NaN, "success": true}'
        ),
        (
            "Positive infinity",
            '{"status": 200, "response_time": Infinity, "success": true}'
        ),
        (
            "Negative infinity",
            '{"status": 200, "response_time": -Infinity, "success": true}'
        ),
        (
            "Numeric overflow",
            '{"status": 200, "response_time": 1e400, "success": true}'
        ),
        (
            "Valid scientific notation",
            '{"status": 200, "response_time": 8.5e-1, "success": true}'
        ),
        (
            "Nested duplicate keys",
            '{"status": 200, "response_time": 1, "success": true, "metadata": {"id": 1, "id": 2}}'
        ),
        (
            "Nested non-standard constant",
            '{"status": 200, "response_time": 1, "success": true, "metadata": {"value": NaN}}'
        ),
        (
            "Malformed JSON",
            '{"status": 200,}'
        ),
        (
            "Invalid status range",
            '{"status": 700, "response_time": 1, "success": true}'
        ),
        (
            "Valid failed response",
            '{"status": 404, "response_time": 1, "success": false}'
        )
    ]

    accepted = 0
    rejected = 0

    for name, raw_response in scenarios:

        print(f"\n--- {name} ---")

        try:
            response = validate_response_strict(raw_response)

        except ResponseValidationError as error:
            rejected += 1
            print(f"REJECTED: {error}")

        else:
            accepted += 1
            print(f"ACCEPTED: {response}")

    print("\n--- Execution Summary ---")
    print(f"Total: {len(scenarios)}")
    print(f"Accepted: {accepted}")
    print(f"Rejected: {rejected}")


if __name__ == "__main__":
    main()
