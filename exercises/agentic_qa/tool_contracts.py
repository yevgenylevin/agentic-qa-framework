"""Typed proposals and application-owned arguments for QA tools."""

from types import MappingProxyType
from typing import Literal

from .contracts import _Contract


class RegressionToolProposal(_Contract):
    """A proposed regression profile for separate authorization."""

    operation: Literal["pytest_regression"]
    profile: Literal["sequential", "parallel_2"]


_PYTEST_REGRESSION_ARGS = MappingProxyType(
    {
        ("pytest_regression", "sequential"): ("-m", "pytest", "-q", "-n", "0"),
        ("pytest_regression", "parallel_2"): ("-m", "pytest", "-q", "-n", "2", "--dist", "load"),
    }
)


def pytest_regression_args(proposal: RegressionToolProposal) -> tuple[str, ...]:
    """Return fixed arguments for the application-selected Python interpreter."""
    return _PYTEST_REGRESSION_ARGS[(proposal.operation, proposal.profile)]
