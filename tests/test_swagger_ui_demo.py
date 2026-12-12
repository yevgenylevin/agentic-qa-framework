
from pathlib import Path

import pytest

from exercises.api_testing import swagger_ui_demo
from exercises.file_handling.yaml_strict_parser import (
    parse_configuration,
)


@pytest.fixture
def assets_directory(tmp_path):
    assets = tmp_path / "swagger-assets"
    assets.mkdir()

    (assets / "swagger-ui.css").write_text(
        "body { color: black; }",
        encoding="utf-8",
    )

    (assets / "swagger-ui-bundle.js").write_text(
        "// Simulated Swagger UI asset",
        encoding="utf-8",
    )

    return assets


@pytest.fixture
def app(assets_directory):
    return swagger_ui_demo.create_swagger_app(
        assets_directory
    )


@pytest.fixture
def client(app):
    return app.test_client()


def test_default_assets_directory():
    repository_root = Path(__file__).resolve().parents[1]

    expected = (
        repository_root
        / "tools"
        / "swagger"
        / "node_modules"
        / "swagger-ui-dist"
    )

    assert (
        swagger_ui_demo.DEFAULT_ASSETS_DIRECTORY
        == expected
    )


def test_default_asset_discovery(
    assets_directory,
    monkeypatch,
):
    monkeypatch.setattr(
        swagger_ui_demo,
        "DEFAULT_ASSETS_DIRECTORY",
        assets_directory,
    )

    app = swagger_ui_demo.create_swagger_app()

    with app.test_client() as client:
        assert client.get("/docs").status_code == 200


def test_documentation_page(client):
    response = client.get("/docs")

    assert response.status_code == 200
    assert response.mimetype == "text/html"

    html = response.get_data(as_text=True)

    assert "QA Training API - Swagger UI" in html
    assert 'id="swagger-ui"' in html
    assert "SwaggerUIBundle" in html


def test_documentation_uses_local_assets(client):
    html = client.get("/docs").get_data(as_text=True)

    assert "/swagger-assets/swagger-ui.css" in html
    assert "/swagger-assets/swagger-ui-bundle.js" in html
    assert 'url: "/openapi.yaml"' in html
    assert "validatorUrl: null" in html


def test_openapi_specification_endpoint(client):
    response = client.get("/openapi.yaml")

    assert response.status_code == 200
    assert response.mimetype == "application/yaml"

    expected = swagger_ui_demo.SPECIFICATION_PATH.read_bytes()

    assert response.data == expected

    specification = parse_configuration(
        response.get_data(as_text=True)
    )

    assert specification["openapi"] == "3.1.0"


@pytest.mark.parametrize(
    "filename",
    [
        "swagger-ui.css",
        "swagger-ui-bundle.js",
    ],
)
def test_static_asset_serving(
    client,
    assets_directory,
    filename,
):
    response = client.get(
        f"/swagger-assets/{filename}"
    )

    assert response.status_code == 200

    assert response.data == (
        assets_directory / filename
    ).read_bytes()


def test_unknown_asset_returns_404(client):
    response = client.get(
        "/swagger-assets/nonexistent.js"
    )

    assert response.status_code == 404


def test_asset_path_traversal_is_rejected(
    client,
    assets_directory,
):
    outside_file = (
        assets_directory.parent / "outside.txt"
    )

    outside_file.write_text(
        "Private test content",
        encoding="utf-8",
    )

    response = client.get(
        "/swagger-assets/../outside.txt"
    )

    assert response.status_code == 404
    assert b"Private test content" not in response.data


@pytest.mark.parametrize(
    "filename",
    [
        "swagger-ui.css",
        "swagger-ui-bundle.js",
    ],
)
def test_missing_required_asset(
    assets_directory,
    filename,
):
    (assets_directory / filename).unlink()

    with pytest.raises(FileNotFoundError) as error:
        swagger_ui_demo.create_swagger_app(
            assets_directory
        )

    message = str(error.value)

    assert filename in message
    assert "npm ci --prefix tools/swagger" in message


def test_missing_assets_directory(tmp_path):
    missing_directory = tmp_path / "nonexistent"

    with pytest.raises(FileNotFoundError) as error:
        swagger_ui_demo.create_swagger_app(
            missing_directory
        )

    message = str(error.value)

    assert "swagger-ui.css" in message
    assert "swagger-ui-bundle.js" in message


def test_missing_specification(
    assets_directory,
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(
        swagger_ui_demo,
        "SPECIFICATION_PATH",
        tmp_path / "missing.yaml",
    )

    with pytest.raises(
        FileNotFoundError,
        match="OpenAPI specification not found",
    ):
        swagger_ui_demo.create_swagger_app(
            assets_directory
        )


def test_existing_health_endpoint_is_preserved(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_existing_crud_endpoints_are_preserved(client):
    response = client.post(
        "/items",
        json={
            "name": "Swagger Test",
            "quantity": 5,
            "status": "active",
        },
    )

    assert response.status_code == 201

    item_id = response.get_json()["id"]

    response = client.get(f"/items/{item_id}")

    assert response.status_code == 200
    assert response.get_json()["quantity"] == 5

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204


def test_application_instances_are_isolated(
    assets_directory,
):
    first = swagger_ui_demo.create_swagger_app(
        assets_directory
    )

    second = swagger_ui_demo.create_swagger_app(
        assets_directory
    )

    with first.test_client() as client:
        response = client.post(
            "/items",
            json={
                "name": "Isolated Item",
                "quantity": 1,
                "status": "active",
            },
        )

        assert response.status_code == 201

    with second.test_client() as client:
        response = client.get("/items")

        assert response.status_code == 200
        assert response.get_json() == []
