import csv
from io import StringIO

fieldnames = ["id", "status", "duration", "message"]

scenarios = {
    "Valid record": {
        "id": "TC-001",
        "status": "PASSED",
        "duration": 0.8,
        "message": "Login successful"
    },
    "Missing field": {
        "id": "TC-002",
        "status": "PASSED",
        "duration": 0.5
    },
    "Extra field": {
        "id": "TC-003",
        "status": "PASSED",
        "duration": 0.7,
        "message": "Successful",
        "browser": "Chromium"
    },
    "None value": {
        "id": "TC-004",
        "status": "ERROR",
        "duration": None,
        "message": "Execution interrupted"
    }
}

for scenario, record in scenarios.items():
    print(f"\n--- {scenario} ---")

    with StringIO(newline="") as buffer:
        writer = csv.DictWriter(
            buffer,
            fieldnames=fieldnames
        )

        writer.writeheader()

        try:
            writer.writerow(record)

        except ValueError as error:
            print(f"Exception: {type(error).__name__}")
            print(f"Message: {error}")

        else:
            print("Write successful")

        print(buffer.getvalue())

print("\n=== Custom Writer Configuration ===")

with StringIO(newline="") as buffer:
    writer = csv.DictWriter(
        buffer,
        fieldnames=fieldnames,
        restval="MISSING",
        extrasaction="ignore"
    )

    writer.writeheader()

    for scenario, record in scenarios.items():
        writer.writerow(record)
        print(f"{scenario}: Write successful")

    print("\n--- Generated CSV ---")
    print(buffer.getvalue())

    buffer.seek(0)

    reader = csv.DictReader(buffer)

    print("--- Reconstructed Records ---")

    for row in reader:
        print(row)
