from copy import deepcopy
from pprint import pprint

from exercises.file_handling.environment_configuration_adapter import (
    build_environment_overrides,
)

from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
)


def main() -> None:

    source = {
        "QA_BROWSER": "  FIREFOX  ",
        "QA_TIMEOUT": "60",
        "QA_HEADLESS": "false",
        "QA_RETRIES": "0",
        "QA_API_TIMEOUT": "15",
        "QA_VERIFY_SSL": "true",
        "QA_PARALLEL": "false",
        "QA_MAX_WORKERS": "4",
        "QA_API_TOKEN": "dummy-training-token",
        "UNRELATED_VARIABLE": "ignored",
    }

    original_source = deepcopy(source)

    overrides = build_environment_overrides(source)

    print("--- Generated Overrides ---")
    pprint(overrides)

    print("\n--- Verification ---")

    print(
        f"Source unchanged: "
        f"{source == original_source}"
    )

    print(
        f"Timeout conversion correct: "
        f"{overrides['browser']['timeout'] == 60000}"
    )

    print(
        f"False value preserved: "
        f"{overrides['browser']['headless'] is False}"
    )

    print(
        f"Zero value preserved: "
        f"{overrides['execution']['retries'] == 0}"
    )

    print(
        f"Secret excluded: "
        f"{source['QA_API_TOKEN'] not in repr(overrides)}"
    )

    print("\n--- Empty Source ---")
    pprint(build_environment_overrides({}))

    print("\n--- Negative Scenarios ---")

    scenarios = [
        {"QA_BROWSER": "safari"},
        {"QA_TIMEOUT": "-1"},
        {"QA_TIMEOUT": "301"},
        {"QA_HEADLESS": "maybe"},
        {"QA_RETRIES": "6"},
        {"QA_MAX_WORKERS": "0"},
        {"QA_BROWSER": ""},
        {"QA_BROWSER": None},
    ]

    for scenario in scenarios:

        try:
            build_environment_overrides(scenario)
            print("UNEXPECTED SUCCESS")

        except EnvironmentVariableError as error:
            print(f"Expected ERROR: {error}")


if __name__ == "__main__":
    main()