"""Construct a closed DatabaseClient using the unified configuration schema."""

from pathlib import Path
from typing import Any

from exercises.database_testing.database_client import DatabaseClient
from exercises.file_handling.configuration_constraints import (
    DEFAULT_DATABASE_CREATE_IF_MISSING,
    DEFAULT_DATABASE_PATH,
    DEFAULT_DATABASE_TIMEOUT_SECONDS,
    resolve_database_path,
)
from exercises.file_handling.yaml_configuration_loader import BASE_CONFIG_PATH
from exercises.file_handling.yaml_configuration_validator import require_type, validate_database_configuration
from exercises.file_handling.yaml_strict_parser import ConfigurationError


def create_database_client(
    configuration: dict[str, Any], *, base_directory: Path = BASE_CONFIG_PATH.parent,
) -> DatabaseClient:
    """Validate the optional database section and return an unopened client.

    The unified loaders anchor paths to the directory containing the base YAML.
    For a direct mapping, relative paths use base_directory. Defaults are private
    memory, a five-second busy timeout and no permission to create a file.
    """
    require_type(configuration, dict, "configuration")
    database = configuration.get("database", {})
    validate_database_configuration(database)
    try:
        path = resolve_database_path(database.get("path", DEFAULT_DATABASE_PATH), base_directory)
    except ValueError as error:
        raise ConfigurationError(f"database.path: {error}") from None
    return DatabaseClient(
        path,
        timeout=database.get("timeout", DEFAULT_DATABASE_TIMEOUT_SECONDS),
        create_if_missing=database.get("create_if_missing", DEFAULT_DATABASE_CREATE_IF_MISSING),
    )
