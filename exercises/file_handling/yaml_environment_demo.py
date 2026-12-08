from copy import deepcopy

from exercises.file_handling.yaml_file_operations import (
    CONFIG_PATH
)

from exercises.file_handling.yaml_strict_parser import (
    parse_configuration
)

from exercises.file_handling.yaml_configuration_validator import (
    validate_configuration
)

from exercises.file_handling.yaml_configuration_merge import (
    merge_configurations
)


ENVIRONMENT_DIR = CONFIG_PATH.parent / "environments"


def main() -> None:

    base = parse_configuration(
        CONFIG_PATH.read_text(encoding="utf-8")
    )

    validate_configuration(base)

    original_base = deepcopy(base)

    environments = [
        "development",
        "staging",
        "production"
    ]

    print("--- Environment Configuration ---")

    for environment in environments:

        environment_path = (
            ENVIRONMENT_DIR / f"{environment}.yaml"
        )

        override = parse_configuration(
            environment_path.read_text(encoding="utf-8")
        )

        original_override = deepcopy(override)

        merged = merge_configurations(
            base,
            override
        )

        validate_configuration(merged)

        print(f"\n--- {environment.upper()} ---")

        print(f"Environment: {merged['environment']}")
        print(f"Browser: {merged['browser']['name']}")
        print(f"Headless: {merged['browser']['headless']}")
        print(f"Browser timeout: {merged['browser']['timeout']}")
        print(f"API URL: {merged['api']['base_url']}")
        print(f"API timeout: {merged['api']['timeout']}")
        print(f"Retries: {merged['execution']['retries']}")
        print(f"Parallel: {merged['execution']['parallel']}")
        print(f"Workers: {merged['execution']['max_workers']}")
        print(f"Report formats: {merged['reporting']['formats']}")

        assert merged["environment"] == environment
        assert base == original_base
        assert override == original_override

        print("Configuration validation: PASSED")
        print("Source preservation: PASSED")

    print("\nAll environment configurations: PASSED")


if __name__ == "__main__":
    main()