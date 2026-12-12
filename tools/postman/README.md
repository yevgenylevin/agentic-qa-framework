
# Postman API Testing

This directory contains a portable Postman collection for the local
QA Training API.

## Assets

- `qa-training-api.postman_collection.json`: Postman Collection v2.1.
- `local.postman_environment.json`: Local development configuration.

## Prerequisites

- Repository Python virtual environment.
- Installed repository dependencies.
- Postman Desktop.

Start the API from the repository root:

```powershell
python -m flask --app exercises.api_testing.service run --host 127.0.0.1 --port 5050
```

Use a dedicated, initially empty local API instance.

## Import and execution

1. Import both JSON files into Postman.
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

The exported files contain no credentials or persisted resource IDs.

Postman is an optional exploratory and integration testing tool.
The Python pytest suite remains the primary regression suite.

No Newman or Postman CLI dependency is required.
