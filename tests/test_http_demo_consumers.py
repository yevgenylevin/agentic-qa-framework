from unittest.mock import Mock

import pytest
import requests

from exercises.api_testing.configuration_driven_client_demo import (
    _run_check,
)
from exercises.api_testing.header_management_demo import (
    _run_invalid_header_check,
    _run_response_check,
)
from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import HttpReadTimeoutError


@pytest.mark.parametrize(
    "exception_type, exception_message, expected_message",
    [
        pytest.param(
            requests.exceptions.ReadTimeout,
            "simulated read timeout",
            "HTTP read timed out",
            id="translated-transport-error",
        ),
        pytest.param(
            requests.exceptions.InvalidURL,
            "simulated invalid URL",
            "simulated invalid URL",
            id="native-request-exception",
        ),
    ],
)
def test_configuration_demo_reports_request_failures(
    capsys,
    exception_type,
    exception_message,
    expected_message,
):

    session = Mock()
    session.headers = {}
    session.request.side_effect = exception_type(exception_message)
    client = HttpClient(
        "https://example.test",
        session_factory=lambda: session,
    )

    with client:
        passed = _run_check(
            client,
            "Health check",
            "/health",
            200,
        )

    assert passed is False
    assert expected_message in capsys.readouterr().out
    session.close.assert_called_once_with()


@pytest.mark.parametrize(
    "exception_type, exception_message, expected_message",
    [
        pytest.param(
            requests.exceptions.ReadTimeout,
            "simulated read timeout",
            "HTTP read timed out",
            id="translated-transport-error",
        ),
        pytest.param(
            requests.exceptions.InvalidURL,
            "simulated invalid URL",
            "simulated invalid URL",
            id="native-request-exception",
        ),
    ],
)
def test_header_demo_reports_request_failures(
    capsys,
    exception_type,
    exception_message,
    expected_message,
):

    session = Mock()
    session.headers = {}
    session.request.side_effect = exception_type(exception_message)
    client = HttpClient(
        "https://example.test",
        session_factory=lambda: session,
    )

    with client:
        passed = _run_response_check(
            "Header check",
            client,
            expected_headers={"X-Expected": "value"},
        )

    assert passed is False
    assert expected_message in capsys.readouterr().out
    session.close.assert_called_once_with()


@pytest.mark.parametrize(
    "exception_type, exception_message",
    [
        pytest.param(
            HttpReadTimeoutError,
            "HTTP read timed out",
            id="translated-transport-error",
        ),
        pytest.param(
            requests.exceptions.InvalidURL,
            "simulated invalid URL",
            id="native-request-exception",
        ),
    ],
)
def test_header_demo_invalid_header_check_reports_unexpected_request_failure(
    capsys,
    exception_type,
    exception_message,
):

    client = Mock(spec=HttpClient)
    client.get.side_effect = exception_type(exception_message)

    passed = _run_invalid_header_check(client)

    assert passed is False
    assert exception_message in capsys.readouterr().out
