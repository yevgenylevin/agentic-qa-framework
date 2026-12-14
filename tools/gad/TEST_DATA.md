# GAD Test Data Management and Environment Isolation

## Baseline

- Application: GAD v2.9.0.
- Deployment image pinned in compose.yaml.
- Development instance: http://127.0.0.1:3000/.
- Default dataset is the primary Book Shop test baseline.
- Mutating tests require a dedicated disposable instance.
- Existing framework tests remain independent of GAD.

## Verified restoration endpoints

| Endpoint | Seed file | Total records | Health |
|---|---|---:|---|
| /api/restoreDB | db-base.json | 786 | OK |
| /api/restoreBigDB | db-base-big.json | 2834 | OK |
| /api/restoreDB2 | db-base-v2.json | 776 | OK |
| /api/restoreInterviewDB | db-base-interview.json | 604 | OK |
| /api/restoreTinyDB | db-base-tiny.json | 285 | Degraded |
| /api/restoreEmptyDB | db-empty.json | 0 | OK |
| /api/restoreTestDB | db-base-test.json | 783 | OK |

All seven endpoints use GET and returned HTTP 201.

Restoration is a destructive operation despite its HTTP method.

All settled datasets contained 27 collections and matched their
corresponding packaged seed logically.

The default dataset contains:

- 15 users.
- 59 articles.
- 227 comments.
- 77 books.
- 58 authors.
- 45 genres.
- 5 Book Shop accounts.
- 5 orders.
- 38 inventory records.
- 5 Book Shop roles.
- 7 order statuses.

Tiny contains missing user references and expected field keys.
Empty lacks Book Shop reference data.
Neither is suitable as the standard Book Shop baseline.

## Restoration semantics

Restoration replaces the entire configured main database,
including users and Book Shop collections.

The response can precede completion of asynchronous persistence.

Do not use HTTP 201 alone as a readiness condition.

Use bounded polling to verify the expected database state.
Serialize restoration operations within each test instance.
Do not perform concurrent restoration and business mutations.

Logical JSON comparison normalizes object-key order while
preserving array order.

Raw file hashes and logical equality establish different properties.

Observed default database SHA-256:

b4feb5cad6f23c3c6230715468641f660b97799eeaf624c8f3970a1b33a5a336

The observed hash was reproducible across two settled default
restorations in the pinned environment.

Treat this fingerprint as version-specific evidence rather than
a universal invariant for future application versions.

## Healthcheck limitations

The dbcheck endpoint returned HTTP 200 for all seven datasets.

areEqual checks expected field-key coverage, not complete
database equality.

areTablesEqual compares collection counts.

An empty database can report OK despite missing field keys.
A legitimate mutation can preserve areEqual=true.

Use separate gates for:

1. Container identity and application availability.
2. Expected dataset identity and readiness.
3. Required business reference data.
4. Scenario-specific preconditions.

## Synthetic account provisioning

Verified sequence:

1. Register with POST /api/users.
2. Authenticate with POST /api/login.
3. Validate the bearer session with GET /api/login.
4. Provision Book Shop account with POST /api/book-shop-accounts.
5. Verify account authorization and default reader role.

Required registration fields:

- firstname
- lastname
- email
- avatar
- password

birthDate is optional.

Successful registration returned HTTP 201.
Successful login returned HTTP 200.
Book Shop account creation returned HTTP 201.

Use unique synthetic identities and generated credentials.
Never log passwords, bearer tokens or complete registration responses.

The registration response included a password field.
Its exposure requires further contract and security review.

Administrative role assignment was inspected but not executed.

## Authentication and fixture lifetime

Default restoration removed the synthetic user, Book Shop
account and order.

The previous bearer token subsequently returned HTTP 401.
Fresh login using the removed identity also returned HTTP 401.

Provision authentication fixtures after dataset restoration.

Do not assume cached browser or API authentication state remains
valid across database resets.

Use fresh tokens and browser contexts where appropriate.

## Isolation policy

The existing development instance must not be the target
of destructive automated tests.

For mutating tests:

1. Start a dedicated container from the pinned image.
2. Verify container identity, image, host port and ownership.
3. Bind only to localhost.
4. Do not share writable storage with other instances.
5. Disable automatic restart.
6. Wait for application availability.
7. Verify the required starting dataset.
8. Provision synthetic accounts.
9. Execute the scenario and collect evidence.
10. Clean up only resources owned by the test run.

Abort before mutation if environment ownership cannot be established.

Use a dedicated disposable instance per mutating test run
or worker.

If a worker reuses its instance, serialize restoration,
verify the settled baseline and provision fresh authentication.

Browser contexts isolate browser state, not server-side data.

Never use global Docker cleanup commands as test teardown.

## Module-specific databases

GadTalk, BugHatch and Learning use separate database files.

Their observed file hashes remained unchanged during the seven
main-database restorations and synthetic mutation experiment.

Main-database restoration must not be assumed to reset
module-local data.

Container removal provides broader cleanup when no persistent
or shared storage is configured.

## Verified mutation experiment

A synthetic user, Book Shop account and empty order were created.

Users, shop accounts and orders changed from:

15 / 5 / 5

to:

16 / 6 / 6

Independent order retrieval confirmed the mutation.
Database health remained OK.

Default restoration removed all three records and reproduced
the original settled database fingerprint.

The development instance retained its original container
identity, start time and database hashes.

## Source references

Read-only implementation investigation:

- server.js:74-178
- helpers/db.helpers.js:52-71,106-115,194-232,332-340
- helpers/setup.js:7-20
- db/migrators/migrator.js:7-49,65-86
- json-server/router/index.js:26-33
- routes/healthcheck.route.js:89-97
- helpers/sanity.check.js:5-28
- helpers/compare.helpers.js:44-94,114-144
- routes/login.route.js:12-64
- endpoints/users-endpoint.helpers.js:92-139
- endpoints/book-shop/book-shop-accounts-endpoint.helpers.js:131-219

## Remaining limitations

- Authenticated browser storage and cookie behavior unverified.
- Staff role provisioning unverified at runtime.
- Concurrent restoration and mutation behavior unverified.
- Restoration of actively mutated module-specific data unverified.
- Full business-rule test suite not executed.
- Evidence based on reviewed Codex investigation report.
- Regression baseline of 2040 tests carried forward.
