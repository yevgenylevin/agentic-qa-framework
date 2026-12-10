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

BASE_URL = "http://127.0.0.1:5000"
SESSION_DEFAULTS = {
    "Accept": "application/json",
    "User-Agent": "QA-Header-Demo/1.0",
    "X-Environment": "lesson-3.2.5",
}


def _run_response_check(
    name: str,
    client: HttpClient,
    *,
    request_headers: dict[str, str] | None = None,
    expected_headers: dict[str, str],
    absent_headers: tuple[str, ...] = (),
    different_headers: dict[str, str] | None = None,
) -> bool:

    expected_result: dict[str, str] = dict(expected_headers)

    for header in absent_headers:
        expected_result[header] = "<absent>"

    if different_headers is not None:
        for header, value in different_headers.items():
            expected_result[header] = f"not {value!r}"

    print(f"\n--- {name} ---")
    print("Expected headers:")
    print(expected_result)

    try:
        if request_headers is None:
            response = client.get("/headers")
        else:
            response = client.get(
                "/headers",
                headers=request_headers,
            )

        assert_status_code(response, 200)
        assert_content_type(response, "application/json")
        actual_headers = parse_json_response(response)

        if not isinstance(actual_headers, dict):
            raise AssertionError(
                "Expected the response JSON to be an object"
            )

    except (
        HttpTransportError,
        requests.exceptions.RequestException,
    ) as error:
        print(f"Actual headers: <request failed: {error}>")
        print("FAILED")
        return False

    except (
        AssertionError,
        ResponseProcessingError,
        TypeError,
        ValueError,
    ) as error:
        print(f"Actual result: <response check failed: {error}>")
        print("FAILED")
        return False

    print("Actual headers:")
    print(actual_headers)

    failures = []

    for header, expected_value in expected_headers.items():
        if actual_headers.get(header) != expected_value:
            failures.append(
                f"{header}: expected {expected_value!r}, "
                f"got {actual_headers.get(header)!r}"
            )

    for header in absent_headers:
        if header in actual_headers:
            failures.append(
                f"{header}: expected to be absent, "
                f"got {actual_headers[header]!r}"
            )

    if different_headers is not None:
        for header, unexpected_value in different_headers.items():
            if actual_headers.get(header) == unexpected_value:
                failures.append(
                    f"{header}: unexpectedly retained "
                    f"{unexpected_value!r}"
                )

    if failures:
        print(f"FAILED: {'; '.join(failures)}")
        return False

    print("PASSED")
    return True


def _run_invalid_header_check(client: HttpClient) -> bool:

    print("\n--- Invalid header rejected locally ---")
    print("Expected result: ValueError before an HTTP request")

    try:
        client.get(
            "/headers",
            headers={"X Test": "synthetic-invalid"},
        )

    except ValueError as error:
        actual_result = f"{type(error).__name__}: {error}"
        print(f"Actual result: {actual_result}")

        if type(error) is not ValueError:
            print("FAILED: expected an exact ValueError")
            return False

        print("PASSED")
        return True

    except (
        HttpTransportError,
        TypeError,
        requests.exceptions.RequestException,
    ) as error:
        print(f"Actual result: {type(error).__name__}: {error}")
        print("FAILED: unexpected exception type")
        return False

    print("Actual result: no exception")
    print("FAILED")
    return False


def main() -> int:

    passed = 0
    failed = 0

    with HttpClient(
        BASE_URL,
        default_headers=SESSION_DEFAULTS,
    ) as client:

        checks = (
            (
                "Session-level defaults received by Flask",
                None,
                SESSION_DEFAULTS,
                (),
                None,
            ),
            (
                "Case-insensitive per-request Accept override",
                {"accept": "application/xml"},
                {
                    **SESSION_DEFAULTS,
                    "Accept": "application/xml",
                },
                (),
                None,
            ),
            (
                "Request-specific ID received by Flask",
                {"X-Request-ID": "synthetic-request-003"},
                {
                    **SESSION_DEFAULTS,
                    "X-Request-ID": "synthetic-request-003",
                },
                (),
                None,
            ),
            (
                "Subsequent request restores Session defaults",
                None,
                SESSION_DEFAULTS,
                ("X-Request-ID",),
                None,
            ),
        )

        for (
            name,
            request_headers,
            expected_headers,
            absent_headers,
            different_headers,
        ) in checks:

            if _run_response_check(
                name,
                client,
                request_headers=request_headers,
                expected_headers=expected_headers,
                absent_headers=absent_headers,
                different_headers=different_headers,
            ):
                passed += 1
            else:
                failed += 1

        with HttpClient(BASE_URL) as independent_client:
            if _run_response_check(
                "Independent client has isolated headers",
                independent_client,
                expected_headers={"Accept": "*/*"},
                absent_headers=(
                    "X-Environment",
                    "X-Request-ID",
                ),
                different_headers={
                    "User-Agent": SESSION_DEFAULTS["User-Agent"],
                },
            ):
                passed += 1
            else:
                failed += 1

        if _run_invalid_header_check(client):
            passed += 1
        else:
            failed += 1

    print("\n--- Execution summary ---")
    print("Total checks: 6")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
