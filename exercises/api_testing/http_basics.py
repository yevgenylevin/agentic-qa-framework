import requests


BASE_URL = "http://127.0.0.1:5000"


def inspect_response(endpoint: str) -> None:
    response = requests.get(
        f"{BASE_URL}{endpoint}",
        timeout=5
    )

    print(f"\n--- GET {endpoint} ---")

    print(f"Request method: {response.request.method}")
    print(f"Request URL: {response.request.url}")

    print(f"Status code: {response.status_code}")
    print(f"Reason: {response.reason}")
    print(f"Successful: {response.ok}")

    print(f"Content type: {response.headers.get('Content-Type')}")
    print(f"Content length: {len(response.content)} bytes")

    print(
        f"Elapsed time: "
        f"{response.elapsed.total_seconds() * 1000:.2f} ms"
    )

    print(f"Response body:\n{response.text}")


def main() -> None:
    inspect_response("/health")
    inspect_response("/nonexistent")


if __name__ == "__main__":
    main()