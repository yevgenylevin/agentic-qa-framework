import requests

from exercises.api_testing.response_assertions import (
    assert_status_code,
    assert_content_type,
    assert_empty_body,
)


BASE_URL = "http://127.0.0.1:5000"


TEST_CASES = [
    {
        "id": "HTTP-001",
        "endpoint": "/health",
        "expected_status": 200,
        "expected_content_type": "application/json",
        "expected_empty": False,
    },
    {
        "id": "HTTP-002",
        "endpoint": "/problem",
        "expected_status": 400,
        "expected_content_type": "application/problem+json",
        "expected_empty": False,
    },
    {
        "id": "HTTP-003",
        "endpoint": "/nonexistent",
        "expected_status": 404,
        "expected_content_type": "text/html",
        "expected_empty": False,
    },
    {
        "id": "HTTP-004",
        "endpoint": "/empty",
        "expected_status": 204,
        "expected_content_type": None,
        "expected_empty": True,
    },
    {
        "id": "HTTP-005",
        "endpoint": "/health",
        "expected_status": 201,
        "expected_content_type": "application/json",
        "expected_empty": False,
    },
    {
        "id": "HTTP-006",
        "endpoint": "/mislabelled-json",
        "expected_status": 200,
        "expected_content_type": "application/json",
        "expected_empty": False,
    },
    {
        "id": "HTTP-007",
        "endpoint": "/health",
        "expected_status": 200,
        "expected_content_type": "application/json",
        "expected_empty": True,
    },
]


def main() -> int:
    passed = 0
    failed = 0
    errors = 0

    for case in TEST_CASES:
        print(f"\n--- {case['id']} ---")
        print(f"Endpoint: {case['endpoint']}")

        try:
            response = requests.get(
                f"{BASE_URL}{case['endpoint']}",
                timeout=5
            )

            assert_status_code(
                response,
                case["expected_status"]
            )

            if case["expected_content_type"] is not None:
                assert_content_type(
                    response,
                    case["expected_content_type"]
                )

            if case["expected_empty"]:
                assert_empty_body(response)

        except AssertionError as exc:
            failed += 1
            print(f"FAILED: {exc}")

        except requests.exceptions.RequestException as exc:
            errors += 1
            print(f"ERROR: {exc}")

        else:
            passed += 1
            print("PASSED")

    print("\n--- Execution summary ---")
    print(f"Total: {len(TEST_CASES)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Errors: {errors}")

    if errors:
        return 2

    if failed:
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())