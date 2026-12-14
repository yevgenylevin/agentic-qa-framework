from pathlib import Path

import pytest
from playwright.sync_api import expect

from exercises.file_handling.yaml_strict_parser import (
    parse_configuration,
)


DATASET_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "ui_quantity_cases.yaml"
)


def load_cases():
    dataset = parse_configuration(
        DATASET_PATH.read_text(encoding="utf-8-sig")
    )

    assert isinstance(dataset, dict)
    assert set(dataset) == {"cases"}

    cases = dataset["cases"]

    assert isinstance(cases, list)
    assert cases

    seen_ids = set()

    for case in cases:
        assert isinstance(case, dict)
        assert set(case) == {
            "id", "quantity", "expected"
        }

        assert all(
            isinstance(value, str)
            for value in case.values()
        )

        assert case["id"]
        assert case["expected"]
        assert case["id"] not in seen_ids

        seen_ids.add(case["id"])

    return cases


CASES = load_cases()


@pytest.fixture
def quantity_page(page):
    page.set_content("""
        <form novalidate>
            <label for="quantity">Quantity</label>

            <input id="quantity" type="text">

            <button type="submit">Add inventory</button>

            <output role="status">Ready</output>

            <ul aria-label="Accepted inventory"></ul>
        </form>

        <script>
            const form = document.querySelector("form");
            const input = document.querySelector("#quantity");
            const status = document.querySelector("output");
            const inventory = document.querySelector("ul");

            form.addEventListener("submit", event => {
                event.preventDefault();

                const raw = input.value.trim();

                if (!raw) {
                    status.textContent = "Quantity is required";
                    return;
                }

                if (!/^-?\\d+$/.test(raw)) {
                    status.textContent =
                        "Quantity must be a whole number";
                    return;
                }

                const quantity = Number(raw);

                if (quantity < 1 || quantity > 100) {
                    status.textContent =
                        "Quantity must be between 1 and 100";
                    return;
                }

                const item = document.createElement("li");
                item.textContent = String(quantity);
                inventory.append(item);

                status.textContent = `Accepted: ${quantity}`;
            });
        </script>
    """)

    return page


@pytest.mark.parametrize(
    "case",
    CASES,
    ids=lambda case: case["id"],
)
def test_inventory_quantity_validation(quantity_page, case):
    page = quantity_page

    quantity = page.get_by_label(
        "Quantity", exact=True
    )

    status = page.get_by_role("status")

    inventory = page.get_by_role(
        "list", name="Accepted inventory"
    ).get_by_role("listitem")

    expect(status).to_have_text("Ready")
    expect(inventory).to_have_count(0)

    quantity.fill(case["quantity"])

    page.get_by_role(
        "button", name="Add inventory"
    ).click()

    expect(status).to_have_text(case["expected"])

    if case["expected"].startswith("Accepted:"):
        expect(inventory).to_have_text(
            [case["quantity"]]
        )
    else:
        expect(inventory).to_have_count(0)
