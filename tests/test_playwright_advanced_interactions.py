from html import escape

from playwright.sync_api import Page, expect


def test_confirmation_acceptance_and_rejection(page: Page):
    page.set_content("""
        <button type="button">Delete report</button>
        <ul aria-label="Reports"><li>Monthly report</li></ul>
        <output role="status">Report available</output>
        <script>
            document.querySelector('button').onclick = () => {
                if (confirm('Delete monthly report?')) {
                    document.querySelector('li').remove();
                    document.querySelector('output').textContent =
                        'Report deleted';
                } else {
                    document.querySelector('output').textContent =
                        'Deletion canceled';
                }
            };
        </script>
    """)

    button = page.get_by_role("button", name="Delete report")
    report = page.get_by_role("listitem")
    status = page.get_by_role("status")
    observed = []

    def dismiss_confirmation(dialog):
        observed.append((dialog.type, dialog.message))
        dialog.dismiss()

    def accept_confirmation(dialog):
        observed.append((dialog.type, dialog.message))
        dialog.accept()

    expect(report).to_have_text("Monthly report")

    page.once("dialog", dismiss_confirmation)
    button.click(timeout=5000)

    assert observed == [
        ("confirm", "Delete monthly report?")
    ]
    expect(status).to_have_text("Deletion canceled")
    expect(report).to_have_text("Monthly report")

    page.once("dialog", accept_confirmation)
    button.click(timeout=5000)

    assert observed == [
        ("confirm", "Delete monthly report?"),
        ("confirm", "Delete monthly report?"),
    ]
    expect(status).to_have_text("Report deleted")
    expect(report).to_have_count(0)


def test_alert_and_prompt_preserve_expected_state(page: Page):
    page.set_content("""
        <button id="rename">Rename report</button>
        <button id="publish">Publish report</button>
        <h1>Draft report</h1>
        <output role="status">Not published</output>
        <script>
            const heading = document.querySelector('h1');
            document.querySelector('#rename').onclick = () => {
                const name = prompt(
                    'Report name', heading.textContent
                );
                if (name !== null) {
                    heading.textContent = name;
                }
            };
            document.querySelector('#publish').onclick = () => {
                alert('Publishing report');
                document.querySelector('output').textContent =
                    'Published: ' + heading.textContent;
            };
        </script>
    """)

    heading = page.get_by_role("heading")
    rename = page.get_by_role("button", name="Rename report")
    publish = page.get_by_role("button", name="Publish report")
    observed = []

    def cancel_prompt(dialog):
        observed.append(
            (dialog.type, dialog.message, dialog.default_value)
        )
        dialog.dismiss()

    page.once("dialog", cancel_prompt)
    rename.click(timeout=5000)

    expect(heading).to_have_text("Draft report")

    def submit_prompt(dialog):
        observed.append(
            (dialog.type, dialog.message, dialog.default_value)
        )
        dialog.accept("Final report")

    page.once("dialog", submit_prompt)
    rename.click(timeout=5000)

    expect(heading).to_have_text("Final report")

    assert observed == [
        ("prompt", "Report name", "Draft report"),
        ("prompt", "Report name", "Draft report"),
    ]

    def accept_alert(dialog):
        observed.append((dialog.type, dialog.message))
        dialog.accept()

    page.once("dialog", accept_alert)
    publish.click(timeout=5000)

    assert observed[-1] == ("alert", "Publishing report")
    expect(page.get_by_role("status")).to_have_text(
        "Published: Final report"
    )


def test_iframe_actions_are_scoped_to_the_correct_document(page: Page):
    editor = escape("""
        <label for="name">Report name</label>
        <input id="name" value="Editor draft">
        <button type="button">Save</button>
        <output role="status">Unsaved</output>
        <script>
            document.querySelector('button').onclick = () => {
                document.querySelector('output').textContent =
                    'Saved: ' + document.querySelector('input').value;
            };
        </script>
    """, quote=True)

    preview = escape("""
        <label for="name">Report name</label>
        <input id="name" value="Preview draft">
        <output role="status">Preview unchanged</output>
    """, quote=True)

    page.set_content(f"""
        <label for="name">Report name</label>
        <input id="name" value="Parent draft">
        <iframe title="Editor" id="editor"
                srcdoc="{editor}"></iframe>
        <iframe title="Preview" id="preview"
                srcdoc="{preview}"></iframe>
    """)

    editor_frame = page.frame_locator("#editor")
    preview_frame = page.frame_locator("#preview")

    parent_name = page.get_by_label("Report name")
    editor_name = editor_frame.get_by_label("Report name")
    preview_name = preview_frame.get_by_label("Report name")

    expect(parent_name).to_have_value("Parent draft")
    expect(editor_name).to_have_value("Editor draft")
    expect(preview_name).to_have_value("Preview draft")

    editor_name.fill("Approved report")
    editor_frame.get_by_role(
        "button", name="Save", exact=True
    ).click()

    expect(editor_name).to_have_value("Approved report")
    expect(editor_frame.get_by_role("status")).to_have_text(
        "Saved: Approved report"
    )

    expect(parent_name).to_have_value("Parent draft")
    expect(preview_name).to_have_value("Preview draft")
    expect(preview_frame.get_by_role("status")).to_have_text(
        "Preview unchanged"
    )
