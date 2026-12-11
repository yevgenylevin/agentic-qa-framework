from unittest.mock import Mock

import requests

from exercises.api_testing.http_client import HttpClient


def main() -> None:

    print("--- Default Session Construction ---")

    with HttpClient("https://example.com") as client:
        assert isinstance(client, HttpClient)

    print("Default session created and closed without a request.")

    print("\n--- Injected Mock Session ---")

    mock_session = Mock()
    mock_session.headers = {}
    session_factory = Mock(return_value=mock_session)

    client = HttpClient(
        "https://example.com/api",
        session_factory=session_factory,
    )

    with client:
        client.get("/health")

    client.close()
    session_factory.assert_called_once_with()
    mock_session.request.assert_called_once_with(
        "GET",
        "https://example.com/api/health",
        timeout=5.0,
    )
    mock_session.close.assert_called_once_with()
    print("Injected request forwarding and idempotent close verified.")

    print("\n--- Independent Real Sessions ---")

    sessions = []

    def create_session() -> requests.Session:
        session = requests.Session()
        sessions.append(session)
        return session

    with (
        HttpClient(
            "https://example.com",
            default_headers={"X-Client": "first"},
            session_factory=create_session,
        ) as first_client,
        HttpClient(
            "https://example.com",
            default_headers={"X-Client": "second"},
            session_factory=create_session,
        ) as second_client,
    ):
        first_session, second_session = sessions
        assert first_session is not second_session

        first_session.cookies.set("client", "first")
        second_session.cookies.set("client", "second")

        first_request = first_session.prepare_request(
            requests.Request("GET", "https://example.com/")
        )
        second_request = second_session.prepare_request(
            requests.Request("GET", "https://example.com/")
        )

        assert first_request.headers["X-Client"] == "first"
        assert second_request.headers["X-Client"] == "second"
        assert first_request.headers["Cookie"] == "client=first"
        assert second_request.headers["Cookie"] == "client=second"

        print(f"First session ID: {id(first_session)}")
        print(f"Second session ID: {id(second_session)}")
        print(f"First prepared headers: {dict(first_request.headers)}")
        print(f"Second prepared headers: {dict(second_request.headers)}")

    print("Independent headers, cookies and context cleanup verified.")


if __name__ == "__main__":
    main()
