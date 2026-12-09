
from exercises.file_handling.environment_configuration_adapter import (
    build_environment_overrides,
)

from exercises.file_handling.unified_configuration_loader import (
    load_unified_configuration,
)

from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
)

from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
)


print("--- Environment variable validation ---")

try:
    overrides = build_environment_overrides(
        {"QA_RETRIES": "6"}
    )

    print(f"ACCEPTED: {overrides}")

except EnvironmentVariableError as error:
    print(f"REJECTED: {error}")


print("\n--- Runtime override validation ---")

try:
    configuration = load_unified_configuration(
        "staging",
        process_environment={},
        runtime_overrides={
            "execution": {
                "retries": 6
            }
        }
    )

    print(
        f"ACCEPTED: retries = "
        f"{configuration['execution']['retries']}"
    )

except ConfigurationError as error:
    print(f"REJECTED: {error}")
