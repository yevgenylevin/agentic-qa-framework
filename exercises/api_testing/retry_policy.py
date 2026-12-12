"""Bounded retry timing for transient HTTP failures."""

import math
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from random import random
from time import sleep


_TIME = r"[0-9]{2}:[0-9]{2}:[0-9]{2}"
_SHORT_WEEKDAY = r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)"
_LONG_WEEKDAY = r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)"
_HTTP_DATE = re.compile(
    rf"(?:{_SHORT_WEEKDAY}, [0-9]{{2}} [A-Z][a-z]{{2}} [0-9]{{4}} {_TIME} GMT"
    rf"|(?P<rfc850>{_LONG_WEEKDAY}, [0-9]{{2}}-[A-Z][a-z]{{2}}-[0-9]{{2}} {_TIME} GMT)"
    rf"|{_SHORT_WEEKDAY} [A-Z][a-z]{{2}} (?: [0-9]|[0-9]{{2}}) {_TIME} [0-9]{{4}})"
)


def _utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    """Configure GET retries and provide injectable timing dependencies."""

    max_retries: int = 0
    base_delay: int | float = 0.5
    max_delay: int | float = 5
    jitter: bool = False
    sleep: Callable[[float], None] = field(default=sleep, kw_only=True, repr=False, compare=False)
    random: Callable[[], float] = field(default=random, kw_only=True, repr=False, compare=False)
    clock: Callable[[], datetime] = field(default=_utc_now, kw_only=True, repr=False, compare=False)

    def __post_init__(self) -> None:
        if type(self.max_retries) is not int:
            raise TypeError("max_retries must be an integer")
        if not 0 <= self.max_retries <= 5:
            raise ValueError("max_retries must be between 0 and 5")

        for name, delay in (("base_delay", self.base_delay), ("max_delay", self.max_delay)):
            if type(delay) not in (int, float):
                raise TypeError(f"{name} must be an integer or float")
            try:
                finite = math.isfinite(delay)
            except OverflowError:
                finite = False
            if not finite or delay < 0:
                raise ValueError(f"{name} must be finite and nonnegative")

        if self.base_delay > self.max_delay:
            raise ValueError("base_delay must not exceed max_delay")
        if type(self.jitter) is not bool:
            raise TypeError("jitter must be a Boolean")
        for name in ("sleep", "random", "clock"):
            if not callable(getattr(self, name)):
                raise TypeError(f"{name} must be callable")

    def delay_for(self, retry_index: int, retry_after: str | None = None) -> int | float | None:
        """Return the delay for a zero-based retry index, or decline an excessive wait."""
        server_delay = self._server_delay(retry_after)
        if server_delay > self.max_delay:
            return None

        backoff = min(self.max_delay, self.base_delay * 2 ** retry_index)
        if self.jitter and backoff:
            sample = self.random()
            if not 0 <= sample <= 1:
                raise ValueError("retry randomness must return a value between 0 and 1")
            backoff *= sample
        return max(backoff, server_delay)

    def _server_delay(self, retry_after: str | None) -> int | float:
        if not isinstance(retry_after, str):
            return 0
        value = retry_after.strip(" \t")
        if value.isascii() and value.isdecimal():
            digits = value.lstrip("0") or "0"
            # Avoid converting an arbitrarily long server-supplied number.
            if len(digits) > len(str(int(self.max_delay))):
                return math.inf
            return int(digits)

        match = _HTTP_DATE.fullmatch(value)
        if match is None:
            return 0
        try:
            retry_time = parsedate_to_datetime(value)
        except ValueError:
            return 0

        now = self.clock()
        if now.utcoffset() is None:
            raise ValueError("retry clock must return a timezone-aware datetime")
        now = now.astimezone(UTC)
        if match["rfc850"]:
            # Resolve the obsolete two-digit year relative to the current UTC year.
            year = now.year + (retry_time.year - now.year + 49) % 100 - 49
            try:
                retry_time = retry_time.replace(year=year)
            except ValueError:
                return 0
        if retry_time.tzinfo is None:
            retry_time = retry_time.replace(tzinfo=UTC)
        return max(0, (retry_time - now).total_seconds())
