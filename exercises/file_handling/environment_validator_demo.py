import os

from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
    get_required_variable,
    get_optional_variable,
)


def main() -> None:
    scenarios = [
        ("Missing", None),
        ("Empty", ""),
        ("Whitespace", "   "),
        ("Valid", "training-value"),
        ("Leading and trailing spaces", "  training-value  "),
    ]

    for description, value in scenarios:
        print(f"\n--- {description} ---")

        if value is None:
            os.environ.pop("QA_DEMO_VARIABLE", None)
        else:
            os.environ["QA_DEMO_VARIABLE"] = value

        try:
            result = get_required_variable("QA_DEMO_VARIABLE")
            print(f"Required: {result!r}")
        except EnvironmentVariableError as error:
            print(f"Required ERROR: {error}")

        try:
            result = get_optional_variable(
                "QA_DEMO_VARIABLE",
                "default-value",
            )
            print(f"Optional: {result!r}")
        except EnvironmentVariableError as error:
            print(f"Optional ERROR: {error}")


if __name__ == "__main__":
    main()