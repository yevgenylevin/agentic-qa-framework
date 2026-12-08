from collections.abc import Mapping
from typing import Any

from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
    parse_integer,
    parse_boolean,
    validate_choice,
    validate_range,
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
                {"chromium", "firefox", "webkit"},
            )

        elif name in {
            "QA_HEADLESS",
            "QA_VERIFY_SSL",
            "QA_PARALLEL",
        }:

            value = parse_boolean(name, raw_value)

        else:

            value = parse_integer(name, raw_value)

            minimum = 0 if name == "QA_RETRIES" else 1

            if value < minimum:
                raise EnvironmentVariableError(
                    f"Environment variable '{name}' "
                    f"must be at least {minimum}"
                )

            if name == "QA_TIMEOUT":

                validate_range(name, value, 1, 300)

                value *= 1000

            elif name == "QA_RETRIES":

                validate_range(name, value, 0, 5)

        overrides.setdefault(section, {})[field] = value

    return overrides