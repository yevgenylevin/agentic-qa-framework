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
        pytest.param({"page": "1", "sort": "id"}, id="unknown-key"),
        pytest.param({"page": "9" * 5000}, id="excessively-large"),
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
