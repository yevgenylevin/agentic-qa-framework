import argparse
import sys

from pathlib import Path

from exercises.data_driven_framework.orchestrator import (
    execute_run,
)

from exercises.data_driven_framework.reporting import (
    persist_reports,
)

from exercises.file_handling.unified_configuration_loader import (
    DEFAULT_ENV_PATH,
)


FILE_HANDLING_DIRECTORY = (
    Path(__file__).resolve().parents[1]
    / "file_handling"
)

DEFAULT_DATASET_PATH = (
    FILE_HANDLING_DIRECTORY
    / "csv_test_data.csv"
)


def build_parser() -> argparse.ArgumentParser:

    parser = argparse.ArgumentParser(
        description="Data-driven QA automation framework",
    )

    parser.add_argument(
        "--environment",
        choices=[
            "development",
            "staging",
            "production",
        ],
        required=True,
        help="Target execution environment",
    )

    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_DATASET_PATH,
        help="CSV test dataset",
    )

    parser.add_argument(
        "--run-id",
        required=True,
        help="Unique execution identifier",
    )

    parser.add_argument(
        "--env-file",
        type=Path,
        default=DEFAULT_ENV_PATH,
        help="Environment configuration file",
    )

    parser.add_argument(
        "--output-dir",
        help="Override configured report directory",
    )

    return parser


def main(argv: list[str] | None = None) -> int:

    parser = build_parser()
    arguments = parser.parse_args(argv)

    runtime_overrides = {}

    if arguments.output_dir is not None:

        runtime_overrides["reporting"] = {
            "output_directory": arguments.output_dir,
        }

    try:

        execution = execute_run(
            arguments.environment,
            arguments.dataset,
            env_path=arguments.env_file,
            runtime_overrides=runtime_overrides,
        )

        artifact_base = (
            FILE_HANDLING_DIRECTORY
            / execution["configuration"]["reporting"][
                "output_directory"
            ]
        ).resolve()

        artifacts = persist_reports(
            execution,
            artifact_base,
            arguments.run_id,
        )

    except Exception as error:

        print(
            f"EXECUTION ERROR: "
            f"{type(error).__name__}: {error}",
            file=sys.stderr,
        )

        return 2

    summary = execution["summary"]

    print("--- Execution Summary ---")
    print(f"Run ID: {arguments.run_id}")
    print(f"Environment: {execution['environment']}")
    print(f"Total: {summary['total']}")
    print(f"Passed: {summary['passed']}")
    print(f"Failed: {summary['failed']}")
    print(f"Errors: {summary['errors']}")
    print(f"Pass rate: {summary['pass_rate']:.2f}%")

    print("\n--- Generated Artifacts ---")

    if artifacts:

        for artifact in artifacts:
            print(artifact)

    else:

        print("No reports generated")

    print(f"\nExit code: {execution['exit_code']}")

    return execution["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())