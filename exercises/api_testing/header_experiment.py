import requests


def main() -> None:

    with requests.Session() as session:

        print("=== Original Session Headers ===")
        print(dict(session.headers))

        print("\n--- HDR-01: Session header type ---")
        print(type(session.headers))

        session.headers.update({
            "Accept": "application/json",
            "User-Agent": "QA-Framework/1.0",
            "X-Environment": "staging",
        })

        print("\n=== Updated Session Headers ===")
        print(dict(session.headers))

        print("\n--- HDR-02: Session Accept header ---")
        session_accept = session.headers["accept"]
        assert session_accept == "application/json"
        print(session_accept)

        session_defaults = dict(session.headers)

        request = requests.Request(
            method="GET",
            url="https://example.com/users",
            headers={
                "accept": "application/xml",
                "X-Request-ID": "test-001",
            },
        )

        prepared = session.prepare_request(request)

        print("\n--- HDR-03/HDR-04: First prepared request ---")
        assert prepared.headers["ACCEPT"] == "application/xml"
        print(dict(prepared.headers))

        print("\n--- HDR-05: Prepare request without custom headers ---")
        second_request = requests.Request(
            method="GET",
            url="https://example.com/users",
        )
        second_prepared = session.prepare_request(second_request)
        print(dict(second_prepared.headers))

        print("\n--- HDR-06: Inherited Session defaults ---")
        for header, value in session_defaults.items():
            assert second_prepared.headers[header] == value
        assert second_prepared.headers["accept"] == session_accept
        print("Second request contains the Session defaults.")

        print("\n--- HDR-07: Request ID is not inherited ---")
        assert "X-Request-ID" not in second_prepared.headers
        print("X-Request-ID is absent from the second request.")

        print("\n=== Session Headers After Preparation ===")
        print(dict(session.headers))


if __name__ == "__main__":
    main()