from typing import Protocol, runtime_checkable


@runtime_checkable
class APIClientProtocol(Protocol):
    def get(self, endpoint: str) -> dict:
        ...


@runtime_checkable
class UIClientProtocol(Protocol):
    def get_title(self, page: str) -> str:
        ...


class SimulatedAPIClient:
    def __init__(self, responses: dict):
        self._responses = responses.copy()

    def get(self, endpoint: str) -> dict:
        if endpoint not in self._responses:
            raise ConnectionError(
                f"Endpoint unavailable: {endpoint}"
            )

        return self._responses[endpoint].copy()


class SimulatedUIClient:
    def __init__(self, pages: dict):
        self._pages = pages.copy()

    def get_title(self, page: str) -> str:
        if page not in self._pages:
            raise ConnectionError(
                f"Page unavailable: {page}"
            )

        return self._pages[page]

if __name__ == "__main__":
    api_client = SimulatedAPIClient({
        "/users": {
            "status_code": 200,
            "response_time": 0.45
        },
        "/admin": {
            "status_code": 403,
            "response_time": 0.65
        }
    })

    ui_client = SimulatedUIClient({
        "/login": "Login",
        "/dashboard": "Dashboard"
    })

    print("--- API client verification ---")

    print(api_client.get("/users"))
    print(api_client.get("/admin"))

    print("\n--- UI client verification ---")

    print(ui_client.get_title("/login"))
    print(ui_client.get_title("/dashboard"))

    print("\n--- Protocol verification ---")

    print(isinstance(api_client, APIClientProtocol))
    print(isinstance(ui_client, UIClientProtocol))
    print(isinstance(api_client, UIClientProtocol))
    print(isinstance(ui_client, APIClientProtocol))

    print("\n--- Unavailable endpoint ---")

    try:
        api_client.get("/missing")
    except ConnectionError as error:
        print(error)

    print("\n--- Unavailable page ---")

    try:
        ui_client.get_title("/missing")
    except ConnectionError as error:
        print(error)

    print("\n--- Response isolation ---")

    response = api_client.get("/users")

    response["status_code"] = 500

    print(response)
    print(api_client.get("/users"))

    assert response["status_code"] == 500
    assert api_client.get("/users")["status_code"] == 200

    print("Response isolation: PASSED")