from playwright.sync_api import Page, expect


def test_example_page(page: Page):
    page.set_content("""
        <html>
            <head>
                <title>QA Training</title>
            </head>
            <body>
                <h1>Agentic QA Framework</h1>
                <button>Login</button>
            </body>
        </html>
    """)

    expect(page).to_have_title("QA Training")

    expect(page.get_by_role("heading")).to_have_text(
        "Agentic QA Framework"
    )

    expect(page.get_by_role("button", name="Login")).to_be_visible()
