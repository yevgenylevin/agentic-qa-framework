from playwright.sync_api import expect


URL = "http://qa.test/"

HTML = """
<html>
    <body>
        <h1>Authentication Simulation</h1>
        <button id="login">Login as admin</button>
        <p id="identity"></p>

        <script>
            function renderIdentity() {
                const authenticated = document.cookie
                    .split("; ")
                    .includes("role=admin");

                document.getElementById("identity").textContent =
                    authenticated ? "Administrator" : "Anonymous";
            }

            document.getElementById("login").onclick = () => {
                document.cookie = "role=admin; path=/";
                renderIdentity();
            };

            renderIdentity();
        </script>
    </body>
</html>
"""


def prepare_context(context):
    def handle_route(route):
        if route.request.url == URL:
            route.fulfill(
                status=200,
                content_type="text/html",
                body=HTML,
            )
        else:
            route.abort()

    context.route("**/*", handle_route)
    return context


def open_page(context):
    page = context.new_page()
    page.goto(URL)
    return page


def set_state(page, role):
    page.evaluate(
        """
        role => {
            document.cookie = `role=${role}; path=/`;
            localStorage.setItem("role", role);
            sessionStorage.setItem("role", role);
        }
        """,
        role,
    )


def read_state(page):
    return page.evaluate("""
        () => ({
            cookie: document.cookie,
            local: localStorage.getItem("role"),
            session: sessionStorage.getItem("role")
        })
    """)


def expected_state(role, *, session=True):
    return {
        "cookie": f"role={role}" if role else "",
        "local": role,
        "session": role if session else None,
    }


def test_same_context_shares_cookie_and_local_storage(new_context):
    context = prepare_context(new_context())

    first = open_page(context)
    set_state(first, "admin")

    second = open_page(context)

    assert read_state(first) == expected_state("admin")
    assert read_state(second) == expected_state(
        "admin",
        session=False,
    )


def test_page_reload_preserves_storage(new_context):
    context = prepare_context(new_context())
    page = open_page(context)

    set_state(page, "admin")
    page.reload()

    assert read_state(page) == expected_state("admin")


def test_replacement_page_does_not_inherit_session_storage(
    new_context,
):
    context = prepare_context(new_context())

    original = open_page(context)
    set_state(original, "admin")
    original.close()

    replacement = open_page(context)

    assert read_state(replacement) == expected_state(
        "admin",
        session=False,
    )


def test_independent_contexts_isolate_user_state(new_context):
    context_a = prepare_context(new_context())
    context_b = prepare_context(new_context())

    page_a = open_page(context_a)
    page_b = open_page(context_b)

    set_state(page_a, "admin")

    assert read_state(page_b) == expected_state(None)

    set_state(page_b, "regular")

    assert read_state(page_a) == expected_state("admin")
    assert read_state(page_b) == expected_state("regular")


def test_fresh_context_starts_with_clean_storage(new_context):
    original_context = prepare_context(new_context())
    original_page = open_page(original_context)

    set_state(original_page, "admin")

    assert read_state(original_page) == expected_state("admin")

    original_context.close()

    fresh_context = prepare_context(new_context())
    fresh_page = open_page(fresh_context)

    assert read_state(fresh_page) == expected_state(None)


def test_authentication_state_isolated_between_contexts(
    new_context,
):
    authenticated_context = prepare_context(new_context())
    page = open_page(authenticated_context)

    expect(page.locator("#identity")).to_have_text("Anonymous")

    page.get_by_role(
        "button",
        name="Login as admin",
    ).click()

    expect(page.locator("#identity")).to_have_text(
        "Administrator"
    )

    page.close()

    shared_page = open_page(authenticated_context)

    expect(shared_page.locator("#identity")).to_have_text(
        "Administrator"
    )

    anonymous_context = prepare_context(new_context())
    anonymous_page = open_page(anonymous_context)

    expect(anonymous_page.locator("#identity")).to_have_text(
        "Anonymous"
    )

    expect(shared_page.locator("#identity")).to_have_text(
        "Administrator"
    )
