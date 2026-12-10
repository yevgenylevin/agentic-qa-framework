import socket
import socketserver
import time
from collections.abc import Callable
from http.server import ThreadingHTTPServer
from threading import Event, Thread

import requests

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import (
    HttpConnectionError,
    HttpReadTimeoutError,
    HttpSSLError,
)
from exercises.api_testing.timeout_experiment import (
    DelayedResponseHandler,
)


class PrematureCloseHandler(socketserver.BaseRequestHandler):

    def handle(self) -> None:

        self.request.settimeout(2.0)
        request_data = bytearray()

        try:
            while b"\r\n\r\n" not in request_data:
                chunk = self.request.recv(4096)
                if not chunk:
                    return
                request_data.extend(chunk)
        except socket.timeout as error:
            self.server.handler_error = error
            return

        self.server.request_received.set()


class PrematureCloseServer(socketserver.ThreadingTCPServer):

    daemon_threads = False
    block_on_close = True

    def __init__(self, address: tuple[str, int]) -> None:
        self.request_received = Event()
        self.handler_error: socket.timeout | None = None
        super().__init__(address, PrematureCloseHandler)


class TransportDemoHandler(DelayedResponseHandler):

    def do_GET(self) -> None:

        if self.path == "/not-found":
            self.send_error(404)
            return

        if self.path == "/server-error":
            self.send_error(500)
            return

        super().do_GET()


def _run_scenario(
    scenario_id: str,
    description: str,
    expected: str,
    action: Callable[[], requests.Response],
    *,
    expected_status: int | None = None,
    expected_exception: type[Exception] | None = None,
    expected_message: str | None = None,
    expected_cause: type[BaseException] | None = None,
) -> bool:

    started_at = time.perf_counter()
    response = None
    cause = None

    try:
        response = action()
        actual = f"HTTP {response.status_code}"
        passed = (
            expected_status is not None
            and response.status_code == expected_status
        )
    except Exception as error:
        actual = type(error).__name__
        cause = error.__cause__
        passed = (
            expected_exception is not None
            and type(error) is expected_exception
            and (
                expected_message is None
                or str(error) == expected_message
            )
            and (
                expected_cause is None
                or (
                    cause is not None
                    and isinstance(cause, expected_cause)
                )
            )
        )
    finally:
        if response is not None:
            response.close()

    elapsed = time.perf_counter() - started_at
    print(f"\n{scenario_id}: {description}")
    print(f"Expected: {expected}")
    print(f"Actual: {actual}")
    if cause is not None:
        print(f"Cause: {type(cause).__name__}")
    print(f"Elapsed: {elapsed:.2f} seconds")
    print(f"Verdict: {'PASSED' if passed else 'FAILED'}")

    return passed


def _request_to_premature_close(
    client: HttpClient,
    server: PrematureCloseServer,
) -> requests.Response:

    try:
        return client.get("/health")
    except HttpConnectionError:
        if not server.request_received.wait(timeout=2.0):
            if server.handler_error is not None:
                raise RuntimeError(
                    "TCP server timed out while receiving the request"
                )
            raise RuntimeError(
                "TCP server did not receive the complete request"
            )
        raise


def main() -> int:

    results = []

    with ThreadingHTTPServer(
        ("127.0.0.1", 0),
        TransportDemoHandler,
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
            print(f"Local server: {base_url}")

            with HttpClient(
                base_url,
                timeout=(1, 3),
            ) as client:
                results.append(
                    _run_scenario(
                        "TE-01",
                        "Successful local HTTP request",
                        "HTTP 200",
                        lambda: client.get("/health"),
                        expected_status=200,
                    )
                )

                results.append(
                    _run_scenario(
                        "TE-02",
                        "Delayed response exceeds read timeout",
                        "HttpReadTimeoutError; message: "
                        "HTTP read timed out; cause: ReadTimeout",
                        lambda: client.get(
                            "/slow",
                            timeout=(1, 0.5),
                        ),
                        expected_exception=HttpReadTimeoutError,
                        expected_message="HTTP read timed out",
                        expected_cause=requests.exceptions.ReadTimeout,
                    )
                )

                results.append(
                    _run_scenario(
                        "TE-03",
                        "Successful request after timeout on same client",
                        "HTTP 200",
                        lambda: client.get("/health"),
                        expected_status=200,
                    )
                )

                with PrematureCloseServer(
                    ("127.0.0.1", 0)
                ) as close_server:
                    close_server_thread = Thread(
                        target=close_server.serve_forever,
                        daemon=True,
                    )
                    close_server_thread.start()

                    try:
                        with HttpClient(
                            f"http://127.0.0.1:{close_server.server_address[1]}",
                            timeout=(1, 2),
                        ) as close_client:
                            results.append(
                                _run_scenario(
                                    "TE-04",
                                    "Peer closes the connection before responding",
                                    "HttpConnectionError; message: "
                                    "HTTP connection failed; "
                                    "cause: ConnectionError",
                                    lambda: _request_to_premature_close(
                                        close_client,
                                        close_server,
                                    ),
                                    expected_exception=HttpConnectionError,
                                    expected_message=(
                                        "HTTP connection failed"
                                    ),
                                    expected_cause=(
                                        requests.exceptions.ConnectionError
                                    ),
                                )
                            )
                    finally:
                        close_server.shutdown()
                        close_server_thread.join()

                with HttpClient(
                    f"https://127.0.0.1:{server.server_port}",
                    timeout=(1, 1),
                ) as tls_client:
                    results.append(
                        _run_scenario(
                            "TE-05",
                            "HTTPS request to plain local HTTP server",
                            "HttpSSLError; message: HTTP SSL/TLS failure; "
                            "cause: SSLError",
                            lambda: tls_client.get("/health"),
                            expected_exception=HttpSSLError,
                            expected_message="HTTP SSL/TLS failure",
                            expected_cause=requests.exceptions.SSLError,
                        )
                    )

                results.append(
                    _run_scenario(
                        "TE-06",
                        "HTTP 404 response is returned without translation",
                        "HTTP 404",
                        lambda: client.get("/not-found"),
                        expected_status=404,
                    )
                )

                results.append(
                    _run_scenario(
                        "TE-07",
                        "HTTP 500 response is returned without translation",
                        "HTTP 500",
                        lambda: client.get("/server-error"),
                        expected_status=500,
                    )
                )

                results.append(
                    _run_scenario(
                        "TE-08",
                        "Invalid timeout is rejected before request",
                        "ValueError",
                        lambda: client.get(
                            "/health",
                            timeout=(0, 1),
                        ),
                        expected_exception=ValueError,
                    )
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
        "Note: TE-04 verifies premature peer closure, not "
        "connection-timeout expiration."
    )
    print(
        "Translated messages are checked; the complete chained "
        "traceback is not claimed to be sanitized."
    )

    return 0 if len(results) == 8 and failed_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())