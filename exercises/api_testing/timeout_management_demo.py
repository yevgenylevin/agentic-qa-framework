import time
from http.server import ThreadingHTTPServer
from threading import Thread

import requests

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import HttpTransportError
from exercises.api_testing.timeout_experiment import (
    DelayedResponseHandler,
)


def main() -> int:

    scenarios = (
        (
            "TM-01",
            "Constructor default timeout",
            {},
            "HTTP 200",
        ),
        (
            "TM-02",
            "Scalar override 0.5",
            {"timeout": 0.5},
            "HttpReadTimeoutError",
        ),
        (
            "TM-03",
            "Tuple override (3, 0.5)",
            {"timeout": (3, 0.5)},
            "HttpReadTimeoutError",
        ),
        (
            "TM-04",
            "Scalar override 5",
            {"timeout": 5},
            "HTTP 200",
        ),
        (
            "TM-05",
            "Omitted timeout after successful and failed overrides",
            {},
            "HTTP 200",
        ),
        (
            "TM-06",
            "Explicit timeout=None",
            {"timeout": None},
            "HTTP 200",
        ),
        (
            "TM-07",
            "Invalid tuple override (0, 5)",
            {"timeout": (0, 5)},
            "ValueError",
        ),
        (
            "TM-08",
            "Omitted timeout following rejected override",
            {},
            "HTTP 200",
        ),
    )
    results = []

    with ThreadingHTTPServer(
        ("127.0.0.1", 0),
        DelayedResponseHandler,
    ) as server:

        server.daemon_threads = False
        server.block_on_close = True

        server_thread = Thread(
            target=server.serve_forever,
            daemon=True,
        )
        server_thread.start()

        try:
            base_url = f"http://127.0.0.1:{server.server_port}"
            print(f"Server: {base_url}")

            with HttpClient(
                base_url,
                timeout=(1, 3),
            ) as client:

                for (
                    scenario_id,
                    description,
                    request_kwargs,
                    expected_outcome,
                ) in scenarios:

                    start_time = time.perf_counter()
                    response = None

                    try:
                        response = client.get(
                            "/slow",
                            **request_kwargs,
                        )
                    except HttpTransportError as error:
                        actual_outcome = type(error).__name__
                    except (
                        requests.exceptions.RequestException,
                        TypeError,
                        ValueError,
                    ) as error:
                        actual_outcome = type(error).__name__
                    else:
                        actual_outcome = (
                            f"HTTP {response.status_code}"
                        )
                    finally:
                        if response is not None:
                            response.close()

                    elapsed = time.perf_counter() - start_time
                    passed = actual_outcome == expected_outcome
                    results.append(passed)

                    print(f"\n{scenario_id}: {description}")
                    print(f"Expected: {expected_outcome}")
                    print(f"Actual: {actual_outcome}")
                    print(f"Elapsed: {elapsed:.2f} seconds")
                    print(
                        f"Verdict: {'PASSED' if passed else 'FAILED'}"
                    )

        finally:
            try:
                server.shutdown()
            finally:
                server_thread.join()

    passed_count = sum(results)
    failed_count = len(results) - passed_count

    print("\n--- Execution summary ---")
    print(f"Total: {len(results)}")
    print(f"Passed: {passed_count}")
    print(f"Failed: {failed_count}")
    print(
        "Note: These scenarios verify read timeouts; "
        "connection-timeout expiration is not demonstrated."
    )

    return 0 if failed_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())