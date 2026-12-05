test_case = {
    "id": "TC-001",
    "expected_status": 200,
    "actual_status": 200,
    "max_response_time": 1.0,
    "actual_response_time": 0.85
}

def validate_status(expected: int, actual: int) -> bool:
    return expected == actual

def validate_performance(
    actual: float, maximum: float = 1.0
) -> bool:
    return actual <= maximum

def validate_test_case(test_case: dict) -> dict:
    status_passed = validate_status(
        test_case["expected_status"],
        test_case["actual_status"]
    )
    performance_passed = validate_performance(
        test_case["actual_response_time"],
        test_case["max_response_time"]
    )

    return {
        "id": test_case["id"],
        "status_passed": status_passed,
        "performance_passed": performance_passed,
        "overall_passed": status_passed and performance_passed
    }


scenarios = [
    ("Positive", 200, 200, 0.85, True),
    ("Status failure", 200, 404, 0.85, False),
    ("Performance failure", 200, 200, 1.25, False),
    ("Both failures", 200, 404, 1.25, False),
    ("Boundary", 200, 200, 1.00, True),
]

for name, expected_status, actual_status, actual_time, expected in scenarios:
    scenario_case = {
        "id": name,
        "expected_status": expected_status,
        "actual_status": actual_status,
        "max_response_time": 1.0,
        "actual_response_time": actual_time
    }
    result = validate_test_case(scenario_case)
    assert result["overall_passed"] == expected, (
        f"{name}: Expected {expected}, "
        f"got {result['overall_passed']}"
    )
    print(f"{name}: PASSED")

assert validate_test_case(test_case) == {
    "id": "TC-001",
    "status_passed": True,
    "performance_passed": True,
    "overall_passed": True
}
