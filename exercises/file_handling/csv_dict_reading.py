import csv
from pathlib import Path

csv_path = Path(__file__).resolve().parent / "csv_test_data.csv"

with csv_path.open(
    mode="r",
    encoding="utf-8",
    newline=""
) as file:
    reader = csv.DictReader(file)

    print(f"Field names: {reader.fieldnames}")

    print("\n--- Raw Dictionaries ---")

    for row in reader:
        print(row)

        print(f"Record type: {type(row).__name__}")
        print(f"Status type: {type(row['expected_status']).__name__}")

        print(
            f"Test: {row['id']} | "
            f"Expected: {row['expected_status']} | "
            f"Actual: {row['actual_status']}"
        )

        print()
