from copy import deepcopy

from exercises.file_handling.yaml_file_operations import (
    CONFIG_PATH
)

from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
    parse_configuration
)

from exercises.file_handling.yaml_configuration_validator import (
    validate_configuration
)


def main() -> None:

    content = CONFIG_PATH.read_text(encoding="utf-8")

    configuration = parse_configuration(content)

    scenarios = [
        ("Valid configuration", None, None),
        ("Unsupported browser", "name", "opera"),
        ("Invalid timeout", "timeout", -100),
        ("Boolean timeout", "timeout", True),
        ("String timeout", "timeout", "30000"),
        ("Zero timeout", "timeout", 0),
        ("Minimum valid timeout", "timeout", 1),
        ("Invalid headless type", "headless", "true")
    ]

    print("--- Configuration Validation ---")

    for name, field, value in scenarios:

        candidate = deepcopy(configuration)

        if field is not None:
            candidate["browser"][field] = value

        print(f"\n--- {name} ---")

        try:
            validate_configuration(candidate)
            print("Configuration: ACCEPTED")

        except ConfigurationError as error:
            print("Configuration: REJECTED")
            print(f"Reason: {error}")


if __name__ == "__main__":
    main()