
from collections.abc import Mapping
from typing import Any

from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
    parse_integer,
    parse_boolean,
    parse_float,
    validate_choice,
    validate_range,
)

from exercises.file_handling.configuration_constraints import (
    MILLISECONDS_PER_SECOND,
    MIN_BROWSER_TIMEOUT_SECONDS,
    MAX_BROWSER_TIMEOUT_SECONDS,
    MIN_RETRIES,
    MAX_RETRIES,
    MAX_DATABASE_TIMEOUT_SECONDS,
    SUPPORTED_BROWSERS,
    validate_database_path,
)


def build_environment_overrides(
    source: Mapping[str, str | None],
) -> dict[str, Any]:

    overrides = {}

    mappings = {
        "QA_BROWSER": ("browser", "name"),
        "QA_HEADLESS": ("browser", "headless"),
        "QA_TIMEOUT": ("browser", "timeout"),
        "QA_RETRIES": ("execution", "retries"),
        "QA_API_TIMEOUT": ("api", "timeout"),
        "QA_VERIFY_SSL": ("api", "verify_ssl"),
        "QA_PARALLEL": ("execution", "parallel"),
        "QA_MAX_WORKERS": ("execution", "max_workers"),
        "QA_DATABASE_PATH": ("database", "path"),
        "QA_DATABASE_TIMEOUT": ("database", "timeout"),
        "QA_DATABASE_CREATE_IF_MISSING": ("database", "create_if_missing"),
    }

    for name, (section, field) in mappings.items():

        if name not in source:
            continue

        raw_value = source[name]

        if raw_value is None or not raw_value.strip():
            raise EnvironmentVariableError(
                f"Environment variable '{name}' cannot be blank"
            )

        if name == "QA_BROWSER":

            value = raw_value.strip().lower()

            validate_choice(
                name,
                value,
                SUPPORTED_BROWSERS,
            )

        elif name in {
            "QA_HEADLESS",
            "QA_VERIFY_SSL",
            "QA_PARALLEL",
            "QA_DATABASE_CREATE_IF_MISSING",
        }:

            value = parse_boolean(name, raw_value)

        elif name == "QA_DATABASE_PATH":
            try:
                validate_database_path(raw_value)
            except ValueError as error:
                raise EnvironmentVariableError(f"Environment variable '{name}': {error}") from None
            value = raw_value

        elif name == "QA_DATABASE_TIMEOUT":
            value = parse_float(name, raw_value)
            validate_range(name, value, 0, MAX_DATABASE_TIMEOUT_SECONDS)

        else:

            value = parse_integer(name, raw_value)

            minimum = (
                MIN_RETRIES
                if name == "QA_RETRIES"
                else 1
            )

            if value < minimum:
                raise EnvironmentVariableError(
                    f"Environment variable '{name}' "
                    f"must be at least {minimum}"
                )

            if name == "QA_TIMEOUT":

                validate_range(
                    name,
                    value,
                    MIN_BROWSER_TIMEOUT_SECONDS,
                    MAX_BROWSER_TIMEOUT_SECONDS,
                )

                value *= MILLISECONDS_PER_SECOND

            elif name == "QA_RETRIES":

                validate_range(
                    name,
                    value,
                    MIN_RETRIES,
                    MAX_RETRIES,
                )

        overrides.setdefault(section, {})[field] = value

    return overrides
