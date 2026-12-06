from .validators import validate_status, validate_response_time
from .test_data import test_cases

def run_tests():
    total_tests = 0
    passed_tests = 0
    failed_tests = 0

    for test_case in test_cases:
        total_tests += 1

        status_passed = validate_status(
            test_case["expected_status"],
            test_case["actual_status"]
        )
        response_time_passed = validate_response_time(
            test_case["max_response_time"],
            test_case["actual_response_time"]
        )
        overall_result = status_passed and response_time_passed

        if overall_result:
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


if __name__ == "__main__":
    run_tests()