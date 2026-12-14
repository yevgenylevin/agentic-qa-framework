from pathlib import Path

from playwright.sync_api import Page, expect


def test_file_upload_reads_selected_content(
    page: Page, tmp_path: Path,
):
    source = tmp_path / "inventory.csv"
    source.write_bytes(b"name,quantity\nWidget,3\n")

    page.set_content("""
        <label for="upload">Inventory file</label>
        <input id="upload" type="file" accept=".csv">
        <output role="status">No file selected</output>
        <pre data-testid="preview"></pre>
        <script>
            const input = document.querySelector('input');
            input.onchange = async () => {
                const file = input.files[0];
                if (!file) {
                    document.querySelector('output').textContent =
                        'No file selected';
                    document.querySelector('pre').textContent = '';
                    return;
                }
                document.querySelector('pre').textContent =
                    await file.text();
                document.querySelector('output').textContent =
                    'Loaded: ' + file.name;
            };
        </script>
    """)

    upload = page.get_by_label("Inventory file")
    status = page.get_by_role("status")
    preview = page.get_by_test_id("preview")

    expect(status).to_have_text("No file selected")

    upload.set_input_files(source)

    expect(status).to_have_text("Loaded: inventory.csv")
    expect(preview).to_have_text(
        "name,quantity Widget,3"
    )

    assert upload.evaluate(
        "(input) => input.files[0].size"
    ) == source.stat().st_size

    assert preview.text_content() == source.read_text(
        encoding="utf-8"
    )

    upload.set_input_files([])

    expect(status).to_have_text("No file selected")
    expect(preview).to_be_empty()

    assert upload.evaluate(
        "(input) => input.files.length"
    ) == 0


def test_dynamic_file_chooser_selects_synthetic_attachment(
    page: Page,
):
    page.set_content("""
        <button type="button">Attach report</button>
        <input type="file" hidden>
        <output role="status">No attachment</output>
        <pre data-testid="attachment"></pre>
        <script>
            const input = document.querySelector('input');

            document.querySelector('button').onclick = () => {
                input.click();
            };

            input.onchange = async () => {
                const file = input.files[0];
                document.querySelector('pre').textContent =
                    await file.text();
                document.querySelector('output').textContent =
                    file.name + ': ' + file.size + ' bytes';
            };
        </script>
    """)

    payload = b"Synthetic QA report"

    with page.expect_file_chooser(timeout=5000) as chooser_info:
        page.get_by_role(
            "button", name="Attach report"
        ).click()

    chooser = chooser_info.value

    assert not chooser.is_multiple()

    chooser.set_files({
        "name": "report.txt",
        "mimeType": "text/plain",
        "buffer": payload,
    })

    expect(page.get_by_role("status")).to_have_text(
        f"report.txt: {len(payload)} bytes"
    )

    expect(page.get_by_test_id("attachment")).to_have_text(
        payload.decode("utf-8")
    )


def test_download_preserves_filename_and_exact_content(
    page: Page, tmp_path: Path,
):
    page.set_content("""
        <button type="button">Export inventory</button>
        <script>
            document.querySelector('button').onclick = () => {
                const csv = 'name,quantity\\nWidget,3\\n';
                const blob = new Blob(
                    [csv], {type: 'text/csv'}
                );
                const url = URL.createObjectURL(blob);
                const link = document.createElement('a');

                link.href = url;
                link.download = 'inventory.csv';
                document.body.appendChild(link);
                link.click();
                link.remove();
            };
        </script>
    """)

    with page.expect_download(timeout=5000) as download_info:
        page.get_by_role(
            "button", name="Export inventory"
        ).click()

    download = download_info.value

    try:
        assert download.suggested_filename == "inventory.csv"
        assert download.failure() is None

        destination = tmp_path / "downloaded-inventory.csv"
        download.save_as(destination)

        assert destination.is_file()
        assert destination.read_bytes() == (
            b"name,quantity\nWidget,3\n"
        )

    finally:
        download.delete()


def test_drag_and_drop_moves_task_to_completed_state(
    page: Page,
):
    page.set_content("""
        <style>
            section {
                display: inline-block;
                vertical-align: top;
                width: 240px;
                min-height: 140px;
                padding: 20px;
                margin: 10px;
                border: 1px solid black;
            }

            li {
                padding: 12px;
                background: lightgray;
            }
        </style>

        <section aria-label="Pending">
            <ul id="pending">
                <li id="task" draggable="true">
                    Review inventory
                </li>
            </ul>
        </section>

        <section aria-label="Completed" id="destination">
            <ul id="completed"></ul>
        </section>

        <output role="status">Task pending</output>

        <script>
            const task = document.querySelector('#task');
            const destination =
                document.querySelector('#destination');

            task.addEventListener('dragstart', event => {
                event.dataTransfer.setData('text/plain', task.id);
            });

            destination.addEventListener('dragover', event => {
                event.preventDefault();
            });

            destination.addEventListener('drop', event => {
                event.preventDefault();

                const id =
                    event.dataTransfer.getData('text/plain');

                if (id === task.id) {
                    document.querySelector('#completed')
                        .appendChild(task);

                    document.querySelector('output')
                        .textContent = 'Task completed';
                }
            });
        </script>
    """)

    pending = page.get_by_role("region", name="Pending")
    completed = page.get_by_role("region", name="Completed")
    task = pending.get_by_role("listitem")

    expect(task).to_have_text("Review inventory")
    expect(completed.get_by_role("listitem")).to_have_count(0)

    task.drag_to(completed, timeout=5000)

    expect(pending.get_by_role("listitem")).to_have_count(0)

    expect(completed.get_by_role("listitem")).to_have_count(1)
    expect(completed.get_by_role("listitem")).to_have_text(
        "Review inventory"
    )

    expect(page.get_by_role("status")).to_have_text(
        "Task completed"
    )
