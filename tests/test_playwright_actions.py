import pytest
from playwright.sync_api import Page, TimeoutError, expect


def test_keyboard_actions_edit_and_preview_a_name(page: Page):
    page.set_content("""
        <label for="name">Display name</label>
        <input id="name" value="Draft" readonly>
        <button type="button">Edit name</button>
        <output role="status">No preview</output>
        <script>
            const name = document.querySelector('#name');
            const preview = document.querySelector('output');
            document.querySelector('button').onclick = () => {
                setTimeout(() => { name.readOnly = false; }, 120);
            };
            name.addEventListener('keydown', event => {
                if (event.key.length === 1) {
                    name.dataset.keys = (name.dataset.keys || '') + event.key;
                }
                if (event.key === 'Enter') preview.textContent = `Preview: ${name.value}`;
            });
        </script>
    """)

    name = page.get_by_label("Display name", exact=True)
    expect(name).not_to_be_editable()
    page.get_by_role("button", name="Edit name", exact=True).click()
    name.fill("Temporary", timeout=4000)
    expect(name).to_be_editable()
    expect(name).to_have_value("Temporary")
    name.clear()
    expect(name).to_have_value("")

    name.focus()
    expect(name).to_be_focused()
    name.press_sequentially("Ada")
    expect(name).to_have_value("Ada")
    expect(name).to_have_attribute("data-keys", "Ada")
    name.press("Enter")
    expect(page.get_by_role("status")).to_have_text("Preview: Ada")


def test_selection_actions_update_delivery_preferences(page: Page):
    page.set_content("""
        <form>
            <label><input type="checkbox" name="updates"> Send updates</label>
            <label><input type="radio" name="speed" value="standard" checked> Standard</label>
            <label><input type="radio" name="speed" value="express"> Express</label>
            <label for="language">Language</label>
            <select id="language" name="language">
                <option value="en">English</option><option value="fr">French</option>
            </select>
            <output role="status"></output>
        </form>
        <script>
            const form = document.querySelector('form');
            const summary = form.querySelector('output');
            form.onchange = () => {
                const {speed, updates, language} = form.elements;
                summary.textContent = `${speed.value} / ${language.value} / ${updates.checked ? 'updates on' : 'updates off'}`;
            };
        </script>
    """)

    updates = page.get_by_role("checkbox", name="Send updates", exact=True)
    summary = page.get_by_role("status")
    updates.check()
    expect(updates).to_be_checked()
    expect(summary).to_have_text("standard / en / updates on")
    updates.uncheck()
    expect(updates).not_to_be_checked()
    expect(summary).to_have_text("standard / en / updates off")
    updates.set_checked(True)
    expect(updates).to_be_checked()

    express = page.get_by_role("radio", name="Express", exact=True)
    express.check()
    expect(express).to_be_checked()
    expect(page.get_by_role("radio", name="Standard", exact=True)).not_to_be_checked()
    language = page.get_by_label("Language", exact=True)
    language.select_option(label="French")
    expect(language).to_have_value("fr")
    expect(summary).to_have_text("express / fr / updates on")


def test_pointer_actions_show_help_preview_and_details(page: Page):
    page.set_content("""
        <button type="button">Open draft</button>
        <p data-testid="help" hidden>Double-click for full details</p>
        <output role="status">Draft closed</output>
        <p data-testid="details" hidden>Full draft details</p>
        <script>
            const button = document.querySelector('button');
            button.onmouseenter = () => { document.querySelector('[data-testid="help"]').hidden = false; };
            button.onclick = () => { document.querySelector('output').textContent = 'Draft preview'; };
            button.ondblclick = () => { document.querySelector('[data-testid="details"]').hidden = false; };
        </script>
    """)

    draft = page.get_by_role("button", name="Open draft", exact=True)
    help_text = page.get_by_test_id("help")
    details = page.get_by_test_id("details")
    expect(help_text).to_be_hidden()
    draft.hover()
    expect(help_text).to_be_visible()
    draft.click()
    expect(page.get_by_role("status")).to_have_text("Draft preview")
    expect(details).to_be_hidden()
    draft.dblclick()
    expect(details).to_be_visible()


def test_click_waits_for_actionability_but_reservation_can_be_rejected(page: Page):
    page.set_content("""
        <button id="load" type="button">Load reservation controls</button>
        <button id="reserve" data-testid="reserve" data-attempts="0" type="button" hidden disabled>Reserve</button>
        <output role="status">Ready to load</output>
        <ul aria-label="Confirmed reservations"></ul>
        <script>
            const reserve = document.querySelector('#reserve');
            const status = document.querySelector('output');
            document.querySelector('#load').onclick = () => {
                setTimeout(() => { reserve.hidden = false; }, 100);
                setTimeout(() => { reserve.disabled = false; }, 250);
            };
            reserve.onclick = () => {
                reserve.dataset.attempts = Number(reserve.dataset.attempts) + 1;
                status.textContent = 'Checking availability';
                setTimeout(() => { status.textContent = 'Reservation rejected: sold out'; }, 120);
            };
        </script>
    """)

    reserve = page.get_by_test_id("reserve")
    expect(reserve).to_be_hidden()
    expect(reserve).to_be_disabled()
    page.get_by_role("button", name="Load reservation controls", exact=True).click()
    reserve.click(timeout=4000)
    expect(reserve).to_be_visible()
    expect(reserve).to_be_enabled()
    expect(reserve).to_have_attribute("data-attempts", "1")
    expect(page.get_by_role("status")).to_have_text("Reservation rejected: sold out")
    expect(page.get_by_role("list", name="Confirmed reservations").get_by_role("listitem")).to_have_count(0)


def test_blocked_trial_and_forced_click_do_not_publish(page: Page):
    page.set_content("""
        <style>
            #stack { position: relative; display: inline-block; }
            #overlay { position: absolute; inset: 0; background: white; }
        </style>
        <div id="stack">
            <button id="publish" type="button">Publish</button>
            <div id="overlay"></div>
        </div>
        <button id="dismiss" type="button">Dismiss overlay</button>
        <output role="status">Draft</output>
        <p data-testid="overlay-events">Overlay clicks: 0</p>
        <script>
            const overlay = document.querySelector('#overlay');
            let overlayClicks = 0;
            overlay.onclick = () => {
                document.querySelector('[data-testid="overlay-events"]').textContent = `Overlay clicks: ${++overlayClicks}`;
            };
            document.querySelector('#dismiss').onclick = () => overlay.remove();
            document.querySelector('#publish').onclick = () => {
                document.querySelector('output').textContent = 'Published';
            };
        </script>
    """)

    publish = page.get_by_role("button", name="Publish", exact=True)
    status = page.get_by_role("status")
    overlay_events = page.get_by_test_id("overlay-events")
    expect(publish).to_be_visible()
    expect(publish).to_be_enabled()
    with pytest.raises(TimeoutError, match="intercepts pointer events"):
        publish.click(timeout=600)
    expect(status).to_have_text("Draft")
    expect(overlay_events).to_have_text("Overlay clicks: 0")

    # A forced click bypasses the hit-target check, but the overlay still receives it.
    publish.click(force=True, timeout=2000)
    expect(overlay_events).to_have_text("Overlay clicks: 1")
    expect(status).to_have_text("Draft")
    page.get_by_role("button", name="Dismiss overlay", exact=True).click()
    publish.click(trial=True, timeout=2000)
    expect(status).to_have_text("Draft")
    publish.click()
    expect(status).to_have_text("Published")


def test_click_requires_stable_geometry(page: Page):
    page.set_content("""
        <style>
            @keyframes slide { from { transform: translateX(0); } to { transform: translateX(100px); } }
            .moving { animation: slide 1s linear infinite alternate; }
        </style>
        <button id="stop" type="button">Stop movement</button>
        <div><button id="item" class="moving" type="button">Select item</button></div>
        <output role="status">No selection</output>
        <script>
            const item = document.querySelector('#item');
            document.querySelector('#stop').onclick = () => item.classList.remove('moving');
            item.onclick = () => { document.querySelector('output').textContent = 'Item selected'; };
        </script>
    """)

    item = page.get_by_role("button", name="Select item", exact=True)
    expect(item).to_be_visible()
    with pytest.raises(TimeoutError, match="element is not stable"):
        item.click(timeout=600)
    status = page.get_by_role("status")
    expect(status).to_have_text("No selection")
    page.get_by_role("button", name="Stop movement", exact=True).click()
    item.click()
    expect(status).to_have_text("Item selected")


def test_wait_states_and_retrying_assertions_for_delayed_report(page: Page):
    page.set_content("""
        <button id="queue" type="button">Queue report</button>
        <button id="hide" type="button">Hide report</button>
        <button id="remove" type="button">Remove report</button>
        <output role="status">Pending</output>
        <main></main>
        <script>
            const panel = document.createElement('section');
            panel.dataset.testid = 'report';
            panel.textContent = 'Sales report';
            panel.hidden = true;
            document.querySelector('#queue').onclick = () => {
                setTimeout(() => document.querySelector('main').append(panel), 100);
            };
            document.querySelector('#hide').onclick = () => { panel.hidden = true; };
            document.querySelector('#remove').onclick = () => panel.remove();
            window.finishReport = () => {
                setTimeout(() => {
                    panel.hidden = false;
                    document.querySelector('output').textContent = 'Complete';
                }, 150);
            };
        </script>
    """)

    report = page.get_by_test_id("report")
    status = page.get_by_role("status")
    page.get_by_role("button", name="Queue report", exact=True).click()
    report.wait_for(state="attached", timeout=2000)
    with pytest.raises(TimeoutError):
        report.wait_for(state="visible", timeout=200)
    with pytest.raises(AssertionError, match="Complete"):
        expect(status).to_have_text("Complete", timeout=200)

    # Sample the initial text in the same browser task that schedules completion.
    snapshot = status.evaluate("element => { window.finishReport(); return element.textContent; }")
    assert snapshot == "Pending"
    expect(status).to_have_text("Complete", timeout=4000)
    report.wait_for(state="visible", timeout=2000)
    expect(report).to_have_text("Sales report")

    page.get_by_role("button", name="Hide report", exact=True).click()
    report.wait_for(state="hidden", timeout=2000)
    expect(report).to_have_count(1)
    page.get_by_role("button", name="Remove report", exact=True).click()
    report.wait_for(state="detached", timeout=2000)
    expect(report).to_have_count(0)
