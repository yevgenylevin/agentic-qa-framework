import requests


BASE_URL = "http://127.0.0.1:5000"


def inspect_status(endpoint: str) -> None:
    response = requests.get(
        f"{BASE_URL}{endpoint}",
        timeout=5
    )

    print(f"\n--- GET {endpoint} ---")
    print(f"HTTP status: {response.status_code}")
    print(f"Response OK: {response.ok}")

    try:
        response.raise_for_status()

    except requests.exceptions.HTTPError as exc:
        print("HTTPError raised")
        print(f"Exception: {exc}")
        print(f"Exception status: {exc.response.status_code}")

    else:
        print("No HTTPError raised")


def main() -> None:
    for endpoint in [
        "/health",
        "/empty",
        "/invalid-json",
        "/problem",
        "/nonexistent",
    ]:
        inspect_status(endpoint)


if __name__ == "__main__":
    main()