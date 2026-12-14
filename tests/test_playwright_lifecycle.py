import pytest

from playwright.sync_api import Error, sync_playwright


@pytest.fixture
def isolated_browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)

        try:
            yield browser
        finally:
            if browser.is_connected():
                try:
                    for context in browser.contexts:
                        context.close()
                finally:
                    browser.close()


def test_browser_resource_hierarchy(isolated_browser):
    browser = isolated_browser

    assert browser.is_connected()
    assert len(browser.contexts) == 0

    context_a = browser.new_context()
    context_b = browser.new_context()

    context_a.new_page()
    context_a.new_page()
    context_b.new_page()

    assert len(browser.contexts) == 2
    assert len(context_a.pages) == 2
    assert len(context_b.pages) == 1


def test_page_closure_preserves_sibling_page(isolated_browser):
    browser = isolated_browser

    context = browser.new_context()

    page_a = context.new_page()
    page_b = context.new_page()

    page_b.set_content("<title>Operational</title>")

    page_a.close()

    assert page_a.is_closed()
    assert not page_b.is_closed()
    assert len(context.pages) == 1
    assert len(browser.contexts) == 1
    assert page_b.title() == "Operational"
    assert browser.is_connected()


def test_context_closure_preserves_other_context(isolated_browser):
    browser = isolated_browser

    context_a = browser.new_context()
    context_b = browser.new_context()

    page_a1 = context_a.new_page()
    page_a2 = context_a.new_page()
    page_b = context_b.new_page()

    page_b.set_content("<title>Context B</title>")

    context_a.close()

    assert page_a1.is_closed()
    assert page_a2.is_closed()
    assert not page_b.is_closed()
    assert browser.is_connected()
    assert len(browser.contexts) == 1
    assert page_b.title() == "Context B"


def test_closed_page_rejects_operations(isolated_browser):
    context = isolated_browser.new_context()
    page = context.new_page()

    page.close()

    assert page.is_closed()

    with pytest.raises(Error, match="has been closed"):
        page.title()


def test_browser_closure_closes_all_pages(isolated_browser):
    browser = isolated_browser

    context_a = browser.new_context()
    context_b = browser.new_context()

    page_a = context_a.new_page()
    page_b = context_b.new_page()

    browser.close()

    assert page_a.is_closed()
    assert page_b.is_closed()
    assert not browser.is_connected()
