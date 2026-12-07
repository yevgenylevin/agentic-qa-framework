
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from typing import Any


def write_json_atomic(
    destination: Path,
    data: Any
) -> None:

    temporary_path = None

    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False
        ) as temporary_file:

            temporary_path = Path(temporary_file.name)

            json.dump(
                data,
                temporary_file,
                indent=4,
                sort_keys=True
            )

        temporary_path.replace(destination)

    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def read_json(source: Path) -> Any:
    with source.open("r", encoding="utf-8") as file:
        return json.load(file)


def main() -> None:

    with TemporaryDirectory() as temp_dir:
        directory = Path(temp_dir)
        report_path = directory / "report.json"

        original_report = {
            "execution_id": "RUN-001",
            "status": "PASSED"
        }

        invalid_report = {
            "execution_id": "RUN-002",
            "status": "FAILED",
            "unsupported": {200, 404}
        }

        updated_report = {
            "execution_id": "RUN-003",
            "status": "PASSED"
        }

        print("--- Scenario 1: Initial Write ---")

        write_json_atomic(report_path, original_report)

        print(f"File exists: {report_path.exists()}")
        print(f"Content: {read_json(report_path)}")
        print(f"Validation: {read_json(report_path) == original_report}")

        print("\n--- Scenario 2: Failed Update ---")

        original_bytes = report_path.read_bytes()

        try:
            write_json_atomic(report_path, invalid_report)
        except TypeError as error:
            print(f"Expected error: {error}")
        else:
            raise AssertionError("Invalid report was accepted")

        print(f"Original preserved: {report_path.read_bytes() == original_bytes}")
        print(f"Temporary files: {len(list(directory.glob('*.tmp')))}")

        print("\n--- Scenario 3: Successful Update ---")

        write_json_atomic(report_path, updated_report)

        print(f"Content: {read_json(report_path)}")
        print(f"Validation: {read_json(report_path) == updated_report}")
        print(f"Temporary files: {len(list(directory.glob('*.tmp')))}")

        print("\n--- Scenario 4: Failed Initial Write ---")

        missing_report = directory / "missing.json"

        try:
            write_json_atomic(missing_report, invalid_report)
        except TypeError as error:
            print(f"Expected error: {error}")
        else:
            raise AssertionError("Invalid report was accepted")

        print(f"Destination exists: {missing_report.exists()}")
        print(f"Temporary files: {len(list(directory.glob('*.tmp')))}")


if __name__ == "__main__":
    main()
