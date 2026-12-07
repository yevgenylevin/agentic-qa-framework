from csv_validator import (
    CSVValidationError,
    parse_status,
    parse_response_time
)


status_values = [
    "200",
    "100",
    "599",
    "99",
    "600",
    "abc",
    "",
    None,
    "200.5"
]

time_values = [
    "0.8",
    "1.0",
    "0",
    "-0.5",
    "nan",
    "inf",
    "-inf",
    "1e999",
    "abc",
    "",
    None
]


print("--- HTTP Status Validation ---")

for value in status_values:
    try:
        result = parse_status(value, "expected_status")
        print(f"{value!r}: VALID -> {result!r}")

    except CSVValidationError as error:
        print(f"{value!r}: INVALID -> {error}")


print("\n--- Maximum Response Time Validation ---")

for value in time_values:
    try:
        result = parse_response_time(
            value,
            "max_response_time"
        )

        print(f"{value!r}: VALID -> {result!r}")

    except CSVValidationError as error:
        print(f"{value!r}: INVALID -> {error}")


print("\n--- Actual Response Time Validation ---")

result = parse_response_time(
    "0",
    "actual_response_time",
    allow_zero=True
)

print(f"'0': VALID -> {result!r}")
