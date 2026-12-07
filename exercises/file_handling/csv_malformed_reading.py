import csv
from pathlib import Path

csv_path = Path(__file__).resolve().parent / "csv_malformed_data.csv"

with csv_path.open(
    mode="r",
    encoding="utf-8",
    newline=""
) as file:
    reader = csv.DictReader(file)

    for row in reader:
        print(f"\n--- Line {reader.line_num} ---")
        print(row)

        print(f"ID: {row['id']!r}")
        print(f"Actual status: {row['actual_status']!r}")
        print(
            f"Actual response time: "
            f"{row['actual_response_time']!r}"
        )

        print(f"Extra columns: {row.get(None)!r}")
