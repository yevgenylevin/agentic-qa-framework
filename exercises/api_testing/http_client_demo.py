from exercises.api_testing.http_client import HttpClient

from exercises.api_testing.response_processing import (
    parse_json_response,
)

from exercises.api_testing.response_assertions import (
    assert_status_code,
)


def main() -> None:

    with HttpClient(
        base_url="http://127.0.0.1:5000/",
        timeout=5.0,
    ) as client:

        response = client.get("/health")

        assert_status_code(response, 200)

        payload = parse_json_response(response)

        print("--- Health Check ---")
        print(f"URL: {response.url}")
        print(f"Status: {response.status_code}")
        print(f"Payload: {payload}")

        response = client.get("users/1")

        assert_status_code(response, 200)

        payload = parse_json_response(response)

        print("\n--- User Check ---")
        print(f"URL: {response.url}")
        print(f"Status: {response.status_code}")
        print(f"Payload: {payload}")

        response = client.get("/nonexistent")

        assert_status_code(response, 404)

        print("\n--- Negative Check ---")
        print(f"URL: {response.url}")
        print(f"Status: {response.status_code}")

    print("\nAll HTTP client checks passed.")


if __name__ == "__main__":
    main()