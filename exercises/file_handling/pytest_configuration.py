"""Resolve QA profiles and expose pytest execution settings."""

import os
from argparse import ArgumentTypeError
from collections.abc import Mapping, Sequence
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import BrowserContext, Page

from exercises.file_handling.configuration_constraints import SUPPORTED_ENVIRONMENTS
from exercises.file_handling.environment_validator import EnvironmentVariableError
from exercises.file_handling.execution_settings import (
    BrowserSettings,
    DefaultSuiteExecution,
    ProfileExecutionSettings,
    SafeEffectiveSettings,
    project_safe_effective_settings,
)
from exercises.file_handling.unified_configuration_loader import (
    DEFAULT_ENV_PATH,
    load_unified_configuration,
)
from exercises.file_handling.yaml_configuration_validator import require_fields
from exercises.file_handling.yaml_strict_parser import ConfigurationError


_PROFILE_SETTINGS = pytest.StashKey[ProfileExecutionSettings]()
_EFFECTIVE_BROWSER_SETTINGS = pytest.StashKey[BrowserSettings]()
_DEFAULT_SUITE_EXECUTION = pytest.StashKey[DefaultSuiteExecution]()
_WORKER_SETTINGS_KEY = "qa_browser_profile"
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


def get_effective_browser_settings(config: pytest.Config) -> BrowserSettings | None:
    """Return the profile-aware browser defaults, if a profile was selected."""
    return config.stash.get(_EFFECTIVE_BROWSER_SETTINGS, None)


def get_default_suite_execution(config: pytest.Config) -> DefaultSuiteExecution | None:
    """Return the established mode and initial worker pool size, once known."""
    return config.stash.get(_DEFAULT_SUITE_EXECUTION, None)


def get_safe_effective_settings(config: pytest.Config) -> SafeEffectiveSettings:
    """Return fresh JSON-compatible metadata for the settings established so far."""
    return project_safe_effective_settings(
        profile=get_profile_settings(config),
        browser=get_effective_browser_settings(config),
        execution=get_default_suite_execution(config),
    )


@pytest.hookimpl(optionalhook=True)
def pytest_xdist_setupnodes(config: pytest.Config, specs: Sequence[Any]) -> None:
    # xdist has already resolved auto/logical, worker caps, and repeated --tx specs.
    config.stash[_DEFAULT_SUITE_EXECUTION] = DefaultSuiteExecution(worker_count=len(specs))


def pytest_collection_finish(session: pytest.Session) -> None:
    config = session.config
    # The xdist controller does not collect items. A local session includes --collect-only.
    if getattr(config, "workerinput", None) is None:
        config.stash[_DEFAULT_SUITE_EXECUTION] = DefaultSuiteExecution()


def apply_browser_timeout(context: BrowserContext, settings: BrowserSettings) -> None:
    """Apply page operation defaults without changing the context's API timeout."""
    def configure_page(page: Page) -> None:
        page.set_default_timeout(settings.timeout_ms)

    # In Playwright Python the context timeout is shared with its APIRequestContext.
    context.on("page", configure_page)
    for page in context.pages:
        configure_page(page)


@pytest.hookimpl(optionalhook=True)
def pytest_configure_node(node: Any) -> None:
    profile = get_profile_settings(node.config)
    browser = get_effective_browser_settings(node.config)
    if profile is not None and browser is not None:
        node.workerinput[_WORKER_SETTINGS_KEY] = {
            "profile": asdict(profile),
            "browser": asdict(browser),
        }


def _read_worker_settings(
    payload: Any, selected_profile: str
) -> tuple[ProfileExecutionSettings, BrowserSettings]:
    try:
        require_fields(payload, {"profile", "browser"}, "worker settings")
        profile = payload["profile"]
        require_fields(
            profile,
            {"environment", "browser", "requested_parallel", "requested_max_workers"},
            "worker profile",
        )
        requested = ProfileExecutionSettings(
            environment=profile["environment"],
            browser=BrowserSettings(**profile["browser"]),
            requested_parallel=profile["requested_parallel"],
            requested_max_workers=profile["requested_max_workers"],
        )
        browser = BrowserSettings(**payload["browser"])
        if requested.environment != selected_profile:
            raise ConfigurationError("Worker profile selection differs from controller")
    except (ConfigurationError, TypeError):
        raise pytest.UsageError("Missing or invalid QA settings from the xdist controller.") from None
    return requested, browser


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

    worker_input = getattr(config, "workerinput", None)
    if worker_input is not None:
        try:
            count = int(os.environ["PYTEST_XDIST_WORKER_COUNT"])
            if count < 1:
                raise ValueError
        except (KeyError, ValueError):
            raise pytest.UsageError("Invalid worker count from xdist.") from None
        config.stash[_DEFAULT_SUITE_EXECUTION] = DefaultSuiteExecution(worker_count=count)

    profile = config.getoption("qa_profile")
    env_file = config.getoption("qa_env_file")
    if profile is None:
        if env_file is not None:
            raise pytest.UsageError("--qa-env-file requires --qa-profile.")
        return

    if worker_input is None:
        requested = _load_selected_profile(profile, env_file)
        browser = replace(
            requested.browser,
            browsers=tuple(config.getoption("browser", default=()) or requested.browser.browsers),
            headless=requested.browser.headless and not config.getoption("headed", default=False),
        )
    else:
        requested, browser = _read_worker_settings(worker_input.get(_WORKER_SETTINGS_KEY), profile)

    config.stash[_PROFILE_SETTINGS] = requested
    config.stash[_EFFECTIVE_BROWSER_SETTINGS] = browser
    # The plugin consumes the parsed list in its own collection and matrix hook.
    if hasattr(config.option, "browser"):
        config.option.browser = list(browser.browsers)


def _load_selected_profile(profile: str, env_file: Path | None) -> ProfileExecutionSettings:
    try:
        if env_file is not None and not env_file.is_file():
            raise pytest.UsageError("--qa-env-file must name an existing file.")
        return resolve_profile_settings(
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
