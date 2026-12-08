import pytest

from exercises.file_handling.yaml_configuration_loader import (
    load_configuration
)


@pytest.fixture
def configured_page(playwright):

    configuration = load_configuration(
        environment="development",
        runtime_overrides={
            "browser": {
                "headless": True,
                "timeout": 5000
            }
        }
    )

    browser_settings = configuration["browser"]

    browser_type = getattr(
        playwright,
        browser_settings["name"]
    )

    browser = browser_type.launch(
        headless=browser_settings["headless"]
    )

    try:
        page = browser.new_page()

        page.set_default_timeout(
            browser_settings["timeout"]
        )

        yield page

    finally:
        browser.close()


def test_configuration_driven_browser(configured_page):

    configured_page.set_content(
        """
        <html>
            <head>
                <title>Configuration Integration</title>
            </head>
            <body>
                <h1>Agentic QA Framework</h1>
                <button id="execute">Execute</button>
                <p id="result">Pending</p>

                <script>
                    document.getElementById(
                        "execute"
                    ).onclick = function() {
                        document.getElementById(
                            "result"
                        ).textContent = "Completed";
                    };
                </script>
            </body>
        </html>
        """
    )

    assert configured_page.title() == (
        "Configuration Integration"
    )

    assert configured_page.locator("h1").inner_text() == (
        "Agentic QA Framework"
    )

    assert configured_page.locator("#result").inner_text() == (
        "Pending"
    )

    configured_page.locator("#execute").click()

    assert configured_page.locator("#result").inner_text() == (
        "Completed"
    )