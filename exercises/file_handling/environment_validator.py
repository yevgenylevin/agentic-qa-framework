import os
import math
from collections.abc import Set

class EnvironmentVariableError(ValueError):
    """Raised when an environment variable is missing or invalid."""


def get_required_variable(name: str) -> str:
    value = os.getenv(name)

    if value is None:
        raise EnvironmentVariableError(
            f"Required environment variable '{name}' is missing"
        )

    if not value.strip():
        raise EnvironmentVariableError(
            f"Environment variable '{name}' cannot be blank"
        )

    return value


def get_optional_variable(name: str, default: str) -> str:
    value = os.getenv(name, default)

    if not value.strip():
        raise EnvironmentVariableError(
            f"Environment variable '{name}' cannot be blank"
        )

    return value

def parse_integer(name: str, value: str) -> int:
    try:
        return int(value)
    except ValueError as error:
        raise EnvironmentVariableError(
            f"Environment variable '{name}' must be an integer"
        ) from error


def parse_float(name: str, value: str) -> float:
    try:
        result = float(value)
    except ValueError as error:
        raise EnvironmentVariableError(
            f"Environment variable '{name}' must be a number"
        ) from error

    if not math.isfinite(result):
        raise EnvironmentVariableError(
            f"Environment variable '{name}' must be finite"
        )

    return result


def parse_boolean(name: str, value: str) -> bool:
    normalized = value.strip().lower()

    if normalized in {"true", "1", "yes", "on"}:
        return True

    if normalized in {"false", "0", "no", "off"}:
        return False

    raise EnvironmentVariableError(
        f"Environment variable '{name}' must be a boolean"
    )

def validate_range(
    name: str,
    value: int | float,
    minimum: int | float,
    maximum: int | float,
) -> None:

    if not minimum <= value <= maximum:
        raise EnvironmentVariableError(
            f"Environment variable '{name}' "
            f"must be between {minimum} and {maximum}"
        )


def validate_choice(
    name: str,
    value: str,
    allowed_values: Set[str],
) -> None:

    if value not in allowed_values:
        raise EnvironmentVariableError(
            f"Environment variable '{name}' "
            f"must be one of: {', '.join(sorted(allowed_values))}"
        )
