import requests

from exercises.api_testing.response_processing import (
    InvalidJsonError,
    UnexpectedContentTypeError,
    parse_json_response,
)


BASE_URL = "http://127.0.0.1:5000"

ENDPOINTS = [
    "/health",
    "/users/1",
    "/invalid-json",
    "/plain-text",
    "/empty",
    "/nonexistent",
    "/mislabelled-json",
    "/problem",
]


def inspect_response(endpoint: str) -> None:
    response = requests.get(
        f"{BASE_URL}{endpoint}",
        timeout=5
    )

    print(f"\n--- GET {endpoint} ---")
    print(f"HTTP status: {response.status_code}")
    print(f"HTTP successful: {response.ok}")
    print(f"Content type: {response.headers.get('Content-Type')}")

    if response.status_code == 204:
        print("Classification: NO_CONTENT")
        return

    try:
        payload = parse_json_response(response)

    except UnexpectedContentTypeError as exc:
        print("Classification: UNEXPECTED_CONTENT_TYPE")
        print(f"Details: {exc}")

    except InvalidJsonError as exc:
        print("Classification: INVALID_JSON")
        print(f"Details: {exc}")

    else:
        print("Classification: JSON_PARSED")
        print(f"Payload: {payload}")


def main() -> None:
    for endpoint in ENDPOINTS:
        inspect_response(endpoint)


if __name__ == "__main__":
    main()