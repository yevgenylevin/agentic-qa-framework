import csv
import math
import re
from pathlib import Path

EXPECTED_FIELDS = (
    "id",
    "description",
    "expected_status",
    "actual_status",
    "max_response_time",
    "actual_response_time"
)

class CSVValidationError(ValueError):
    """Raised when CSV test data violates its data contract."""


def parse_status(value: str, field_name: str) -> int:
    try:
        status = int(value)

    except (ValueError, TypeError) as error:
        raise CSVValidationError(
            f"{field_name}: invalid integer {value!r}"
        ) from error

    if not 100 <= status <= 599:
        raise CSVValidationError(
            f"{field_name}: status must be between 100 and 599"
        )

    return status


def parse_response_time(
    value: str,
    field_name: str,
    *,
    allow_zero: bool = False
) -> float:

    try:
        response_time = float(value)

    except (ValueError, TypeError) as error:
        raise CSVValidationError(
            f"{field_name}: invalid number {value!r}"
        ) from error

    if not math.isfinite(response_time):
        raise CSVValidationError(
            f"{field_name}: number must be finite"
        )

    if response_time < 0:
        raise CSVValidationError(
            f"{field_name}: number cannot be negative"
        )

    if response_time == 0 and not allow_zero:
        raise CSVValidationError(
            f"{field_name}: number must be greater than zero"
        )

    return response_time

def validate_record(row: dict) -> dict:
    if None in row:
        raise CSVValidationError(
            f"Unexpected extra columns: {row[None]!r}"
        )

    missing_fields = set(EXPECTED_FIELDS) - set(row)
    unexpected_fields = set(row) - set(EXPECTED_FIELDS)

    if missing_fields:
        raise CSVValidationError(
            f"Missing fields: {sorted(missing_fields)}"
        )

    if unexpected_fields:
        raise CSVValidationError(
            f"Unexpected fields: {sorted(unexpected_fields)}"
        )

    for field in EXPECTED_FIELDS:
        value = row[field]

        if value is None:
            raise CSVValidationError(
                f"{field}: missing column value"
            )

        if not isinstance(value, str):
            raise CSVValidationError(
                f"{field}: expected a string"
            )

        if not value.strip():
            raise CSVValidationError(
                f"{field}: empty value"
            )

    test_id = row["id"].strip()

    if not re.fullmatch(r"TC-[0-9]{3}", test_id):
        raise CSVValidationError(
            f"Invalid test ID: {test_id!r}"
        )

    return {
        "id": test_id,
        "description": row["description"].strip(),
        "expected_status": parse_status(
            row["expected_status"],
            "expected_status"
        ),
        "actual_status": parse_status(
            row["actual_status"],
            "actual_status"
        ),
        "max_response_time": parse_response_time(
            row["max_response_time"],
            "max_response_time"
        ),
        "actual_response_time": parse_response_time(
            row["actual_response_time"],
            "actual_response_time",
            allow_zero=True
        )
    }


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
