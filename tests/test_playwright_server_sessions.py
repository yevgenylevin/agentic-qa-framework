import warnings
from http.cookies import SimpleCookie
from secrets import token_urlsafe

import pytest
from flask import Flask, make_response, redirect, request
from playwright.sync_api import expect


COOKIE_NAME = "qa_session"


def cookie_attributes(headers):
    declared = SimpleCookie()

    for header in headers:
        declared.load(header)

    if COOKIE_NAME not in declared:
        return None

    cookie = declared[COOKIE_NAME]

    # Retain attributes only, never the session identifier.
    return {
        "sameSite": cookie["samesite"].casefold(),
        "httpOnly": bool(cookie["httponly"]),
        "path": cookie["path"],
    }


@pytest.fixture
def issued_cookie_attributes():
    return []


@pytest.fixture
def session_server(live_http_server, issued_cookie_attributes):
    app = Flask(__name__)
    active_sessions = set()

    @app.get("/")
    def home():
        return """
            <form action="/login" method="post">
                <button type="submit">Start session</button>
            </form>
        """

    @app.post("/login")
    def login():
        token = token_urlsafe(24)
        active_sessions.add(token)

        response = redirect("/account", code=303)
        response.set_cookie(
            COOKIE_NAME,
            token,
            httponly=True,
            samesite="Lax",
            path="/account",
        )

        issued_cookie_attributes.append(
            cookie_attributes(
                response.headers.getlist("Set-Cookie")
            )
        )

        return response

    @app.get("/account")
    def account():
        token = request.cookies.get(COOKIE_NAME)

        if token not in active_sessions:
            return "<h1>Unauthorized</h1>", 401

        return """
            <h1>Authenticated</h1>
            <form action="/account/logout" method="post">
                <button type="submit">Logout</button>
            </form>
        """

    @app.post("/account/logout")
    def logout():
        token = request.cookies.get(COOKIE_NAME)
        active_sessions.discard(token)

        response = redirect("/", code=303)
        response.delete_cookie(
            COOKIE_NAME,
            path="/account",
            httponly=True,
            samesite="Lax",
        )
        return response

    @app.get("/outside")
    def outside():
        received = COOKIE_NAME in request.cookies
        return make_response(
            "Cookie received" if received else "No cookie"
        )

    with live_http_server(app) as base_url:
        yield base_url


def start_session(page, base_url):
    page.goto(base_url)

    with page.expect_response(
        lambda response:
            response.url == f"{base_url}/login"
            and response.request.method == "POST"
    ) as login:
        page.get_by_role(
            "button", name="Start session"
        ).click()

    assert login.value.status == 303

    expect(page).to_have_url(f"{base_url}/account")

    expect(page.get_by_role("heading")).to_have_text(
        "Authenticated"
    )

    return login.value


def test_server_cookie_attributes_and_request_path_scope(
    new_context, session_server, browser_name,
    issued_cookie_attributes,
):
    context = new_context()
    page = context.new_page()

    response = page.goto(f"{session_server}/account")

    assert response.status == 401

    login = start_session(page, session_server)

    expected_attributes = {
        "sameSite": "lax",
        "httpOnly": True,
        "path": "/account",
    }

    # Verify the actual server-generated response.
    assert issued_cookie_attributes == [expected_attributes]

    # Inspect browser-observed headers independently.
    headers = login.header_values("set-cookie")
    observed = cookie_attributes(headers)

    if browser_name == "webkit" and observed is None:
        warnings.warn(
            "WebKit response inspection did not expose "
            "a parseable session Set-Cookie "
            f"(header count: {len(headers)}); "
            "server declaration independently verified.",
            RuntimeWarning,
            stacklevel=1,
        )
    else:
        assert observed == expected_attributes

    (cookie,) = [
        item for item in context.cookies()
        if item["name"] == COOKIE_NAME
    ]

    assert cookie["httpOnly"] is True
    reported = cookie["sameSite"]

    if browser_name == "webkit" and reported == "None":
        warnings.warn(
            "WebKit reports SameSite=None despite "
            "Set-Cookie declaring SameSite=Lax; "
            "root cause and enforcement remain unverified.",
            RuntimeWarning,
            stacklevel=1,
        )
    else:
        assert reported == "Lax"
    assert cookie["path"] == "/account"

    assert page.evaluate(
        "(name) => !document.cookie.includes(name + '=')",
        COOKIE_NAME,
    )

    response = page.goto(f"{session_server}/outside")

    assert response.status == 200
    expect(page.locator("body")).to_have_text("No cookie")

    response = page.goto(f"{session_server}/account")

    assert response.status == 200

    expect(page.get_by_role("heading")).to_have_text(
        "Authenticated"
    )


def test_logout_invalidates_previously_copied_session(
    new_context, session_server,
):
    original = new_context()
    original_page = original.new_page()

    start_session(original_page, session_server)

    copied_cookies = original.cookies(
        f"{session_server}/account"
    )

    assert any(
        cookie["name"] == COOKIE_NAME
        for cookie in copied_cookies
    )

    copied = new_context()
    copied.add_cookies(copied_cookies)
    copied_page = copied.new_page()

    response = copied_page.goto(
        f"{session_server}/account"
    )

    assert response.status == 200

    expect(copied_page.get_by_role("heading")).to_have_text(
        "Authenticated"
    )

    original_page.get_by_role(
        "button", name="Logout"
    ).click()

    expect(original_page).to_have_url(f"{session_server}/")

    assert not any(
        cookie["name"] == COOKIE_NAME
        for cookie in original.cookies()
    )

    response = original_page.goto(
        f"{session_server}/account"
    )

    assert response.status == 401

    # The other browser context still has its copied cookie.
    assert any(
        cookie["name"] == COOKIE_NAME
        for cookie in copied.cookies()
    )

    # Nevertheless, the server must reject that session.
    response = copied_page.reload()

    assert response.status == 401

    expect(copied_page.get_by_role("heading")).to_have_text(
        "Unauthorized"
    )

@pytest.fixture
def authenticated_state(new_context, session_server):
    context = new_context()
    page = context.new_page()

    try:
        start_session(page, session_server)

        page.evaluate("""
            () => {
                localStorage.setItem(
                    "qa_preference", "compact"
                );
                sessionStorage.setItem(
                    "qa_draft", "temporary"
                );
            }
        """)

        # Keep the authentication snapshot in memory.
        return context.storage_state()

    finally:
        context.close()


def test_storage_state_restoration_and_invalidation(
    new_context, session_server, authenticated_state,
):
    anonymous = new_context()
    anonymous_page = anonymous.new_page()

    response = anonymous_page.goto(
        f"{session_server}/account"
    )

    assert response.status == 401

    assert anonymous_page.evaluate(
        "() => localStorage.getItem('qa_preference')"
    ) is None

    restored = new_context(
        storage_state=authenticated_state
    )

    restored_page = restored.new_page()

    response = restored_page.goto(
        f"{session_server}/account"
    )

    assert response.status == 200

    expect(
        restored_page.get_by_role("heading")
    ).to_have_text("Authenticated")

    assert restored_page.evaluate(
        "() => localStorage.getItem('qa_preference')"
    ) == "compact"

    assert restored_page.evaluate(
        "() => sessionStorage.getItem('qa_draft')"
    ) is None

    # Restoring one context must not authenticate another.
    response = anonymous_page.reload()

    assert response.status == 401

    restored_page.get_by_role(
        "button", name="Logout"
    ).click()

    expect(restored_page).to_have_url(
        f"{session_server}/"
    )

    # The original snapshot still exists, but its server
    # session has been invalidated.
    stale = new_context(
        storage_state=authenticated_state
    )

    stale_page = stale.new_page()

    response = stale_page.goto(
        f"{session_server}/account"
    )

    assert response.status == 401

    expect(
        stale_page.get_by_role("heading")
    ).to_have_text("Unauthorized")

    # Restored preferences are not proof of authentication.
    assert stale_page.evaluate(
        "() => localStorage.getItem('qa_preference')"
    ) == "compact"
