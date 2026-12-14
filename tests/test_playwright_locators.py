import re

import pytest
from playwright.sync_api import Error, Page, Playwright, expect


@pytest.fixture
def catalog_page(page: Page) -> Page:
    page.set_content("""
        <section aria-label="Catalog">
            <ul id="products">
                <li class="product" data-sku="standard">
                    <h2>Field   Notebook</h2><span class="badge">Featured</span>
                    <button>Open</button>
                </li>
                <li class="product" data-sku="mini">
                    <h2>Field Notebook Mini</h2><button>Open</button>
                </li>
                <li class="product" data-sku="classic">
                    <h2>Field Notebook Classic</h2>
                    <span class="badge">Featured</span><span class="badge">Discontinued</span>
                    <button>Open</button>
                </li>
                <li class="product" data-sku="deluxe">
                    <h2>Field Notebook Deluxe</h2><span class="badge">Featured</span>
                    <div><span class="badge">Clearance</span></div><button>Open</button>
                </li>
                <li class="product" data-sku="sketch">
                    <h2>Sketch Pad</h2><span class="badge">Featured</span><button>Open</button>
                </li>
            </ul>
            <output role="status"></output>
        </section>
        <script>
            document.querySelector('#products').addEventListener('click', event => {
                if (event.target.matches('button')) {
                    document.querySelector('output').textContent = event.target.closest('li').dataset.sku;
                }
            });
        </script>
    """)
    return page


def test_semantic_locators_save_a_profile(page: Page):
    page.set_content("""
        <form aria-label="Profile settings">
            <label for="display-name">Display name</label>
            <input id="display-name" name="displayName" placeholder="e.g. Ada" data-testid="name-input">
            <img alt="Profile emblem" width="16" height="16"
                 src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7">
            <button type="reset" title="Clear editable fields">Reset</button>
            <button type="submit" aria-label="Save profile">Save</button>
            <output role="status">Unsaved</output>
        </form>
        <script>
            document.querySelector('form').addEventListener('submit', event => {
                event.preventDefault();
                event.target.querySelector('output').textContent = `Saved ${event.target.elements.displayName.value}`;
            });
        </script>
    """)

    profile = page.get_by_role("form", name="Profile settings", exact=True)
    expect(profile.get_by_alt_text("Profile emblem", exact=True)).to_be_visible()
    expect(profile.get_by_title("Clear editable fields", exact=True)).to_have_text("Reset")
    profile.get_by_label("Display name", exact=True).fill("Ada")
    expect(profile.get_by_placeholder("e.g. Ada", exact=True)).to_have_value("Ada")
    expect(profile.get_by_test_id("name-input")).to_have_value("Ada")
    profile.get_by_role("button", name="Save profile", exact=True).click()
    expect(profile.get_by_text("Saved Ada", exact=True)).to_be_visible()


def test_css_and_relative_xpath_resolve_the_intended_structure(catalog_page: Page):
    products = catalog_page.locator("#products")
    expect(products.locator(".product")).to_have_count(5)
    expect(products.locator('[data-sku="mini"] h2')).to_have_text("Field Notebook Mini")
    expect(catalog_page.locator("#products .badge")).to_have_count(6)
    expect(catalog_page.locator("#products .product > .badge")).to_have_count(5)

    # The XPath starts at the list; the parent step starts at the matched heading.
    heading = products.locator("xpath=.//li[@data-sku='classic']/h2")
    expect(heading).to_have_text("Field Notebook Classic")
    heading.locator("xpath=..").get_by_role("button", name="Open", exact=True).click()
    expect(catalog_page.get_by_role("status")).to_have_text("classic")


def test_text_locators_support_exact_partial_and_regex_matches(catalog_page: Page):
    catalog = catalog_page.get_by_role("region", name="Catalog", exact=True)
    # Exact text matching still normalizes whitespace in the rendered text.
    exact = catalog.get_by_text("Field Notebook", exact=True)
    expect(exact).to_have_count(1)
    expect(exact).to_be_visible()
    expect(catalog.get_by_text("field notebook")).to_have_count(4)
    expect(catalog.get_by_text(re.compile(r"^Field Notebook (Mini|Classic)$"))).to_have_text(
        ["Field Notebook Mini", "Field Notebook Classic"]
    )


def test_chained_filters_scope_an_action_to_one_catalog_row(catalog_page: Page):
    rows = catalog_page.get_by_role("region", name="Catalog", exact=True).get_by_role("listitem")
    # Each excluded row deliberately fails a different filter.
    eligible = rows.filter(
        has=catalog_page.get_by_text("Featured", exact=True),
        has_not=catalog_page.get_by_text("Discontinued", exact=True),
        has_text="field notebook",
        has_not_text="clearance",
    )
    expect(eligible).to_have_count(1)
    eligible.get_by_role("button", name="Open", exact=True).click()
    expect(catalog_page.get_by_role("status")).to_have_text("standard")


def test_strictness_and_positional_locators_after_reordering(catalog_page: Page):
    rows = catalog_page.get_by_role("listitem")
    open_buttons = rows.get_by_role("button", name="Open", exact=True)
    assert open_buttons.count() == 5
    with pytest.raises(Error, match="strict mode violation"):
        open_buttons.click()
    expect(catalog_page.get_by_role("status")).to_be_empty()

    second_row = rows.nth(1)
    mini = rows.filter(has=catalog_page.get_by_role("heading", name="Field Notebook Mini", exact=True))
    expect(rows.first).to_have_attribute("data-sku", "standard")
    expect(rows.last).to_have_attribute("data-sku", "sketch")
    expect(second_row).to_have_attribute("data-sku", "mini")

    # Reordering changes positions without changing any product identity.
    catalog_page.locator("#products").evaluate("list => list.prepend(list.lastElementChild)")
    expect(second_row).to_have_attribute("data-sku", "standard")
    expect(mini).to_have_attribute("data-sku", "mini")
    mini.get_by_role("button", name="Open", exact=True).click()
    expect(catalog_page.get_by_role("status")).to_have_text("mini")


def test_locator_resolves_replacement_while_handle_retains_original_node(page: Page):
    page.set_content("""
        <button data-testid="submission">Save draft</button>
        <output role="status"></output>
    """)
    submission = page.get_by_test_id("submission")
    handle = submission.element_handle()
    try:
        submission.evaluate("""old => {
            const replacement = old.cloneNode();
            replacement.textContent = 'Publish draft';
            replacement.onclick = () => document.querySelector('output').textContent = 'Published';
            old.replaceWith(replacement);
        }""")
        assert handle.evaluate("element => element.isConnected") is False
        assert handle.text_content() == "Save draft"
        expect(submission).to_have_text("Publish draft")
        submission.click()
        expect(page.get_by_role("status")).to_have_text("Published")
    finally:
        handle.dispose()


def test_role_locators_use_accessible_name_and_exclude_hidden_elements(page: Page):
    page.set_content("""
        <button aria-label="Publish report">Publish</button>
        <button aria-label="Publish archived report" hidden>Publish</button>
        <button aria-hidden="true">Legacy action</button>
    """)
    expect(page.get_by_role("button", name="Publish report", exact=True)).to_be_visible()
    expect(page.get_by_role("button", name="Publish", exact=True)).to_have_count(0)

    hidden_name = "Publish archived report"
    expect(page.get_by_role("button", name=hidden_name, exact=True)).to_have_count(0)
    hidden = page.get_by_role("button", name=hidden_name, exact=True, include_hidden=True)
    expect(hidden).to_have_count(1)
    expect(hidden).to_be_hidden()

    # CSS visibility and inclusion in the accessibility tree are separate properties.
    expect(page.get_by_text("Legacy action", exact=True)).to_be_visible()
    expect(page.get_by_role("button", name="Legacy action", exact=True)).to_have_count(0)


def test_custom_test_id_attribute_is_restored(page: Page, playwright: Playwright):
    page.set_content("""
        <button data-testid="target">Default target</button>
        <button data-qa="target">Custom target</button>
    """)
    expect(page.get_by_test_id("target")).to_have_text("Default target")

    # The selector setting belongs to the shared Playwright instance.
    try:
        playwright.selectors.set_test_id_attribute("data-qa")
        expect(page.get_by_test_id("target")).to_have_text("Custom target")
    finally:
        playwright.selectors.set_test_id_attribute("data-testid")

    expect(page.get_by_test_id("target")).to_have_text("Default target")
