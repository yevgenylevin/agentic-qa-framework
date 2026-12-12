
# Swagger UI — Optional API Documentation Tool

## Purpose

Swagger UI provides interactive exploration of the QA
Training API using the project's OpenAPI 3.1 specification.

This tooling is optional and is isolated from the core
Python automation framework.

## Prerequisites

- Python 3.12
- Installed Python project requirements
- Node.js and npm

Node.js and npm are required only for interactive Swagger UI.

## Installation

Run from the repository root:

```bash
python -m pip install -r requirements.txt
npm ci --prefix tools/swagger --ignore-scripts
```

On Windows, use `npm.cmd` instead of `npm` if required
by PowerShell execution policy.

Swagger UI is pinned to version 5.36.0.
The committed package-lock.json provides reproducible
dependency installation.

The generated node_modules directory is excluded from Git.

## Launch

From the repository root:

```bash
python -m exercises.api_testing.swagger_ui_demo
```

Open http://127.0.0.1:5000/docs in a browser.

To use a different port:

```bash
python -m exercises.api_testing.swagger_ui_demo --port 5050
```

The launcher binds to localhost and is intended for
local development and QA exploration, not production use.

## API Specification

The authoritative OpenAPI document is located at:

`exercises/api_testing/openapi.yaml`

Validate it with:

```bash
openapi-spec-validator exercises/api_testing/openapi.yaml
```

The specification describes all six item CRUD operations,
request schemas, response schemas, path parameters,
response headers and error contracts.

## Architecture

- Swagger assets are served locally.
- No external CDN is required.
- External Swagger specification validation is disabled.
- The existing Flask API implementation remains unchanged.
- The documentation launcher creates an isolated API instance.
- API data is stored in memory and resets on server restart.
- Node.js dependencies are isolated under tools/swagger.

## Automated Verification

```bash
python -m pytest tests/test_openapi_specification.py tests/test_swagger_ui_demo.py -q
```

These tests do not require installed npm assets.

They verify specification compliance, schemas, examples,
error contracts, launcher behavior, asset serving,
failure handling and application isolation.

Actual browser rendering is verified separately.

## Troubleshooting

If Swagger UI assets are missing, run:

```bash
npm ci --prefix tools/swagger --ignore-scripts
```

If the default port is occupied, select another port
using the --port argument.

If the specification changes while the server is running,
refresh the browser to reload the documentation.
