from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
    parse_integer,
    parse_float,
    parse_boolean,
)


def main() -> None:
    scenarios = [
        (parse_integer, "QA_TIMEOUT", "30"),
        (parse_integer, "QA_TIMEOUT", "-5"),
        (parse_integer, "QA_TIMEOUT", "3.5"),
        (parse_integer, "QA_TIMEOUT", "invalid"),

        (parse_float, "QA_RESPONSE_LIMIT", "1.5"),
        (parse_float, "QA_RESPONSE_LIMIT", "30"),
        (parse_float, "QA_RESPONSE_LIMIT", "nan"),
        (parse_float, "QA_RESPONSE_LIMIT", "inf"),
        (parse_float, "QA_RESPONSE_LIMIT", "1e999"),
        (parse_float, "QA_RESPONSE_LIMIT", "invalid"),

        (parse_boolean, "QA_HEADLESS", "true"),
        (parse_boolean, "QA_HEADLESS", "false"),
        (parse_boolean, "QA_HEADLESS", "TRUE"),
        (parse_boolean, "QA_HEADLESS", "  false  "),
        (parse_boolean, "QA_HEADLESS", "1"),
        (parse_boolean, "QA_HEADLESS", "0"),
        (parse_boolean, "QA_HEADLESS", "yes"),
        (parse_boolean, "QA_HEADLESS", "off"),
        (parse_boolean, "QA_HEADLESS", "maybe"),
        (parse_boolean, "QA_HEADLESS", ""),
    ]

    for parser, name, value in scenarios:
        try:
            result = parser(name, value)

            print(
                f"{parser.__name__:15} | "
                f"{value!r:15} | "
                f"{result!r:10} | "
                f"{type(result).__name__}"
            )

        except EnvironmentVariableError as error:
            print(
                f"{parser.__name__:15} | "
                f"{value!r:15} | ERROR: {error}"
            )


if __name__ == "__main__":
    main()