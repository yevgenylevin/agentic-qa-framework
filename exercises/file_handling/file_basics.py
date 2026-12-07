report_path = "test_report.txt"

with open(report_path, "w", encoding="utf-8") as report:
    report.write("QA Execution Report\n")
    report.write("TC-001: PASSED\n")
    report.write("TC-002: FAILED\n")
    report.write("TC-003: PASSED\n")

print("Test report created successfully.")

print("\n--- Reading the entire report ---")

with open(report_path, "r", encoding="utf-8") as report:
    content = report.read()

print(content)

print("\n--- File cursor experiment ---")

with open(report_path, "r", encoding="utf-8") as report:
    first_line = report.readline()
    second_line = report.readline()
    remaining_lines = report.readlines()

    print("First line:", repr(first_line))
    print("Second line:", repr(second_line))
    print("Remaining lines:", remaining_lines)
    print("Reading again:", repr(report.read()))

    report.seek(0)

    print("After resetting cursor:", repr(report.readline()))