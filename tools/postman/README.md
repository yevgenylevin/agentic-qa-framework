
# Postman API Testing

This directory contains two portable Postman collections for the local
QA Training API.

## Assets

- `qa-training-api.postman_collection.json` and
  `local.postman_environment.json` contain the CRUD workflow.
- `qa-training-auth.postman_collection.json` and
  `local-auth.postman_environment.json` contain the authentication workflow.

## Prerequisites

- Repository Python virtual environment.
- Installed repository dependencies.
- Postman Desktop.

Start the API from the repository root:

```powershell
python -m flask --app exercises.api_testing.service run --host 127.0.0.1 --port 5050
```

Use a dedicated, initially empty local API instance.

## CRUD import and execution

1. Import the CRUD collection and its environment into Postman.
2. Select the Local Development environment.
3. Verify that base_url resolves to http://127.0.0.1:5050.
4. Open the QA Training API collection in Collection Runner.
5. Select all 12 requests in their original order.
6. Run one or more iterations.

Each iteration contains 54 Postman test definitions.

## Coverage

- Health endpoint verification.
- Complete CRUD resource lifecycle.
- Dynamic resource ID extraction and request chaining.
- HTTP status and response header validation.
- Response structure and semantic validation.
- PUT replacement and PATCH preservation semantics.
- Resource deletion verification.
- Malformed JSON rejection.
- Invalid payload rejection.
- Unsupported media type rejection.
- Final collection state verification.

## State management

The collection creates its own resource and captures its ID
in the item_id collection variable.

The creation request clears any previous runtime ID before
sending the request.

Subsequent requests use the dynamically captured ID.
The resource is deleted before the iteration finishes.

The final request verifies that the collection is empty.

If an interrupted execution leaves resources behind,
restart the dedicated local API before retrying.

## Troubleshooting

- Unresolved base_url: select the Local Development environment.
- Connection refused: verify that the Flask server is running.
- Final collection is not empty: check for leftover test resources.

## Verified execution

- Original collection: 54/54 tests passed.
- Three consecutive iterations: 162/162 tests passed.
- Fresh import: 54/54 tests passed.

## Authentication import and execution

1. Import `qa-training-auth.postman_collection.json` and
   `local-auth.postman_environment.json` in Postman Desktop. Select
   **Local Authentication Training** and confirm the URL is
   `http://127.0.0.1:5050` on your owned local service.
2. Fill the local environment values `auth_basic_username`,
   `auth_basic_password`, `auth_api_key` and `auth_static_bearer` with the
   corresponding synthetic credentials for viewer `101`. The exported
   placeholders are empty. Keep their populated values local and clear
   them before sharing or exporting the environment.
3. Run all 10 requests in order using Collection Runner. Expect 23 named
   tests per successful iteration. The workflow checks Basic, API key
   and static Bearer, issues a JWT, reads the JWT identity and owned
   resource, rejects a foreign read and viewer deletion, revokes the JWT,
   and verifies that the revoked token returns `401`.

The collection keeps the JWT in `pm.variables` for the current collection
run. The issuance request clears it before issuing a new token, and the
last request clears it after checking rejection. Leave the name
`training_access_token` absent from persistent scopes such as environment
and collection variables. Use Runner for the complete sequence so that the
run-local value is available across requests.

After an interrupted run, close the run and start a fresh iteration. If
revocation did not execute, restart the local API to invalidate the token
immediately or wait for its 300-second lifetime to expire. Remove any
credentials or tokens you saved manually, and clear relevant request history,
Runner results and Console output. The Postman client can display sent
headers and issuance response bodies even when collection scripts log
nothing.

### Verified authentication execution

- Initial iteration: 23/23 tests passed.
- Three consecutive iterations: 69/69 tests passed.
- Combined execution: 92 passed tests across four iterations.
- No failed or skipped tests or execution errors.
- Verified on 2026-12-12 using Postman Desktop.

Postman is an optional exploratory and integration testing tool.
The Python pytest suite remains the primary regression suite.

No Newman or Postman CLI dependency is required.
