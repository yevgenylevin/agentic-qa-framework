import time
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)
from threading import Thread

import requests


class DelayedResponseHandler(BaseHTTPRequestHandler):

    def do_GET(self) -> None:

        if self.path == "/slow":
            time.sleep(2)

        try:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")
        except OSError:
            pass

    def log_message(self, format, *args) -> None:
        pass


def main() -> None:

    with ThreadingHTTPServer(
        ("127.0.0.1", 0),
        DelayedResponseHandler,
    ) as server:

        thread = Thread(
            target=server.serve_forever,
            daemon=True,
        )

        thread.start()

        base_url = (
            f"http://127.0.0.1:{server.server_port}"
        )

        try:
            print(f"Server: {base_url}")

            scenarios = (
                (1, 5, 200),
                (2, 1, "ReadTimeout"),
                (3, (1, 3), 200),
                (4, (3, 0.5), "ReadTimeout"),
            )
            failures = []

            for scenario_number, timeout, expected in scenarios:
                start_time = time.perf_counter()

                try:
                    response = requests.get(
                        f"{base_url}/slow",
                        timeout=timeout,
                    )
                except requests.exceptions.ReadTimeout as error:
                    outcome = type(error).__name__
                    displayed_outcome = outcome
                else:
                    outcome = response.status_code
                    displayed_outcome = f"HTTP {outcome}"
                    response.close()

                elapsed = time.perf_counter() - start_time

                print(
                    f"\nScenario {scenario_number}: "
                    f"{displayed_outcome}"
                )
                print(f"Elapsed: {elapsed:.2f} seconds")

                if outcome != expected:
                    failures.append(
                        f"Scenario {scenario_number}: expected "
                        f"{expected!r}, got {outcome!r}"
                    )

            if failures:
                raise AssertionError("; ".join(failures))

        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()