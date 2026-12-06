test_cases = [
    {
        "id": "TC-001",
        "expected_status": 200,
        "actual_status": 200,
        "max_response_time": 1.0,
        "actual_response_time": 0.8
    },
    {
        "id": "TC-002",
        "expected_status": 200,
        "actual_status": 404,
        "max_response_time": 1.0,
        "actual_response_time": 0.7
    },
    {
        "id": "TC-003",
        "expected_status": 200,
        "actual_status": None,
        "max_response_time": 1.0,
        "actual_response_time": 0.5
    },
    {
        "id": "TC-004",
        "expected_status": 200,
        "actual_status": 200,
        "max_response_time": 1.0,
        "actual_response_time": -0.5
    },
    {
        "id": "TC-005",
        "expected_status": 200,
        "max_response_time": 1.0,
        "actual_response_time": 0.8
    },
    {
        "id": "TC-006",
        "expected_status": 404,
        "actual_status": 404,
        "max_response_time": 1.0,
        "actual_response_time": 0.5
    },
    {
        "id": "TC-007",
        "expected_status": 200,
        "actual_status": 200,
        "max_response_time": 1.0,
        "actual_response_time": 1.5
    }
]


class InvalidStatusCodeError(Exception):
    pass


class InvalidResponseTimeError(Exception):
    pass


def validate_status_code(status_code):
    if isinstance(status_code, bool) or not isinstance(status_code, int):
        raise InvalidStatusCodeError("Status code must be an integer")

    if status_code < 100 or status_code > 599:
        raise InvalidStatusCodeError("Status code must be between 100 and 599")

    return True


def validate_response_time(response_time):
    if isinstance(response_time, bool) or not isinstance(response_time, (int, float)):
        raise InvalidResponseTimeError("Response time must be an integer or float")

    if response_time < 0:
        raise InvalidResponseTimeError("Response time cannot be negative")

    return True


def validate_test_case(test_case):
    expected_status = test_case["expected_status"]
    actual_status = test_case["actual_status"]
    max_response_time = test_case["max_response_time"]
    actual_response_time = test_case["actual_response_time"]

    validate_status_code(expected_status)
    validate_status_code(actual_status)
    validate_response_time(max_response_time)
    validate_response_time(actual_response_time)

    status_passed = expected_status == actual_status
    response_time_passed = actual_response_time <= max_response_time
    return status_passed and response_time_passed


total_tests = 0
passed_tests = 0
failed_tests = 0
error_tests = 0

for test_case in test_cases:
    total_tests += 1
    test_id = test_case.get("id", "Unknown test")

    try:
        if validate_test_case(test_case):
            passed_tests += 1
            print(f"{test_id}: PASSED")
        else:
            failed_tests += 1
            expected_status = test_case["expected_status"]
            actual_status = test_case["actual_status"]
            if expected_status != actual_status:
                reason = "Status mismatch"
            else:
                reason = "Response time exceeded"
            print(f"{test_id}: FAILED: {reason}")
    except KeyError as error:
        error_tests += 1
        print(f"{test_id}: ERROR: Missing mandatory field: {error.args[0]}")
    except InvalidStatusCodeError as error:
        error_tests += 1
        print(f"{test_id}: ERROR: Invalid status code: {error}")
    except InvalidResponseTimeError as error:
        error_tests += 1
        print(f"{test_id}: ERROR: Invalid response time: {error}")

pass_rate = passed_tests / total_tests * 100 if total_tests else 0.0

print("\n--- Execution Summary ---")
print(f"Total tests: {total_tests}")
print(f"Passed tests: {passed_tests}")
print(f"Failed tests: {failed_tests}")
print(f"Error tests: {error_tests}")
print(f"Pass rate: {pass_rate:.1f}%")