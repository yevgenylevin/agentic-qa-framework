import json
from collections.abc import Callable
from copy import deepcopy

from flask import Flask, jsonify, request


def _create_app(
    initial_resources: dict[int, dict[str, object]] | None = None,
) -> tuple[Flask, dict[int, dict[str, object]]]:
    app = Flask(__name__)
    resources = deepcopy(initial_resources) if initial_resources else {}
    next_id = max(resources, default=0) + 1

    @app.get("/items")
    def list_items():
        return jsonify(list(resources.values())), 200

    @app.get("/items/<int:item_id>")
    def get_item(item_id: int):
        resource = resources.get(item_id)
        if resource is None:
            return jsonify({"error": "not found"}), 404
        return jsonify(resource), 200

    @app.post("/items")
    def create_item():
        nonlocal next_id
        resource = {**request.get_json(), "id": next_id}
        resources[next_id] = resource
        next_id += 1
        return jsonify(resource), 201

    @app.put("/items/<int:item_id>")
    def replace_item(item_id: int):
        resource = {**request.get_json(), "id": item_id}
        resources[item_id] = resource
        return jsonify(resource), 200

    @app.patch("/items/<int:item_id>")
    def update_item(item_id: int):
        resource = resources.get(item_id)
        if resource is None:
            return jsonify({"error": "not found"}), 404

        payload = request.get_json()
        if payload.get("operation") == "increment":
            field = payload["field"]
            amount = payload["amount"]
            if not isinstance(field, str) or not isinstance(amount, int):
                raise ValueError("Increment requires a field name and integer amount")
            current_value = resource.get(field)
            if not isinstance(current_value, int):
                raise ValueError("Increment requires an integer resource field")
            resource[field] = current_value + amount
        else:
            resource.update(payload)
        return jsonify(resource), 200

    @app.delete("/items/<int:item_id>")
    def delete_item(item_id: int):
        if item_id not in resources:
            return "", 404
        del resources[item_id]
        return "", 204

    return app, resources


def _print_state(label: str, state: object) -> None:
    print(f"{label}:\n{json.dumps(state, indent=2, sort_keys=True)}")


def _assert_status(response, expected_status: int) -> None:
    assert response.status_code == expected_status, (
        f"Expected HTTP {expected_status}, got HTTP {response.status_code}"
    )


def _scenario_repeated_get() -> None:
    initial = {1: {"id": 1, "name": "notebook", "quantity": 3}}
    app, resources = _create_app(initial)
    client = app.test_client()
    before = deepcopy(resources)

    first = client.get("/items/1")
    _assert_status(first, 200)
    assert first.get_json() == initial[1], "First GET returned an unexpected resource"
    _print_state("State after GET #1", resources)

    second = client.get("/items/1")
    _assert_status(second, 200)
    assert second.get_json() == first.get_json(), "Repeated GET responses differ"
    assert resources == before, "GET modified the resource store"
    _print_state("State after GET #2 (unchanged)", resources)


def _scenario_repeated_post() -> None:
    app, resources = _create_app()
    client = app.test_client()

    first = client.post("/items", json={"name": "notebook"})
    _assert_status(first, 201)
    first_resource = first.get_json()
    _print_state("State after POST #1", resources)

    second = client.post("/items", json={"name": "notebook"})
    _assert_status(second, 201)
    second_resource = second.get_json()
    _print_state("State after POST #2", resources)

    assert first_resource["id"] != second_resource["id"], (
        "Repeated POST requests should create distinct resource IDs"
    )
    assert len(resources) == 2, "Expected two separately created resources"
    assert resources[first_resource["id"]] == first_resource
    assert resources[second_resource["id"]] == second_resource


def _scenario_repeated_put() -> None:
    app, resources = _create_app(
        {1: {"id": 1, "name": "old name", "quantity": 1, "status": "draft"}}
    )
    client = app.test_client()
    replacement = {"name": "notebook", "quantity": 5, "status": "active"}
    expected = {"id": 1, **replacement}

    first = client.put("/items/1", json=replacement)
    _assert_status(first, 200)
    assert first.get_json() == expected, "First PUT returned an unexpected resource"
    _print_state("State after PUT #1", resources)

    second = client.put("/items/1", json=replacement)
    _assert_status(second, 200)
    assert second.get_json() == expected, "Second PUT returned an unexpected resource"
    assert resources == {1: expected}, "Repeated PUT changed the final resource state"
    _print_state("State after PUT #2 (same final state)", resources)


def _scenario_idempotent_patch() -> None:
    app, resources = _create_app(
        {1: {"id": 1, "name": "notebook", "quantity": 3, "status": "draft"}}
    )
    client = app.test_client()
    expected = {"id": 1, "name": "notebook", "quantity": 3, "status": "active"}

    first = client.patch("/items/1", json={"status": "active"})
    _assert_status(first, 200)
    assert first.get_json() == expected, "First PATCH did not assign the status"
    _print_state("State after PATCH #1", resources)

    second = client.patch("/items/1", json={"status": "active"})
    _assert_status(second, 200)
    assert second.get_json() == expected, "Second PATCH changed the assigned value"
    assert resources == {1: expected}, "Repeated assignment PATCH changed final state"
    _print_state("State after PATCH #2 (same final state)", resources)


def _scenario_non_idempotent_patch() -> None:
    app, resources = _create_app(
        {1: {"id": 1, "name": "notebook", "quantity": 3}}
    )
    client = app.test_client()
    increment = {"operation": "increment", "field": "quantity", "amount": 2}

    first = client.patch("/items/1", json=increment)
    _assert_status(first, 200)
    assert first.get_json()["quantity"] == 5, "First PATCH did not increment quantity"
    _print_state("State after increment PATCH #1", resources)

    second = client.patch("/items/1", json=increment)
    _assert_status(second, 200)
    assert second.get_json()["quantity"] == 7, "Second PATCH did not increment again"
    assert resources[1]["quantity"] == 7, "Final quantity should reflect both increments"
    _print_state("State after increment PATCH #2 (quantity increased again)", resources)


def _scenario_repeated_delete() -> None:
    app, resources = _create_app({1: {"id": 1, "name": "notebook"}})
    client = app.test_client()

    first = client.delete("/items/1")
    _assert_status(first, 204)
    assert 1 not in resources, "First DELETE did not remove the resource"
    _print_state("State after DELETE #1", resources)

    second = client.delete("/items/1")
    _assert_status(second, 404)
    assert resources == {}, "Repeated DELETE changed the already-empty store"
    _print_state("State after DELETE #2 (still absent)", resources)


def _run_scenario(
    scenario_id: str,
    description: str,
    action: Callable[[], None],
) -> bool:
    print(f"\n{scenario_id}: {description}")
    try:
        action()
    except Exception as error:
        print(f"Result: FAIL ({type(error).__name__}: {error})")
        return False
    print("Result: PASS")
    return True


def main() -> int:
    scenarios = (
        (
            "HM-01",
            "Repeated identical GET requests do not modify state",
            _scenario_repeated_get,
        ),
        (
            "HM-02",
            "Repeated POST requests create separate resources",
            _scenario_repeated_post,
        ),
        (
            "HM-03",
            "Repeated identical PUT requests produce the same state",
            _scenario_repeated_put,
        ),
        (
            "HM-04",
            "PATCH assigning a field value is idempotent",
            _scenario_idempotent_patch,
        ),
        (
            "HM-05",
            "PATCH incrementing a numeric field is non-idempotent",
            _scenario_non_idempotent_patch,
        ),
        (
            "HM-06",
            "Repeated DELETE requests keep the resource absent",
            _scenario_repeated_delete,
        ),
    )
    results = [
        _run_scenario(scenario_id, description, action)
        for scenario_id, description, action in scenarios
    ]

    passed = sum(results)
    failed = len(results) - passed
    print("\n--- Final results ---")
    print(f"Scenarios: {len(results)}")
    print(f"PASS: {passed}")
    print(f"FAIL: {failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
