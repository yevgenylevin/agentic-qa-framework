
import argparse
from pathlib import Path

from flask import Flask, Response, send_file, send_from_directory

from exercises.api_testing.service import create_app


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_ASSETS_DIRECTORY = (
    REPOSITORY_ROOT
    / "tools"
    / "swagger"
    / "node_modules"
    / "swagger-ui-dist"
)

SPECIFICATION_PATH = Path(__file__).resolve().with_name(
    "openapi.yaml"
)

REQUIRED_ASSETS = (
    "swagger-ui.css",
    "swagger-ui-bundle.js",
)


SWAGGER_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1">
    <title>QA Training API - Swagger UI</title>
    <link rel="stylesheet"
          href="/swagger-assets/swagger-ui.css">
</head>
<body>
    <div id="swagger-ui"></div>

    <script src="/swagger-assets/swagger-ui-bundle.js"></script>
    <script>
        SwaggerUIBundle({
            url: "/openapi.yaml",
            dom_id: "#swagger-ui",
            validatorUrl: null,
            displayOperationId: true,
            displayRequestDuration: true,
            deepLinking: true
        });
    </script>
</body>
</html>
"""


def create_swagger_app(
    assets_directory: Path | None = None,
) -> Flask:
    if assets_directory is None:
        assets_directory = DEFAULT_ASSETS_DIRECTORY

    assets_directory = assets_directory.resolve()

    missing_assets = [
        filename
        for filename in REQUIRED_ASSETS
        if not (assets_directory / filename).is_file()
    ]

    if missing_assets:
        raise FileNotFoundError(
            f"Missing Swagger UI assets: "
            f"{', '.join(missing_assets)}. "
            f"Directory: {assets_directory}. "
            "Run 'npm ci --prefix tools/swagger "
            "--ignore-scripts' from the repository root."
        )

    if not SPECIFICATION_PATH.is_file():
        raise FileNotFoundError(
            f"OpenAPI specification not found: "
            f"{SPECIFICATION_PATH}"
        )

    app = create_app()

    @app.get("/docs")
    def swagger_ui():
        return Response(
            SWAGGER_HTML,
            mimetype="text/html",
        )

    @app.get("/openapi.yaml")
    def openapi_specification():
        return send_file(
            SPECIFICATION_PATH,
            mimetype="application/yaml",
        )

    @app.get("/swagger-assets/<path:filename>")
    def swagger_assets(filename: str):
        return send_from_directory(
            assets_directory,
            filename,
        )

    return app


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Launch the QA API with local Swagger UI."
    )

    parser.add_argument(
        "--assets",
        type=Path,
        default=None,
        help="Override the default Swagger UI assets directory.",
    )

    parser.add_argument(
        "--port",
        type=int,
        default=5000,
        help="Local server port (default: 5000).",
    )

    args = parser.parse_args()

    if not 1 <= args.port <= 65535:
        parser.error("Port must be between 1 and 65535.")

    try:
        app = create_swagger_app(args.assets)
    except FileNotFoundError as error:
        parser.exit(1, f"Error: {error}\n")

    app.run(
        host="127.0.0.1",
        port=args.port,
        debug=False,
    )


if __name__ == "__main__":
    main()
