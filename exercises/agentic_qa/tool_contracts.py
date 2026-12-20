"""Typed proposals and application-owned arguments for QA tools."""

from types import MappingProxyType
from typing import Literal

from .contracts import _Contract


class RegressionToolProposal(_Contract):
    """A proposed regression profile for separate authorization."""

    operation: Literal["pytest_regression"]
    profile: Literal["sequential", "parallel_2"]


class GadToolProposal(_Contract):
    """A proposed sequential run of the existing cross-browser GAD suite."""

    operation: Literal["gad_integration"]
    profile: Literal["sequential_cross_browser"]


type PytestToolProposal = RegressionToolProposal | GadToolProposal


_PYTEST_ARGS = MappingProxyType(
    {
        ("pytest_regression", "sequential"): ("-m", "pytest", "-q", "-n", "0"),
        ("pytest_regression", "parallel_2"): ("-m", "pytest", "-q", "-n", "2", "--dist", "load"),
        ("gad_integration", "sequential_cross_browser"): (
            "-m", "pytest", "integration_tests/gad", "-q", "-n", "0",
            "--browser", "chromium", "--browser", "firefox", "--browser", "webkit",
            "--tracing", "off", "--video", "off", "--screenshot", "off", "--color=no",
        ),
    }
)


def pytest_regression_args(proposal: RegressionToolProposal) -> tuple[str, ...]:
    """Return fixed arguments for the application-selected Python interpreter."""
    return pytest_tool_args(proposal)


def pytest_tool_args(proposal: PytestToolProposal) -> tuple[str, ...]:
    """Return fixed arguments for the proposed pytest operation and profile."""
    return _PYTEST_ARGS[(proposal.operation, proposal.profile)]
