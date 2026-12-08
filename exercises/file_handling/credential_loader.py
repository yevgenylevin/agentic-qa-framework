import os

from collections.abc import Mapping
from pathlib import Path

from exercises.file_handling.secret_value import (
    SecretValue,
)

from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
)

from exercises.file_handling.unified_configuration_loader import (
    DEFAULT_ENV_PATH,
    read_dotenv_configuration,
)


def load_required_secret(
    name: str,
    *,
    env_path: Path = DEFAULT_ENV_PATH,
    process_environment: Mapping[str, str] | None = None,
) -> SecretValue:

    if process_environment is None:
        process_environment = os.environ

    if name in process_environment:

        value = process_environment[name]

    else:

        dotenv_source = read_dotenv_configuration(
            env_path
        )

        value = dotenv_source.get(name)

    if value is None:

        raise EnvironmentVariableError(
            f"Required secret '{name}' is missing"
        )

    if not isinstance(value, str):

        raise EnvironmentVariableError(
            f"Secret '{name}' must be a string"
        )

    if not value.strip():

        raise EnvironmentVariableError(
            f"Secret '{name}' cannot be blank"
        )

    return SecretValue(value)