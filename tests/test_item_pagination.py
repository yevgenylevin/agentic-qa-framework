import pytest

from exercises.api_testing.service import create_app


PAGE_PATH = "/items/paginated"


def _seed_items(client, count):
    expected = []
    for item_id in range(1, count + 1):
        fields = {
            "name": f"Seed item {item_id}",
            "quantity": item_id * 3,
            "status": "active" if item_id % 2 else "draft",
        }
        response = client.post("/items", json=fields)
        assert response.status_code == 201
        expected.append({"id": item_id, **fields})
    return expected


def _read_page(client, validator, params=None):
    return validator.assert_response(
        client.get(PAGE_PATH, params=params),
        path=PAGE_PATH,
        method="get",
        expected_status=200,
    )


@pytest.fixture
def catalog(crud_client):
    records = {}
    for item_id, (name, quantity, status) in enumerate([
        ("Zulu Stra\u00dfe", 10, "archived"),
        ("apple", 2, "archived-pending"),
        ("Apple", 2, "archived"),
        ("Stra\u00dfe sign", 0, "archived"),
        ("Stra\u00dfe Case", 2, "Archived"),
        ("apple Fan", 1_000_000_000, "archived"),
        ("alpha", 1_000_000_001, "archived"),
        ("Stra\u00dfe Case", 2, "archived"),
    ], start=1):
        fields = {"name": name, "quantity": quantity, "status": status}
        assert crud_client.post("/items", json=fields).status_code == 201
        records[item_id] = {"id": item_id, **fields}
    return records


def test_default_page_returns_first_ten_items(crud_client, openapi_validator):
    expected = _seed_items(crud_client, 12)

    assert _read_page(crud_client, openapi_validator) == {
        "items": expected[:10],
        "page": 1,
        "limit": 10,
        "total": 12,
        "total_pages": 2,
        "has_next": True,
        "has_previous": False,
    }


def test_empty_collection_has_no_pages_at_default_and_max_bounds(
    crud_client, openapi_validator
):
    for params, page, limit, has_previous in (
        (None, 1, 10, False),
        ({"page": 1_000_000, "limit": 100}, 1_000_000, 100, True),
    ):
        assert _read_page(crud_client, openapi_validator, params) == {
            "items": [],
            "page": page,
            "limit": limit,
            "total": 0,
            "total_pages": 0,
            "has_next": False,
            "has_previous": has_previous,
        }


def test_minimum_limit_preserves_exact_multiple_page_count(crud_client, openapi_validator):
    expected = _seed_items(crud_client, 2)

    assert _read_page(crud_client, openapi_validator, {"limit": 1, "page": 2}) == {
        "items": [expected[1]],
        "page": 2,
        "limit": 1,
        "total": 2,
        "total_pages": 2,
        "has_next": False,
        "has_previous": True,
    }


def test_live_traversal_matches_independent_records_and_unpaginated_list(
    crud_client, openapi_validator
):
    seeded = _seed_items(crud_client, 9)
    for deleted_id in (2, 5):
        assert crud_client.delete(f"/items/{deleted_id}").status_code == 204

    expected = [seeded[index] for index in (0, 2, 3, 5, 6, 7, 8)]
    collected = []
    for page, page_items, has_next, has_previous in (
        (1, expected[:3], True, False),
        (2, expected[3:6], True, True),
        (3, expected[6:], False, True),
        (4, [], False, True),
    ):
        result = _read_page(crud_client, openapi_validator, {"page": page, "limit": 3})
        assert result == {
            "items": page_items,
            "page": page,
            "limit": 3,
            "total": 7,
            "total_pages": 3,
            "has_next": has_next,
            "has_previous": has_previous,
        }
        collected.extend(result["items"])

    unpaginated = openapi_validator.assert_response(
        crud_client.get("/items"), path="/items", method="get", expected_status=200
    )
    assert collected == expected == unpaginated


def test_duplicate_query_parameter_returns_documented_error(crud_client, openapi_validator):
    response = crud_client.get(PAGE_PATH, params=[("page", 1), ("page", 2)])

    assert openapi_validator.assert_response(
        response, path=PAGE_PATH, method="get", expected_status=400
    ) == {
        "error": {"code": "invalid_query", "message": "page must be a single integer from 1 to 1000000."},
    }


@pytest.mark.parametrize(
    "query",
    [
        pytest.param({"page": ""}, id="empty"),
        pytest.param("limit", id="missing-value"),
        pytest.param({"page": "-1"}, id="negative"),
        pytest.param({"page": "+1"}, id="explicit-sign"),
        pytest.param({"page": " 1"}, id="whitespace"),
        pytest.param({"page": "1.0"}, id="fractional-notation"),
        pytest.param({"page": "1e2"}, id="exponent-notation"),
        pytest.param({"page": "one"}, id="text"),
        pytest.param({"page": "\u0661"}, id="non-ascii-digit"),
        pytest.param({"page": "0"}, id="page-below-minimum"),
        pytest.param({"page": "1000001"}, id="page-above-maximum"),
        pytest.param({"limit": "0"}, id="limit-below-minimum"),
        pytest.param({"limit": "101"}, id="limit-above-maximum"),
        pytest.param({"limit": ["1", "1"]}, id="identical-duplicate-limit"),
        pytest.param({"page": "1", "category": "office"}, id="unknown-key"),
        pytest.param({"page": "9" * 5000}, id="excessively-large"),
        pytest.param({"status": " \t"}, id="blank-status"),
        pytest.param({"name": ""}, id="empty-name"),
        pytest.param({"status": ["archived", "Archived"]}, id="duplicate-status"),
        pytest.param({"min_quantity": "-1"}, id="negative-min-quantity"),
        pytest.param({"min_quantity": "1.5"}, id="fractional-min-quantity"),
        pytest.param({"max_quantity": ""}, id="empty-max-quantity"),
        pytest.param({"max_quantity": "1000000001"}, id="max-quantity-above-limit"),
        pytest.param({"max_quantity": "9" * 5000}, id="excessively-large-max-quantity"),
        pytest.param({"min_quantity": ["0", "1"]}, id="duplicate-min-quantity"),
        pytest.param({"sort": "owner"}, id="unsupported-sort"),
        pytest.param({"sort": ""}, id="empty-sort"),
        pytest.param({"sort": ["name", "name"]}, id="duplicate-sort"),
        pytest.param({"order": "DESC"}, id="unsupported-order"),
        pytest.param({"order": ""}, id="empty-order"),
        pytest.param({"order": ["asc", "desc"]}, id="duplicate-order"),
    ],
)
def test_invalid_pagination_parameters_return_structured_error(query):
    response = create_app().test_client().get(PAGE_PATH, query_string=query)

    assert response.status_code == 400
    payload = response.get_json()
    assert set(payload) == {"error"}
    assert set(payload["error"]) == {"code", "message"}
    assert payload["error"]["code"] == "invalid_query"
    assert payload["error"]["message"]


def test_long_leading_zero_prefix_is_safe_and_preserves_value():
    response = create_app().test_client().get(
        PAGE_PATH, query_string={"page": "0" * 5000 + "1", "limit": "001"}
    )

    assert response.status_code == 200
    assert response.get_json() == {
        "items": [],
        "page": 1,
        "limit": 1,
        "total": 0,
        "total_pages": 0,
        "has_next": False,
        "has_previous": False,
    }


@pytest.mark.parametrize(
    ("filters", "expected_ids"),
    [
        pytest.param({"status": "archived"}, [1, 3, 4, 6, 7, 8], id="exact-status"),
        pytest.param({"name": "STRASSE"}, [1, 4, 5, 8], id="unicode-name-substring"),
        pytest.param({"max_quantity": 0}, [4], id="inclusive-zero-maximum"),
        pytest.param(
            {"min_quantity": 1_000_000_000, "max_quantity": 1_000_000_000},
            [6],
            id="inclusive-upper-bound",
        ),
        pytest.param({"status": "unmatched"}, [], id="empty-result"),
    ],
)
def test_item_filters_return_matching_records_and_totals(
    crud_client, openapi_validator, catalog, filters, expected_ids
):
    assert _read_page(crud_client, openapi_validator, filters) == {
        "items": [catalog[item_id] for item_id in expected_ids],
        "page": 1,
        "limit": 10,
        "total": len(expected_ids),
        "total_pages": 1 if expected_ids else 0,
        "has_next": False,
        "has_previous": False,
    }


@pytest.mark.parametrize(
    ("sort_field", "ascending", "descending"),
    [
        ("id", [1, 2, 3, 4, 5, 6, 7, 8], [8, 7, 6, 5, 4, 3, 2, 1]),
        ("quantity", [4, 2, 3, 5, 8, 1, 6, 7], [7, 6, 1, 2, 3, 5, 8, 4]),
        ("name", [3, 5, 8, 4, 1, 7, 2, 6], [6, 2, 7, 1, 4, 5, 8, 3]),
        ("status", [5, 1, 3, 4, 6, 7, 8, 2], [2, 1, 3, 4, 6, 7, 8, 5]),
    ],
)
def test_item_sort_uses_ascending_id_on_primary_ties_in_both_directions(
    crud_client, openapi_validator, catalog, sort_field, ascending, descending
):
    for order, expected_ids in (("asc", ascending), ("desc", descending)):
        result = _read_page(
            crud_client, openapi_validator, {"sort": sort_field, "order": order}
        )
        assert result["items"] == [catalog[item_id] for item_id in expected_ids]


def test_filtered_sorted_traversal_and_unpaginated_collection(
    crud_client, openapi_validator, catalog
):
    filters = {
        "status": "archived", "name": "STRASSE", "min_quantity": 0, "max_quantity": 2,
        "sort": "quantity", "order": "desc", "limit": 1,
    }
    expected = [catalog[8], catalog[4]]
    collected = []
    for page, page_items, has_next, has_previous in (
        (1, expected[:1], True, False),
        (2, expected[1:], False, True),
        (3, [], False, True),
    ):
        result = _read_page(crud_client, openapi_validator, {**filters, "page": page})
        assert result == {
            "items": page_items,
            "page": page,
            "limit": 1,
            "total": 2,
            "total_pages": 2,
            "has_next": has_next,
            "has_previous": has_previous,
        }
        collected.extend(result["items"])

    assert collected == expected
    assert openapi_validator.assert_response(
        crud_client.get("/items"), path="/items", method="get", expected_status=200
    ) == list(catalog.values())


def test_inverted_quantity_range_returns_documented_error(crud_client, openapi_validator):
    response = crud_client.get(PAGE_PATH, params={"min_quantity": 1, "max_quantity": 0})

    assert openapi_validator.assert_response(
        response, path=PAGE_PATH, method="get", expected_status=400,
    ) == {
        "error": {"code": "invalid_query", "message": "min_quantity must not exceed max_quantity."},
    }


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"status": "draft"}, id="status-transition"),
        pytest.param({"quantity": 11}, id="quantity-transition"),
    ],
)
def test_filtered_pages_shrink_after_update_and_delete(
    crud_client, openapi_validator, changes
):
    notebook = {
        "id": 1,
        "name": "Notebook",
        "quantity": 5,
        "status": "active",
    }
    planner = {
        "id": 2,
        "name": "Planner",
        "quantity": 8,
        "status": "active",
    }
    folder = {
        "id": 3,
        "name": "Folder",
        "quantity": 20,
        "status": "active",
    }

    for record in (notebook, planner, folder):
        payload = {
            key: value
            for key, value in record.items()
            if key != "id"
        }
        response = crud_client.post("/items", json=payload)
        assert openapi_validator.assert_response(
            response,
            path="/items",
            method="POST",
            expected_status=201,
        ) == record

    filters = {
        "status": "active",
        "min_quantity": 1,
        "max_quantity": 10,
        "sort": "id",
        "order": "asc",
        "limit": 1,
    }

    assert _read_page(
        crud_client, openapi_validator, {**filters, "page": 1}
    ) == {
        "items": [notebook],
        "page": 1,
        "limit": 1,
        "total": 2,
        "total_pages": 2,
        "has_next": True,
        "has_previous": False,
    }

    assert _read_page(
        crud_client, openapi_validator, {**filters, "page": 2}
    ) == {
        "items": [planner],
        "page": 2,
        "limit": 1,
        "total": 2,
        "total_pages": 2,
        "has_next": False,
        "has_previous": True,
    }

    updated = {**notebook, **changes}

    assert openapi_validator.assert_response(
        crud_client.patch("/items/1", json=changes),
        path="/items/{item_id}",
        method="PATCH",
        expected_status=200,
    ) == updated

    assert _read_page(
        crud_client, openapi_validator, {**filters, "page": 1}
    ) == {
        "items": [planner],
        "page": 1,
        "limit": 1,
        "total": 1,
        "total_pages": 1,
        "has_next": False,
        "has_previous": False,
    }

    assert _read_page(
        crud_client, openapi_validator, {**filters, "page": 2}
    ) == {
        "items": [],
        "page": 2,
        "limit": 1,
        "total": 1,
        "total_pages": 1,
        "has_next": False,
        "has_previous": True,
    }

    assert openapi_validator.assert_response(
        crud_client.delete("/items/2"),
        path="/items/{item_id}",
        method="DELETE",
        expected_status=204,
    ) is None

    assert _read_page(
        crud_client, openapi_validator, {**filters, "page": 1}
    ) == {
        "items": [],
        "page": 1,
        "limit": 1,
        "total": 0,
        "total_pages": 0,
        "has_next": False,
        "has_previous": False,
    }

    assert openapi_validator.assert_response(
        crud_client.get("/items"),
        path="/items",
        method="GET",
        expected_status=200,
    ) == [updated, folder]
