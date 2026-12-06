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
        "actual_status": 200,
        "max_response_time": 1.0,
        "actual_response_time": 1.5
    },
    {
        "id": "TC-004",
        "expected_status": 404,
        "actual_status": 404,
        "max_response_time": 1.0,
        "actual_response_time": 0.5
    },
    {
        "id": "TC-005",
        "expected_status": 200,
        "actual_status": 500,
        "max_response_time": 1.0,
        "actual_response_time": 2.0
    }
]


def validate_test_case(test_case):
    status_passed = test_case["expected_status"] == test_case["actual_status"]
    response_time_passed = (
        test_case["actual_response_time"] <= test_case["max_response_time"]
    )
    return status_passed and response_time_passed


total_tests = 0
passed_tests = 0
failed_tests = 0

for test_case in test_cases:
    total_tests += 1
    if validate_test_case(test_case):
        passed_tests += 1
        print(f"{test_case['id']}: PASSED")
    else:
        failed_tests += 1
        print(f"{test_case['id']}: FAILED")

pass_rate = passed_tests / total_tests * 100 if total_tests else 0.0

print("\n--- Execution Summary ---")
print(f"Total tests: {total_tests}")
print(f"Passed tests: {passed_tests}")
print(f"Failed tests: {failed_tests}")
print(f"Pass rate: {pass_rate:.1f}%")