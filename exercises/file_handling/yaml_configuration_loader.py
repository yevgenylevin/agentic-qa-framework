from pathlib import Path
from typing import Any

from exercises.file_handling.configuration_constraints import resolve_database_path
from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
    parse_configuration
)

from exercises.file_handling.yaml_configuration_validator import (
    validate_configuration
)

from exercises.file_handling.yaml_configuration_merge import (
    merge_configurations
)


BASE_CONFIG_PATH = (
    Path(__file__).resolve().parent
    / "config"
    / "qa_config.yaml"
)

SUPPORTED_ENVIRONMENTS = frozenset({
    "development",
    "staging",
    "production"
})


def read_configuration_file(
    file_path: Path
) -> dict[str, Any]:

    try:
        content = file_path.read_text(
            encoding="utf-8"
        )

    except FileNotFoundError as error:
        raise ConfigurationError(
            f"Configuration file not found: {file_path}"
        ) from error

    except UnicodeError as error:
        raise ConfigurationError(
            f"Invalid configuration file encoding: {file_path}"
        ) from error

    except OSError as error:
        raise ConfigurationError(
            f"Cannot read configuration file: {file_path}"
        ) from error

    try:
        return parse_configuration(content)

    except ConfigurationError as error:
        raise ConfigurationError(
            f"Invalid configuration file {file_path}: {error}"
        ) from error


def validate_environment(environment: str) -> None:

    if (
        not isinstance(environment, str)
        or environment not in SUPPORTED_ENVIRONMENTS
    ):
        raise ConfigurationError(
            f"Unsupported environment: {environment!r}. "
            f"Allowed environments: "
            f"{sorted(SUPPORTED_ENVIRONMENTS)}"
        )


def resolve_configured_database_path(configuration: dict[str, Any], base_path: Path) -> None:
    database = configuration.get("database", {})
    if "path" in database:
        try:
            database["path"] = resolve_database_path(database["path"], base_path.parent)
        except ValueError as error:
            raise ConfigurationError(f"database.path: {error}") from None


def load_configuration(
    environment: str,
    *,
    runtime_overrides: dict[str, Any] | None = None,
    base_path: Path = BASE_CONFIG_PATH
) -> dict[str, Any]:

    validate_environment(environment)

    if (
        runtime_overrides is not None
        and not isinstance(runtime_overrides, dict)
    ):
        raise ConfigurationError(
            "Runtime overrides must be a mapping"
        )

    base = read_configuration_file(base_path)

    validate_configuration(base)

    environment_path = (
        base_path.parent
        / "environments"
        / f"{environment}.yaml"
    )

    environment_override = read_configuration_file(
        environment_path
    )

    configuration = merge_configurations(
        base,
        environment_override
    )

    if configuration["environment"] != environment:
        raise ConfigurationError(
            "Environment configuration mismatch: "
            f"expected {environment!r}, "
            f"got {configuration['environment']!r}"
        )

    validate_configuration(configuration)

    if runtime_overrides is not None:

        configuration = merge_configurations(
            configuration,
            runtime_overrides
        )

        if configuration["environment"] != environment:
            raise ConfigurationError(
                "Runtime overrides cannot change "
                "the selected environment"
            )

        validate_configuration(configuration)

    resolve_configured_database_path(configuration, base_path)
    return configuration
