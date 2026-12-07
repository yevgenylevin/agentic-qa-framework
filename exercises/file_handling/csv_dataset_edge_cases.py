from pathlib import Path
from tempfile import TemporaryDirectory

from csv_validator import (
    CSVValidationError,
    EXPECTED_FIELDS,
    load_dataset
)


header = ",".join(EXPECTED_FIELDS)
valid_row = "TC-001,Successful login,200,200,1.0,0.8"

valid_dataset = f"{header}\n{valid_row}\n"

scenarios = [
    (
        "DS-01",
        "Valid dataset",
        valid_dataset,
        "utf-8",
        None
    ),
    (
        "DS-02",
        "Reordered columns",
        (
            "description,id,actual_status,expected_status,"
            "actual_response_time,max_response_time\n"
            "Successful login,TC-001,200,200,0.8,1.0\n"
        ),
        "utf-8",
        None
    ),
    (
        "DS-03",
        "UTF-8 with BOM",
        valid_dataset,
        "utf-8-sig",
        None
    ),
    (
        "DS-04",
        "Empty file",
        "",
        "utf-8",
        "CSV header is missing"
    ),
    (
        "DS-05",
        "Header without records",
        f"{header}\n",
        "utf-8",
        "CSV dataset contains no test records"
    ),
    (
        "DS-06",
        "Duplicate headers",
        f"{header},id\n",
        "utf-8",
        "Duplicate headers"
    ),
    (
        "DS-07",
        "Missing header",
        ",".join(EXPECTED_FIELDS[:-1]) + "\n",
        "utf-8",
        "Missing headers"
    ),
    (
        "DS-08",
        "Unexpected header",
        f"{header},browser\n",
        "utf-8",
        "Unexpected headers"
    ),
    (
        "DS-09",
        "Duplicate test IDs",
        f"{header}\n{valid_row}\n{valid_row}\n",
        "utf-8",
        "Duplicate test ID"
    ),
    (
        "DS-10",
        "Unterminated quoted field",
        f'{header}\nTC-001,"Unterminated description\n',
        "utf-8",
        "Malformed CSV"
    ),
    (
        "DS-11",
        "Multiline quoted description",
        (
            f'{header}\n'
            'TC-001,"First line\nSecond line",200,200,1.0,0.8\n'
        ),
        "utf-8",
        None
    ),
    (
        "DS-12",
        "Invalid UTF-8 encoding",
        b"\xff\xfe\xff",
        None,
        "Cannot read CSV"
    )
]

passed = 0
failed = 0

with TemporaryDirectory() as temp_dir:
    base_path = Path(temp_dir)

    for scenario_id, name, content, encoding, expected_error in scenarios:
        dataset_path = base_path / f"{scenario_id}.csv"

        if isinstance(content, bytes):
            dataset_path.write_bytes(content)
        else:
            dataset_path.write_text(
                content,
                encoding=encoding,
                newline=""
            )

        try:
            records = load_dataset(dataset_path)

        except CSVValidationError as error:
            actual_error = str(error)

            success = (
                expected_error is not None
                and expected_error in actual_error
            )

            detail = actual_error

        else:
            success = (
                expected_error is None
                and len(records) == 1
                and records[0]["id"] == "TC-001"
            )

            detail = f"{len(records)} record(s) loaded"

            if scenario_id == "DS-11" and success:
                expected_description = "First line\nSecond line"
                actual_description = records[0]["description"]

                success = (
                    actual_description == expected_description
                )

                detail = (
                    f"Expected: {expected_description!r}, "
                    f"Actual: {actual_description!r}"
                )

        if success:
            passed += 1
            verdict = "PASS"
        else:
            failed += 1
            verdict = "FAIL"

        print(
            f"[{verdict}] {scenario_id} - "
            f"{name}: {detail}"
        )


print("\n--- Regression Summary ---")
print(f"Total: {len(scenarios)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if passed + failed != len(scenarios):
    print("ERROR: Regression counter mismatch")
    raise SystemExit(2)

raise SystemExit(0 if failed == 0 else 1)
