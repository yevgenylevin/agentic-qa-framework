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

## Defect and risk management

Confirmed defects, significant verification findings and
actionable technical debt are tracked through
[GitHub Issues](https://github.com/yevgenylevin/agentic-qa-framework/issues).

Issue records connect problem investigation, corrective changes,
regression evidence and final acceptance. Historical findings
are explicitly identified as retrospective records.

External application defects remain separate from framework
defects and are not marked fixed solely because characterization
tests pass.

See the [issue management strategy](docs/issue-management.md)
for classification, traceability and closure rules.

## Extending the framework

See the [Framework Extension Guide](docs/framework-extension-guide.md)
for supported extension points, dependency direction, resource
ownership and verification requirements.

## Chapter 6 architecture acceptance

See [Chapter 6 Architecture Acceptance](docs/chapter-6-acceptance.md)
for architecture finding dispositions, verified execution modes,
integration evidence, remaining limitations and subsequent
Docker, CI/CD and agentic execution requirements.

## Automated execution readiness

See [CI/CD and Agentic Execution Readiness](docs/execution-readiness.md)
for supported execution interfaces, structured result consumption
and future automation boundaries.

## Running tests

See [Environment provisioning](docs/environment-provisioning.md) for Windows and
Ubuntu 24.04 WSL2 setup, browser installation, and regression commands.

```powershell
python -m pytest -v
```

### Opt-in QA profiles

```powershell
python -m pytest --qa-profile development --collect-only -q
python -m pytest integration_tests/gad --qa-profile staging --qa-env-file .env.example -n 0 --collect-only -q
```

Select `development`, `staging`, or `production` explicitly with
`--qa-profile`. A selected profile reads the workspace `.env` by default if
it exists. Use `--qa-env-file PATH` to select an existing dotenv file.
Relative paths start at the invocation directory. Without a profile, pytest
keeps its usual behavior and skips the QA dotenv file and ambient QA
overrides.

The existing loader resolves base YAML, selected environment YAML, dotenv,
process environment, and explicit programmatic runtime overrides in that
order. `QA_TIMEOUT` uses seconds in the environment. The resolved browser
timeout and explicit `browser.timeout` runtime overrides use milliseconds.

Suite code can call `get_profile_settings(pytestconfig)` from
`exercises.file_handling.pytest_configuration` to read the frozen requested
settings, and `get_effective_browser_settings(pytestconfig)` for the browser
defaults after runtime options. Both return `None` without a QA profile.
The xdist controller resolves the profile before collection and sends a
validated snapshot of the typed settings to explicitly requested workers.
GAD remains sequential.

With a profile, pytest uses its browser unless pytest receives
`--browser` values from the command line, pytest `addopts`, or
`PYTEST_ADDOPTS`. Explicit selections replace the profile browser as a
group, even for `--browser chromium`. The Playwright plugin keeps their order
and parametrizes every occurrence, including duplicates with distinct case
IDs. For example:

```powershell
python -m pytest tests/test_playwright_isolation.py --qa-profile staging --qa-env-file .env.example --browser chromium --browser firefox -q
```

Profile `browser.headless` controls plugin-managed launches unless
`--headed` is supplied. Existing explicit launch options on individual
fixtures or calls still apply. To request headless through a profile, set
`QA_HEADLESS=true` and omit `--headed`. The profile timeout applies to
operations and navigation on pages created in a managed context.
Explicit operation timeouts and page-specific overrides still work.
Playwright shares its context timeout with API requests, so the fixture
applies the setting per page at the context boundary. Context-wide waits,
API requests, and assertions retain their own timeouts.

Plugin-managed contexts and GAD's directly managed contexts apply this page
policy. The standalone YAML configuration exercise and the explicit browser
lifecycle exercise still launch and configure their own resources.

### Workers and fixture isolation

Use pytest-xdist's own options to select workers. With no worker selection,
pytest runs locally. `-n 0` forces local execution. Positive counts,
`-n auto`, `-n logical`, worker caps, and explicit `--tx` configurations
retain xdist's rules. A positive `-n` can select load distribution even
with `--dist no`. Use `-n 0` when sequential execution is required.
Requested profile parallelism has no effect on worker activation.

`get_default_suite_execution(pytestconfig)` exposes the mode once
established and the initial resolved worker pool size, rather than a
requested count or a live concurrency measurement. Local and collection-only
sessions have zero workers.

Run GAD sequentially, including its browser matrices. The controller checks
the selected GAD test paths after distributed collection and refuses the run
before scheduling any tests. The GAD fixture also rejects worker execution.
Collection-only runs still show the selected matrix without starting Docker.

Deterministic API and SQLite fixtures own their loopback addresses, HTTP
sessions, and private database paths. Their HTTP clients ignore ambient proxy
and netrc settings without changing other clients. Configured HTTP, database,
and CSV consumers retain their separate entry points. For GAD, profiles
control eligible browser settings while Compose and the disposable fixtures
own the image, platform, local Docker endpoint checks, dynamic port, request
routing, browser restrictions, dataset restoration, and cleanup budgets.

### Safe settings projection

Call `get_safe_effective_settings(pytestconfig)` from
`exercises.file_handling.pytest_configuration` for a fresh, JSON-compatible
view of the established settings. For example, a staging invocation with two
xdist workers and an explicitly ordered browser matrix can return:

```json
{
  "profile": "staging",
  "browser_defaults": {
    "browsers": ["firefox", "chromium", "firefox"],
    "headless": true,
    "page_timeout_ms": 30000
  },
  "execution": {
    "mode": "xdist",
    "initial_worker_count": 2
  }
}
```

These are the complete allowlisted fields:

| Field | Meaning |
| --- | --- |
| `profile` | Selected profile name once resolved, or `null`. |
| `browser_defaults` | Profile-aware defaults after browser and headed overrides, or `null` before resolution and on no-profile runs. `browsers` preserves order and duplicates, `headless` is a Boolean, and `page_timeout_ms` is the default page timeout in milliseconds. |
| `execution` | `null` before the mode is established. After local collection, including collection-only, `mode` is `sequential` and `initial_worker_count` is zero. In xdist, the controller establishes the initial pool during node setup and workers receive its size before collection. Their established `mode` is `xdist`. |

The initial pool size describes the start of the run. Browser defaults
describe configuration for managed contexts. Independent browser exercises
retain their own settings, and the projection records no launch outcomes.
Requested profile worker values are available separately through
`get_profile_settings(pytestconfig)`.

The getter uses the existing typed pytest settings in each process. It
excludes credentials and their references, raw configuration and environment
data, endpoints, paths, headers, account identifiers, and Docker details.
It does not print or write anything. Later diagnostic, reporting, CI, and
controlled agentic integrations can consume it through their own approved
interfaces. Logs, captures, and other artifacts still require their own
security controls.

### Safe reports and failure evidence

Reporting is opt-in. `--qa-report` aggregates validated setup, call and
teardown evidence in controller memory. `--qa-diagnostics` separately enables
the structured diagnostic logger. Use `--qa-persist-report` with `--qa-report`
to write `report.json`, and add `--qa-failure-evidence` to also write the
focused `failure-evidence.json` attachment.

```powershell
python -m pytest -q -n 0 --qa-report tests/test_safe_reporting.py
python -m pytest -q -n 2 --dist load --qa-report --qa-persist-report --qa-failure-evidence tests/test_safe_reporting.py
```

The controller writes the requested files to an ignored `.qa-reports/<run-id>/`
directory under pytest's root and finalizes it with `publication.json`. The
`QA report storage` status describes publication. The pytest exit code reports
the test session outcome independently. Local execution and xdist `load` support
report coverage verification. GAD runs sequentially. Other xdist schedulers
leave report coverage unverified. Xfail and xpass detail is limited to the
projected pytest outcome.

Inspect eligible reports from the checkout that owns them. `--apply` removes
eligible finalized reports after the seven-day retention period. Review the
dry-run result before applying cleanup.

```powershell
python -m exercises.diagnostics.report_retention --dry-run
python -m exercises.diagnostics.report_retention --apply
```

Approved reporting excludes native pytest output and diagnostic trace files.
The repository's pytest startup guard rejects native `--debug` before its
trace file is opened. Native JUnit, `--log-file` and browser recording are
blocked by the configuration guard. Raw authenticated capture remains
prohibited. See the [safe reporting contract](docs/safe-reporting-contract.md),
[storage and retention guide](docs/report-storage.md), and [integration audit](docs/reporting-integration-audit.md).

## API documentation and contract testing

The project includes an OpenAPI 3.1 specification,
automated contract validation and optional interactive
Swagger UI tooling.

- [OpenAPI specification](exercises/api_testing/openapi.yaml)
- [Swagger UI installation and usage](tools/swagger/README.md)

Swagger UI dependencies are isolated from the core
Python framework. The automated OpenAPI and launcher
regression tests do not require npm dependencies.

### Item pagination

With the local API running, request a page ordered by ascending item ID.

```powershell
curl.exe -sS 'http://127.0.0.1:5050/items/paginated?page=2&limit=5'
```

`page` defaults to `1` and accepts `1`–`1000000`. `limit` defaults to `10`
and accepts `1`–`100`. Invalid, duplicate or unknown query parameters
return `400`. A page beyond the end returns `200` with an empty `items`
array. `has_previous` indicates that the requested page is greater than
`1`. Use `has_next` to decide whether to request another page.

Combine filters with `status` (exact and case-sensitive), `name`
(case-insensitive substring), and inclusive `min_quantity` and
`max_quantity` bounds. The API applies all supplied filters, sorts the
matches, then takes the requested page. Totals count matching items.

```powershell
curl.exe -sS 'http://127.0.0.1:5050/items/paginated?status=active&name=desk&min_quantity=0&max_quantity=30&sort=quantity&order=desc&limit=5'
```

Sort by `id`, `name`, `quantity`, or `status` in `asc` or `desc` order.
The default is ascending ID. Text sorts are case-sensitive, and ties
always use ascending ID.

Each page uses its own snapshot. Inserts or deletes between offset-based
requests can shift the results and cause omissions or duplicates during
traversal. Cursor-based pagination instead uses a position from the previous
response to continue through the ordered collection.

### Data-driven API tests

Add a case to the `cases` list in the [pagination dataset](tests/data/paginated_item_cases.yaml).
Use a unique ID and write the expected result against the fixed seed data
in the [pytest integration test](tests/test_api_dataset_integration.py).

```yaml
- id: active-second-page
  description: The second page contains the final two active items.
  request:
    method: GET
    path: /items/paginated
    params: {status: active, page: 2, limit: 2}
  expected: {status: 200, item_ids: [3, 5], total: 4}
```

Pytest loads and validates the entire YAML or JSON dataset during
collection. Cases in this lesson support only `GET /items/paginated`,
with optional query parameters as a mapping or an ordered list of pairs.
For a repeated key, use `params: [[page, 1], [page, 2]]`. Values can be
strings, integers, finite floats, or booleans. Use `""` for an empty value.
Dataset validation checks this structure and leaves filter and pagination
rules to the API. Use `expected: {status: 400, error_code: invalid_query}`
for a request the API should reject.

Each test seeds a fresh loopback API instance, sends the request through
`HttpClient`, checks the response against OpenAPI, then compares the
ordered IDs and total or the error code with the declared expectations.

```powershell
python -m pytest --collect-only -q tests/test_api_dataset_integration.py
python -m pytest -q tests/test_api_dataset_integration.py
```

### Multi-step API workflows

Add an ordered workflow to `workflows` in the
[item workflow dataset](tests/data/item_workflows.yaml). A successful create
step can capture its response `id` for later requests.

```yaml
- id: create-and-read-note
  description: Verify that a newly created note can be retrieved.
  steps:
    - id: create
      request: {method: POST, path: /items, json: {name: Note, quantity: 1, status: draft}}
      expected: {status: 201, fields: {name: Note}}
      capture: {item_id: id}
    - id: read
      request: {method: GET, path: "/items/{item_id}"}
      expected: {status: 200, fields: {name: Note, quantity: 1, status: draft}}
```

Pytest validates the complete YAML or JSON dataset during collection.
Each invocation starts with an empty capture context. The executor checks
the response status and OpenAPI contract, then checks the declared
`fields` or `error_code`. It saves a positive integer ID only after those
checks pass. A failed step stops execution. The fixture tears down its API
instance and client, including after a failure.

Workflows support `POST /items` and `GET`, `PUT`, `PATCH`, and `DELETE`
on `/items/{item_id}`. Request JSON is supported for write operations.
Omit `json` to send no body. The HTTP client treats top-level null as an
omitted body, so the dataset rejects explicit top-level null. Field assertions
compare exact JSON values. Substitution is limited to `{item_id}` in the
resource path. Workflows have no expressions, custom headers, dynamic hosts,
branching, or retries.

```powershell
python -m pytest --collect-only -q tests/test_api_workflow_integration.py
python -m pytest -q tests/test_api_workflow_integration.py
```


### HTTP retries

`HttpClient` makes one attempt by default. To opt in to bounded retries,
pass a `RetryPolicy` when constructing the client.

```python
from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.retry_policy import RetryPolicy

policy = RetryPolicy(max_retries=2, base_delay=0.5, max_delay=5, jitter=True)
with HttpClient("http://127.0.0.1:5050", timeout=(1, 3), retry_policy=policy) as client:
    response = client.get("/items/paginated", params={"page": 1})
```

The same settings are optional under `api.retry_policy` in unified YAML
configuration. They apply independently of `execution.retries`.

```yaml
api:
  base_url: http://127.0.0.1:5050
  timeout: 3
  verify_ssl: true
  retry_policy:
    max_retries: 2
    base_delay: 0.5
    max_delay: 5
    jitter: true
```

- Body-free GET requests can retry `429`, `502`, `503`, and `504`
  responses or native Requests connect and read timeouts. The maximum is
  `max_retries + 1` attempts. TLS and other transport failures surface
  immediately. Automatic retries exclude writes because a timed-out write
  may already have taken effect.
- Exponential delays start at `base_delay` and cap at `max_delay`. Full
  jitter samples from zero through the capped delay. A valid `Retry-After`
  delta or HTTP-date sets a minimum wait. If it exceeds the cap, the client
  returns that response. Tests can inject sleep, randomness, and a
  timezone-aware UTC clock through `RetryPolicy`.
- The client closes discarded responses before retrying and returns the
  final response to the caller. Timeouts apply independently to each
  attempt. Backoff and multiple attempts can extend the total duration.
- Retried requests use a snapshot of headers and replayable parameters.
  Supported parameters include strings, bytes, built-in dictionaries,
  and lists or tuples of query pairs containing scalar values or scalar
  lists or tuples. One-shot iterables and other parameter objects get one
  attempt. Inject a fresh session whose mounted adapters have urllib3
  retries disabled. Custom transports must honor the same single-attempt
  contract.


### Idempotent item creation

Supply an optional `Idempotency-Key` on `POST /items` when the caller needs
to replay a creation explicitly. Keys are case-sensitive and accept 1–128
ASCII letters, digits, underscores, hyphens, and periods.

```python
from exercises.api_testing.http_client import HttpClient

headers = {"Idempotency-Key": "notebook-create-01"}
item = {"name": "Notebook", "quantity": 3, "status": "draft"}

with HttpClient("http://127.0.0.1:5050") as client:
    created = client.post("/items", json=item, headers=headers)
    replayed = client.post("/items", json=item, headers=headers)
    conflict = client.post("/items", json={**item, "quantity": 4}, headers=headers)

assert created.status_code == replayed.status_code == 201
assert created.json() == replayed.json()
assert created.headers["Location"] == replayed.headers["Location"]
assert conflict.status_code == 409
assert conflict.json()["error"]["code"] == "idempotency_conflict"
```

The item lock covers key lookup, payload comparison, ID allocation, and
recording the original response. Equivalent validated JSON replays the same
body and `Location`, even after the item changes or is deleted. Invalid
requests reserve no key and consume no ID. Duplicate-header
detection is limited to the value visible after WSGI normalization.

Each running application instance keeps up to 1024 successful distinct
keys in memory. At capacity, new valid keyed requests return `503`.
Existing replays, conflicts, and unkeyed creation continue to work. Records
are lost on restart and are local to one instance. Replay remains a caller
decision, and `HttpClient` still excludes POST from automatic retries.
Concurrent tests exercise race-condition risks under overlapping requests,
but cannot prove that every possible interleaving is safe.


### Mocking and HTTP service virtualization

A mock can replace `Session.request` to test client behavior in isolation.
The virtual service runs a scripted Flask dependency on loopback so a test
can verify real HTTP encoding, transport, and response processing without
contacting the actual dependency.

```python
import requests

from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.virtual_service import Interaction, ScriptedResponse, VirtualService


def local_session():
    session = requests.Session()
    session.trust_env = False
    return session


service = VirtualService([
    Interaction("GET", "/reports", ScriptedResponse(503)),
    Interaction("GET", "/reports", ScriptedResponse(200, json_body={"status": "ready"})),
])
with service.serve() as url, HttpClient(url, timeout=(1, 3), session_factory=local_session) as client:
    assert client.get("/reports").status_code == 503
    assert client.get("/reports").json() == {"status": "ready"}
service.verify()
```

An instance matches each request against its next interaction using the
method, exact Flask-decoded path, and complete query. Distinct query keys
may arrive in any order. Repeated values under the same key must keep their
order. Selected header names are case-insensitive and their values match
exactly. A supplied `json_body` matches by JSON type and value, preserving
array order and ignoring object key order. Omit `json_body` to skip body
matching, or pass `None` to require a valid JSON `null`.

Unexpected requests return `409`, leave the next interaction pending, and
cause `verify()` to fail even if a later request matches. Verification also
fails if interactions remain unused. To script malformed JSON, use
`raw_text` with an `application/json` response header. Fixtures can create
a fresh instance and use `serve()` for startup and teardown, including
when a test fails.

Verification messages show mismatch categories and request positions.
The server suppresses Werkzeug access logs. History records only the
presence of selected headers, while its path, query, and parsed JSON
properties expose captured test data. Use synthetic values for scripts
and requests. The virtual service supports finite, in-memory HTTP scripts
for local tests. It has no recording proxy, upstream forwarding, or
network fault injection.


### REST API integration verification

The [final integration tests](tests/test_final_api_integration.py) use real
loopback HTTP. They connect item writes and idempotent replay to
OpenAPI-validated filtered pages, and use the existing data-driven cases
to check inventory prepared by a declarative workflow on the same API
instance. A separate virtual dependency checks that a strategy configured
through unified configuration authenticates each retry. Another scenario
checks that the client returns the final HTTP failure when retries run out
and that the existing JSON parser can read its problem response.

```powershell
python -m pytest -q tests/test_final_api_integration.py
```

These scenarios use disposable in-memory state and synthetic credentials.
Mocked transport tests cover detailed retry timing and exception paths.
In-process tests cover parser validation and the virtual service's matching
rules. The loopback tests cover how the components behave together within
one application instance. Idempotency records disappear on restart, and
automatic retries remain limited to eligible GET requests.


### Practical API testing tools

The repository includes reusable assets for independent API
exploration and integration testing:

- The Postman CRUD workflow contains 12 requests and 54 test definitions.
  The separate authentication workflow contains 10 requests and 23 test
  definitions. [Postman setup and execution](tools/postman/README.md)
- [cURL API testing](tools/curl/README.md) - command-line
  HTTP inspection, CRUD, authentication, negative testing and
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


### OAuth 2.0 and OpenID Connect

Authentication establishes who the caller is. Authorization determines
which actions that caller can perform. In OAuth 2.0, the resource owner
can grant access to a resource, the client requests that access, the
authorization server issues access tokens, and the resource server
validates tokens and enforces access. Scopes describe the access granted
to a client, such as read access to a class of resources.

- **Authorization Code with PKCE** supports user-delegated access. The
  client sends a challenge derived from a verifier with the authorization
  request, then presents the verifier when exchanging the code for tokens.
- **Client Credentials** lets a confidential client act on its own behalf
  without a user authorization step.
- **OpenID Connect** adds an identity layer to OAuth 2.0. The client
  receives an ID token for sign-in, while the API uses an access token
  to authorize requests. A JWT is a token format that either protocol
  may use.

The local `POST /auth/token` endpoint directly checks synthetic Basic
credentials and issues a short-lived JWT for this Flask app. It has no
OAuth authorization endpoint, client registrations, grants, or scopes.

## SQLite database testing

The [database exercises](exercises/database_testing) use Python's standard-library `sqlite3`
with synthetic data in memory or in temporary files. They cover connection and transaction
lifecycles, storage classes and `STRICT` tables, CRUD and cursor behavior, filtering and NULL
handling, key and column constraints, and secure parameter binding. The integration tests
combine these topics to verify persistence, rollback, safe queries and cascading deletes.

The advanced exercises cover relational joins, aggregation, subqueries, CTEs, set operations,
and window functions for event history and duplicate detection. They include a reusable
inventory reconciler for record, referential and business-rule findings, plus index and query
plan checks that verify query results and plan structure. The advanced integration scenario
derives expected inventory from opening stock and movement history through an inclusive cutoff.
It keeps the earliest copy of each business event, reports later copies as validation failures,
and reconciles the derived state against an actual snapshot. Validation reads the source and
uses a separate in-memory database for staging.

Use Python 3.12 or later and the project's installed test dependencies. The `STRICT` schemas
require SQLite 3.37 or later. Use SQLite 3.39 or later for the complete join demonstration and
tests using native `RIGHT` and `FULL OUTER JOIN`.
Run the demos from the repository root.

```powershell
python -m exercises.database_testing.connection_lifecycle_demo
python -m exercises.database_testing.schema_types_demo
python -m exercises.database_testing.crud_demo
python -X utf8 -m exercises.database_testing.query_filtering_demo
python -m exercises.database_testing.constraints_demo
python -X utf8 -m exercises.database_testing.parameterized_queries_demo
```

Run the advanced demos.

```powershell
python -m exercises.database_testing.relational_joins_demo
python -m exercises.database_testing.aggregation_demo
python -m exercises.database_testing.subqueries_demo
python -m exercises.database_testing.cte_set_operations_demo
python -m exercises.database_testing.window_functions_demo
python -m exercises.database_testing.data_reconciliation_demo
python -m exercises.database_testing.query_execution_plans_demo
python -m exercises.database_testing.advanced_sql_integration_demo
```

Run all database tests, or run either integration checkpoint on its own.

```powershell
python -m pytest -q tests -k test_database_
python -m pytest -q tests/test_database_fundamentals_integration.py
python -m pytest -q tests/test_database_advanced_sql_integration.py
```

### Reusable SQLite database client

[`DatabaseClient`](exercises/database_testing/database_client.py) owns one SQLite connection
on the thread that opens it. Use `open()` and `close()` or a `with client` block. `open()`
reuses an open handle, `close()` is safe to repeat, and context entry requires a closed client.
Use `is_open`, `in_transaction`, and `is_compromised` to inspect lifecycle state. The `connection`
property lends the SQLite handle for integrations such as `reconcile_inventory()`. Leave it open
and reserve raw transaction control for use outside a managed scope.

[`create_database_client(configuration)`](exercises/database_testing/database_client_factory.py)
validates the optional `database` section and returns a closed client. The unified configuration
applies base YAML, environment YAML, dotenv, process environment, and runtime overrides in that
order. Relative database paths resolve against the directory containing the base YAML. For a
direct mapping, the factory accepts `base_directory` and defaults to the standard YAML directory.

| `database` field | Default | Environment variable |
| --- | --- | --- |
| `path` | `":memory:"` | `QA_DATABASE_PATH` |
| `timeout` | `5.0` seconds of eligible SQLite lock waits | `QA_DATABASE_TIMEOUT` |
| `create_if_missing` | `false` | `QA_DATABASE_CREATE_IF_MISSING` |

Set `create_if_missing` to `true` explicitly to allow creating a missing file. The default opens
existing files only. Busy timeout governs lock waits and provides no general query deadline.

`query()` returns immutable columns and positional rows, preserving duplicate column labels.
Use it for `SELECT`, `VALUES`, and DML with `RETURNING`. `execute()` handles non-returning DML
and schema statements. `execute_many()` handles batches of ordinary non-returning DML.
Both return immutable execution metadata with `None` for unavailable counts or insert IDs.
Bind values with a positional sequence or a named dictionary.

```python
import sqlite3

from exercises.database_testing.database_client_factory import create_database_client
from exercises.database_testing.database_errors import DatabaseOperation, diagnose_database_error

with create_database_client({"database": {"timeout": 0.25}}) as client:
    client.execute("CREATE TABLE stock (name TEXT PRIMARY KEY, quantity INTEGER NOT NULL)")
    with client.transaction():
        client.execute_many("INSERT INTO stock VALUES (?, ?)", [("Brush", 3), ("Tape", 2)])

    result = client.query("SELECT name, quantity FROM stock WHERE quantity >= :minimum", {"minimum": 3})
    assert result.rows == (("Brush", 3),)

    try:
        with client.transaction():
            client.execute("INSERT INTO stock VALUES (?, ?)", ("Brush", 1))
    except sqlite3.IntegrityError as error:
        print(diagnose_database_error(DatabaseOperation.EXECUTE, error))
```

The client opens with `autocommit=True` and foreign keys enabled. `transaction()` uses explicit
SQL transaction control. Let errors escape the scope for all-or-nothing behavior. A batch
outside a transaction can partially commit. Managed scopes reject nesting, and closing the
client discards pending caller-owned work. If rollback and closure fail, retry `close()` to
dispose of the compromised handle before reopening. Query rows are fully materialized.
The safe diagnostic omits SQL, parameters, paths, and native exception messages. Native
exceptions and tracebacks can still contain sensitive details.

Pytest provides `memory_database_client` and `file_database_client` as function-scoped fixtures.
They open isolated databases, ignore ambient database settings, and close the client at teardown.
The file fixture uses `tmp_path`.

```powershell
python -m exercises.database_testing.database_client_demo
python -m exercises.database_testing.database_client_queries_demo
python -m exercises.database_testing.database_client_transactions_demo
python -m exercises.database_testing.database_client_errors_demo
python -m exercises.database_testing.database_client_configuration_demo
python -m exercises.database_testing.database_client_integration_demo
python -m pytest -q tests -k test_database_
python -m pytest -q tests/test_database_client_integration.py
```

### Persistent inventory API

The Flask service uses an isolated in-memory inventory by default. Pass
`inventory_database_path` to [`create_app()`](exercises/api_testing/service.py) to store
inventory and idempotency records in a local SQLite file. The factory creates the file
and schema if needed and keeps existing rows on reopening. Relative paths resolve
from the working directory.

Run this example from the repository root. It creates an item through Flask's test
client, then reads it through a fresh application instance using the same temporary file.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from exercises.api_testing.service import create_app

with TemporaryDirectory() as directory:
    database = Path(directory) / "inventory.sqlite3"
    item = {"name": "Tape", "quantity": 8, "status": "active"}
    with create_app(inventory_database_path=database).test_client() as client:
        created = client.post("/items", json=item, headers={"Idempotency-Key": "tape-order"})
        assert created.status_code == 201
        location = created.headers["Location"]

    with create_app(inventory_database_path=database).test_client() as reopened:
        response = reopened.get(location)
        assert response.status_code == 200
        assert response.get_json() == {"id": 1, **item}
        print(response.get_json())
```

Both backends use the same routes, validation and pagination. The SQLite backend opens
and closes a `DatabaseClient` for each storage operation on the calling thread.
Writes use explicit `BEGIN IMMEDIATE` transactions, so a keyed creation commits
its inventory row and idempotency record together. Replaying the same key and
payload returns the original POST response, even after the item is updated or deleted.

The function-scoped fixtures in [`tests/conftest.py`](tests/conftest.py) provide a
database path under `tmp_path`, a `persistent_inventory_app`, and a
`persistent_inventory_client` that uses `HttpClient` against a loopback server.
Use `inventory_database_observer` to query committed rows independently over a
read-only connection. Use `live_api_client(app)` as a context manager when a test
needs to stop and reopen an app or run two apps against separate files.
The cross-layer tests also reuse `reconcile_inventory()` to compare item IDs, fields
and exact quantity totals against SQL snapshots.

SQLite serializes writes and generated IDs are limited to signed 64-bit integers.
Quantities beyond that range are stored as decimal text and returned as exact JSON
integers. Pagination reads a full inventory snapshot per request, so predictable
page traversal assumes stable data. Each database retains up to 1,024 idempotency records.

```powershell
python -m pytest -q tests -k test_persistent_inventory
python -m pytest -q tests -k test_database_
```

### Practical database diagnostics

Python 3.12 includes a SQLite command-line interface:

```powershell
python -m sqlite3 -v
```

After creating an isolated persistent inventory database through
the application, use the SQLite CLI to inspect committed state
independently of the framework's DatabaseClient.

Replace the example path with your temporary database path.

```powershell
$db = "C:/path/to/inventory.sqlite3"

python -m sqlite3 "$db" "SELECT * FROM inventory ORDER BY id;"
python -m sqlite3 "$db" "SELECT status, COUNT(*), SUM(quantity) FROM inventory GROUP BY status;"
python -m sqlite3 "$db" "SELECT request_key, original_response FROM inventory_idempotency;"
python -m sqlite3 "$db" "SELECT type, name, sql FROM sqlite_schema;"
python -m sqlite3 "$db" "PRAGMA table_info('inventory');"
python -m sqlite3 "$db" "PRAGMA index_list('inventory_idempotency');"
python -m sqlite3 "$db" "SELECT id, quantity, typeof(quantity) FROM inventory;"
python -m sqlite3 "$db" "EXPLAIN QUERY PLAN SELECT * FROM inventory WHERE id = 2;"
python -m sqlite3 "$db" "EXPLAIN QUERY PLAN SELECT * FROM inventory WHERE status = 'active';"
python -m sqlite3 "$db" "PRAGMA integrity_check;"
python -m sqlite3 "$db" "PRAGMA foreign_key_check;"
```

These inspection statements do not modify inventory data.
The CLI connection itself is not enforced as read-only.
Use isolated synthetic databases for diagnostic experiments.

A table scan is not automatically a performance defect.
Evaluate it against representative workloads and requirements.
An empty foreign-key check does not prove that foreign-key
constraints exist.

DBeaver is an optional graphical database inspection tool,
not a framework dependency.

## Project status

Under active development.

## Parallel test execution

The default regression supports local process-based parallel
execution using pytest-xdist.

```powershell
python -m pytest -n 2 --dist load -q
```

Sequential execution remains the default.

For small browser test matrices, sequential execution may be
faster because worker and browser startup introduce overhead.

The GAD integration suite must run sequentially because its
disposable environment and dataset restoration are shared
within the session. Its fixture rejects distributed execution.

Worker counts should be selected according to available RAM,
CPU capacity and measured execution performance.

## Playwright UI and Cross-Layer Business Testing

The framework provides Python-based Playwright automation
using Pytest fixtures and reusable page objects.

Implemented coverage includes:

- Browser, context and session isolation.
- Semantic locators and condition-based synchronization.
- Advanced interactions, dialogs, uploads and downloads.
- Page Object Model architecture.
- Authentication and browser storage state.
- Network interception and controlled failure simulation.
- Data-driven UI validation.
- Cross-browser execution and stability verification.
- End-to-end article lifecycle workflows.
- API-driven preparation and independent backend verification.
- Multi-user authorization and cross-user state consistency.

### GAD integration environment

The integration suite targets the pinned GAD v2.9.0
application in an independently owned disposable Docker
container.

Synthetic accounts and controlled dataset restoration
provide repeatable business workflows without modifying
the development application instance.

Browser and API resources are managed through context
managers and ExitStack. Multiple authenticated identities
can participate in one test-owned mutation scope.

UI permission restrictions and backend authorization
are verified independently.

### Execution

Default regression:

```powershell
python -m pytest -n 2 --dist load -q
```

GAD integration regression:

```powershell
python -m pytest integration_tests/gad -n 0 -q
```

Complete GAD cross-browser matrix:

```powershell
python -m pytest integration_tests/gad --browser chromium --browser firefox --browser webkit -n 0 -q
```

GAD execution must remain sequential.

### Verified Chapter 5 baseline

- 2103 default regression tests.
- 20 unique GAD integration tests.
- 2123 total unique tests.
- 52 successful GAD cross-browser test executions.
- Chromium, Firefox and WebKit verified.

Known application defects and browser-specific limitations
are documented in COURSE_STATE.md.

## Docker execution environments

Chapter 7 will establish reproducible containerized QA
execution while preserving the existing native execution
interfaces, resource ownership and security contracts.

See the [Chapter 7 curriculum and acceptance plan](docs/chapter-7-plan.md).

Linux AMD64 container regression qualification is complete
within the tested scope of Lesson 7.5.

GitHub Actions implementation remains deferred to
the subsequent CI/CD chapter.

## Containerized QA Runner

See [Containerized QA Runner](docs/docker-runner-image.md)
for the qualified Linux AMD64 runner and verified build procedure.

See [Docker Networking and Orchestration](docs/docker-networking.md)
for verified network behavior, readiness mechanisms and
GAD topology constraints.

Native-host sequential GAD execution remains supported.
Containerized GAD execution remains unqualified.

See [Docker Storage, Configuration and Security](docs/docker-storage-security.md)
for verified storage behavior, credential injection, privilege
boundaries, safe report publication and retention.

See [Containerized Regression Qualification](docs/docker-regression-qualification.md)
for verified execution modes, resource budgets and platform parity.

See [Docker Image Security and Troubleshooting](docs/docker-image-security.md)
for image provenance, vulnerability scanning, security
policy, failure diagnostics and recovery verification.

Functional runner qualification remains valid within
the tested scope. Unconditional image security acceptance
is blocked pending disposition of issue #80.

See [Chapter 7 Architecture and Integration Acceptance](docs/chapter-7-acceptance.md)
for the consolidated execution mode matrix, final runner
qualification evidence and security acceptance boundaries.

## Chapter 8 - CI/CD

See the [Chapter 8 curriculum and acceptance plan](docs/chapter-8-plan.md)
for GitHub Actions architecture, hosted regression,
container qualification, GAD integration, secure reporting,
security gates and final CI/CD integration.

See the [Chapter 8 CI/CD architecture](docs/ci-cd-architecture.md)
for selected runners, execution topology, security policy
and hosted qualification requirements.

### CI/CD integration status

Chapter 8 is technically completed within its verified scope
(36/36 sublessons).

The integrated GitHub Actions pipeline automatically executes
native regression and local reporting, container regression
and security evidence assessment, and sequential GAD integration
for pull requests targeting main and pushes to main.

- Native regression: 2584 passed, one expected skip.
- Container regression: 2584 passed, one expected skip.
- Sequential GAD integration: 53 passed.
- Structured reporting qualification: 77/77.
- Controlled security qualification: 18/18.
- Three required CI checks enforced through main branch protection.

Source integration and strict image security acceptance are
separate decisions. Routine source CI has been independently
qualified successfully. The independently qualified manual strict
security workflow continues to reject images containing verified
HIGH or CRITICAL vulnerabilities.

Unconditional image security acceptance remains blocked under
[SEC-IMG-001](https://github.com/yevgenylevin/agentic-qa-framework/issues/80)
and ARCH-008. No image promotion or deployment is implemented.

Verified workflow evidence:

- [Pull request CI](https://github.com/yevgenylevin/agentic-qa-framework/actions/runs/50510032956)
- [Main branch CI](https://github.com/yevgenylevin/agentic-qa-framework/actions/runs/50511063228)
- [Strict image security acceptance](https://github.com/yevgenylevin/agentic-qa-framework/actions/runs/50512945763)
  (expected security policy failure, exit code 42).

## Chapter 9 - Agentic QA Engineering

See the [Chapter 9 curriculum and acceptance plan](docs/chapter-9-plan.md)
for agentic AI architecture, LLM integration, state-driven
STLC orchestration, controlled tool execution, intelligent
test planning, failure triage and agent evaluation.

The implemented agentic layer reuses the existing QA
framework rather than replacing its execution infrastructure.

Deterministic test outcomes, validated evidence, resource
ownership and security policies remain authoritative.

See the [Offline Agentic Evaluation Guide](docs/agentic-evaluation.md)
for reproducible quality, safety and provider-measurement qualification.
See [COURSE_STATE.md](COURSE_STATE.md) for the current verified
integration status and outstanding acceptance limitations.

MCP and final portfolio integration are planned for Chapter 10.

See the [Agentic QA Target Architecture](docs/agentic-target-architecture.md)
for the selected orchestration approach, component boundaries,
security restrictions and implementation sequence.
