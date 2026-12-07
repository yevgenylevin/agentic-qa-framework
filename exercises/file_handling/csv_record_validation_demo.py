import csv
from pathlib import Path

from csv_validator import (
    CSVValidationError,
    validate_record
)

csv_path = (
    Path(__file__).resolve().parent
    / "csv_malformed_data.csv"
)

valid_count = 0
invalid_count = 0

with csv_path.open(
    mode="r",
    encoding="utf-8",
    newline=""
) as file:
    reader = csv.DictReader(file)

    for row in reader:
        try:
            validated_record = validate_record(row)

        except CSVValidationError as error:
            invalid_count += 1

            print(
                f"Line {reader.line_num}: "
                f"INVALID -> {error}"
            )

        else:
            valid_count += 1

            print(
                f"Line {reader.line_num}: VALID"
            )

            print(validated_record)


print("\n--- Validation Summary ---")
print(f"Total records: {valid_count + invalid_count}")
print(f"Valid records: {valid_count}")
print(f"Invalid records: {invalid_count}")

def validate_header(fieldnames: list[str] | None) -> None:
    if not fieldnames:
        raise CSVValidationError("CSV header is missing")

    seen = set()
    duplicates = set()

    for field in fieldnames:
        if field in seen:
            duplicates.add(field)

        seen.add(field)

    if duplicates:
        raise CSVValidationError(
            f"Duplicate headers: {sorted(duplicates)}"
        )

    missing = set(EXPECTED_FIELDS) - set(fieldnames)
    unexpected = set(fieldnames) - set(EXPECTED_FIELDS)

    if missing:
        raise CSVValidationError(
            f"Missing headers: {sorted(missing)}"
        )

    if unexpected:
        raise CSVValidationError(
            f"Unexpected headers: {sorted(unexpected)}"
        )

def load_dataset(csv_path: Path) -> list[dict]:
    records = []
    seen_ids = set()

    try:
        with csv_path.open(
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file, strict=True)

            validate_header(reader.fieldnames)

            for row in reader:
                try:
                    record = validate_record(row)

                    test_id = record["id"]

                    if test_id in seen_ids:
                        raise CSVValidationError(
                            f"Duplicate test ID: {test_id}"
                        )

                    seen_ids.add(test_id)
                    records.append(record)

                except CSVValidationError as error:
                    raise CSVValidationError(
                        f"Line {reader.line_num}: {error}"
                    ) from error

    except csv.Error as error:
        raise CSVValidationError(
            f"Malformed CSV: {error}"
        ) from error

    except (OSError, UnicodeError) as error:
        raise CSVValidationError(
            f"Cannot read CSV: {error}"
        ) from error

    if not records:
        raise CSVValidationError(
            "CSV dataset contains no test records"
        )

    return records
