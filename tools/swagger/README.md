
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

The specification describes six public item CRUD operations and eight
authentication and authorization operations, including their request and
response schemas, path parameters, response headers and error contracts.

## Authorize requests

Open **Authorize** in the local Swagger UI and enter synthetic local
credentials for the scheme used by the operation.

| Scheme | Input and operation |
|---|---|
| `BasicAuth` | Username and password for `GET /auth/basic/me` or `POST /auth/token`. |
| `ApiKeyAuth` | Raw API key for `GET /auth/api-key/me`. Swagger sends it as `X-API-Key`. |
| `StaticBearerAuth` | Raw static token for `GET /auth/bearer/me`. Swagger adds the `Bearer` prefix. |
| `JwtBearerAuth` | Raw JWT for identity, protected resources and revocation. Swagger adds the `Bearer` prefix. |

1. Authorize `BasicAuth`, then use **Try it out** and **Execute** on
   `POST /auth/token`. Copy the `access_token` from the `200` response.
2. Authorize `JwtBearerAuth` with that token. Execute `GET /auth/jwt/me`
   and, with viewer `101`, `GET /auth/resources/1`. `DELETE` on that same
   resource should return `403` for the viewer.
3. Execute `POST /auth/token/revoke` with the JWT. A subsequent
   `GET /auth/jwt/me` should return `401`. Use **Logout** in **Authorize**
   to clear each configured scheme.

The pinned Swagger UI has authorization persistence disabled by default,
and the launcher uses that default. Enter credentials only in the local
session. Swagger displays successful token responses and can display
generated requests containing credentials. Keep them out of screenshots,
logs and shared clipboard tools. Clear the clipboard after use.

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
