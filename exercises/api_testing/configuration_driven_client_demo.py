from collections.abc import Callable
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import requests

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import HttpTransportError
from exercises.api_testing.response_assertions import (
    assert_content_type,
    assert_status_code,
)
from exercises.api_testing.response_processing import (
    ResponseProcessingError,
    parse_json_response,
)
from exercises.file_handling.unified_configuration_loader import (
    load_unified_configuration,
)
from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
)


def _validate_health_payload(payload: Any) -> None:

    if (
        not isinstance(payload, dict)
        or payload.get("status") != "healthy"
    ):
        raise AssertionError(
            "Expected JSON payload status to be 'healthy'"
        )


def _validate_user_payload(payload: Any) -> None:

    if not isinstance(payload, dict) or payload.get("id") != 1:
        raise AssertionError(
            "Expected JSON payload user ID to be 1"
        )


def _run_check(
    client: HttpClient,
    name: str,
    endpoint: str,
    expected_status: int,
    payload_validator: Callable[[Any], None] | None = None,
) -> bool:

    print(f"\n--- {name} ---")
    print(f"Request: GET {endpoint}")

    try:
        response = client.get(endpoint)

    except (
        HttpTransportError,
        requests.exceptions.RequestException,
    ) as error:
        print(f"FAILED: HTTP request error: {error}")
        return False

    print(f"URL: {response.url}")
    print(f"Status: {response.status_code}")

    try:
        assert_status_code(response, expected_status)

        if payload_validator is not None:
            assert_content_type(
                response,
                "application/json",
            )
            payload = parse_json_response(response)
            print(f"Payload: {payload}")
            payload_validator(payload)

    except (AssertionError, ResponseProcessingError) as error:
        print(f"FAILED: {error}")
        return False

    print("PASSED")
    return True


def main() -> int:

    checks = [
        (
            "Health check",
            "/health",
            200,
            _validate_health_payload,
        ),
        (
            "User check",
            "/users/1",
            200,
            _validate_user_payload,
        ),
        (
            "Not-found check",
            "/nonexistent",
            404,
            None,
        ),
    ]

    passed = 0
    failed = 0

    try:
        with TemporaryDirectory() as temporary_directory:
            configuration = load_unified_configuration(
                "development",
                env_path=Path(temporary_directory) / ".env",
                process_environment={},
                runtime_overrides={
                    "api": {
                        "base_url": (
                            "http://127.0.0.1:5000/"
                        ),
                        "timeout": 10,
                        "verify_ssl": True,
                    },
                },
            )

    except (
        ConfigurationError,
        OSError,
        TypeError,
        ValueError,
    ) as error:
        print(f"\nERROR: Configuration loading failed: {error}")
        failed = len(checks)

    else:
        api_configuration = configuration["api"]

        print("Effective API configuration:")
        print(f"  base_url: {api_configuration['base_url']}")
        print(f"  timeout: {api_configuration['timeout']} seconds")
        print(f"  verify_ssl: {api_configuration['verify_ssl']}")

        try:
            client = HttpClient.from_configuration(
                configuration
            )

        except (
            ConfigurationError,
            TypeError,
            ValueError,
        ) as error:
            print(f"\nERROR: HTTP client initialization failed: {error}")
            failed = len(checks)

        else:
            with client:

                for (
                    name,
                    endpoint,
                    expected_status,
                    payload_validator,
                ) in checks:

                    if _run_check(
                        client,
                        name,
                        endpoint,
                        expected_status,
                        payload_validator,
                    ):
                        passed += 1
                    else:
                        failed += 1

    print("\n--- Execution summary ---")
    print(f"Total checks: {len(checks)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())