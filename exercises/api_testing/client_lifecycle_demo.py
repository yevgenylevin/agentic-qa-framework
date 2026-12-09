from exercises.api_testing.http_client import HttpClient


def main() -> None:

    print("--- Client Initialization ---")

    with HttpClient(
        "http://127.0.0.1:5000"
    ) as client:

        print("Client context entered.")

    print("Client context exited.")

    print("\n--- Repeated Cleanup ---")

    client.close()
    client.close()

    print("Repeated close operations completed.")

    print("\n--- Request After Closure ---")

    try:
        client.get("/health")

    except RuntimeError as exc:
        print(f"Expected exception: {exc}")

    else:
        raise AssertionError(
            "Closed client accepted a request"
        )

    print("\n--- Re-entering Closed Client ---")

    try:
        with client:
            pass

    except RuntimeError as exc:
        print(f"Expected exception: {exc}")

    else:
        raise AssertionError(
            "Closed client context was reopened"
        )

    print("\nAll lifecycle checks passed.")


if __name__ == "__main__":
    main()