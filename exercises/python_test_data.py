test_cases = [
    {
        "id": "TC-001",
        "expected_status": 200,
        "actual_status": 404,
        "max_response_time": 1.0,
        "actual_response_time": 1.25,
        "expected_result": False
    },
    {
        "id": "TC-002",
        "expected_status": 200,
        "actual_status": 200,
        "max_response_time": 1.0,
        "actual_response_time": 1.25,
        "expected_result": False
    },
    {
        "id": "TC-003",
        "expected_status": 200,
        "actual_status": 404,
        "max_response_time": 1.0,
        "actual_response_time": 0.85,
        "expected_result": False
    },
    {
        "id": "TC-004",
        "expected_status": 200,
        "actual_status": 200,
        "max_response_time": 1.0,
        "actual_response_time": 0.85,
        "expected_result": True
    }
]

print(f"Total test cases: {len(test_cases)}")
print(f"First test ID: {test_cases[0]['id']}")
print(f"Third test status: {test_cases[2]['actual_status']}")
print(f"Last test expected result: {test_cases[-1]['expected_result']}")

tc004_status_passed = test_cases[3]["expected_status"] == test_cases[3]["actual_status"]
tc004_response_time_passed = (
    test_cases[3]["actual_response_time"] <= test_cases[3]["max_response_time"]
)
tc004_actual_result = tc004_status_passed and tc004_response_time_passed
tc004_validation_passed = (
    tc004_actual_result == test_cases[3]["expected_result"]
)

test_cases[3]["actual_result"] = tc004_actual_result

print(f"TC-004 actual result: {tc004_actual_result}")
print(f"TC-004 validation passed: {tc004_validation_passed}")
print(test_cases[3])