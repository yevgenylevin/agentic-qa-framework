"""Resolve an explicitly selected QA profile for a pytest invocation."""

from argparse import ArgumentTypeError
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest

from exercises.file_handling.configuration_constraints import SUPPORTED_ENVIRONMENTS
from exercises.file_handling.environment_validator import EnvironmentVariableError
from exercises.file_handling.execution_settings import ProfileExecutionSettings
from exercises.file_handling.unified_configuration_loader import (
    DEFAULT_ENV_PATH,
    load_unified_configuration,
)
from exercises.file_handling.yaml_strict_parser import ConfigurationError


_PROFILE_SETTINGS = pytest.StashKey[ProfileExecutionSettings]()
_PROFILE_CHOICES = ", ".join(sorted(SUPPORTED_ENVIRONMENTS))


def _parse_profile(value: str) -> str:
    if value not in SUPPORTED_ENVIRONMENTS:
        raise ArgumentTypeError(f"choose a QA profile from: {_PROFILE_CHOICES}")
    return value


def resolve_profile_settings(
    profile: str,
    *,
    env_file: Path = DEFAULT_ENV_PATH,
    process_environment: Mapping[str, str] | None = None,
    runtime_overrides: dict[str, Any] | None = None,
) -> ProfileExecutionSettings:
    """Adapt resolved configuration and forward only supplied runtime overrides."""
    configuration = load_unified_configuration(
        profile,
        env_path=env_file,
        process_environment=process_environment,
        runtime_overrides=runtime_overrides,
    )
    return ProfileExecutionSettings.from_configuration(configuration)


def get_profile_settings(config: pytest.Config) -> ProfileExecutionSettings | None:
    """Return the resolved profile for this pytest process, if selected."""
    return config.stash.get(_PROFILE_SETTINGS, None)


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("QA profiles")
    group.addoption(
        "--qa-profile",
        type=_parse_profile,
        metavar="PROFILE",
        help=f"Resolve an explicit QA settings profile ({_PROFILE_CHOICES}).",
    )
    group.addoption(
        "--qa-env-file",
        type=Path,
        metavar="PATH",
        help="Use this dotenv file with --qa-profile (defaults to the workspace .env).",
    )


def pytest_configure(config: pytest.Config) -> None:
    if config.getoption("help"):
        return

    profile = config.getoption("qa_profile")
    env_file = config.getoption("qa_env_file")
    if profile is None:
        if env_file is not None:
            raise pytest.UsageError("--qa-env-file requires --qa-profile.")
        return

    try:
        if env_file is not None and not env_file.is_file():
            raise pytest.UsageError("--qa-env-file must name an existing file.")
        settings = resolve_profile_settings(
            profile, env_file=DEFAULT_ENV_PATH if env_file is None else env_file
        )
    except EnvironmentVariableError as error:
        # The existing adapter's errors identify allowlisted variables without their values.
        raise pytest.UsageError(f"Invalid QA override for profile '{profile}'. {error}") from None
    except ConfigurationError:
        # Loader errors can contain input values, paths or excerpts from YAML.
        raise pytest.UsageError(
            f"Could not resolve QA profile '{profile}'. Check the base and profile YAML and dotenv file."
        ) from None
    except OSError:
        raise pytest.UsageError("Could not access --qa-env-file.") from None

    config.stash[_PROFILE_SETTINGS] = settings
