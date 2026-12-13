import os

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from dotenv import dotenv_values

from exercises.file_handling.yaml_configuration_loader import (
    BASE_CONFIG_PATH,
    load_configuration,
    resolve_configured_database_path,
)

from exercises.file_handling.yaml_configuration_merge import (
    merge_configurations,
)

from exercises.file_handling.yaml_configuration_validator import (
    validate_configuration,
)

from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
)

from exercises.file_handling.environment_configuration_adapter import (
    build_environment_overrides,
)


DEFAULT_ENV_PATH = (
    Path(__file__).resolve().parents[2] / ".env"
)


def read_dotenv_configuration(
    env_path: Path,
) -> dict[str, str | None]:

    try:

        with env_path.open(
            "r",
            encoding="utf-8",
        ) as file:

            return dict(
                dotenv_values(
                    stream=file,
                    interpolate=False,
                )
            )

    except FileNotFoundError:
        return {}

    except (OSError, UnicodeError) as error:

        raise ConfigurationError(
            f"Cannot read environment configuration: "
            f"{env_path}"
        ) from error


def apply_configuration_layer(
    configuration: dict[str, Any],
    overrides: dict[str, Any],
    environment: str,
) -> dict[str, Any]:

    merged = merge_configurations(
        configuration,
        overrides,
    )

    if merged["environment"] != environment:

        raise ConfigurationError(
            "Configuration overrides cannot change "
            "the selected environment"
        )

    validate_configuration(merged)

    return merged


def load_unified_configuration(
    environment: str,
    *,
    base_path: Path = BASE_CONFIG_PATH,
    env_path: Path = DEFAULT_ENV_PATH,
    process_environment: Mapping[str, str] | None = None,
    runtime_overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:

    configuration = load_configuration(
        environment,
        base_path=base_path,
    )

    # Layer 3: Local dotenv configuration

    dotenv_source = read_dotenv_configuration(
        env_path
    )

    dotenv_overrides = build_environment_overrides(
        dotenv_source
    )

    configuration = apply_configuration_layer(
        configuration,
        dotenv_overrides,
        environment,
    )

    # Layer 4: Process environment

    if process_environment is None:
        process_environment = os.environ

    environment_snapshot = dict(
        process_environment
    )

    environment_overrides = build_environment_overrides(
        environment_snapshot
    )

    configuration = apply_configuration_layer(
        configuration,
        environment_overrides,
        environment,
    )

    # Layer 5: Explicit runtime overrides

    if runtime_overrides is not None:

        if not isinstance(runtime_overrides, dict):

            raise ConfigurationError(
                "Runtime overrides must be a mapping"
            )

        configuration = apply_configuration_layer(
            configuration,
            runtime_overrides,
            environment,
        )

    resolve_configured_database_path(configuration, base_path)
    return configuration
