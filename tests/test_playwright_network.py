import pytest
from flask import Flask, jsonify, request
from playwright.sync_api import expect


@pytest.fixture
def network_server(live_http_server):
    app = Flask(__name__)
    received = []

    @app.get("/")
    def home():
        return """
            <button id="submit">Submit</button>
            <div role="status">Ready</div>

            <script>
                document.querySelector("#submit")
                    .addEventListener("click", async () => {
                        const response = await fetch(
                            "/api/items",
                            {
                                method: "POST",
                                headers: {
                                    "Content-Type":
                                        "application/json"
                                },
                                body: JSON.stringify({
                                    name: "Keyboard",
                                    quantity: 2
                                })
                            }
                        );

                        const data = await response.json();

                        document.querySelector(
                            '[role="status"]'
                        ).textContent =
                            data.message;
                    });
            </script>
        """

    @app.post("/api/items")
    def create_item():
        payload = request.get_json()

        received.append({
            "payload": payload,
            "source": request.headers.get("X-QA-Source"),
        })

        return jsonify({
            "message": "Created",
            "item": payload,
        }), 201

    with live_http_server(app) as base_url:
        yield base_url, received


def test_observe_browser_request_and_response(
    page, network_server,
):
    base_url, received = network_server
    endpoint = f"{base_url}/api/items"
    events = []

    def record_request(req):
        if req.url == endpoint:
            events.append(("request", req.method))

    def record_response(response):
        if response.url == endpoint:
            events.append(("response", response.status))

    def record_finished(req):
        if req.url == endpoint:
            events.append(("finished", req.method))

    def record_failed(req):
        if req.url == endpoint:
            events.append(("failed", req.method))

    page.goto(base_url)

    page.on("request", record_request)
    page.on("response", record_response)
    page.on("requestfinished", record_finished)
    page.on("requestfailed", record_failed)

    with page.expect_request_finished(
        lambda req: req.url == endpoint
        and req.method == "POST"
    ) as finished:
        with page.expect_response(
            lambda response: response.url == endpoint
            and response.request.method == "POST"
        ) as captured:
            page.get_by_role(
                "button", name="Submit"
            ).click()

    response = captured.value
    req = response.request

    expected_payload = {
        "name": "Keyboard",
        "quantity": 2,
    }

    assert req.method == "POST"
    assert req.post_data_json == expected_payload
    assert finished.value.url == endpoint

    assert response.status == 201
    assert response.json() == {
        "message": "Created",
        "item": expected_payload,
    }

    expect(page.get_by_role("status")).to_have_text(
        "Created"
    )

    assert received == [{
        "payload": expected_payload,
        "source": None,
    }]

    assert events == [
        ("request", "POST"),
        ("response", 201),
        ("finished", "POST"),
    ]


def test_intercept_modify_and_restore_request(
    page, network_server,
):
    base_url, received = network_server
    endpoint = f"{base_url}/api/items"
    intercepted = []

    def modify_request(route):
        req = route.request

        intercepted.append(req.method)

        headers = req.all_headers()
        headers["x-qa-source"] = "playwright"

        route.continue_(headers=headers)

    page.goto(base_url)

    page.route(endpoint, modify_request)

    try:
        with page.expect_response(
            lambda response: response.url == endpoint
            and response.request.method == "POST"
        ) as captured:
            page.get_by_role(
                "button", name="Submit"
            ).click()

        assert captured.value.status == 201

        expect(page.get_by_role("status")).to_have_text(
            "Created"
        )

        assert intercepted == ["POST"]

        assert received == [{
            "payload": {
                "name": "Keyboard",
                "quantity": 2,
            },
            "source": "playwright",
        }]

    finally:
        page.unroute(endpoint, modify_request)

    page.reload()

    expect(page.get_by_role("status")).to_have_text(
        "Ready"
    )

    with page.expect_response(
        lambda response: response.url == endpoint
        and response.request.method == "POST"
    ) as captured:
        page.get_by_role(
            "button", name="Submit"
        ).click()

    assert captured.value.status == 201

    expect(page.get_by_role("status")).to_have_text(
        "Created"
    )

    assert intercepted == ["POST"]

    assert len(received) == 2
    assert received[1] == {
        "payload": {
            "name": "Keyboard",
            "quantity": 2,
        },
        "source": None,
    }
