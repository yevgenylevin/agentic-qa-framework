"""Typed settings built from resolved configuration without applying them."""

from dataclasses import dataclass
from typing import Any, Literal, Self, TypedDict

from exercises.file_handling.configuration_constraints import (
    MAX_BROWSER_TIMEOUT_MS,
    MIN_BROWSER_TIMEOUT_MS,
    SUPPORTED_BROWSERS,
    SUPPORTED_ENVIRONMENTS,
)
from exercises.file_handling.yaml_configuration_validator import require_integer, require_type
from exercises.file_handling.yaml_strict_parser import ConfigurationError


def _require_supported(value: str, choices: frozenset[str], field: str) -> None:
    require_type(value, str, field)
    if value not in choices:
        raise ConfigurationError(f"{field} must be one of: {', '.join(sorted(choices))}")


@dataclass(frozen=True, slots=True)
class BrowserSettings:
    """An ordered browser selection and its launch and timeout preferences."""

    browsers: tuple[str, ...]
    headless: bool
    timeout_ms: int

    def __post_init__(self) -> None:
        require_type(self.browsers, tuple, "browser selection")
        if not self.browsers:
            raise ConfigurationError("browser selection must contain at least one browser")
        for browser in self.browsers:
            _require_supported(browser, SUPPORTED_BROWSERS, "browser name")
        require_type(self.headless, bool, "browser.headless")
        require_integer(
            self.timeout_ms,
            MIN_BROWSER_TIMEOUT_MS,
            "browser timeout (ms)",
            maximum=MAX_BROWSER_TIMEOUT_MS,
        )


@dataclass(frozen=True, slots=True)
class ProfileExecutionSettings:
    """Execution preferences requested by the selected configuration profile."""

    environment: str
    browser: BrowserSettings
    requested_parallel: bool
    requested_max_workers: int

    def __post_init__(self) -> None:
        _require_supported(self.environment, SUPPORTED_ENVIRONMENTS, "environment")
        require_type(self.browser, BrowserSettings, "browser")
        require_type(self.requested_parallel, bool, "execution.parallel")
        require_integer(self.requested_max_workers, 1, "execution.max_workers")

    @classmethod
    def from_configuration(cls, configuration: dict[str, Any]) -> Self:
        """Copy the execution fields from an existing loader result."""
        require_type(configuration, dict, "configuration")
        browser = configuration.get("browser")
        execution = configuration.get("execution")
        require_type(browser, dict, "browser")
        require_type(execution, dict, "execution")
        return cls(
            environment=configuration.get("environment"),
            browser=BrowserSettings(
                browsers=(browser.get("name"),),
                headless=browser.get("headless"),
                timeout_ms=browser.get("timeout"),
            ),
            requested_parallel=execution.get("parallel"),
            requested_max_workers=execution.get("max_workers"),
        )


@dataclass(frozen=True, slots=True)
class DefaultSuiteExecution:
    """Worker settings selected by the default suite for an invocation."""

    worker_count: int = 0

    def __post_init__(self) -> None:
        require_integer(self.worker_count, 0, "default suite worker count")

    @property
    def mode(self) -> Literal["sequential", "xdist"]:
        return "xdist" if self.worker_count else "sequential"


class SafeBrowserDefaults(TypedDict):
    browsers: list[str]
    headless: bool
    page_timeout_ms: int


class SafeExecutionMode(TypedDict):
    mode: Literal["sequential", "xdist"]
    initial_worker_count: int


class SafeEffectiveSettings(TypedDict):
    profile: str | None
    browser_defaults: SafeBrowserDefaults | None
    execution: SafeExecutionMode | None


def project_safe_effective_settings(
    *,
    profile: ProfileExecutionSettings | None,
    browser: BrowserSettings | None,
    execution: DefaultSuiteExecution | None,
) -> SafeEffectiveSettings:
    """Copy only approved metadata from validated execution settings."""
    if profile is not None and type(profile) is not ProfileExecutionSettings:
        raise TypeError("Expected validated profile settings or None.")
    if browser is not None and type(browser) is not BrowserSettings:
        raise TypeError("Expected validated browser defaults or None.")
    if execution is not None and type(execution) is not DefaultSuiteExecution:
        raise TypeError("Expected validated execution settings or None.")
    if browser is not None and profile is None:
        raise ValueError("Profile-aware browser defaults require a selected profile.")

    return {
        "profile": profile.environment if profile is not None else None,
        "browser_defaults": {
            "browsers": list(browser.browsers),
            "headless": browser.headless,
            "page_timeout_ms": browser.timeout_ms,
        } if browser is not None else None,
        "execution": {
            "mode": execution.mode,
            "initial_worker_count": execution.worker_count,
        } if execution is not None else None,
    }
