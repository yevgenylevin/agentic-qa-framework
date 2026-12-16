"""Interim default-deny policy for diagnostic capture."""

import pytest


_RECORDING_OPTIONS = (
    "--tracing",
    "--video",
    "--screenshot",
)


def validate_native_debug(debug: object) -> None:
    if debug:
        raise pytest.UsageError("Diagnostic capture is currently restricted: --debug")


def validate_capture_options(config: pytest.Config) -> None:
    """Reject unapproved capture through supported pytest options."""

    validate_native_debug(config.getoption("debug", default=None))

    for option in _RECORDING_OPTIONS:
        if config.getoption(option, default="off") != "off":
            raise pytest.UsageError(
                f"Diagnostic capture is currently restricted: {option}"
            )

    restricted_options = (
        ("--full-page-screenshot", False),
        ("--playwright-debug", None),
        ("showlocals", False),
        ("xmlpath", None),
        ("log_file", None),
    )

    for option, default in restricted_options:
        if config.getoption(option, default=default):
            raise pytest.UsageError(
                f"Diagnostic capture is currently restricted: {option}"
            )

    try:
        configured_log_file = config.getini("log_file")
    except ValueError:
        configured_log_file = None

    if configured_log_file:
        raise pytest.UsageError(
            "Diagnostic capture is currently restricted: log_file"
        )
