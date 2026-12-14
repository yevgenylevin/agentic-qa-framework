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
                        const status = document.querySelector(
                            '[role="status"]'
                        );

                        status.textContent = "Submitting";

                        let response;

                        try {
                            response = await fetch(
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
                        } catch {
                            status.textContent = "Network error";
                            return;
                        }

                        const data = await response.json();

                        if (!response.ok) {
                            status.textContent =
                                `HTTP error ${response.status}: ${data.message}`;
                            return;
                        }

                        status.textContent = data.message;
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


@pytest.mark.parametrize(
    "status, message, expected_ui",
    [
        (201, "Mocked creation", "Mocked creation"),
        (
            503,
            "Service unavailable",
            "HTTP error 503: Service unavailable",
        ),
    ],
    ids=["mocked-success", "http-error"],
)
def test_mock_api_response(
    page, network_server, status, message, expected_ui,
):
    base_url, received = network_server
    endpoint = f"{base_url}/api/items"

    intercepted = []
    failures = []

    def mock_response(route):
        intercepted.append({
            "method": route.request.method,
            "payload": route.request.post_data_json,
        })

        route.fulfill(
            status=status,
            json={"message": message},
        )

    def record_failure(req):
        if req.url == endpoint:
            failures.append(req.failure)

    page.goto(base_url)
    page.on("requestfailed", record_failure)
    page.route(endpoint, mock_response)

    try:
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

        assert response.status == status
        assert response.ok is (status == 201)
        assert response.json() == {"message": message}
        assert finished.value.failure is None

        expect(page.get_by_role("status")).to_have_text(
            expected_ui
        )

        assert intercepted == [{
            "method": "POST",
            "payload": {
                "name": "Keyboard",
                "quantity": 2,
            },
        }]

        assert failures == []

        # Mocked requests must not reach the backend.
        assert received == []

    finally:
        page.unroute(endpoint, mock_response)
        page.remove_listener(
            "requestfailed", record_failure
        )


def test_network_failure_and_recovery(
    page, network_server,
):
    base_url, received = network_server
    endpoint = f"{base_url}/api/items"

    events = []
    intercepted = []

    def record_request(req):
        if req.url == endpoint:
            events.append("request")

    def record_response(response):
        if response.url == endpoint:
            events.append("response")

    def record_finished(req):
        if req.url == endpoint:
            events.append("finished")

    def record_failed(req):
        if req.url == endpoint:
            events.append("failed")

    def abort_request(route):
        intercepted.append(route.request.method)
        route.abort("failed")

    page.goto(base_url)

    page.on("request", record_request)
    page.on("response", record_response)
    page.on("requestfinished", record_finished)
    page.on("requestfailed", record_failed)

    page.route(endpoint, abort_request)

    try:
        with page.expect_event(
            "requestfailed",
            predicate=lambda req: req.url == endpoint
            and req.method == "POST",
        ) as failed:
            page.get_by_role(
                "button", name="Submit"
            ).click()

        req = failed.value

        assert req.failure
        assert req.response() is None

        expect(page.get_by_role("status")).to_have_text(
            "Network error"
        )

        assert events == ["request", "failed"]
        assert intercepted == ["POST"]
        assert received == []

    finally:
        page.unroute(endpoint, abort_request)

    events.clear()

    # Explicit user retry on the same page.
    with page.expect_request_finished(
        lambda req: req.url == endpoint
        and req.method == "POST"
    ):
        with page.expect_response(
            lambda response: response.url == endpoint
            and response.request.method == "POST"
        ) as recovered:
            page.get_by_role(
                "button", name="Submit"
            ).click()

    assert recovered.value.status == 201

    expect(page.get_by_role("status")).to_have_text(
        "Created"
    )

    assert events == [
        "request",
        "response",
        "finished",
    ]

    assert intercepted == ["POST"]

    assert received == [{
        "payload": {
            "name": "Keyboard",
            "quantity": 2,
        },
        "source": None,
    }]
