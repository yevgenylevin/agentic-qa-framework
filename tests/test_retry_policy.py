from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from exercises.api_testing.retry_policy import RetryPolicy


def test_retry_policy_is_immutable_and_disabled_by_default():
    policy = RetryPolicy()

    assert (policy.max_retries, policy.base_delay, policy.max_delay, policy.jitter) == (0, 0.5, 5, False)
    with pytest.raises(FrozenInstanceError):
        policy.max_retries = 1


@pytest.mark.parametrize(
    ("options", "error", "message"),
    [
        ({"max_retries": True}, TypeError, "max_retries"),
        ({"max_retries": 1.0}, TypeError, "max_retries"),
        ({"max_retries": -1}, ValueError, "max_retries"),
        ({"max_retries": 6}, ValueError, "max_retries"),
        ({"base_delay": False}, TypeError, "base_delay"),
        ({"max_delay": True}, TypeError, "max_delay"),
        ({"base_delay": -0.1}, ValueError, "base_delay"),
        ({"max_delay": -1}, ValueError, "max_delay"),
        ({"base_delay": float("nan")}, ValueError, "base_delay"),
        ({"max_delay": float("inf")}, ValueError, "max_delay"),
        ({"base_delay": 6}, ValueError, "must not exceed"),
        ({"jitter": 1}, TypeError, "jitter"),
        ({"sleep": None}, TypeError, "sleep must be callable"),
    ],
)
def test_invalid_policy_settings(options, error, message):
    with pytest.raises(error, match=message):
        RetryPolicy(**options)


def test_exponential_backoff_caps_at_max_delay():
    policy = RetryPolicy(max_retries=5, base_delay=0.5, max_delay=3)

    assert [policy.delay_for(retry) for retry in range(5)] == [0.5, 1, 2, 3, 3]


def test_full_jitter_uses_capped_delay_and_preserves_server_minimum():
    random = Mock(side_effect=[0, 0.5, 1])
    policy = RetryPolicy(base_delay=2, max_delay=3, jitter=True, random=random)

    assert policy.delay_for(0) == 0
    assert policy.delay_for(1, "2") == 2
    assert policy.delay_for(2) == 3
    assert random.call_count == 3


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        pytest.param(None, 0.5, id="absent"),
        pytest.param("0", 0.5, id="zero"),
        pytest.param(" 03\t", 3, id="delta-seconds"),
        pytest.param("-1", 0.5, id="negative"),
        pytest.param("1.5", 0.5, id="fractional"),
        pytest.param("\u0663", 0.5, id="non-ascii"),
        pytest.param("after lunch", 0.5, id="malformed"),
        pytest.param(
            "Foo, 21 Oct 2015 07:28:06 GMT",
            0.5,
            id="invalid-short-weekday",
        ),
        pytest.param(
            "Funday, 21-Oct-15 07:28:03 GMT",
            0.5,
            id="invalid-long-weekday",
        ),
        pytest.param(
            "Foo Oct 21 07:28:03 2015",
            0.5,
            id="invalid-asctime-weekday",
        ),
        pytest.param("Wed, 21 Oct 2015 07:28:03 GMT", 3, id="http-date"),
        pytest.param("Wednesday, 21-Oct-15 07:28:03 GMT", 3, id="obsolete-http-date"),
        pytest.param("Wed Oct 21 07:28:03 2015", 3, id="asctime-http-date"),
        pytest.param("Wed, 21 Oct 2015 07:27:59 GMT", 0.5, id="past-date"),
        pytest.param("Wed, 21 Oct 2015 07:28:03 GMT extra", 0.5, id="date-with-garbage"),
        pytest.param("Wed, 99 Oct 2015 07:28:03 GMT", 0.5, id="invalid-date"),
        pytest.param("Wed, 21 Oct 2015 07:28:06 GMT", None, id="date-beyond-cap"),
        pytest.param("6", None, id="delta-beyond-cap"),
        pytest.param("9" * 5000, None, id="excessive-integer"),
        pytest.param("0" * 5000 + "3", 3, id="long-leading-zero-prefix"),
    ],
)
def test_retry_after_is_a_minimum_and_excessive_waits_are_declined(header, expected):
    policy = RetryPolicy(clock=lambda: datetime(2015, 10, 21, 7, 28, tzinfo=UTC))

    assert policy.delay_for(0, header) == expected
