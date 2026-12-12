# Agentic QA Framework

A practical QA automation and agentic AI engineering project combining traditional software testing with specialized AI agents.

## Project objectives

- UI automation using Python, Pytest and Playwright.
- REST API testing and database validation.
- Specialized AI agents for test planning, execution and failure analysis.
- Automated defect reporting.
- Docker-based testing environments.
- CI/CD integration using GitHub Actions.

## Technology stack

- Python 3.12
- Pytest
- Playwright
- VS Code
- Git and GitHub

## Running tests

```powershell
python -m pytest -v
```


## API documentation and contract testing

The project includes an OpenAPI 3.1 specification,
automated contract validation and optional interactive
Swagger UI tooling.

- [OpenAPI specification](exercises/api_testing/openapi.yaml)
- [Swagger UI installation and usage](tools/swagger/README.md)

Swagger UI dependencies are isolated from the core
Python framework. The automated OpenAPI and launcher
regression tests do not require npm dependencies.


### Practical API testing tools

The repository includes reusable assets for independent API
exploration and integration testing:

- [Postman API testing](tools/postman/README.md) - portable
  collection and local environment, containing 12 requests
  and 54 automated test definitions.
- [cURL API testing](tools/curl/README.md) - command-line
  HTTP inspection, CRUD operations, negative testing and
  exit-code diagnostics.

These tools complement the primary Python regression suite
without introducing additional framework dependencies.


### Local API authorization

`POST /auth/token` authenticates synthetic users with Basic credentials
and issues a JWT. The protected resource endpoints use that JWT as a
Bearer token and resolve the caller's identity and roles on the server.
The resources start with owners 101, 303 and 202 for IDs 1, 2 and 3,
respectively. Each Flask app instance has its own set of resources.

- `GET /auth/resources/<id>` returns `200` with `id`, `owner_id` and
  `name`. Viewers can read their own resources and administrators can
  read any resource.
- `DELETE /auth/resources/<id>` returns `204` with an empty body after
  an administrator deletes a resource.
- Missing, invalid or ambiguous authentication returns `401` with a
  Bearer challenge before the app looks up the resource.
- A caller without permission receives `403` with the `forbidden` JSON
  error envelope and no authentication challenge. The app checks the
  delete permission before looking up the resource.

The deliberate training contract exposes the difference between a
foreign resource and a missing one on reads by viewers. An existing
resource owned by someone else returns `403`. A missing resource returns
`404` with the `not_found` JSON error envelope. An administrator also
receives `404` when trying to delete a missing resource.

### Authenticated HTTP client transport

`HttpClient` requires HTTPS and `verify_ssl=True` when it uses a Basic,
Bearer, or API-key authentication strategy. Controlled local tests can set
`allow_insecure_loopback=True` in the constructor or `api.allow_insecure_loopback:
true` in YAML to allow HTTP to a literal loopback IP such as `127.0.0.1`
or `[::1]`. The option defaults to false and does not allow hostnames.
Configure authentication using credential names and supply their values
through the existing environment or `.env` loader.

Strategy-authenticated clients disable Requests' environment settings,
including proxy, CA bundle and netrc discovery. They reject sessions with
explicit proxies and block caller headers that conflict with authentication
or override the request host. They return redirect responses without
following them and remove strategy headers from Requests' prepared follow-up.
These guarantees apply to configured strategies. Legacy clients that
manually supply credential headers keep their existing transport behavior.

Authenticated transport failures use the client's safe exception messages
and omit the underlying Requests error from ordinary tracebacks. Prepared
requests still carry credentials, and successful token issuance responses
contain a JWT. Keep credentials out of URLs because server access logs can
record them. Debugger inspection, traceback locals, custom hooks and
low-level wire logs can still expose sensitive data.


## Project status

Under active development.
