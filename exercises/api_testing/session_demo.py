import requests


def main() -> None:

    with requests.Session() as session:

        print("--- Session Initialization ---")
        print(f"Session ID: {id(session)}")

        print("\n--- Default Headers ---")

        for name, value in session.headers.items():
            print(f"{name}: {value}")

        session.headers.update({
            "X-Client": "QA-Framework",
            "Accept": "application/json",
        })

        session.cookies.set(
            "training_session",
            "demo-session-001",
        )

        endpoints = [
            "/health",
            "/users/1",
        ]

        for endpoint in endpoints:

            request = requests.Request(
                "GET",
                f"http://127.0.0.1:5000{endpoint}",
            )

            prepared = session.prepare_request(request)

            print(f"\n--- Prepared Request: {endpoint} ---")
            print(f"URL: {prepared.url}")
            print(f"Headers: {dict(prepared.headers)}")

            assert prepared.headers["X-Client"] == "QA-Framework"

            assert prepared.headers["Accept"] == "application/json"

            assert (
                prepared.headers["Cookie"]
                == "training_session=demo-session-001"
            )

        print("\nAll session state checks passed.")

    print("Session context exited.")


if __name__ == "__main__":
    main()