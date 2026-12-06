expected_status = 200

status_codes = [200, 404, 500, 403, 401]

total_tests = 0
passed_tests = 0
failed_tests = 0

for status in status_codes:
    total_tests += 1
    if status == expected_status:
        passed_tests += 1
        print(f"{status}: Test passed")
    else:
        failed_tests += 1
        if status == 404:
            print(f"{status}: Test failed: Resource not found")
        elif status == 500:
            print(f"{status}: Test failed: Internal server error")
        elif status == 401:
            print(f"{status}: Test failed: Unauthorized")
        else:
            print(f"{status}: Test failed: Unexpected status code")

print("\n--- Execution Summary ---")
print(f"Total tests: {total_tests}")
print(f"Passed tests: {passed_tests}")
print(f"Failed tests: {failed_tests}")