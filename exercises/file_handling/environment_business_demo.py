from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
    get_optional_variable,
    parse_integer,
    parse_float,
    parse_boolean,
    validate_range,
    validate_choice,
)


def load_execution_settings() -> dict:
    timeout = parse_integer(
        "QA_TIMEOUT",
        get_optional_variable("QA_TIMEOUT", "30"),
    )

    validate_range("QA_TIMEOUT", timeout, 1, 300)

    retries = parse_integer(
        "QA_RETRIES",
        get_optional_variable("QA_RETRIES", "0"),
    )

    validate_range("QA_RETRIES", retries, 0, 5)

    response_limit = parse_float(
        "QA_RESPONSE_LIMIT",
        get_optional_variable("QA_RESPONSE_LIMIT", "1.5"),
    )

    validate_range(
        "QA_RESPONSE_LIMIT",
        response_limit,
        0.1,
        60,
    )

    browser = get_optional_variable(
        "QA_BROWSER",
        "chromium",
    ).strip().lower()

    validate_choice(
        "QA_BROWSER",
        browser,
        {"chromium", "firefox", "webkit"},
    )

    log_level = get_optional_variable(
        "QA_LOG_LEVEL",
        "INFO",
    ).strip().upper()

    validate_choice(
        "QA_LOG_LEVEL",
        log_level,
        {"DEBUG", "INFO", "WARNING", "ERROR"},
    )

    headless = parse_boolean(
        "QA_HEADLESS",
        get_optional_variable("QA_HEADLESS", "true"),
    )

    return {
        "timeout": timeout,
        "retries": retries,
        "response_limit": response_limit,
        "browser": browser,
        "log_level": log_level,
        "headless": headless,
    }


def main() -> int:
    try:
        settings = load_execution_settings()

        print("--- Execution Settings ---")

        for name, value in settings.items():
            print(f"{name}: {value} ({type(value).__name__})")

        return 0

    except EnvironmentVariableError as error:
        print(f"Configuration ERROR: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())