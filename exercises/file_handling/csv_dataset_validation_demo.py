from pathlib import Path

from csv_validator import (
    CSVValidationError,
    load_dataset
)


base_path = Path(__file__).resolve().parent

datasets = [
    "csv_test_data.csv",
    "csv_malformed_data.csv",
    "nonexistent_dataset.csv"
]

for filename in datasets:
    print(f"\n--- {filename} ---")

    try:
        records = load_dataset(base_path / filename)

    except CSVValidationError as error:
        print(f"INVALID DATASET: {error}")

    else:
        print("VALID DATASET")
        print(f"Total records: {len(records)}")

        for record in records:
            print(record["id"])
