from collections.abc import Mapping
from pathlib import Path
from typing import Any

from exercises.data_driven_framework.adapters import (
    build_test_cases,
)

from exercises.file_handling.csv_validator import (
    load_dataset,
)

from exercises.file_handling.unified_configuration_loader import (
    load_unified_configuration,
    DEFAULT_ENV_PATH,
    BASE_CONFIG_PATH,
)

from exercises.oop.mini_framework.runner import (
    TestRunner,
)

from exercises.oop.mini_framework.reporter import (
    TestReporter,
)


def determine_exit_code(summary: dict) -> int:

    if summary["errors"] > 0:
        return 2

    if summary["failed"] > 0:
        return 1

    return 0


def execute_run(
    environment: str,
    dataset_path: Path,
    *,
    base_path: Path = BASE_CONFIG_PATH,
    env_path: Path = DEFAULT_ENV_PATH,
    process_environment: Mapping[str, str] | None = None,
    runtime_overrides: dict[str, Any] | None = None,
) -> dict:

    configuration = load_unified_configuration(
        environment,
        base_path=base_path,
        env_path=env_path,
        process_environment=process_environment,
        runtime_overrides=runtime_overrides,
    )

    records = load_dataset(dataset_path)

    test_cases = build_test_cases(records)

    runner = TestRunner()
    results = runner.run(test_cases)

    reporter = TestReporter()
    report = reporter.generate_report(results)

    records_by_id = {
        record["id"]: record
        for record in records
    }

    for result in report["results"]:

        record = records_by_id[result["test_id"]]

        result["description"] = record["description"]
        result["duration"] = record["actual_response_time"]

    return {
        "environment": configuration["environment"],
        "configuration": configuration,
        "summary": report["summary"],
        "results": report["results"],
        "exit_code": determine_exit_code(
            report["summary"]
        ),
    }