"""Shared pytest configuration for the default and integration suites."""

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import BrowserContext

pytest_plugins = (
    "exercises.file_handling.pytest_configuration",
    "exercises.diagnostics.pytest_diagnostics",
)


@pytest.hookimpl(optionalhook=True)
def pytest_xdist_node_collection_finished(node: Any, ids: list[str]) -> None:
    """Reject selected GAD items on the controller before xdist schedules tests."""
    gad_directory = Path(__file__).resolve().parent / "integration_tests" / "gad"
    selected_files = {node_id.split("::", 1)[0] for node_id in ids}
    if any(
        (node.config.rootpath / filename).resolve().is_relative_to(gad_directory)
        for filename in selected_files
    ):
        raise pytest.UsageError("GAD tests require sequential execution. Use -n 0.")


@pytest.fixture(scope="session")
def browser_type_launch_args(
    browser_type_launch_args: dict[str, Any],
    pytestconfig: pytest.Config,
    request: pytest.FixtureRequest,
) -> dict[str, Any]:
    # Import after pytest registers the profile plugin.
    from exercises.file_handling.pytest_configuration import get_effective_browser_settings

    settings = get_effective_browser_settings(pytestconfig)
    if settings is None or "headless" in getattr(request, "param", {}):
        return browser_type_launch_args
    return {**browser_type_launch_args, "headless": settings.headless}


@pytest.fixture
def new_context(
    new_context: Callable[..., BrowserContext], pytestconfig: pytest.Config
) -> Callable[..., BrowserContext]:
    from exercises.file_handling.pytest_configuration import (
        apply_browser_timeout,
        get_effective_browser_settings,
    )

    settings = get_effective_browser_settings(pytestconfig)
    if settings is None:
        return new_context

    def open_context(**kwargs: Any) -> BrowserContext:
        context = new_context(**kwargs)
        apply_browser_timeout(context, settings)
        return context

    return open_context


@pytest.fixture(scope="session", autouse=True)
def delete_output_dir() -> None:
    """Disable plugin output cleanup until run ownership is established."""
    return None
