"""Bounded diagnostic summaries without raw exception content."""

from dataclasses import dataclass
from enum import Enum


MAX_FAILURE_MEMBERS = 8
MAX_FAILURE_DEPTH = 8
MAX_FAILURE_NODES = 32


class ErrorCategory(str, Enum):
    ASSERTION = "assertion"
    TIMEOUT = "timeout"
    IO = "io"
    VALUE = "value"
    TYPE = "type"
    RUNTIME = "runtime"
    INTERRUPTED = "interrupted"
    SYSTEM_EXIT = "system_exit"
    GROUP = "group"
    OTHER = "other"


@dataclass(frozen=True, slots=True)
class FailureSummary:
    categories: tuple[ErrorCategory, ...]
    truncated: bool
    has_notes: bool

    def __post_init__(self) -> None:
        if (
            type(self.categories) is not tuple
            or not 1 <= len(self.categories) <= MAX_FAILURE_MEMBERS
            or any(
                type(category) is not ErrorCategory
                for category in self.categories
            )
        ):
            raise ValueError("Invalid failure categories")

        if (
            type(self.truncated) is not bool
            or type(self.has_notes) is not bool
        ):
            raise TypeError("Invalid failure summary flags")

    def to_dict(self) -> dict:
        self.__post_init__()

        return {
            "categories": [
                category.value for category in self.categories
            ],
            "truncated": self.truncated,
            "has_notes": self.has_notes,
        }


def _classify(error: BaseException) -> ErrorCategory:
    mapping = (
        (AssertionError, ErrorCategory.ASSERTION),
        (TimeoutError, ErrorCategory.TIMEOUT),
        (OSError, ErrorCategory.IO),
        (ValueError, ErrorCategory.VALUE),
        (TypeError, ErrorCategory.TYPE),
        (RuntimeError, ErrorCategory.RUNTIME),
        (KeyboardInterrupt, ErrorCategory.INTERRUPTED),
        (SystemExit, ErrorCategory.SYSTEM_EXIT),
    )

    for exception_type, category in mapping:
        if isinstance(error, exception_type):
            return category

    return ErrorCategory.OTHER


def summarize_failure(error: BaseException) -> FailureSummary:
    if not isinstance(error, BaseException):
        raise TypeError("Expected an exception")

    categories = []
    truncated = False
    has_notes = False
    visited = 0

    def visit(current: BaseException, depth: int) -> None:
        nonlocal truncated, has_notes, visited

        if (
            len(categories) >= MAX_FAILURE_MEMBERS
            or visited >= MAX_FAILURE_NODES
        ):
            truncated = True
            return

        visited += 1

        if getattr(current, "__notes__", None):
            has_notes = True

        if isinstance(current, BaseExceptionGroup):
            if depth >= MAX_FAILURE_DEPTH:
                categories.append(ErrorCategory.GROUP)
                truncated = True
                return

            for member in current.exceptions:
                if (
                    len(categories) >= MAX_FAILURE_MEMBERS
                    or visited >= MAX_FAILURE_NODES
                ):
                    truncated = True
                    break

                visit(member, depth + 1)
        else:
            categories.append(_classify(current))

    visit(error, 0)

    if not categories:
        categories.append(ErrorCategory.GROUP)

    return FailureSummary(
        categories=tuple(categories),
        truncated=truncated,
        has_notes=has_notes,
    )
