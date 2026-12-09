import requests


BASE_URL = "http://127.0.0.1:5000"

ENDPOINTS = [
    "/health",
    "/users/1",
    "/invalid-json",
    "/plain-text",
    "/empty",
    "/nonexistent"
]


def inspect_json_response(endpoint: str) -> None:
    response = requests.get(
        f"{BASE_URL}{endpoint}",
        timeout=5
    )

    print(f"\n--- GET {endpoint} ---")
    print(f"Status code: {response.status_code}")
    print(f"Content type: {response.headers.get('Content-Type')}")
    print(f"Body size: {len(response.content)} bytes")

    try:
        payload = response.json()

    except requests.exceptions.JSONDecodeError as exc:
        print(f"JSON parsing failed: {exc}")

    else:
        print("JSON parsing successful")
        print(f"Payload type: {type(payload).__name__}")
        print(f"Payload: {payload}")


def main() -> None:
    for endpoint in ENDPOINTS:
        inspect_json_response(endpoint)


if __name__ == "__main__":
    main()