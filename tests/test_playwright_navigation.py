from dataclasses import dataclass
from threading import Event

import pytest
from flask import Flask, redirect, request

from playwright.sync_api import Error, TimeoutError, expect


PAGES = {
    "/": (200, "Home"),
    "/inventory": (200, "Inventory"),
    "/missing": (404, "Not Found"),
    "/failure": (500, "Server Error"),
}


@dataclass
class NavigationServer:
    base_url: str
    image_release: Event
    slow_release: Event
    slow_started: Event


@pytest.fixture
def navigation_server(live_http_server):
    app = Flask(__name__)

    image_release = Event()
    slow_release = Event()
    slow_started = Event()

    @app.get("/")
    @app.get("/inventory")
    @app.get("/missing")
    @app.get("/failure")
    def serve_page():
        status, title = PAGES[request.path]

        return f"""
            <html>
                <head><title>{title}</title></head>
                <body>
                    <h1>{title}</h1>
                    <a href="/report" target="_blank"
                       rel="opener">Open report</a>
                </body>
            </html>
        """, status

    @app.get("/redirect")
    def redirect_page():
        return redirect("/inventory", code=302)

    @app.get("/report")
    def report():
        return "<title>Report</title><h1>Inventory Report</h1>"

    @app.get("/slow")
    def slow():
        slow_started.set()

        if not slow_release.wait(timeout=10):
            return "Test synchronization timeout", 504

        return "<title>Slow Page</title>"

    @app.get("/loading")
    def loading():
        return """
            <title>Loading Experiment</title>
            <h1>Document Ready</h1>
            <img src="/slow-image">
        """

    @app.get("/slow-image")
    def slow_image():
        if not image_release.wait(timeout=10):
            return "Test synchronization timeout", 504

        return (
            '<svg xmlns="http://www.w3.org/2000/svg" '
            'width="10" height="10"></svg>',
            200,
            {"Content-Type": "image/svg+xml"},
        )

    with live_http_server(app, threaded=True) as base_url:
        try:
            yield NavigationServer(
                base_url=base_url,
                image_release=image_release,
                slow_release=slow_release,
                slow_started=slow_started,
            )
        finally:
            image_release.set()
            slow_release.set()


@pytest.mark.parametrize(
    "path,status,title",
    [
        ("/", 200, "Home"),
        ("/inventory", 200, "Inventory"),
        ("/missing", 404, "Not Found"),
        ("/failure", 500, "Server Error"),
    ],
)
def test_navigation_http_response(
    navigation_server, page, path, status, title,
):
    url = navigation_server.base_url + path

    response = page.goto(url)

    assert response is not None
    assert response.status == status
    assert response.ok == (200 <= status < 300)
    assert response.url == url

    expect(page).to_have_url(url)
    expect(page).to_have_title(title)
    expect(page.get_by_role("heading")).to_have_text(title)


def test_navigation_redirect_chain(navigation_server, page):
    base_url = navigation_server.base_url

    response = page.goto(base_url + "/redirect")

    assert response is not None
    assert response.status == 200

    previous_request = response.request.redirected_from

    assert previous_request is not None
    assert previous_request.url == base_url + "/redirect"

    previous_response = previous_request.response()

    assert previous_response is not None
    assert previous_response.status == 302

    expect(page).to_have_url(base_url + "/inventory")
    expect(page).to_have_title("Inventory")


def test_browser_history_and_reload(navigation_server, page):
    base_url = navigation_server.base_url

    page.goto(base_url + "/")
    page.goto(base_url + "/inventory")

    page.go_back()

    expect(page).to_have_url(base_url + "/")
    expect(page).to_have_title("Home")

    page.go_forward()

    expect(page).to_have_url(base_url + "/inventory")
    expect(page).to_have_title("Inventory")

    response = page.reload()

    assert response is not None
    assert response.status == 200

    expect(page).to_have_title("Inventory")


def test_navigation_network_failure_and_context_recovery(
    navigation_server, page,
):
    base_url = navigation_server.base_url
    aborted_url = base_url + "/aborted"

    context = page.context

    page.route(aborted_url, lambda route: route.abort())

    with page.expect_event(
        "requestfailed",
        predicate=lambda request: request.url == aborted_url,
        timeout=5000,
    ) as failed_request_info:
        with pytest.raises(Error) as captured:
            page.goto(aborted_url, timeout=5000)

    assert not isinstance(captured.value, TimeoutError)

    failed_request = failed_request_info.value

    assert failed_request.url == aborted_url
    assert failed_request.is_navigation_request()
    assert failed_request.failure

    # Avoid racing with Chromium's internal error-page navigation.
    # Upstream reference: microsoft/playwright#35944.
    page.close()

    assert page.is_closed()
    assert context.browser.is_connected()

    replacement_page = context.new_page()

    try:
        response = replacement_page.goto(
            base_url + "/",
            timeout=5000,
        )

        assert response is not None
        assert response.ok

        expect(replacement_page).to_have_title("Home")
        expect(replacement_page).to_have_url(base_url + "/")

    finally:
        replacement_page.close()


def test_navigation_timeout_and_context_recovery(
    navigation_server, page,
):
    base_url = navigation_server.base_url
    context = page.context

    try:
        with pytest.raises(TimeoutError):
            page.goto(base_url + "/slow", timeout=1500)

        assert navigation_server.slow_started.is_set()

    finally:
        navigation_server.slow_release.set()

    # A navigation timeout does not guarantee that the
    # original page has completed its pending navigation.
    # Recover using a fresh page in the same context.
    page.close()

    assert page.is_closed()
    assert context.browser.is_connected()

    replacement_page = context.new_page()

    try:
        response = replacement_page.goto(
            base_url + "/",
            timeout=5000,
        )

        assert response is not None
        assert response.status == 200

        expect(replacement_page).to_have_title("Home")
        expect(replacement_page).to_have_url(base_url + "/")

    finally:
        replacement_page.close()


def test_document_loading_before_resource_completion(
    navigation_server, page,
):
    try:
        page.goto(
            navigation_server.base_url + "/loading",
            wait_until="domcontentloaded",
            timeout=5000,
        )

        expect(page.get_by_role("heading")).to_have_text(
            "Document Ready"
        )

        assert page.evaluate("document.readyState") == "interactive"

        assert not page.locator("img").evaluate(
            "(image) => image.complete"
        )

    finally:
        navigation_server.image_release.set()

    page.wait_for_load_state("load")

    assert page.evaluate("document.readyState") == "complete"

    assert page.locator("img").evaluate(
        "(image) => image.complete && image.naturalWidth > 0"
    )


def test_popup_lifecycle(navigation_server, page):
    base_url = navigation_server.base_url

    page.goto(base_url + "/")

    context = page.context
    initial_count = len(context.pages)

    with page.expect_popup() as popup_info:
        page.get_by_role("link", name="Open report").click()

    popup = popup_info.value

    popup.wait_for_load_state("load")

    assert popup.context == context
    assert popup.opener() == page
    assert len(context.pages) == initial_count + 1

    expect(popup).to_have_url(base_url + "/report")
    expect(popup).to_have_title("Report")

    popup.close()

    assert popup.is_closed()
    assert not page.is_closed()
    assert len(context.pages) == initial_count

    expect(page).to_have_title("Home")
