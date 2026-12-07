report_path = "test_report.txt"

total_tests = 0
passed_tests = 0
failed_tests = 0
failed_test_ids = []

with open(report_path, "r", encoding="utf-8") as report:
    for line in report:
        line = line.strip()

        if not line.startswith("TC-"):
            continue

        test_id, status = line.split(":", 1)
        status = status.strip()

        total_tests += 1

        if status == "PASSED":
            passed_tests += 1

        elif status == "FAILED":
            failed_tests += 1
            failed_test_ids.append(test_id)

pass_rate = passed_tests / total_tests * 100

print("--- Execution Summary ---")
print(f"Total tests: {total_tests}")
print(f"Passed tests: {passed_tests}")
print(f"Failed tests: {failed_tests}")
print(f"Pass rate: {pass_rate:.2f}%")
print(f"Failed test IDs: {failed_test_ids}")