
import json
import math
from typing import Any


class ResponseValidationError(ValueError):
    pass


def validate_response(raw_response: str) -> dict[str, Any]:

    try:
        response = json.loads(raw_response)
    except json.JSONDecodeError as error:
        raise ResponseValidationError(
            f"Invalid JSON syntax: {error.msg}"
        ) from error

    return validate_payload(response)


def validate_payload(response: Any) -> dict[str, Any]:

    if not isinstance(response, dict):
        raise ResponseValidationError(
            "Response must be a JSON object"
        )

    required_fields = {
        "status": int,
        "response_time": (int, float),
        "success": bool
    }

    for field, expected_type in required_fields.items():

        if field not in response:
            raise ResponseValidationError(
                f"Missing required field: {field}"
            )

        value = response[field]

        if type(value) is bool and expected_type is not bool:
            raise ResponseValidationError(
                f"Invalid type for field: {field}"
            )

        if not isinstance(value, expected_type):
            raise ResponseValidationError(
                f"Invalid type for field: {field}"
            )

    if not 100 <= response["status"] <= 599:
        raise ResponseValidationError(
            "HTTP status must be between 100 and 599"
        )

    response_time = response["response_time"]

    if isinstance(response_time, float):
        if not math.isfinite(response_time):
            raise ResponseValidationError(
                "Response time must be finite"
            )

    if response_time < 0:
        raise ResponseValidationError(
            "Response time cannot be negative"
        )

    return response





def main() -> None:

    scenarios = {
        "Valid response":
            '{"status": 200, "response_time": 0.85, "success": true}',

        "Malformed JSON":
            '{"status": 200,}',

        "Incorrect root type":
            '[200, 0.85, true]',

        "Missing field":
            '{"status": 200, "success": true}',

        "Incorrect status type":
            '{"status": "200", "response_time": 0.85, "success": true}',

        "Boolean status":
            '{"status": true, "response_time": 0.85, "success": true}',

        "Invalid status range":
            '{"status": 700, "response_time": 0.85, "success": true}',

        "Negative response time":
            '{"status": 200, "response_time": -0.5, "success": true}',

        "Boolean response time":
            '{"status": 200, "response_time": true, "success": true}',

        "Null response time":
            '{"status": 200, "response_time": null, "success": true}',

        "Non-finite response time":
            '{"status": 200, "response_time": NaN, "success": true}',

        "Integer response time":
            '{"status": 200, "response_time": 1, "success": true}',

        "Valid failed response":
            '{"status": 404, "response_time": 0.5, "success": false}'
    }

    accepted = 0
    rejected = 0

    for name, raw_response in scenarios.items():

        print(f"\n--- {name} ---")

        try:
            response = validate_response(raw_response)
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
