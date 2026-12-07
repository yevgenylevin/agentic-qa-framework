import csv
from pathlib import Path

csv_path = Path(__file__).resolve().parent / "csv_test_data.csv"

with csv_path.open(
    mode="r",
    encoding="utf-8",
    newline=""
) as file:
    reader = csv.reader(file)

    header = next(reader)

    print(f"Header: {header}")
    print(f"Number of columns: {len(header)}")

    print("\n--- Test Cases ---")

    test_count = 0

    for row in reader:
        test_count += 1
        print(f"{test_count}. {row[0]} - {row[1]}")

    print(f"\nTotal test cases: {test_count}")

    print(f"Remaining records: {list(reader)}")
