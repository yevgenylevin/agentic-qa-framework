import re

report_path = "test_report.txt"

results = {
    "PASSED": 0,
    "FAILED": 0,
    "SKIPPED": 0
}

seen_test_ids = set()
failed_test_ids = []
errors = []

try:
    with open(report_path, "r", encoding="utf-8") as report:
        for line_number, line in enumerate(report, start=1):
            line = line.strip()

            if not line or line == "QA Execution Report":
                continue

            if ":" not in line:
                errors.append(
                    f"Line {line_number}: Invalid format"
                )
                continue

            test_id, status = line.split(":", 1)

            test_id = test_id.strip()
            status = status.strip().upper()

            if status not in results:
                errors.append(
                    f"Line {line_number}: Unknown status '{status}'"
                )
                continue

            if test_id in seen_test_ids:
                errors.append(
                    f"Line {line_number}: Duplicate ID '{test_id}'"
                )
                continue

            if not re.fullmatch(r"TC-[0-9]{3}", test_id):
                errors.append(
                f"Line {line_number}: Invalid test ID '{test_id}'"
                )
                continue

            seen_test_ids.add(test_id)
            results[status] += 1

            if status == "FAILED":
                failed_test_ids.append(test_id)




except FileNotFoundError:
    print(f"ERROR: Report '{report_path}' was not found.")
    raise SystemExit(3)

except PermissionError:
    print(f"ERROR: Permission denied for '{report_path}'.")
    raise SystemExit(3)

except UnicodeDecodeError as error:
    print(f"ERROR: Invalid file encoding: {error}")
    raise SystemExit(3)

except OSError as error:
    print(f"ERROR: Unable to read report: {error}")
    raise SystemExit(3)

total_tests = sum(results.values())
executed_tests = results["PASSED"] + results["FAILED"]

print("--- Execution Summary ---")
print(f"Total tests: {total_tests}")
print(f"Passed: {results['PASSED']}")
print(f"Failed: {results['FAILED']}")
print(f"Skipped: {results['SKIPPED']}")

if executed_tests > 0:
    pass_rate = results["PASSED"] / executed_tests * 100
    print(f"Pass rate: {pass_rate:.2f}%")
else:
    print("WARNING: No executed tests found.")

print(f"Failed test IDs: {failed_test_ids}")
print(f"Parsing errors: {len(errors)}")

for error in errors:
    print(f"  - {error}")

if errors:
    raise SystemExit(2)

if executed_tests == 0:
    raise SystemExit(4)

if results["FAILED"] > 0:
    raise SystemExit(1)

raise SystemExit(0)