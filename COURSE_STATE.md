# Course State

## Course

Modern QA Automation and Agentic Engineering

Start date: 2026-12-04

Current stage: Week 1 - Lesson 4 completed; Lesson 5 not started

Current branch: `main`

Lesson 3.2 — Reusable Python HTTP Client — Completed, committed, pushed and remotely verified

Lesson 3.3 — Completed and integrated into `main`

Lesson 3.4 — Completed and integrated into `main`

Lesson 3 — REST API Testing — Technically completed; knowledge assessment pending

Lesson 2.8 — File Handling and Configuration — Completed

## Repository development workflow

Adopted on December 11, 2026, effective from Lesson 3.3.2 onward. The repository follows lightweight GitHub Flow: keep `main` as the stable integration branch; use one `feature/lesson-X.X` branch per lesson; preserve individual `X.X.X` sublesson commits; and push and independently verify completed sublessons on the active feature branch. Do not commit implementation directly to `main`.

Sublesson completion on a feature branch is distinct from final lesson integration into `main`. At completion of an `X.X` lesson, create a pull request targeting `main`. Before merge, require full regression, dependency integrity, compilation, source review, documentation consistency and Git whitespace validation; require CI checks once CI is introduced. Use regular merge commits to preserve sublesson history, then delete the feature branch after successful merge verification.

Merging, force-pushing, deleting branches, committing and pushing all require explicit user authorization. Historical commits and completed lessons are not to be rewritten or retrospectively reorganized.

Historical checkpoint at workflow adoption on December 11, 2026: Lesson 3.3.1 was completed and integrated into `main`; Lesson 3.3.2 was next and had not yet been implemented.

## Completed lessons

### Week 1 — Lesson 1: Environment Setup

- Development environment configuration
- VS Code and Python extensions
- Git repository initialization
- Python 3.12 virtual environment
- Pytest and Playwright installation
- Chromium browser verification
- First automated UI test
- Controlled assertion failure
- Diagnostic artifact collection
- Playwright Trace Viewer investigation
- Headless test execution
- Dependency version pinning
- Gitignore configuration
- Initial project documentation
- First Git commit
- GitHub repository creation
- Remote synchronization
- Remote code inspection by ChatGPT

### Week 1 — Lesson 2.1: Variables and Data Types

- Basic Python data types
- Variable declaration
- Type inspection
- Comparison operators
- Boolean operators
- F-string formatting
- Simulated API validation
- All four Boolean scenarios verified

### Week 1 — Lesson 2.2: Lists and Dictionaries

- List creation, indexing and manipulation
- Membership validation
- Dictionary creation and manipulation
- Mandatory and optional key retrieval
- KeyError and basic exception handling
- Nested dictionaries and lists
- Equality versus object identity
- Lists of dictionaries
- Structured test data
- Expected versus actual result validation
- All exercise requirements verified

### Week 1 — Lesson 2.3: Functions and Return Values

- Function declarations and return values
- Function composition
- Structured dictionary return values
- Default parameters
- Positional and keyword arguments
- Local and global variable scope
- Variable shadowing
- NameError investigation and resolution
- Type hints and runtime behavior
- Data-driven validation
- Automated assertions and diagnostic messages
- Positive, negative and boundary value testing
- All four exercise scripts verified
- Regression test passed without warnings

### Week 1 — Lesson 2.4: Python Conditions and Loops

- Conditional and nested conditional statements
- For and while loops
- Test execution counters
- Code refactoring and regression validation
- Service availability simulation
- Standalone Python test runner
- Execution summaries and pass rate calculation

### Week 1 — Lesson 2.5: Exception Handling

- Exception and traceback investigation
- Try, except, else and finally
- Multiple exception types
- Explicit exception raising
- Custom exception classes
- Input validation
- Data-driven exception testing
- Resilient test runner
- PASSED, FAILED and ERROR classification
- All seven expected test verdicts verified

### Week 1 — Lesson 2.6: Modules and Imports

- Python standard library modules
- Direct imports and module aliases
- Custom module implementation
- Separation of concerns
- Modular test runner architecture
- Module import side effects
- Main guard implementation
- Explicit execution of imported functions
- Python packages and `__init__.py`
- Absolute and relative imports
- Direct execution versus package execution
- Circular import investigation and resolution
- Python module search path investigation
- Working directory versus module search path
- Package context investigation
- Successful package integration
- Import side-effect regression validation
- Existing framework regression passed without warnings

### Week 1 — Lesson 2.7: Object-Oriented Programming

- Classes and objects
- Constructors and instance attributes
- Instance methods and method binding
- Class attributes and attribute shadowing
- Shared mutable state and test isolation
- Encapsulation and name mangling
- Properties, setters and controlled validation
- Automated boundary value testing
- Inheritance and parent initialization
- Method overriding
- Method Resolution Order (MRO)
- Multiple inheritance and diamond inheritance
- Cooperative and non-cooperative inheritance
- Polymorphism and abstract base classes
- Duck typing and interface contracts
- Structural typing and Protocol
- Composition and dependency injection
- Test doubles and unittest.mock
- Mock interaction and exception verification
- Resilient execution and error classification
- Enums and frozen dataclasses
- Modular OOP-based QA mini-framework
- Reusable API, UI and performance validators
- Unified test execution engine
- Execution statistics and JSON reporting
- Process exit codes
- Temporary directories and filesystem isolation
- Mock patching
- Automated framework regression suite
- Pytest discovery configuration
- Import verification
- Syntax and dependency verification
- All framework regression checks passed

### Week 1 — Lesson 2.8.1: File Reading and Writing

- File operations and context managers
- File cursor management
- Streaming file processing
- Defensive report parsing
- Regular expression validation
- Duplicate detection
- File exception handling
- CI/CD exit code contracts
- PowerShell regression test matrix
- Validation: 14/14 scenarios passed

### Week 1 — Lesson 2.8.2: Path Management with pathlib

- Platform-independent path construction
- Absolute and relative path resolution
- Working-directory-independent execution
- Filesystem inspection and directory management
- Temporary directory isolation
- Directory traversal and recursive file discovery
- Deterministic filesystem enumeration
- Dynamic repository root discovery
- Configurable project markers and search boundaries
- Strict path validation
- Iterable and keyword argument unpacking
- Static methods and pure path objects
- QA Artifact Manager implementation
- Cross-platform filename validation
- Path traversal prevention
- Execution directory isolation
- Component lifecycle management
- Controlled security defect reproduction
- Independent regression scenario execution
- Exception type and message validation
- Controlled failure and error injection
- Regression exit code contracts
- Protection against optimized Python execution

Validation:
- Repository discovery regression: 14/14 passed
- Artifact Manager regression: 18/18 passed
- Report parser regression: 14/14 passed
- Playwright regression: 1/1 passed
- Dependency integrity: PASSED
- Python compilation: PASSED

### Week 1 — Lesson 2.8.3: JSON Structured Data Handling (Completed)

#### JSON — Completed

- JSON serialization and deserialization
- JSON-compatible data types and type conversion
- Unsupported data types and serialization exceptions
- Custom serialization callbacks
- Dataclass, datetime, set and path serialization
- Deterministic JSON formatting
- JSON file reading and writing
- Atomic file replacement
- Temporary file lifecycle management
- Original file preservation during serialization failures
- Defensive JSON parsing
- Structural and business validation
- Boolean rejection in numeric validation
- Non-finite numeric value detection
- Strict JSON parsing
- Duplicate key detection
- Nested object validation
- Numeric overflow detection
- Exception chaining
- Separation of parsing and payload validation
- Pytest parametrization
- Exception type and message validation
- Filesystem isolation using tmp_path
- Automated JSON regression testing

Validation:
- Unsupported type scenarios: 8/8 verified
- Atomic persistence scenarios: 4/4 verified
- Defensive parser scenarios: 13/13 verified
- Strict parser scenarios: 13/13 verified
- JSON regression suite: 22/22 passed
- Pytest warnings: 0
- Execution duration: 0.25 seconds
- Exit code: 0

Controlled mutation testing was intentionally skipped
because equivalent defect injection techniques were
practiced during earlier lessons.

### Week 1 — Lesson 2.8.4: CSV Structured Data Handling (Completed)

- CSV reading and writing using the Python standard library
- Header handling and iterator consumption
- Dictionary-based CSV processing
- Quoted fields and embedded delimiters
- Missing, empty and unexpected column detection
- CSV report generation and round-trip verification
- In-memory serialization using StringIO
- DictWriter restval and extrasaction configuration
- Explicit numeric type conversion
- Keyword-only function parameters
- Structural and business validation
- HTTP status and response time validation
- Non-finite numeric value rejection
- Dataset-level header validation
- Duplicate header and test ID detection
- UTF-8 BOM compatibility
- Strict CSV parsing
- Multiline field handling
- LF and CRLF regression coverage
- Fail-fast dataset loading
- CSV-driven test execution
- Structured execution reports
- Report schema validation
- CI/CD exit code contracts
- Generated artifact management
- Pytest fixture isolation
- Custom parameterized test identifiers
- Component integration testing
- Test discovery verification
- Regression suite organization

Validation:

- Numeric conversion scenarios: 21/21 passed
- Standalone dataset regression: 12/12 passed
- CSV validation Pytest suite: 44/44 passed
- CSV execution Pytest suite: 12/12 passed
- Combined CSV regression: 56/56 passed
- Full Pytest regression: 79/79 passed
- Pytest warnings: 0
- Full regression duration: 1.37 seconds
- Exit code: 0
- Python compilation: PASSED
- Dependency integrity: PASSED
- Generated artifact exclusion: PASSED

### Week 1 — Lesson 2.8.5: YAML Configuration Files (Completed)

Date completed: 2026-12-08

- PyYAML installation and dependency version pinning
- YAML syntax, mappings, sequences and scalar values
- Implicit YAML type conversion, including booleans, octal integers, dates and null values
- Explicit quotation and string preservation
- Safe YAML serialization and deserialization
- Working-directory-independent configuration loading
- YAML file generation and round-trip verification
- Shallow and deep copying
- Configuration isolation and original file preservation
- Defensive YAML parsing
- Custom SafeLoader inheritance and method overriding
- Duplicate root and nested mapping key detection
- String-only mapping key validation
- Unsupported YAML tag and merge key rejection
- Configuration schema and business-level validation
- Mandatory and unexpected configuration field validation
- Exact data type validation and Boolean rejection in integer fields
- Boundary value and allowed-value validation
- Basic URL validation
- Configuration validator non-mutation contract
- Nested dictionary access using dotted paths
- Stacked Pytest parametrization and Cartesian product coverage
- Environment-specific YAML configuration
- Recursive dictionary merging
- List replacement and falsy override value preservation
- Configuration precedence and source isolation
- Negative component integration testing
- Unified configuration loader
- Environment allowlisting and path traversal prevention
- Runtime configuration overrides
- Fail-fast validation of configuration layers
- Filesystem exception handling and exception chaining
- Temporary configuration directory isolation using shutil.copytree
- Simulated permission failures using monkeypatch
- Console output regression using capsys
- Configuration-driven Playwright browser initialization
- Dynamic attribute retrieval using getattr
- Pytest fixture lifecycle management using yield
- Shared Playwright session management through fixture dependency injection
- Test execution order dependency investigation and resolution

Final regression results and additional standalone verification are recorded below under "Last verified test result." Standalone regression counts are not added to the 239-test Pytest total.

### Week 1 — Lesson 2.8.6: Environment Variables and Secrets (Completed)

Date completed: 2026-12-08

- Process environment variables, process isolation and parent-child environment inheritance
- Mandatory and optional variable retrieval; missing, empty and whitespace-only value validation
- Custom environment-variable exceptions with deterministic messages and fail-fast validation
- Preservation of original credential and string values
- Integer, float and Boolean conversion; non-empty Boolean-string truthiness pitfalls
- Non-finite numeric rejection, numeric boundaries and allowed-value validation
- python-dotenv installation and version pinning: 1.2.4
- Local `.env` configuration, `.env.example` template and Git ignore behavior
- `load_dotenv` override behavior; `dotenv_values` non-mutating reads with interpolation disabled
- Environment snapshots, source isolation and temporary-directory/file lifecycle checks
- `Mapping` interfaces, nested tuple unpacking and `setdefault`
- Allowlisted environment-variable mapping into the existing YAML configuration schema
- Browser timeout conversion from seconds to milliseconds; preservation of `False` and zero
- Unified five-layer configuration loading and injected process-environment mappings
- Distinguishing `None` from an explicitly empty injected mapping
- Missing dotenv file handling and chained filesystem exceptions
- Separate credential retrieval and validation
- `SecretValue` redacted `str` and `repr`, explicit retrieval through `reveal()`, and `__slots__` limitations
- Process-first credential precedence; invalid higher-priority credentials are rejected rather than masked by fallback
- Pytest environment isolation with `monkeypatch` and exact type assertions
- Console redaction with `capsys` and logging redaction with `caplog`

Configuration precedence, lowest to highest:

1. Base YAML
2. Environment-specific YAML
3. Local `.env` configuration
4. Process environment variables
5. Explicit runtime overrides

The general configuration loader validates each layer before applying the next. The credential loader checks the process environment first and falls back to `.env` only when the requested credential is absent; a present but invalid process credential fails validation.

### Week 1 — Lesson 2.8.7: Configuration Validation and Defaults (Completed)

Date completed: 2026-12-09

- Reviewed existing configuration validation, default handling and regression coverage across YAML, environment and runtime configuration paths.
- Identified inconsistent upper numeric boundaries between the environment adapter and YAML/runtime configuration validator.
- Reproduced the defect: six execution retries were rejected by the environment adapter but accepted through runtime overrides.
- Applied Red-Green-Refactor methodology.
- Extended `require_integer()` with an optional keyword-only `maximum` parameter.
- Preserved exact integer type validation, minimum boundaries, exception types and diagnostic messages.
- Introduced shared configuration constraints to eliminate duplicated upper boundaries.
- Established browser timeout boundaries of 1–300000 milliseconds internally and 1–300 whole seconds for environment variables.
- Established execution retry boundaries of 0–5.
- Preserved existing API timeout and maximum worker constraints.
- Verified consistent upper-boundary enforcement across all five configuration sources.
- Verified inheritance of base configuration defaults.
- Retained base YAML as the source of default values rather than introducing redundant Python defaults.

Files created:
- `exercises/file_handling/configuration_constraints.py`
- `exercises/file_handling/configuration_consistency_demo.py`
- `tests/test_configuration_consistency.py`

Implementation and regression files modified:
- `exercises/file_handling/yaml_configuration_validator.py`
- `exercises/file_handling/environment_configuration_adapter.py`
- `tests/test_yaml_configuration_validator.py`

Defect investigation:
- The inconsistent numeric constraints were reproduced and corrected as a resolved technical defect.
- The RED phase produced two expected failures and two passes. Both failures correctly reported that `ConfigurationError` was not raised.
- During implementation, an accidental duplicate `require_integer()` definition and incorrect function indentation were identified and corrected before successful regression execution.
- The GREEN phase verified all four new boundary tests and preserved the existing regression baseline.
- The REFACTOR phase centralized shared constraints without changing verified behavior.
- The original reproduction script subsequently confirmed that both environment variables and runtime overrides rejected six retries.

Verified regression results:
- Previous baseline: 312 tests passed in 2.75 seconds.
- RED phase: 2 expected failures, 2 passes, 86 deselected.
- GREEN phase targeted regression: 4/4 passed.
- GREEN phase full regression: 316/316 passed in 5.18 seconds.
- Refactored component regression: 140/140 passed in 0.99 seconds.
- Refactored full regression: 316/316 passed in 3.19 seconds.
- Cross-source integration: 20/20 passed in 0.92 seconds.
- Final full regression: 336/336 passed in 3.32 seconds.
- New permanent regression tests: 24.
- Failures: 0.
- Errors: 0.
- Warnings: 0.
- Final exit code: 0.
- Python compilation: PASSED.
- Dependency integrity: PASSED.
- Shared constraints verification: PASSED.
- Tracked-file Git whitespace verification: PASSED.

QA engineering principles:
- Reproduce defects before correcting implementation.
- Verify expected failures during the RED phase.
- Preserve existing behavior during refactoring.
- Maintain a single source of truth for shared business constraints.
- Distinguish source-specific input conversion from internal configuration constraints.
- Test equivalent logical values across configuration sources.
- Keep expected boundary values independent from implementation constants in regression tests.
- Isolate integration tests using temporary configuration files.
- Avoid redundant implementations when existing functionality already satisfies requirements.

Known limitations and intentional decisions:
- Environment variables accept whole seconds, while internal browser timeout values support millisecond precision.
- No new upper boundaries were introduced for API timeout or maximum workers.
- No additional dependencies were introduced.
- Existing default-handling behavior was retained.
- No external API requests or real browser navigation were introduced during this lesson.
- Git commit 0e3264a was created and pushed successfully.
- The local and remote branches were verified as synchronized.

### Week 1 — Lesson 2.8.8: Configuration Precedence and Environment Selection (Completed)

Date completed: 2026-12-09

- Conducted a targeted coverage-gap review of the existing configuration architecture.
- Reviewed existing precedence, environment allowlisting, environment mismatch rejection, source isolation and cross-source validation without unnecessary repetition.
- Added three permanent regression tests to `tests/test_unified_configuration.py`:
  - `test_repeated_environment_switching`
  - `test_configuration_override_leakage`
  - `test_recovery_after_failed_configuration_load`
- Covered ordered environment switching within one process, state leakage prevention, mutable object isolation and object identity assertions.
- Covered failure isolation, recoverability and exception contracts.
- Verified that loading another environment or a valid configuration after a failed load does not retain state from the failed configuration.
- Verified mutable nested configuration values are isolated between separately loaded configurations.
- No production implementation changes, new dependencies or identified implementation defects were introduced.

Verified regression results:
- Previous baseline: 336/336 passed in 5.77 seconds.
- Environment switching regression: 15/15 passed in 0.54 seconds.
- Override leakage regression: 16/16 passed in 0.42 seconds.
- Final unified configuration suite: 17/17 passed in 0.38 seconds.
- Full regression: 339/339 passed in 3.58 seconds.
- Failures: 0.
- Errors: 0.
- Warnings: 0.
- Exit code: 0.
- Three new permanent regression tests.
- No production implementation changes or new dependencies.
- No implementation defects were identified.
- Lesson 2.8.8 commit 0e9aeba was pushed and the local and remote branches were verified as synchronized.

### Week 1 — Lesson 2.8.9: Practical Data-Driven Automation Framework Implementation (Completed)

Date completed: 2026-12-09

- Reviewed the existing component inventory and interfaces.
- Applied the adapter design pattern.
- Reused existing CSV execution logic through the OOP `TestRunner`.
- Added dictionary-to-object adaptation and enum conversion.
- Separated framework concerns into orchestration, adapters and reporting.
- Added fail-fast configuration and dataset validation.
- Used dictionary comprehension and indexed metadata lookup.
- Enriched execution results without repeated test execution.
- Added configuration-driven JSON and CSV reporting.
- Added atomic JSON persistence.
- Verified cross-format semantic consistency.
- Preserved artifact isolation and duplicate execution ID protection.
- Added an `argparse` command-line interface and testable CLI entry point.
- Separated standard output from standard error.
- Verified operating-system process exit codes.
- Added subprocess-based end-to-end testing.
- Isolated Python interpreter and process environment usage.
- Used factory fixtures and subprocess timeout protection.
- Verified execution error precedence over ordinary test failures.

Files created:
- `exercises/data_driven_framework/__init__.py`
- `exercises/data_driven_framework/adapters.py`
- `exercises/data_driven_framework/orchestrator.py`
- `exercises/data_driven_framework/reporting.py`
- `exercises/data_driven_framework/cli.py`
- `tests/test_data_driven_adapters.py`
- `tests/test_data_driven_reporting.py`
- `tests/test_data_driven_cli.py`
- `tests/test_data_driven_orchestrator.py`

Verified regression results:
- Previous baseline: 339/339 passed in 7.39 seconds.
- Adapter regression: 9/9 passed in 0.14 seconds.
- Reporting regression: 7/7 passed in 0.46 seconds.
- Combined adapter and reporting regression: 16/16 passed in 0.51 seconds.
- CLI end-to-end regression: 9/9 passed in 2.74 seconds.
- Intermediate full regression: 364/364 passed in 5.53 seconds.
- Exit-code contract regression: 4/4 passed in 0.09 seconds.
- Final full regression: 368/368 passed in 5.29 seconds.
- New permanent automated tests: 29.
- Failures: 0.
- Errors: 0.
- Warnings: 0.
- Final regression exit code: 0.

Manual integrated execution:
- Five simulated test records: 3 PASSED, 2 FAILED, 0 ERROR.
- Pass rate: 60%.
- Exit code: 1.

Manual CLI verification:
- Help: exit code 0.
- Mixed execution: exit code 1.
- Duplicate run ID: exit code 2.

Automated subprocess testing also confirmed:
- Successful execution: exit code 0.
- Configuration and dataset error handling.
- Argument validation.
- Preservation of existing reports.

Known limitations and intentional decisions:
- Execution remains simulated and sequential.
- No real REST API requests or authenticated requests were introduced.
- Retry, parallel execution and browser settings are not yet operational.
- CSV remains the input dataset format; JSON and CSV are supported report formats.
- Report duration represents simulated response time rather than measured execution duration.
- JSON persistence is atomic individually, but JSON and CSV persistence are not transactional as a pair.
- Execution ERROR precedence was verified at the exit-code calculation level, not through real network failures.
- No new dependencies were introduced.
- Existing reusable components were retained without unnecessary rewriting.
- Credential management remains available for future authenticated testing.
- Lesson 2.8.9 commit 4342863 was successfully pushed and verified on the remote main branch.

### Week 1 — Lesson 3.1: HTTP Fundamentals and Real API Requests (Completed)

Date completed: 2026-12-09

- Covered HTTP request and response fundamentals.
- Built and operated a local Flask REST API service.
- Exercised positive and negative HTTP requests using cURL and Requests.
- Inspected HTTP status codes, headers, media types and response bodies.
- Investigated HTTP response timing and timeout semantics.
- Added JSON response parsing and defensive response processing.
- Covered malformed JSON, unexpected content types and HTTP 204 responses.
- Covered mislabelled JSON and application/problem+json responses.
- Separated HTTP success, JSON validity and test success.
- Added custom response processing exceptions and exception chaining.
- Added reusable HTTP status, content-type and empty-body assertions.
- Exercised data-driven assertion execution and exit-code contracts.
- Used constructed `Response` objects for component testing.
- Used Pytest factory fixtures and parametrization.
- Added real HTTP integration testing.
- Used dynamic port allocation, background server threads and module-scoped fixtures.
- Automated server lifecycle management and resource cleanup.
- Investigated dependency manifest regeneration and active-interpreter resolution.

Files created:
- `exercises/api_testing/__init__.py`
- `exercises/api_testing/http_basics.py`
- `exercises/api_testing/http_status_demo.py`
- `exercises/api_testing/json_responses.py`
- `exercises/api_testing/response_assertions.py`
- `exercises/api_testing/response_assertions_demo.py`
- `exercises/api_testing/response_processing.py`
- `exercises/api_testing/response_processing_demo.py`
- `exercises/api_testing/service.py`
- `tests/test_http_response_processing.py`
- `tests/test_http_response_assertions.py`
- `tests/test_http_integration.py`

Regression suite:

| Regression suite | Passed | Duration |
|---|---:|---:|
| Initial baseline | 368/368 | 7.15s |
| Post-dependency correction | 368/368 | 5.83s |
| HTTP response processing | 34/34 | 0.40s |
| Intermediate full regression | 402/402 | 6.80s |
| HTTP response assertions | 16/16 | 0.58s |
| Real HTTP integration | 8/8 | 1.40s |
| Combined HTTP regression | 58/58 | 0.56s |
| Final full regression | 426/426 | 6.45s |

- New permanent automated tests: 58.
- Final regression failures: 0.
- Final regression errors: 0.
- Warnings reported: 0.
- Final regression exit code: 0.

Standalone `http_status_demo.py` verification:
- Executed against the running local Flask service on 2026-12-09 using the project virtual environment.
- Verified five expected outcomes: `/health`, `/empty`, `/invalid-json`, `/problem` and `/nonexistent`.

Known limitations:
- HTTP communication is limited to GET requests.
- Authentication, CRUD operations and database validation remain pending.
- The service uses predefined, stateless response data.
- JSON Schema is installed but validation has not yet been implemented.
- Strict duplicate-key and non-finite number rejection are not enforced for HTTP JSON responses.
- Session management and configurable retries are not implemented.
- Standalone demonstrations use port 5000, while integration tests use dynamically allocated ports.
- Flask development server is used exclusively for local testing.

### Week 1 — Lesson 3.2.1: HTTP Client Architecture (Completed)

Date completed: 2026-12-09

- Created a reusable `HttpClient` class.
- Centralized base URL and default timeout management.
- Implemented basic URL boundary slash normalization.
- Preserved original `requests.Response` objects.
- Preserved HTTP error responses for negative testing without automatically invoking `raise_for_status()`.
- Reused existing response processing and assertion components.
- Verified real HTTP communication with the local Flask service.
- Implemented isolated unit tests using `unittest.mock`.
- Verified dependency interactions and response object identity.

Files created:
- `exercises/api_testing/http_client.py`
- `exercises/api_testing/http_client_demo.py`
- `tests/test_http_client.py`

Verified results:

| Verification | Result |
|---|---|
| Previous regression baseline | 426/426 passed in 6.94s |
| Standalone HTTP demonstration | 3/3 scenarios passed |
| Targeted HTTP client regression | 11/11 passed in 0.37s |
| Full regression | 437/437 passed in 7.82s |
| New permanent automated tests | 11 |
| Failures | 0 |
| Errors | 0 |
| Warnings | 0 |
| Python compilation | Passed |
| Exit codes | All 0 |
| Requests version | 2.34.2 |

The 11 permanent tests cover five URL normalization scenarios, two timeout scenarios and four HTTP response status scenarios.

Troubleshooting and learning outcomes:
- The initial standalone demonstration failed with `requests.exceptions.ConnectionError` and `WinError 10061`.
- The failure occurred because `python -m exercises.api_testing.service` executed the service module successfully but did not start a listening Flask server; the module has no `app.run()` entry point.
- The issue was resolved by starting the service with `python -m flask --app exercises.api_testing.service run --host 127.0.0.1 --port 5000`.
- No application or HTTP client implementation correction was required.
- Successful Python module execution only proves module loading and code execution; it does not prove service availability.
- Transport failures indicate that the HTTP request could not reach or establish communication with a service.
- HTTP error responses remain valid HTTP responses and were preserved without automatic `raise_for_status()` behavior.

Known limitations:
- The client uses `requests.get()` rather than a persistent `Session`.
- Only GET requests are implemented.
- URL validation is limited to boundary slash normalization.
- Transport exceptions propagate directly from Requests.

### Week 1 — Lesson 3.2.2: Requests Session and Connection Reuse (Completed)

Date completed: 2026-12-09

- Migrated `HttpClient` from individual `requests.get()` calls to a persistent `requests.Session` instance.
- Implemented explicit `Session` resource management.
- Implemented context manager support using `__enter__()` and `__exit__()`.
- Added `Self` and `TracebackType` type annotations.
- Implemented idempotent `close()` behavior.
- Implemented terminal client closure semantics.
- Rejected requests and context re-entry after closure.
- Verified cleanup during exceptions without suppressing the original exception.
- Migrated existing unit tests to mock the `Session` constructor with `autospec=True`.
- Preserved all 11 existing HTTP client test scenarios.
- Added six permanent `Session` lifecycle regression tests.
- Updated the original HTTP client demonstration to use context-managed resource cleanup.

New files created:
- `exercises/api_testing/session_demo.py`
- `exercises/api_testing/client_lifecycle_demo.py`

Existing files extended:
- `exercises/api_testing/http_client.py`
- `exercises/api_testing/http_client_demo.py`
- `tests/test_http_client.py`

Verified results:

| Verification | Result |
|---|---|
| Previous Lesson 3.2.1 baseline | 437/437 passed in 7.82s |
| Session state demonstration | 6/6 assertions passed |
| Client lifecycle demonstration | Passed |
| Adapted original unit tests | 11/11 passed in 0.57s |
| Intermediate targeted regression | 12/12 passed in 0.83s |
| Intermediate full regression | 438/438 passed in 6.93s |
| Final test discovery | 17 tests collected in 0.40s |
| Final targeted regression | 17/17 passed in 1.03s |
| Final full regression | 443/443 passed in 7.28s |
| Final real HTTP demonstration | 3/3 passed |
| New permanent automated tests | 6 |
| Python compilation | Passed |
| Final regression failures | 0 |
| Final regression errors | 0 |
| Final regression warnings | 0 |
| Successful execution exit codes | 0 |

Troubleshooting and learning outcomes:

1. Mock migration after implementation refactoring:
   - Deliberately executing the original unit tests after introducing `requests.Session` observed eight failures and three unfinished tests. Execution was interrupted with `KeyboardInterrupt` after 36.89 seconds.
   - Existing `requests.get` mocks no longer intercepted the `Session`-based implementation, so tests attempted unintended real connections and observed `ConnectionError` exceptions.
   - Resolution used `autospec=True` mocks for the `Session` constructor while preserving the original test scenarios and coverage.

2. Incomplete test implementation:
   - An intermediate regression passed all 438 discovered tests, but five intended lifecycle tests had not been added to the test file.
   - The discrepancy was identified by comparing expected and actual test counts and inspecting the test source.
   - Resolution added the five missing tests and explicitly verified discovery with `pytest --collect-only` before the final regression.
   - A completely passing regression does not guarantee complete intended test coverage.

Session verification boundaries:
- Shared `Session` headers and cookies were verified through prepared requests without sending network traffic.
- Reuse of one `Session` instance across multiple HTTP requests was verified.
- Actual HTTP communication was verified through the context-managed client.
- Resource cleanup was verified through mock interaction assertions.
- Actual TCP connection reuse was not demonstrated.
- Earlier local Flask verification returned `Connection: close`.
- `Session` object reuse and physical TCP connection reuse are distinct verification objectives.

### Week 1 — Lesson 3.2.3: Base URL and Endpoint Management (Completed)

Date completed: 2026-12-09

- Created `exercises/api_testing/url_management_demo.py`.
- Extended `exercises/api_testing/http_client.py` and `tests/test_http_client.py`.
- Compared manual URL concatenation with `urllib.parse.urljoin()` and introduced URL structure inspection using `urlsplit()`.
- Implemented `_normalize_base_url()`, `_validate_endpoint()` and `_build_url()`.
- Validated base URLs before `Session` allocation and endpoints before HTTP request execution.
- Restricted base URLs to HTTP and HTTPS.
- Rejected missing hostnames, embedded credentials, invalid ports, whitespace, query strings and fragments in base URLs.
- Rejected empty endpoint paths, absolute URLs, alternative network locations, fragments and plain or simply percent-encoded directory traversal.
- Preserved API path prefixes, legitimate query parameters and existing boundary slash normalization.
- Preserved existing `Session` lifecycle and HTTP response behavior.

Verified results:

| Verification | Result |
|---|---|
| Previous full regression | 443/443 passed in 7.28 seconds |
| URL management demonstration | Passed, exit code 0 |
| Initial RED phase | 28 collected; 20 passed and 8 intentional failures in 1.27 seconds |
| Corrected RED phase discovery | 35 collected in 0.23 seconds |
| Corrected RED phase execution | 20 passed and 15 intentional failures in 1.32 seconds; exit code 1 |
| GREEN phase | 35/35 passed in 0.94 seconds |
| Intermediate full regression | 461/461 passed in 9.46 seconds |
| Final HTTP client discovery | 56 tests collected in 0.38 seconds |
| Final HTTP client regression | 56/56 passed in 2.76 seconds |
| Final full regression | 482/482 passed in 11.01 seconds |
| New permanent automated tests | 39 |
| Final failures | 0 |
| Final errors | 0 |
| Warnings | None reported |
| Real HTTP demonstration | 3/3 passed, including HTTP 200 and 404 responses |
| Prepared request URL | `http://127.0.0.1:5000/health`, HTTP 200 |
| Python compilation | Passed |
| Dependency integrity | Passed |
| Tracked-file Git whitespace validation | Passed |
| Successful verification exit codes | 0 |

New test coverage:

- API prefix preservation: 3.
- Invalid base URLs: 7.
- Invalid endpoints: 8.
- Additional base URL edge cases: 7.
- Additional invalid endpoint edge cases: 9.
- Valid endpoint edge cases: 5.

Learning outcomes:

- `urljoin()` can replace API path prefixes or destination hosts.
- URL parsing is not equivalent to URL validation.
- Validation must precede resource allocation and request execution.
- Path traversal and query parameter contents require different treatment.
- Test discovery must be independently verified.
- The initial RED phase omitted seven base URL tests. They were added, and the expected RED phase was reproduced before implementation.

Verification boundaries:

- API prefix preservation was verified through mocked `Session` calls.
- Actual HTTP communication and root-level URL normalization were verified against the local Flask service.
- URL validation is not a comprehensive security or SSRF prevention mechanism.

Git finalization:

- Commit: `1feaea4` — “Complete lesson 3.2.3 - Base URL and endpoint management”.
- Full SHA: `1feaea495e9f7ebbbdfedb2e7b1662f4facf27af`.
- Branch: `main`.
- Files changed: 5; insertions: 494; deletions: 10.
- Push succeeded.
- Local and remote commit hashes are identical.
- Working tree was clean after the push.
- Independent GitHub commit and documentation verification succeeded.

### Week 1 — Lesson 3.2.4: Configuration-driven Initialization (Completed)

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

Initial baseline:

- HTTP client regression: 56/56 passed in 1.85 seconds.
- Full regression: 482/482 passed in 10.97 seconds.
- Starting commit: `23ad5dd6db349077b5627bfb784346b15f35be6b`.
- Working tree initially clean.
- Local and remote commit hashes were identical.

Implementation:

- Extended `HttpClient` with keyword-only `verify_ssl`, defaulting to `True`.
- Implemented constructor argument validation before `Session` allocation.
- Added typed `from_configuration()` alternative constructor returning `Self`.
- Reused existing configuration validation helpers and `ConfigurationError`.
- Preserved the positive integer timeout requirement for unified configuration.
- Supported positive finite integer and fractional timeouts for direct constructor initialization.
- Preserved `ValueError` for invalid configured URL strings.
- Applied SSL verification through `Session.verify`.
- Preserved existing URL construction, response handling and `Session` lifecycle behavior.
- Created `exercises/api_testing/configuration_driven_client_demo.py`.
- Extended `tests/test_http_client.py` with 51 permanent regression cases.

RED phase:

- 85 tests collected in 0.63 seconds.
- 57 passed and 28 intentional failures in 3.45 seconds.
- 26 failures were caused by the missing `from_configuration()` class method.
- Two failures were caused by the missing `verify_ssl` constructor argument.
- Exit code: 1, as expected.

GREEN phase:

- HTTP client regression: 85/85 passed in 2.29 seconds.
- Full regression: 511/511 passed in 12.56 seconds.
- Both exit codes: 0.
- Git whitespace validation: Passed.
- Production implementation reviewed and accepted.

Coverage-gap review:

- Added 22 permanent parameterized regression cases.
- 107 tests collected in 0.27 seconds.
- HTTP client regression: 107/107 passed in 2.79 seconds.
- Full regression: 533/533 passed in 9.37 seconds.
- No production implementation defects were identified during the review.

Practical demonstration:

- Initial execution with the local Flask service stopped: 0 passed, 3 failed; exit code 1.
- Successful execution with the Flask service running: 3/3 checks passed; exit code 0.
- Effective API base URL: `http://127.0.0.1:5000/`.
- Effective timeout: 10 seconds.
- SSL verification: `True`.
- `GET /health`: HTTP 200; healthy status verified.
- `GET /users/1`: HTTP 200; user ID 1 verified.
- `GET /nonexistent`: HTTP 404.

Final verification:

- Full regression: 533/533 passed in 9.04 seconds.
- Python compilation: Passed.
- Dependency integrity: Passed.
- Tracked-file Git whitespace validation: Passed.
- Successful final verification exit codes: 0.
- Warnings: None reported.

Learning outcomes:

- Alternative constructors and separation of responsibilities.
- Keyword-only constructor parameters.
- Boolean values as a subclass of integers in Python.
- Rejection of non-finite timeout values.
- Validation before resource allocation.
- Reusing configuration validation infrastructure.
- Distinguishing configured integer timeout values from direct-constructor fractional timeout values.
- Positive and negative execution-path verification.

Verification boundaries:

- Actual local HTTP communication was verified.
- SSL configuration propagation was verified through regression tests.
- Actual TLS certificate verification was not demonstrated.
- Standalone demonstration checks are not included in the Pytest total.

Git finalization:

- Commit: `e39a3bd` — “Complete lesson 3.2.4 - Configuration-driven initialization”.
- Full SHA: `e39a3bd11cf3bd7e846fa7fbe2a8b5c460fa48ef`.
- Branch: `main`.
- Files changed: 5; insertions: 943; deletions: 8.
- Staged whitespace validation passed.
- Push succeeded.
- Local and remote commit hashes are identical.
- Working tree was clean after the push.
- Independent GitHub commit and documentation verification succeeded.

### Week 1 — Lesson 3.2.5: Default and Per-request Headers (Completed)

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

Teaching methodology:

- The student raised concerns about excessive delegation during Lesson 3.2.4.
- Adopted a balanced methodology: learn, experiment manually, design, delegate selectively, review and verify.
- The student manually implemented the core functionality and six regression tests.
- Copilot assisted with 53 additional collected regression cases and the practical demonstration.
- Curriculum and project objectives remain unchanged.

Implementation:

- Extended `HttpClient` with optional keyword-only `default_headers` and `get()` with optional keyword-only per-request `headers`.
- Reused native Requests Session header merging and `CaseInsensitiveDict` behavior, preserving native defaults and backward compatibility.
- Implemented reusable `_validate_headers()` with dictionary and string type checks, HTTP token name syntax, case-insensitive duplicate detection, control-character checks and Latin-1 encoding validation.
- Allowed empty values and permitted internal horizontal tabs.
- Converted native `InvalidHeader` exceptions into sanitized `ValueError` exceptions and suppressed underlying exception display with `from None`.
- Validated default headers before Session allocation and per-request headers before request execution.
- Added `GET /headers` to the local Flask service with an explicit allowlist.
- Created `header_experiment.py`, `header_validation_experiment.py` and `header_management_demo.py`.
- Added 59 permanent collected regression cases: six manually implemented and 53 Copilot-assisted.

Verification:

- Initial baseline: HTTP client 107/107; full regression 533/533; starting commit `2a44c1a0987a68bbac2629df4cd863e4cb7657b6`.
- Manual implementation RED: 107 passed and one intentional failure in 3.51 seconds. An intermediate implementation exposed an initialization-order `AttributeError` by accessing Session headers before Session creation.
- Corrected GREEN: HTTP client 108/108 in 3.44 seconds; full regression 534/534 in 8.21 seconds.
- Header validation RED: 108 passed, three failed in 3.33 seconds. Autospecced Session mocks lacked dynamically initialized headers; after correcting the mock setup, the intended RED result was reproduced: 108 passed, three failed in 3.59 seconds.
- Header validation GREEN: HTTP client 111/111 in 3.25 seconds; full regression 537/537 in 8.99 seconds.
- Exception handling: identified native exception propagation and sensitive exception chaining. Two regression tests were added and the implementation corrected. A separate RED execution for these two tests was not captured.
- HTTP client regression: 113/113 in 3.21 seconds; full regression 539/539 in 9.30 seconds.
- Extended coverage: 166 tests collected in 0.41 seconds; HTTP client 166/166 in 3.90 seconds; full regression 592/592 in 9.85 seconds. No production defects were reported during coverage expansion.
- Flask test client verified the header allowlist and existing endpoint statuses. The demonstration initially ran with Flask stopped (one passed, five failed; exit code 1) and later with Flask running (six passed, zero failed; exit code 0).
- Both manual educational experiments executed successfully without network communication.
- Final full regression: 592/592 in 9.89 seconds.
- Python compilation, dependency integrity and tracked-file Git whitespace validation passed. A line-ending conversion warning was observed in `test_http_client.py`; no whitespace error was reported.
- Final successful verification exit codes: 0.

Learning outcomes:

- Native Session header management, `CaseInsensitiveDict` and header precedence.
- Mutable default argument pitfalls and explicit `None` checks versus truthiness.
- Mocking `Session.send()` instead of `Session.get()` to preserve real request preparation.
- Autospec limitations for dynamically initialized attributes.
- Validation before resource allocation, HTTP token `fullmatch`, case-insensitive duplicate detection, control-character and encoding validation.
- Sanitized exception conversion and exception context suppression.
- Prepared-request verification versus actual HTTP transmission.
- Human-led engineering with selective AI delegation.

Verification boundaries:

- Prepared-request behavior was verified with network transmission mocked.
- Actual HTTP header transmission was verified against the local Flask service.
- Invalid-header rejection was verified locally and through automated interaction assertions.
- Standalone experiments and demonstration checks are not included in the 592-test Pytest total.
- Exception context suppression prevents normal traceback display but does not erase underlying exception data.

Git finalization:

- Commit: `4fdf4a105523efee801fbc455a917497853643b6` — “Complete lesson 3.2.5 - Default and per-request headers”.
- Branch: `main`.
- Files changed: 8; insertions: 1,265; deletions: 8.
- Staged whitespace validation passed.
- Push succeeded.
- Local and remote commit hashes matched.
- Working tree was clean.
- Independent GitHub retrieval verified the commit, all eight committed file paths and both documentation files.
- Final regression: 592/592 passed in 9.89 seconds.
- Practical demonstration: 6/6 passed.

### Week 1 — Lesson 3.2.6: Connection and Read Timeouts (Completed)

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

Starting baseline:

- Starting commit: `57a64be237232ba2e51ac0dd41ee15121ba35c80`.
- Initial working tree was clean and local and remote commit hashes matched.
- Initial HTTP client regression: 166/166 passed in 4.31 seconds.
- Initial full regression: 592/592 passed in 10.20 seconds.

Teaching methodology:

- Preserved the human-led, selectively delegated approach: learn, experiment manually, design, delegate selectively, review and verify.
- The student manually implemented the experiment, six regression tests and timeout support.
- Copilot assisted with 43 additional collected regression cases and the practical demonstration.

Implementation and learning:

- Created `exercises/api_testing/timeout_experiment.py`, using an isolated local HTTP server on `127.0.0.1` with an automatically allocated port and a two-second delayed response.
- Verified four native Requests scalar and tuple timeout scenarios: HTTP 200 in 2.01 seconds, `ReadTimeout` in 1.04 seconds, HTTP 200 in 2.02 seconds and `ReadTimeout` in 0.53 seconds. All four passed.
- Added six manually implemented regression tests. The RED phase collected 172 HTTP client tests in 0.53 seconds: 166 passed and six intentional failures in 6.39 seconds; all failures were for the expected reasons.
- Extended `HttpClient` with scalar and tuple timeout support and introduced the Python 3.12 `TimeoutValue` type alias.
- Extracted reusable scalar timeout validation; implemented tuple length validation and independent connection/read component validation while preserving scalar exception types and messages.
- Added keyword-only per-request timeout overrides, explicit `None` handling, and preservation of constructor defaults and existing header behavior.
- Preserved the scalar-only unified configuration contract.
- The GREEN implementation full regression passed: 598/598 in 12.10 seconds.

Extended regression coverage:

- Added 43 Copilot-assisted collected regression cases; total new permanent tests for the lesson: 49.
- HTTP client discovery: 215 tests in 0.57 seconds; regression: 215/215 passed in 5.42 seconds.
- Full regression: 641/641 passed in 11.93 seconds.
- No production implementation defects were identified during coverage expansion; existing regression tests remained passing.

Practical integration demonstration:

- Created `exercises/api_testing/timeout_management_demo.py`, reusing `DelayedResponseHandler` from `timeout_experiment.py`.
- Used one context-managed `HttpClient` and real local HTTP communication.
- Eight scenarios passed, zero failed; exit code 0.
- Verified scalar and tuple read timeouts, successful HTTP communication, explicit `None`, invalid override rejection and client recovery.
- Preserved the distinction between omitted and explicitly supplied timeout arguments through dictionary unpacking.

Final verification:

- Full regression: 641/641 passed in 13.78 seconds.
- Python compilation, dependency integrity and Git whitespace validation passed; each exit code was 0.
- Git displayed an LF-to-CRLF conversion notification for `test_http_client.py`.
- No new dependencies, unexpected failures or errors.

Verification boundaries:

- Actual connection-timeout expiration was not demonstrated.
- Mock-based regression verifies timeout forwarding and validation, not actual TCP connection-timeout expiration.
- Successful requests after overrides verify client recovery but do not independently prove exact restoration of the original tuple timeout.
- Direct list timeout rejection, successful override preservation of tuple defaults and exact tuple forwarding for explicit `None` remain minor regression coverage gaps; these were intentionally not expanded further.
- Standalone demonstration scenarios are not included in the 641-test Pytest total.

Files created:

- `exercises/api_testing/timeout_experiment.py`.
- `exercises/api_testing/timeout_management_demo.py`.

Files modified:

- `exercises/api_testing/http_client.py`.
- `tests/test_http_client.py`.

Git finalization:

- Commit: `38f2ae90cc9c1ac93d59fc3bd0002634751ecb2b` — “Complete lesson 3.2.6 - Connection and read timeouts”.
- Branch: `main`.
- Files changed: 6; insertions: 929; deletions: 18.
- Staged whitespace validation passed.
- Push succeeded.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Independent GitHub verification confirmed the commit, all six file paths and both documentation files.
- Final regression: 641/641 passed in 13.78 seconds.

### Week 1 — Lesson 3.2.7: Transport Exception Handling

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

Starting checkpoint:

- Previous documentation commit: `88b4567`.
- HTTP client baseline: 215/215 passed in 6.03 seconds.
- Full regression baseline: 641/641 passed in 14.48 seconds.

Teaching methodology:

- Preserved the human-led, selectively delegated methodology and existing course objectives.
- Added 22 Copilot-assisted collected regression cases.
- Production implementation authorship was not established and is not attributed exclusively to manual work or Copilot.

Manual educational experiments:

- Created `exercises/api_testing/transport_exception_experiment.py` to inspect the installed Requests exception hierarchy, Method Resolution Order and multiple inheritance. All 10 inheritance scenarios passed; exit code 0.
- Created `exercises/api_testing/exception_ordering_experiment.py` to compare general-first and specific-first exception handling. All 12 classification checks passed; exit code 0.

Framework exception design and implementation:

- Created `exercises/api_testing/http_exceptions.py` with six framework exception classes independent of Requests and a single-inheritance classification hierarchy. Compilation passed.
- Implemented five specific Requests-to-framework transport exception mappings with explicit exception chaining and fixed translated messages.
- Preserved input validation, HTTP response behavior, request options and Session lifecycle. No retries or broad exception fallback were introduced.

RED and GREEN phases:

- Added seven collected regression cases. Discovery collected 222 tests in 0.63 seconds; 217 passed and five intentional translation failures occurred in 7.59 seconds. Exit code 1 was expected; unsupported exception propagation passed.
- GREEN HTTP client regression: 222/222 passed in 6.37 seconds.
- GREEN full regression: 648/648 passed in 12.61 seconds.

Extended regression coverage:

- Added 22 Copilot-assisted collected regression cases; total new permanent cases for the lesson: 29.
- HTTP client discovery: 244 tests in 0.57 seconds; regression: 244/244 passed in 6.07 seconds.
- Full regression: 670/670 passed in 13.06 seconds.
- Verified exception inheritance and classification, cause identity, translated-message sanitization, request options, client recovery, interaction counts, Session cleanup, unsupported exceptions and validation boundaries.
- No production implementation defects were identified.

Practical integration:

- Updated `exercises/api_testing/timeout_management_demo.py` for framework-specific timeout exceptions; all eight scenarios passed, exit code 0.
- Created `exercises/api_testing/transport_exception_demo.py` using real local HTTP and TCP communication.
- Initial demonstration passed seven of eight scenarios. On Windows, the reserved non-listening port produced `ConnectTimeout` instead of the expected `ConnectionError`.
- Redesigned TE-04 to use a controlled local TCP server that receives the HTTP request and closes the connection without a response. The corrected demonstration passed all eight scenarios, exit code 0.
- Verified read-timeout translation, premature peer closure, TLS protocol failure against a plain HTTP server, client recovery, HTTP 404 and 500 responses, and invalid timeout rejection.

Final demonstration source review:

- Completed and accepted review of `exercises/api_testing/transport_exception_demo.py`, `exercises/api_testing/timeout_management_demo.py` and `exercises/api_testing/exception_ordering_experiment.py`.
- No blocking implementation defects were identified.

Final verification:

- Full regression: 670/670 passed in 12.72 seconds; exit code 0.
- Python compilation, dependency integrity and Git whitespace validation passed.
- No new dependencies.

Verification boundaries:

- Controlled connection-timeout expiration was not independently demonstrated; TE-04 verifies premature peer closure, not connection refusal.
- Sanitization applies to translated exception messages, not the complete chained traceback.
- Context cleanup when a translated exception escapes was directly tested with `ReadTimeout`.
- Standalone experiments and integration demonstrations are not included in the 670-test Pytest total.

Files created:

- `exercises/api_testing/transport_exception_experiment.py`.
- `exercises/api_testing/exception_ordering_experiment.py`.
- `exercises/api_testing/http_exceptions.py`.
- `exercises/api_testing/transport_exception_demo.py`.

Files modified:

- `exercises/api_testing/http_client.py`.
- `exercises/api_testing/timeout_management_demo.py`.
- `tests/test_http_client.py`.

Git finalization:

- Commit: `3014a24eb115aa07eb445eb9a6f94b543134fda8` — “Complete lesson 3.2.7 - Transport exception handling.”
- Branch: `main`.
- Files changed: 9; insertions: 1,075; deletions: 16.
- Staged whitespace validation passed; exit code 0.
- Push succeeded.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Independent GitHub verification confirmed the commit, all nine file paths and both documentation files.
- Final regression: 670/670 passed in 12.72 seconds.

### Week 1 — Lesson 3.2.8: Dependency Injection and Testability

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

Starting checkpoint:

- Commit: `16f959f68b3ad3da5c962cd1a72edb0f49a807d4`.
- Working tree was clean; local and remote HEAD matched.
- HTTP client regression baseline: 244/244 passed in 6.07 seconds.
- Full regression baseline: 670/670 passed in 13.08 seconds.

Concepts and implementation:

- Constructor-based session factory dependency injection and callable type annotations.
- Session injection versus factory injection.
- Dynamic default dependency resolution and Python default argument evaluation.
- Explicit `None` checks, including support for falsey callable factories.
- Factory validation before invocation.
- Session ownership and lifecycle contracts.
- Factory exception identity preservation.
- Configuration-based dependency injection.
- Mock-based testing without patching internal Requests dependencies.
- Independent real-session header and cookie isolation without network access.
- Backward compatibility with existing callers and regression tests.

RED-GREEN verification:

- Agent-reported RED phase: 14 failures.
- Added 16 permanent regression tests; existing tests were preserved.

Final independent verification:

- HTTP client regression: 260/260 passed in 6.69 seconds.
- Full regression: 686/686 passed in 12.52 seconds.
- Standalone dependency injection demonstration passed.
- Failures: 0; errors: 0; warnings reported: 0.
- Python compilation, dependency integrity and Git whitespace validation passed.
- All independent verification exit codes: 0.
- Independent source review passed.

Interpreter verification:

- Copilot used `py -3.12`, which selected the system Python installation.
- The activated project's `python` command selected `.venv/Scripts/python.exe`.
- All required runtime checks were independently reproduced successfully using the project virtual environment.
- Future agent-assisted verification should explicitly select the project virtual environment interpreter.
- No dependency or environment modifications were necessary.

Files created:

- `exercises/api_testing/dependency_injection_demo.py`.

Files modified:

- `exercises/api_testing/http_client.py`.
- `tests/test_http_client.py`.

Git finalization:

- Commit: `a247c49a1bff7a27c5197eae84435c479a18176b` — “Complete lesson 3.2.8 - Dependency injection and testability.”
- Branch: `main`.
- Files changed: 5; insertions: 560; deletions: 6.
- Staged whitespace validation passed; exit code 0.
- Push succeeded.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Independent GitHub verification confirmed the commit, all five file paths and both documentation files.
- Final HTTP client regression: 260/260 passed in 6.69 seconds.
- Final full regression: 686/686 passed in 12.52 seconds.

### Week 1 — Lesson 3.2.9: Integration, Regression and Final Verification

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

Starting checkpoint:

- Commit: `d97d62c765531abb9c87dc59616de1910c40ca3a`.
- Working tree was clean.
- Full regression: 686/686 passed in 13.10 seconds.
- Dependency integrity and Git whitespace validation passed.

Architectural audit and reproduced defects:

- Reviewed HTTP client consumers, local service infrastructure, response processing, response assertions and integration tests.
- Found outdated exception handling in `configuration_driven_client_demo.py` and `header_management_demo.py`; the handlers caught native Requests exceptions but not translated `HttpTransportError` exceptions.
- Reproduced the configuration-driven demonstration failure with an injected mock session raising `requests.exceptions.ReadTimeout`. Confirmed exception chaining was preserved and the session closed exactly once despite the unhandled translated exception.
- Identified and corrected the additional invalid-header fallback handler in `header_management_demo.py`.

Corrective implementation and integration:

- Updated affected consumers to handle both `HttpTransportError` and native Requests exceptions while preserving reporting behavior and return contracts.
- Preserved existing direct Requests integration tests as an independent response-processing baseline.
- Added integration coverage for unified configuration using the dynamically allocated local server URL, real session-factory injection, successful requests, ordinary HTTP error responses, malformed JSON, unexpected content types, actual header transmission, case-insensitive overrides, request-header non-persistence, and independent client isolation.
- Reused the existing Flask service and delayed-response handler infrastructure.
- Added local read-timeout translation, exception-chaining and subsequent-request recovery coverage using dynamically allocated ports and bounded request timeouts.
- Used no external network dependencies, added no dependencies, and made no changes to the core `HttpClient`.

Agent-reported RED-GREEN execution results:

- Initial consumer RED phase: two failures and two passes.
- Additional invalid-header fallback RED phase: one failure and one pass.
- Total agent-reported RED failures: three; these execution counts are distinct from independent defect reproduction and final regression verification.
- All consumer regressions passed after correction.
- Added six consumer regression cases and seven integration cases, 13 new permanent automated test cases total.

Independent defect reproduction:

- Manually reproduced the configuration-driven demonstration failure using an injected mock session raising `requests.exceptions.ReadTimeout`.
- Confirmed the translated exception retained its cause and the client context closed the session exactly once.
- The invalid-header fallback was separately identified and covered by its own regression test.

Independently verified final results:

- Consumer regression: 6/6 passed in 0.50 seconds.
- HTTP integration regression: 15/15 passed in 3.02 seconds.
- HTTP client regression: 260/260 passed in 5.89 seconds.
- Timeout management demonstration: 8/8 passed.
- Transport exception demonstration: 8/8 passed.
- Full regression: 699/699 passed in 14.68 seconds.
- Failures: 0; errors: 0; warnings reported: 0.
- Python compilation, dependency integrity and Git whitespace validation passed.
- All independent verification exit codes: 0.
- Correct project virtual environment interpreter verified.
- Independent source review passed.
- Standalone demonstrations are not included in the permanent Pytest total.

Limitations:

- Real connection-timeout expiration remains unverified; simulated exception coverage exists.
- SSL configuration propagation is verified, but the configuration integration test does not perform an HTTPS certificate-validation exchange.
- The controlled local read-timeout test remains inherently timing-dependent.
- No claim is made that complete chained exception tracebacks are sanitized.

Files created:

- `tests/test_http_demo_consumers.py`.

Files modified:

- `exercises/api_testing/configuration_driven_client_demo.py`.
- `exercises/api_testing/header_management_demo.py`.
- `tests/test_http_integration.py`.

Lesson 3.2 technical completion:

- All nine sublessons are technically complete: HTTP Client Architecture; Requests Session and Connection Reuse; Base URL and Endpoint Management; Configuration-driven Initialization; Default and Per-request Headers; Connection and Read Timeouts; Transport Exception Handling; Dependency Injection and Testability; and Integration, Regression and Final Verification.
- Lesson 3.2 — Reusable Python HTTP Client is completed, committed, pushed and remotely verified. Lesson 3 — REST API Testing remains in progress.

Git finalization:

- Commit: `c68dfd1ba145071e1ae65bd3ee981191933a473e` — “Complete lesson 3.2.9 and finalize reusable HTTP client.”
- Branch: `main`.
- Files changed: 6; insertions: 591; deletions: 17.
- Post-commit whitespace validation passed; exit code 0.
- Push succeeded.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Independent GitHub verification confirmed the commit, all six file paths and both documentation files.
- Final full regression: 699/699 passed in 14.68 seconds.

Overall Lesson 3.2 regression growth:

- Full regression at the Lesson 3.1 checkpoint: 426 passing tests.
- Full regression at the Lesson 3.2 checkpoint: 699 passing tests.
- Net increase: 273 permanent automated regression cases, a 64.1% increase from the Lesson 3.1 checkpoint.

## Last verified test result

### Integration, regression and final verification — 2026-12-10

- Starting checkpoint: `d97d62c765531abb9c87dc59616de1910c40ca3a`; working tree clean.
- Starting full regression: 686/686 passed in 13.10 seconds.
- Agent-reported RED-GREEN execution results: initial consumer phase had two failures and two passes; the additional invalid-header fallback phase had one failure and one pass; three agent-reported RED failures total.
- Independently reproduced the configuration-driven demonstration defect with a mock-session `ReadTimeout`; confirmed preserved exception chaining and exactly-once session cleanup. The additional invalid-header fallback was separately identified and covered by its own regression test.
- Added six consumer regression cases and seven integration cases; 13 new permanent test cases total.
- Consumer regression: 6/6 passed in 0.50 seconds.
- HTTP integration regression: 15/15 passed in 3.02 seconds.
- HTTP client regression: 260/260 passed in 5.89 seconds.
- Timeout and transport demonstrations: 8/8 each.
- Final full regression: 699/699 passed in 14.68 seconds.
- Failures: 0; errors: 0; warnings reported: 0.
- Python compilation, dependency integrity and Git whitespace validation passed; all independent verification exit codes were 0.
- Independently verified final regression and source review passed. Lesson 3.2 is completed, committed, pushed and remotely verified.

### Dependency injection and testability — 2026-12-10

- Starting checkpoint: commit `16f959f68b3ad3da5c962cd1a72edb0f49a807d4`; working tree clean and local/remote HEAD matched.
- Starting HTTP client regression: 244/244 passed in 6.07 seconds.
- Starting full regression: 670/670 passed in 13.08 seconds.
- Agent-reported RED phase: 14 failures; 16 permanent regression tests were added and existing tests were preserved.
- Final HTTP client regression: 260/260 passed in 6.69 seconds.
- Final full regression: 686/686 passed in 12.52 seconds.
- Standalone dependency injection demonstration passed.
- Failures: 0; errors: 0; warnings reported: 0.
- Python compilation, dependency integrity and Git whitespace validation passed; all independent verification exit codes were 0.
- Independent source review passed. Implementation, runtime verification, source review and Git finalization are complete.

### Transport exception handling baseline — 2026-12-10

- Starting HTTP client regression: 215/215 passed in 6.03 seconds.
- Starting full regression: 641/641 passed in 14.48 seconds.
- RED phase: 222 collected; 217 passed and five intentional failures in 7.59 seconds; exit code 1 was expected.
- GREEN HTTP client regression: 222/222 passed in 6.37 seconds.
- GREEN full regression: 648/648 passed in 12.61 seconds.
- Extended HTTP client regression: 244/244 passed in 6.07 seconds.
- Extended full regression: 670/670 passed in 13.06 seconds.
- Final full regression: 670/670 passed in 12.72 seconds.
- Corrected integration demonstration: 8/8 passed; exit code 0.
- Final verification exit codes: 0.

### Connection and read timeouts baseline — 2026-12-10

- Starting HTTP client regression: 166/166 passed in 4.31 seconds.
- Starting full regression: 592/592 passed in 10.20 seconds.
- RED phase: 172 collected; 166 passed and six intentional failures in 6.39 seconds.
- GREEN full regression: 598/598 passed in 12.10 seconds.
- Extended HTTP client regression: 215/215 passed in 5.42 seconds.
- Extended full regression: 641/641 passed in 11.93 seconds.
- Final full regression: 641/641 passed in 13.78 seconds.
- Final verification exit codes: 0.

### Default and per-request headers baseline — 2026-12-10

- Initial HTTP client regression: 107/107; initial full regression: 533/533.
- Manual implementation corrected GREEN: HTTP client 108/108; full regression 534/534.
- Header validation corrected GREEN: HTTP client 111/111; full regression 537/537.
- Exception handling: HTTP client 113/113; full regression 539/539.
- Extended HTTP client regression: 166/166; extended full regression: 592/592.
- Final full regression: 592/592 passed in 9.89 seconds.
- Final verification exit codes: 0.

### Configuration-driven initialization baseline — 2026-12-10

- Previous HTTP client regression: 56/56 passed in 1.85 seconds.
- Previous full regression: 482/482 passed in 10.97 seconds.
- RED phase: 85 collected; 57 passed and 28 intentional failures in 3.45 seconds; exit code 1.
- GREEN phase HTTP client regression: 85/85 passed in 2.29 seconds.
- GREEN phase full regression: 511/511 passed in 12.56 seconds.
- Coverage-gap review: 22 new permanent parameterized cases.
- Coverage-gap HTTP client discovery: 107 tests collected in 0.27 seconds.
- Coverage-gap HTTP client regression: 107/107 passed in 2.79 seconds.
- Coverage-gap full regression: 533/533 passed in 9.37 seconds.
- Demonstration with service stopped: 0 passed, 3 failed; exit code 1.
- Demonstration with service running: 3/3 passed; exit code 0.
- Final full regression: 533/533 passed in 9.04 seconds.
- Python compilation: Passed.
- Dependency integrity: Passed.
- Tracked-file Git whitespace validation: Passed.
- Final verification exit codes: 0.
- Warnings: None reported.

### Base URL and endpoint management baseline — 2026-12-09

- Previous full regression: 443/443 passed in 7.28 seconds.
- URL management demonstration: Passed, exit code 0.
- Initial RED phase: 28 collected; 20 passed and 8 intentional failures in 1.27 seconds.
- Corrected RED phase: 35 collected; 20 passed and 15 intentional failures in 1.32 seconds; exit code 1.
- GREEN phase: 35/35 passed in 0.94 seconds.
- Intermediate full regression: 461/461 passed in 9.46 seconds.
- Final HTTP client discovery: 56 tests collected in 0.38 seconds.
- Final HTTP client regression: 56/56 passed in 2.76 seconds.
- Final full regression: 482/482 passed in 11.01 seconds.
- New permanent automated tests: 39.
- Final real HTTP demonstration: 3/3 passed, including HTTP 200 and 404 responses.
- Prepared request URL: `http://127.0.0.1:5000/health`, HTTP 200.
- Python compilation: Passed.
- Dependency integrity: Passed.
- Tracked-file Git whitespace validation: Passed.
- Failures: 0.
- Errors: 0.
- Warnings: None reported.
- Successful verification exit codes: 0.

### Requests Session and connection reuse baseline — 2026-12-09

- Previous Lesson 3.2.1 baseline: 437/437 passed in 7.82 seconds.
- Session state demonstration: 6/6 assertions passed.
- Client lifecycle demonstration: Passed.
- Adapted original unit tests: 11/11 passed in 0.57 seconds.
- Intermediate targeted regression: 12/12 passed in 0.83 seconds.
- Intermediate full regression: 438/438 passed in 6.93 seconds.
- Final test discovery: 17 tests collected in 0.40 seconds.
- Final targeted regression: 17/17 passed in 1.03 seconds.
- Final full regression: 443/443 passed in 7.28 seconds.
- Final real HTTP demonstration: 3/3 passed.
- New permanent automated tests: 6.
- Failures: 0.
- Errors: 0.
- Warnings: 0.
- Python compilation: Passed.
- Exit codes: 0.

### HTTP client architecture baseline — 2026-12-09

- Previous regression baseline: 426/426 passed in 6.94 seconds.
- Standalone HTTP demonstration: 3/3 scenarios passed.
- Targeted HTTP client regression: 11/11 passed in 0.37 seconds.
- Full regression: 437/437 passed in 7.82 seconds.
- New permanent automated tests: 11.
- Failures: 0.
- Errors: 0.
- Warnings: 0.
- Python compilation: Passed.
- Exit codes: All 0.

### HTTP fundamentals and real API requests baseline — 2026-12-09

Subsequent verification:
- Full regression: 426/426 passed in 7.36 seconds.
- Failures: 0.
- Errors: 0.
- Warnings: 0.
- Exit code: 0.
- Python compilation: PASSED.
- `pip check`: PASSED, no broken requirements.
- Exact requirements.txt consistency with virtual-environment `pip freeze`: PASSED.
- Requirements manifest: 31 pinned packages.
- UTF-8 without BOM: PASSED.
- `http_status_demo.py`: PASSED against a running local service for five expected outcomes.
- Git whitespace validation: PASSED.

The historical 426/426 results are retained in the Lesson 3.1 regression records, the 437/437 result of 7.82 seconds is retained as the Lesson 3.2.1 baseline, and 443/443 in 7.28 seconds was the latest overall full-regression result at that earlier milestone.

### Final practical data-driven framework regression baseline — 2026-12-09

- Previous baseline: 339/339 passed in 7.39 seconds.
- Adapter regression: 9/9 passed in 0.14 seconds.
- Reporting regression: 7/7 passed in 0.46 seconds.
- Combined adapter and reporting regression: 16/16 passed in 0.51 seconds.
- CLI end-to-end regression: 9/9 passed in 2.74 seconds.
- Intermediate full regression: 364/364 passed in 5.53 seconds.
- Exit-code contract regression: 4/4 passed in 0.09 seconds.
- Final full regression: 368/368 passed in 5.29 seconds.
- New permanent automated tests: 29.
- Failures: 0.
- Errors: 0.
- Warnings: 0.
- Exit code: 0.

### Final configuration precedence lesson regression baseline — 2026-12-09

- Previous baseline: 336/336 passed in 5.77 seconds.
- Environment switching regression: 15/15 passed in 0.54 seconds.
- Override leakage regression: 16/16 passed in 0.42 seconds.
- Final unified configuration suite: 17/17 passed in 0.38 seconds.
- Full regression: 339/339 passed in 3.58 seconds.
- Failures: 0.
- Errors: 0.
- Warnings: 0.
- Exit code: 0.
- Three new permanent regression tests.
- No production implementation changes or new dependencies.

### Final environment and secrets lesson regression baseline — 2026-12-08

- Previous regression baseline: 239 tests
- Unified configuration integration: 14/14 passed in 0.58 seconds
- Environment component regression: 36/36 passed in 0.22 seconds
- Credential regression: 23/23 passed in 0.45 seconds
- New permanent automated tests: 73
- Full regression: 312/312 passed in 3.79 seconds
- Failed: 0
- Errors: 0
- Warnings: 0
- Exit code: 0

Standalone demonstrations (not included in the Pytest total):

- Typed environment conversion: 20/20 expected outcomes
- Business configuration validation: 6/6 scenarios
- Dotenv precedence: 3/3 scenarios
- Environment adapter: 5/5 explicit verification checks and 8/8 negative scenarios
- Unified configuration demonstration: all five layers verified and seven final checks passed
- Credential demonstration: 6/6 redaction checks and 3/3 negative scenarios

### Final YAML lesson regression baseline — 2026-12-08

- Original Playwright test: 1/1 passed
- JSON regression: 22/22 passed
- CSV regression: 56/56 passed
- YAML configuration validation: 86/86 passed
- YAML configuration merging and negative integration: 28/28 passed
- YAML configuration loader: 25/25 passed
- Strict YAML parser: 18/18 passed
- YAML file operations: 2/2 passed
- YAML–Playwright integration: 1/1 passed
- Total collected: 239
- Passed: 239
- Failed: 0
- Errors: 0
- Warnings: 0
- Duration: 2.58 seconds
- Exit code: 0

Additional verification (not included in the 239-test total):

- Standalone YAML parser limitation scenarios: 12/12
- Standalone strict YAML parser regression: 16/16
- Configuration isolation checks: 5/5
- Environment configuration demonstrations: 3/3
- Standalone YAML–Playwright integration: 1/1 passed
- Original Playwright test followed by YAML integration: 2/2 passed
- Reverse execution order: 2/2 passed

### Combined Pytest regression

- Playwright: 1/1 passed
- JSON regression: 22/22 passed
- CSV validation: 44/44 passed
- CSV execution and reporting: 12/12 passed
- Total collected: 79
- Passed: 79
- Failed: 0
- Errors: 0
- Warnings: 0
- Duration: 1.37 seconds
- Exit code: 0

### JSON regression suite

- Collected: 22
- Passed: 22
- Failed: 0
- Errors: 0
- Warnings: 0
- Duration: 0.25 seconds
- Exit code: 0

### Existing Pytest regression

- Passed: 1
- Failed: 0
- Errors: 0
- Warnings: 0
- Duration: 1.90 seconds

### OOP mini-framework regression

- Total regression functions: 5
- Passed: 5
- Failed: 0
- Errors: 0
- Exit code: 0

### Mini-framework demonstration execution

- Total test cases: 9
- PASSED: 3
- FAILED: 3
- ERROR: 3
- Pass rate: 33.33%
- Expected exit code: 2
- All expected verdicts verified

### Additional verification

- Dependency integrity: PASSED
- Python compilation: PASSED
- Module import verification: PASSED
- Pytest discovery verification: PASSED

## Technical debt

- TD-001: Resolved on 2026-12-04 — Docker Desktop engine restored after the Windows restart; successfully pulled and executed the hello-world image. The root cause was not conclusively identified.
- TD-002: Resolved on 2026-12-04 — GitHub Copilot Chat, repository context awareness, instruction compliance and inline Python code completion were successfully verified.
- TD-003: Resolved on 2026-12-04 — The PytestRemovedIn10Warning originated from the base_url fixture in pytest-playwright 0.10.0. Downgraded Pytest from 9.2.0 to 9.1.0 as a compatibility workaround; no dependency conflicts were found.
- TD-004: Resolved on 2026-12-04 — Regenerated requirements.txt using UTF-8 without BOM and verified the BOM absence programmatically.
- TD-005: Resolved on 2026-12-06 — Pytest incorrectly discovered the mini-framework test_cases.py implementation module and attempted to collect imported TestResult and TestStatus classes. Added pytest.ini with testpaths = tests. Collection and execution regression passed without warnings. The independent mini-framework regression remained unaffected.
- TD-006: Resolved on 2026-12-07 — Windows newline conversion caused a false failure in the multiline CSV regression scenario. Explicit newline handling resolved the issue. Permanent LF and CRLF regression tests were added.
- TD-007: Resolved on 2026-12-07 — Incorrect indentation in the CSV regression runner caused incomplete scenario counting. Execution block corrected and counter consistency verification added.
- TD-008: Resolved on 2026-12-07 — JSON regression tests were excluded from automatic Pytest discovery because they resided outside the configured tests directory. The regression file was relocated without source modifications. At that milestone, all 79 tests were automatically discovered and passing.
- TD-009: Resolved on 2026-12-08 — Unexpected requirements.txt changes occurred during dependency file regeneration. Restored the committed dependency baseline and explicitly added PyYAML==6.0.4. Installed dependencies were verified against the expected versions. The exact root cause of the unexpected regeneration output was not established.
- TD-010: Resolved on 2026-12-08 — Incorrect indentation and duplicated implementation caused repeated reporting and serialization console headings. Corrected the implementation and added permanent console output regression using the Pytest capsys fixture.
- TD-011: Resolved on 2026-12-08 — Inconsistent standalone and package-based imports could cause module resolution problems and inconsistent exception class identities. Reusable YAML components were standardized on package-based imports.
- TD-012: Resolved on 2026-12-08 — The YAML–Playwright integration test passed independently but failed during full regression with an asyncio event loop conflict. The custom fixture attempted to initialize a second synchronous Playwright session while the pytest-playwright session was active. Resolved by injecting the plugin-managed playwright fixture and retaining independent browser lifecycle management. Verified standalone execution, both execution orders and the full 239-test regression.
- TD-013: Resolved on 2026-12-09 — Execution retry upper boundaries were inconsistent: the environment adapter rejected six retries while runtime overrides accepted them. Shared configuration constraints and maximum-boundary support were added; all five configuration sources now enforce the 0–5 retry boundary consistently. Six retries were rejected by environment variables and runtime overrides after correction.
- TD-014: Resolved on 2026-12-09 — Regenerating requirements.txt through an unqualified Python executable in `subprocess.check_output` selected the system Python installation instead of the active virtual environment. Direct PowerShell execution selected the project virtual environment and returned 31 packages; implicit subprocess execution selected the system Python and returned eight packages; explicit subprocess execution using `sys.executable` selected the project virtual environment and returned 31 packages. The original requirements.txt was restored, then regenerated with `sys.executable`, with exact manifest consistency, 31 pinned packages including all 13 previously pinned packages and 18 new packages, UTF-8 without BOM, dependency integrity and the full 368-test regression verified after correction.

## Technical debt resolution lessons

- A Windows restart can restore a Docker Desktop engine after a prior engine failure even when the underlying root cause cannot be determined conclusively.
- Successful Docker execution should include an actual pull and container run rather than only confirming that Docker Desktop is open.
- Copilot verification should cover chat, repository awareness, instruction compliance and inline code completion as separate capabilities.
- pytest-playwright fixture compatibility can require checking the installed pytest and pytest-playwright versions together; the Pytest 9.1.0 downgrade resolved the `base_url` warning without dependency conflicts.
- requirements.txt encoding should be explicitly confirmed as UTF-8 without BOM, preferably by programmatic verification after regeneration.
- Pytest discovery boundaries should be explicitly configured to prevent implementation modules from being incorrectly collected as test modules.
- Test fixture generation must explicitly control newline handling when exact multiline string preservation is required.
- Regression runners must verify that the number of processed scenarios matches the expected scenario count.
- Successful execution exit codes do not guarantee complete test discovery.
- Automated regression tests should reside within the configured test discovery boundaries.
- Dependency-file regeneration can produce unexpected changes; compare against the committed baseline and verify the installed package versions rather than assuming generated output is correct.
- Regression tests should assert user-visible console behavior when duplicate output would obscure execution results.
- Reusable package components should use consistent package-based imports to avoid module resolution and exception identity differences.
- Integrations must reuse plugin-managed asynchronous resources where applicable; independent ownership of a browser lifecycle does not justify initializing a conflicting event loop.
- Run integration tests independently, in both execution orders, and as part of the full suite to expose fixture lifecycle and order dependencies.
- Defects should be reproduced before correction, expected failures should be retained as evidence of the RED phase, and shared boundaries should have one source of truth across configuration paths.
- Python subprocesses that must inherit the parent interpreter environment should launch through `sys.executable`; TD-009 is a potentially related historical dependency-manifest incident, but its original root cause was not conclusively established.

## Next action

Curriculum continuation: pending planning. No subsequent lesson is explicitly established; do not begin a new lesson until the next curriculum step is planned.

Curriculum decision agreed on 2026-12-08: avoid repeating verified material or significantly expanding foundational lessons. Prioritize reusable portfolio components and progress toward real REST API and UI automation, professional framework architecture, SQL, Docker/CI/CD, and controlled agentic execution with MCP. Introduce advanced Python topics when needed for practical work. Maintain regression, documentation and Git verification discipline.

Lessons 2.8.7, 2.8.8 and 2.8.9 are completed.

Lesson 3.1 is completed.

Lesson 3.2.1 is completed.

Lesson 3.2.2 is completed.

Lesson 2.8 — File Handling and Configuration is completed.

Lesson 3 — REST API Testing is in progress.

Lesson 3.1 commit e97c0f6 was successfully pushed and independently verified on the remote main branch.

Lesson 2.8.9 commit 4342863 was successfully pushed and verified on the remote main branch.

Lessons 3.2.1 and 3.2.2 were committed together as commit 7e00d4c — “Complete lessons 3.2.1 and 3.2.2 - Reusable HTTP client and Session lifecycle” — and successfully pushed to branch main. Full SHA: 7e00d4cf06a26c66a83d183ae7518c2e4220c4f4. The local and remote commit hashes are identical, independent GitHub verification succeeded, and the working tree was clean after the push.

The commit contains 7 files with 769 insertions and 25 deletions. Independent remote verification of COURSE_STATE.md succeeded, staged whitespace validation passed, dependency integrity passed and Python compilation passed.

At the Lesson 3.2.7 checkpoint, the latest verified regression was 670/670 passed in 12.72 seconds. Lessons 3.2.1 through 3.2.7 were completed, committed, pushed and remotely verified. Lesson 3.2.7 commit `3014a24eb115aa07eb445eb9a6f94b543134fda8` on `main` contains 9 files changed, 1,075 insertions and 16 deletions. The push succeeded, local and remote hashes matched, the working tree was clean, and independent GitHub verification confirmed the commit, all nine paths and both documentation files.

At the Lesson 3.2.9 checkpoint, Week 1 — Lesson 3.2.9 and Lesson 3.2 — Reusable Python HTTP Client were completed, committed, pushed and remotely verified as commit `c68dfd1ba145071e1ae65bd3ee981191933a473e` on `main`. Full regression: 699/699 passed in 14.68 seconds; HTTP client regression: 260/260 passed in 5.89 seconds; HTTP integration regression: 15/15 passed in 3.02 seconds. All nine Lesson 3.2 sublessons were complete; Lesson 3 remained in progress.

### Week 1 — Lesson 3.3.1: HTTP Method Semantics and Idempotency

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

#### Starting checkpoint

- Commit: `ac8746dd77cd9ccf67897874203710bf7d575aa2`.
- Working tree was clean.
- Initial full regression: 699/699 passed in 15.94 seconds.

#### Implementation

- Created `exercises/api_testing/http_method_semantics_experiment.py`.
- Used isolated Flask applications, in-memory resource stores and Flask `test_client`.
- Demonstrated repeated GET, POST, PUT, idempotent assignment PATCH, non-idempotent increment PATCH and repeated DELETE behavior.
- Added explicit HTTP status, response and resource-state assertions, scenario failure reporting, nonzero failure exit handling and module import safety.
- No existing HTTP client or Flask service was modified.
- No new permanent Pytest tests or dependencies were added.

#### Verified results

- Standalone experiment: 6/6 scenarios passed.
- Import safety: passed.
- Pylance diagnostics: none.
- Independent ChatGPT source review: approved.
- Final full regression: 699/699 passed in 20.77 seconds.

#### Considerations for Lesson 3.3.2

The following are considerations for the experimental implementation and the upcoming local CRUD service lesson, not unresolved defects in the existing HTTP client:

- Potential ID allocation collision when PUT creates a resource.
- Resource ID immutability.
- Request payload validation.
- Explicit rejection of Boolean values where integer values are required.

#### Git finalization

- Commit: `9f03389b628a37b43cf376be4cbabac5e1f6ff61` — “Complete lesson 3.3.1 - HTTP method semantics and idempotency”.
- Branch: `main`.
- Files changed: 3; insertions: 352; deletions: 3.
- Push succeeded; local and remote commit hashes are identical.
- Working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, remote branch HEAD and all three changed file paths.
- Staged whitespace validation passed.

Lesson 3.3.1 is completed, committed, pushed and remotely verified. Lesson 3.3 remains in progress. Next lesson: Week 1 — Lesson 3.3.2 — Local Flask CRUD Service.

### Week 1 — Lesson 3.3.2: Local Flask CRUD Service

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; Lesson 3.3.2 is not integrated into `main`.

#### Starting checkpoint

- Feature branch: `feature/lesson-3.3`.
- Starting commit: `f8dc2139983b0c8bcfd97ba033b06dfd4f3a3841`.
- Main branch baseline: `41933812444e915259818679e866fca1680371a3`.
- Initial full regression: 699/699 passed in 16.95 seconds.
- Repository governance transition was completed and independently verified.

#### RED, application-factory and GREEN checkpoints

- Initial RED: 66 tests collected; 1 passed, 1 failed and 64 fixture setup errors in 1.64 seconds; expected exit code 1. The missing `service.create_app()` was the common cause.
- Intermediate application-factory checkpoint: existing HTTP integration 15/15 passed in 3.06 seconds; CRUD regression 1 passed and 65 failed with zero setup errors in 1.66 seconds; expected RED exit code 1.
- The factory checkpoint preserved existing endpoint definitions and the module-level `app` compatibility export.
- GREEN: CRUD regression 66/66 passed in 1.40 seconds; HTTP integration 15/15 passed in 2.73 seconds; standalone HTTP method semantics experiment 6/6 passed.
- Independent implementation source review approved.

#### Final verification

- Final CRUD regression: 76/76 passed in 1.35 seconds.
- HTTP integration: 15/15 passed in 3.15 seconds.
- Full regression: 775/775 passed in 17.39 seconds.
- Failures: 0; errors: 0.
- Python compilation, dependency integrity and tracked-file Git whitespace validation passed.
- No new dependencies were introduced.
- Independent test source review approved.
- Current Pylance diagnostics: none in `service.py` or `tests/test_flask_crud_service.py`.
- `service.py` was not modified during the final coverage-gap pass.

#### Git finalization

- Commit: `5b0e71b3502f75b7c596d7e2f43bb717a32688a4` on `feature/lesson-3.3`.
- Files changed: 4; insertions: 966; deletions: 75.
- The push succeeded; local and remote commit hashes matched.
- The working tree was clean after the push.
- Independent remote verification succeeded.
- `main` remained at `41933812444e915259818679e866fca1680371a3`; Lesson 3.3.2 is not integrated into `main`.

#### Lesson 3.3 roadmap

Original roadmap agreed on December 10, 2026:

1. 3.3.1 — HTTP Method Semantics and Idempotency
2. 3.3.2 — Local Flask CRUD Service
3. 3.3.3 — Generic HTTP Request Architecture
4. 3.3.4 — POST and JSON Request Bodies
5. 3.3.5 — PUT and PATCH Operations
6. 3.3.6 — DELETE Operations
7. 3.3.7 — Complete CRUD Lifecycle Automation
8. 3.3.8 — Regression and Integration Verification

Next planned sublesson: 3.3.4 — POST and JSON Request Bodies.

### Week 1 — Lesson 3.3.3: Generic HTTP Request Architecture

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; Lesson 3.3.3 is not integrated into `main`.

#### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `5b0e71b3502f75b7c596d7e2f43bb717a32688a4`.
- Working tree was clean.
- Initial full regression: 775/775 passed in 16.43 seconds.

#### Architecture

- Introduced the generic `HttpClient.request(method, endpoint, *, headers=None, timeout=None)` method for GET, POST, PUT, PATCH and DELETE.
- Method validation rejects non-string inputs with `TypeError`; rejects empty, whitespace-padded, non-ASCII and unsupported methods with `ValueError`; and validates ASCII before uppercase normalization.
- Supported method names are case-insensitive and normalized to uppercase. The closed-client check remains the first request lifecycle check.
- Reused existing URL, header and timeout validation and centralized transport exception handling.
- Dispatch uses `Session.request`. Omitted headers remain distinct from an explicitly empty dictionary.
- The original `requests.Response` is returned unchanged. Existing transport exception types, messages, ordering and exception chaining are preserved.
- The existing public `get` interface delegates to the generic request path.
- Migrated affected transport mocks and assertions without weakening existing regression coverage.

#### RED checkpoint

- Generic request regression: 32 expected failures in 0.64 seconds: 31 `AttributeError` failures caused by the missing `request` method and one GET-delegation `AssertionError`; zero collection errors.
- Existing regression excluding the new module: 775/775 passed in 17.07 seconds.

#### GREEN checkpoint

- Generic request regression: 32/32 passed in 0.40 seconds.
- Existing HTTP client, integration and demo-consumer regression: 281/281 passed in 9.24 seconds.
- Combined targeted regression: 313/313 passed.
- Independent implementation and regression source review approved.
- Unicode source integrity was verified using Python UTF-8 decoding and ASCII representations. No corrections were necessary for the Unicode test inputs.

#### Final verification

- Full regression: 807/807 passed in 15.38 seconds.
- Added 32 permanent automated regression cases.
- Dependency injection demonstration passed.
- Python compilation passed with exit code 0; dependency integrity and tracked-file Git whitespace validation passed.
- No dependencies were added.
- Copilot reported no Pylance errors; unused-symbol warnings were reported and unrelated cleanup was deferred.

#### Git finalization

- Commit: `24d2533c0917078984694e7ff40184d5f1b44c0c` — “Complete lesson 3.3.3 - Generic HTTP request architecture.”
- Branch: `feature/lesson-3.3`.
- Files changed: 7; insertions: 552; deletions: 71.
- Staged whitespace validation passed.
- Push succeeded; local and remote commit hashes matched.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all seven changed file paths and the remote feature branch HEAD.
- `main` remains unchanged at `41933812444e915259818679e866fca1680371a3`; Lesson 3.3.3 is not integrated into `main`.

#### Files created

- `tests/test_http_request.py`.

#### Files modified

- `exercises/api_testing/http_client.py`.
- `exercises/api_testing/dependency_injection_demo.py`.
- `tests/test_http_client.py`.
- `tests/test_http_demo_consumers.py`.

#### Compatibility and limitations

- Injected session implementations must support `Session.request`, consistent with the declared `requests.Session` interface; GET-only custom session doubles are no longer sufficient.
- JSON request bodies and CRUD convenience methods are deferred to subsequent lessons.
- Real HTTP CRUD lifecycle verification remains deferred.
- An initial run used an incorrect Python interpreter and encountered a collection `SyntaxError`. Explicit use of the project virtual-environment interpreter resolved the issue; the system interpreter version was not conclusively identified.
- Manual runtime verification was adopted to avoid repeated agent terminal execution problems.

Lesson 3.3.3 is completed, committed, pushed and independently remotely verified on its feature branch. Lesson 3.3 remains in progress; Lesson 3.3.3 is not integrated into `main`.

Next lesson: Week 1 — Lesson 3.3.4 — POST and JSON Request Bodies.

### Week 1 — Lesson 3.3.4: POST and JSON Request Bodies

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; Lesson 3.3.4 is not integrated into `main`.

#### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `1e9f0603527629aef68f488302580d3ebdc4a281`.
- Working tree was clean; local and remote HEAD were identical.
- Python 3.12.1.
- Initial full regression: 807/807 passed in 16.37 seconds.
- Dependency integrity passed.

#### RED phase

- Initial collection: 18 tests.
- Initial RED: 16 failed and 2 passed in 0.70 seconds.
- Independent review identified a false-positive invalid-headers case: it matched a `TypeError` raised for an unrelated reason. The validation tests were corrected to assert exception messages.
- Corrected RED: 17 failed and 1 legitimate pass in 0.83 seconds; zero collection errors.
- Existing regression: 807/807 passed in 15.17 seconds.

#### Implementation

- Added a keyword-only `json` argument to `HttpClient.request()` and the public `HttpClient.post()` convenience method.
- POST delegates to the generic request execution path.
- Omitted JSON and explicit `None` represent an absent body. Non-`None` payloads are forwarded unchanged, including empty dictionaries, empty lists, `False`, zero and empty strings.
- Requests owns JSON serialization and automatic `Content-Type` handling. Explicit caller headers remain supported.
- Existing validation, timeout handling, transport exceptions, response identity and session lifecycle behavior were preserved.
- No dependencies were added.

#### GREEN checkpoint

- Initial JSON regression: 18/18 passed in 0.48 seconds.
- Existing HTTP client and generic request regression: 292/292 passed in 10.45 seconds.
- Intermediate full regression: 825/825 passed in 15.28 seconds.
- Independent implementation source review approved.

#### Final coverage

- Added 12 real Requests preparation tests using `Session.send` mocks to prevent network transmission.
- Verified JSON serialization, decoded scalar types, `Content-Type`, `Content-Length`, omitted payloads, custom headers, explicit `Content-Type` and native serialization exceptions.
- Independent test source review approved.
- Final JSON regression: 30/30 passed in 0.47 seconds.

#### Final verification

- Full regression: 837/837 passed in 15.40 seconds.
- Failures: 0; errors: 0.
- Added 30 permanent automated regression cases.
- Python compilation passed with exit code 0; dependency integrity and tracked-file Git whitespace validation passed.
- Staged whitespace validation passed.

#### Git finalization

- Commit: `a1bbcd882dab5761fd14e1800f1056dd6341f5ea` — “Complete lesson 3.3.4 - POST and JSON request bodies.”
- Branch: `feature/lesson-3.3`.
- Files changed: 4; insertions: 595; deletions: 3.
- Staged whitespace validation passed.
- Push succeeded. Local HEAD, remote-tracking HEAD and `git ls-remote` returned identical commit hashes.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all four changed file paths and the remote feature branch HEAD.
- `main` remains unchanged at `41933812444e915259818679e866fca1680371a3`; Lesson 3.3.4 is not integrated into `main`.

#### Files created

- `tests/test_http_json_requests.py`.

#### Files modified

- `exercises/api_testing/http_client.py`.

#### Lesson learned and limitations

- Exception-type-only assertions can produce false-positive tests when unrelated failures raise the same exception type. Verify specific exception messages when necessary.
- Mocked transport calls verify argument forwarding; real `PreparedRequest` tests verify serialization behavior.
- Explicit `None` does not represent literal JSON `null`.
- Real HTTP CRUD lifecycle verification remains deferred to Lesson 3.3.7.
- PUT, PATCH and DELETE convenience methods remain deferred.

Lesson 3.3.4 is completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; Lesson 3.3.4 is not integrated into `main`.

Next lesson: Week 1 — Lesson 3.3.5 — PUT and PATCH Operations.

### Week 1 — Lesson 3.3.5: PUT and PATCH Operations

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; Lesson 3.3.5 is not integrated into `main`.

#### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `46e7e57cc90b00bffcf616df5615c7a2a53cd9ce`; independently remotely verified.
- Working tree was clean.
- Previous verified full regression: 837/837 passed.
- The previous runtime baseline was reused because the intervening commit modified documentation only.

#### RED phase

- Eight tests collected in 0.28 seconds.
- Eight expected `AttributeError` failures in 0.38 seconds, caused by the missing `put()` and `patch()` methods.
- Zero collection errors; production code remained unchanged.

#### Implementation

- Added public `HttpClient.put()` and `HttpClient.patch()` methods following the existing `post()` signature.
- Both delegate directly to the generic `request()` method, forwarding endpoint, JSON payload, headers and timeout unchanged.
- Response identity is preserved. Generic request execution remains unchanged.
- No new abstractions or dependencies were added.

#### Regression coverage

- Verified correct PUT and PATCH delegation, explicit argument forwarding, optional argument defaults, mocked session dispatch, response identity, payload and header immutability, and closed-client rejection without transport execution.

#### Final verification

- Targeted regression: 8/8 passed in 0.43 seconds.
- Full regression: 845/845 passed in 19.47 seconds.
- Failures: 0; errors: 0.
- Added 8 permanent regression cases.
- Independent implementation and test source reviews approved.
- Python compilation passed with exit code 0; dependency integrity and tracked-file whitespace validation passed.
- Staged whitespace validation passed.

#### Git finalization

- Commit: `3109450878085967e329c14c4932f03a471586f1` — “Complete lesson 3.3.5 - PUT and PATCH operations.”
- Branch: `feature/lesson-3.3`.
- Files changed: 4; insertions: 307; deletions: 2.
- Staged whitespace validation passed.
- Push succeeded. Local HEAD, remote-tracking HEAD and `git ls-remote` returned identical commit hashes.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all four changed file paths and the remote feature branch HEAD.
- `main` was independently confirmed unchanged at `41933812444e915259818679e866fca1680371a3`; Lesson 3.3.5 is not integrated into `main`.

#### Files created

- `tests/test_http_update_requests.py`.

#### Files modified

- `exercises/api_testing/http_client.py`.

#### Architectural lesson and limitations

- A centralized request execution path lets HTTP convenience methods remain thin wrappers without duplicating transport, serialization, validation or exception handling.
- The DELETE convenience method remains deferred.
- Real HTTP CRUD lifecycle verification remains deferred to Lesson 3.3.7.

Lesson 3.3.5 is completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; Lesson 3.3.5 is not integrated into `main`.

Next lesson: Week 1 — Lesson 3.3.6 — DELETE Operations.

### Week 1 — Lesson 3.3.6: DELETE Operations

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; Lesson 3.3.6 is not integrated into `main`.

#### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `965178dd3dabc0ebc8e2df9d169e053c09c7602c`; independently remotely verified.
- Working tree was clean.
- Previous verified full regression: 845/845 passed.
- The previous runtime baseline was reused because the intervening commit modified documentation only.

#### RED phase

- Four tests collected in 0.38 seconds.
- Four expected `AttributeError` failures in 0.38 seconds, all caused by the missing `delete()` method.
- Zero collection errors; production code remained unchanged.

#### Implementation

- Added public `HttpClient.delete()` following the existing `get()` signature and delegation pattern.
- Delegates directly to `request()` using `DELETE`, forwarding endpoint, headers and timeout unchanged.
- Returns the original response object.
- Does not introduce a JSON body argument; generic `request()` remains available for APIs that explicitly require DELETE request bodies.
- Existing transport architecture remains unchanged; no new abstractions or dependencies were added.

#### Regression coverage

- Verified correct DELETE delegation, optional argument defaults, mocked session dispatch to the correct URL, header and timeout forwarding, absence of a JSON body, header immutability, response identity, and closed-client rejection without transport execution.

#### Final verification

- Targeted regression: 4/4 passed in 0.38 seconds.
- Full regression: 849/849 passed in 15.67 seconds.
- Failures: 0; errors: 0.
- Added 4 permanent regression cases.
- Independent implementation and test source reviews approved.
- Python compilation passed with exit code 0; dependency integrity and tracked-file whitespace validation passed.
- Staged whitespace validation passed.

#### Files created

- `tests/test_http_delete_requests.py`.

#### Files modified

- `exercises/api_testing/http_client.py`.

#### Architectural milestone and limitations

- All five public HTTP convenience methods are implemented and locally verified: GET, POST, PUT, PATCH and DELETE.
- Real HTTP CRUD lifecycle verification remains deferred to Lesson 3.3.7.

#### Git finalization

- Commit: `a3d7adfc23d89ed1b61dd9201dd0c5a8fb4d2e2c` — “Complete lesson 3.3.6 - DELETE operations.”
- Branch: `feature/lesson-3.3`.
- Files changed: 4; insertions: 244; deletions: 2.
- Staged whitespace validation passed.
- Push succeeded. Local HEAD, remote-tracking HEAD and `git ls-remote` returned identical commit hashes.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all four changed file paths and the remote feature branch HEAD.
- `main` was independently confirmed unchanged at `41933812444e915259818679e866fca1680371a3`; Lesson 3.3.6 is not integrated into `main`.

Lesson 3.3.6 is completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; Lesson 3.3.6 is not integrated into `main`.

Next lesson: Week 1 — Lesson 3.3.7 — Complete CRUD Lifecycle Automation.

### Week 1 — Lesson 3.3.7: Complete CRUD Lifecycle Automation

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; Lesson 3.3.7 is not integrated into `main`.

#### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `c4e98b98179b81ef3acd1383c89c6cf759e8826a`; independently remotely verified.
- Working tree was clean.
- Previous verified full regression: 849/849 passed.
- Existing HTTP and Flask CRUD infrastructure was independently inspected.

#### Implementation

- Created `tests/test_http_crud_integration.py`.
- Reused the existing `HttpClient`, Flask `create_app()`, response processing and assertion utilities.
- Added real HTTP integration over localhost with a function-scoped fresh Flask application and Werkzeug server, dynamic port allocation, disabled environment proxy handling, and bounded connection and read timeouts.
- Used real Requests sessions without mocked transport; no external network access, production code changes or new dependencies.
- No artificial RED phase was required because the production functionality already existed.

#### Integration coverage

- Complete CRUD lifecycle, POST non-idempotency, PUT replacement idempotency, PATCH assignment idempotency, repeated DELETE, invalid creation, rejected update state preservation, missing-resource handling for GET/PUT/PATCH/DELETE, unsupported request media type, resource isolation, structured error responses and persisted state verification.
- Added 14 permanent integration test cases.

#### Fixture source review and correction

- Independent review identified a potential resource leak if fixture initialization failed before entering the cleanup block.
- Corrected the fixture to protect partial initialization and guarantee server socket cleanup, close a session if `HttpClient` initialization fails, and leave session ownership with `HttpClient` after successful initialization.
- Server shutdown is conditional on successful thread startup. Cleanup uses a bounded thread join and verifies termination.
- All 14 functional scenarios were preserved. The corrected fixture was independently reviewed and approved; partial initialization failure paths were reviewed in source but not exercised through fault injection.

#### Final verification

- Initial integration regression: 14/14 passed in 3.05 seconds.
- Final CRUD integration regression: 14/14 passed in 2.98 seconds.
- Existing HTTP integration followed by CRUD integration: 29/29 passed in 4.41 seconds.
- Reverse execution order: 29/29 passed in 3.91 seconds.
- Full regression: 863/863 passed in 17.18 seconds.
- Failures: 0; errors: 0.
- Python compilation and dependency integrity passed.
- Tracked-file and staged whitespace validation passed.

#### Files created

- `tests/test_http_crud_integration.py`.

#### Production files modified

- None.

#### Architectural milestone

- The reusable HTTP client, JSON request handling, Flask CRUD service, response processing and assertion utilities operate together through real HTTP communication.
- Lesson 3.3 remains in progress; Lesson 3.3.7 is not integrated into `main`.

#### Git finalization

- Commit: `d1a4322a9f530f2a8e7a67b17ddf029b16a018b6` — “Complete lesson 3.3.7 - CRUD lifecycle automation.”
- Branch: `feature/lesson-3.3`.
- Files changed: 3; insertions: 562; deletions: 2.
- Staged whitespace validation passed.
- Push succeeded. Local HEAD, remote-tracking HEAD and `git ls-remote` returned identical commit hashes.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all three changed file paths and the remote feature branch HEAD.
- `main` was independently confirmed unchanged at `41933812444e915259818679e866fca1680371a3`; Lesson 3.3.7 is not integrated into `main`.

Lesson 3.3.7 is completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; Lesson 3.3.7 is not integrated into `main`.

Next lesson: Week 1 — Lesson 3.3.8 — Regression and Integration Verification.

### Week 1 — Lesson 3.3.8: Regression and Integration Verification

Date: 2026-12-11

Historical pre-merge status (before PR #2): Technical implementation and pre-merge release-readiness verification were completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`; pull request creation, merge and post-merge verification were pending at that checkpoint. Integration was subsequently completed; see the consolidated record below.

#### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `b1e934569c4879e971a1e03d6dd97647f1fe4c08`.
- Main baseline: `41933812444e915259818679e866fca1680371a3`.
- Working tree was clean; the remote feature branch was independently verified.
- Feature branch was 12 commits ahead and 0 behind `main`.
- 14 changed files; 3,363 insertions and 141 deletions.
- Previous verified regression: 863/863 passed.

#### Cumulative release-readiness review

- Confirmed that the objectives of Lessons 3.3.1 through 3.3.7 are satisfied.
- Reviewed the centralized HTTP request architecture, all five convenience methods, session ownership and lifecycle, JSON serialization, and transport exception contracts.
- Reviewed Flask CRUD semantics, validation, structured errors, state preservation, resource isolation and idempotency.
- Confirmed reuse of response processing and assertion utilities, no duplicated production transport logic and no unrelated scope expansion.
- No blocking defects were identified.
- Pylance reported zero errors and six unused-variable diagnostics.
- Cumulative branch whitespace validation passed.

#### Initial final quality gates

- Full regression: 863/863 passed in 17.88 seconds.
- Python compilation passed with exit code 0.
- Dependency integrity passed.

#### Targeted coverage improvement

- Extended the existing generic JSON-forwarding parameterization in `tests/test_http_json_requests.py` to cover DELETE as well as PUT and PATCH.
- Renamed the test function to reflect all three methods; existing assertions were preserved.
- Added exactly one permanent regression case; no production code or dependencies changed.
- Independent diff review approved.

#### Final verification

- JSON request regression: 31/31 passed in 0.60 seconds.
- Full regression: 864/864 passed in 16.68 seconds.
- Failures: 0; errors: 0.
- Python compilation and dependency integrity passed.
- Tracked-file whitespace validation passed.
- Staged whitespace validation and cumulative whitespace validation against `main` passed.

#### Accepted non-blocking limitations

- The existing HTTP integration fixture uses default environment proxy behavior.
- CRUD fixture partial-initialization failure paths were reviewed but not fault-injected.
- Six unused-variable Pylance diagnostics were left unchanged.
- CI gates will be introduced at the planned CI/CD stage.

#### Historical pre-merge milestone

- All eight sublessons are technically completed, committed, pushed and independently remotely verified. The feature branch is ready for pull request preparation.
- At this checkpoint, Lesson 3.3 remained in progress and was not integrated into `main`; the pull request and merge had not yet been completed.
- The next curriculum lesson was held until Lesson 3.3 integration and post-merge verification.

#### Git finalization

- Commit: `1ee68bdb12e7bbeec2ef3173b11e2bbf1bf48a6f` — “Complete lesson 3.3.8 - Regression and integration verification.”
- Branch: `feature/lesson-3.3`.
- Files changed: 3; insertions: 131; deletions: 8.
- Staged whitespace validation and cumulative whitespace validation against `main` passed.
- Push succeeded. Local HEAD, remote-tracking HEAD and `git ls-remote` returned identical commit hashes.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all three changed file paths and the remote feature branch HEAD.
- `main` was independently confirmed unchanged at `41933812444e915259818679e866fca1680371a3`.
- The feature branch is 13 commits ahead and 0 behind `main`, with 14 cumulative changed files.

Historical checkpoint note: The preceding Lesson 3.3 sublesson records describe their status at the time, before Lesson 3.3 was integrated into `main`. Any pending-integration language in those records is historical; the consolidated integration status below is current.

## Lesson 3.3 — Integration Record

Date: 2026-12-11

Status: Lesson 3.3 is fully completed, committed, pushed, merged into `main` and independently verified. All eight sublessons are completed.

### Pull request and merge

- Pull request: [yevgenylevin/agentic-qa-framework#2](https://github.com/yevgenylevin/agentic-qa-framework/pull/2) — “Complete Lesson 3.3 - REST API CRUD Automation.”
- Previous `main` baseline: `41933812444e915259818679e866fca1680371a3`.
- Final feature branch commit: `f5fe1b035037cb2451f74454aaf2ce8c5474d539`.
- Merge commit: `58f7229c04803a94e50dbb26602bd907886c15d3`.
- Merge strategy: regular merge commit. Both merge parents were independently confirmed, and all 14 feature branch commits were preserved.
- The merged change contains 14 files, 3,519 insertions and 146 deletions. No content differences remained between the final feature branch and merged `main`.
- The pull request was reviewed and approved by ChatGPT within the course workflow; the user performed the GitHub merge.
- Independent remote merge verification passed.

### Post-merge verification

- Local `main` was synchronized using `git pull --ff-only`.
- Local HEAD, remote-tracking HEAD and `git ls-remote` returned the same merge commit hash.
- Full regression: 864/864 passed in 17.75 seconds; failures: 0; errors: 0.
- Python compilation, dependency integrity and whitespace validation passed.
- The working tree was clean after post-merge verification.

### Feature branch cleanup

- The feature branch was confirmed merged into `main`, then safely deleted locally with `git branch -d` and deleted remotely.
- Remote-tracking references were pruned.
- Independent GitHub verification confirmed that only `main` remains; `main` HEAD was unchanged after cleanup.
- The complete feature commit history was preserved.

### Lesson summary and accepted limitations

- All eight sublessons are completed.
- This was the first complete lightweight GitHub Flow integration in the course.
- The regression baseline increased from 699 to 864 tests during feature branch development: 165 new permanent regression cases.
- No known blocking defects remain.
- Previously accepted non-blocking limitations remain: the existing HTTP integration fixture uses default environment proxy behavior; CRUD fixture partial-initialization failure paths were reviewed but not fault-injected; six unused-variable Pylance diagnostics were left unchanged; CI gates are planned for the CI/CD stage.

Lesson 3.3 is completed and integrated into `main`. Pull request, merge, post-merge verification and feature branch cleanup are complete.

Next curriculum lesson: pending planning. No subsequent lesson is explicitly established; do not begin a new lesson until the next curriculum step is planned.

## Repository

https://github.com/yevgenylevin/agentic-qa-framework

## Course scope

Python, Pytest, Playwright, REST API, SQL, agentic AI, MCP, Docker, CI/CD and GitHub.


## Curriculum benchmark and tooling strategy (2026-12-11)

Agreed planning refinement: retain the existing portfolio objectives and lesson checkpoint while checking relevant Israeli QA automation syllabi and supplementary learning resources before each major lesson. Introduce appropriate professional tools through bounded, practical exercises rather than parallel courses.

- Core direction (unchanged): Python, Pytest, Requests/REST API, Playwright, SQL, Git/GitHub, Docker, CI/CD, agentic AI and MCP.
- Complementary practical candidates: Postman, cURL, Swagger/OpenAPI, browser DevTools, a database client (e.g. DBeaver), coverage and reporting (e.g. pytest-cov and Allure), and one performance tool (e.g. k6 or JMeter).
- Selective familiarity or optional exercises: Newman/Postman CLI, Jira/Xray or TestRail, Wireshark, OWASP ZAP, Selenium, Appium, NoSQL, cloud browser platforms, and static analysis tools. Choose depth based on project and role relevance.
- Knowledge checkpoints: requirements traceability and test design, HTTP/authentication/contracts, DOM and browser/network debugging, fixtures and Page Object Model, database integrity, reporting and diagnostics, performance metrics, AI product evaluation, and controlled agentic execution.
- For the current API stage, consider a small Postman collection against the existing Flask service, environment templates without secrets, and representative assertions. Do not replicate the Python regression suite. Consider OpenAPI and CLI exploration when relevant.
- Benchmark sources and rationale: see the dated curriculum review in `COURSE_NOTES.md`. These are candidates, not newly mandatory lessons or installed dependencies.

Lesson 3.3 remains completed and integrated. The next lesson remains pending planning. No lesson completion status, test baseline, or implementation is changed by this decision.

## Coding agent usage and allowance strategy (2026-12-11)

The user approved the usage policy in `AGENTS.md`: continue using the included Copilot allowance until exhausted, then use Codex selectively to maximize useful progress until the next allowance reset.

ChatGPT handles research, planning, scoped prompts, routine documentation, remote review and authorized GitHub administration; the student performs routine local commands and remains involved in technical decisions. Coding agents focus on implementation and difficult local debugging. Use concise, relevant context, appropriately sized tasks and reasoning effort, and avoid duplicated work. Check actual allowance/reset information when needed; additional purchases require explicit user approval.

Existing regression, documentation, review and Git governance remain mandatory. This decision changes no implementation, dependencies, curriculum checkpoint or verified test baseline. Lesson 3.3 remains completed; the next lesson remains pending planning.

## Lesson 3.4 — API Response and Contract Validation

Planned on 2026-12-11.

- 3.4.1 — API Response Contracts and JSON Schema Fundamentals.
- 3.4.2 — Reusable JSON Schema Validation Component.
- 3.4.3 — Business Rules and Semantic Validation.
- 3.4.4 — Negative Responses and Error Contracts.
- 3.4.5 — OpenAPI and Swagger.
- 3.4.6 — Practical API Testing with Postman and cURL.
- 3.4.7 — Contract Integration and Regression Verification.

This plan supersedes earlier pending-planning statements.
Lesson 3.4 is in progress on `feature/lesson-3.4`.

## Week 1 — Lesson 3.4.1: API Response Contracts and JSON Schema Fundamentals

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.4`.

### Starting checkpoint

- Branch: `feature/lesson-3.4`.
- Starting commit: `93e222bb65747f6a1885bc2274c00667fc28ef7a`.
- Starting regression: 864/864 passed in 20.21 seconds.
- Existing dependency: jsonschema 4.26.0.

### Implementation and learning outcomes

- JSON Schema Draft 2020-12.
- Schema definition and schema validity verification.
- Required properties, field types and numeric boundaries.
- String length and additional property constraints.
- Collection of multiple validation errors.
- Validation error paths and diagnostic messages.
- Structural versus semantic validation.
- Boolean rejection for integer fields.
- Acceptance of mathematically integral floating-point values.
- Acceptance of whitespace-only strings under minLength.
- Unrestricted status values consistent with the current API.
- Positive, negative, boundary and invalid-root testing.

### Files created

- `exercises/api_testing/json_schema_experiment.py`.
- `tests/test_json_schema_experiment.py`.

### Verification

- Initial experiment: 6/6 scenarios verified.
- Boundary experiment: 8/8 scenarios verified.
- Targeted regression: 27/27 passed in 0.24 seconds.
- Full regression: 891/891 passed in 17.11 seconds.
- Failures: 0; errors: 0.
- Dependency integrity and Python compilation passed.
- Tracked-file and staged whitespace validation passed.
- Independent source review approved.
- Two new files and 206 insertions before documentation updates.
- No existing production code or dependencies modified.

### Limitations and architectural decisions

- The experiment schema does not enforce all application semantics.
- Strict application-specific integer and non-blank string
  validation are deferred to Lesson 3.4.3.
- Status enumeration is not imposed because the service
  does not currently define one.
- Reusable validation infrastructure is deferred to Lesson 3.4.2.
- The exercise and regression tests were implemented manually.
- No Copilot or Codex usage was required.

### Git finalization

- Implementation commit: `52a40c6654a3738625fc99bfbba0d88e0f091ace`.
- Four files changed; 366 insertions and 2 deletions.
- Push succeeded and the remote branch was independently verified.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Main remains unchanged at `93e222bb65747f6a1885bc2274c00667fc28ef7a`.

Lesson 3.4.1 is completed on `feature/lesson-3.4`.
Lesson 3.4 remains in progress and is not integrated into `main`.

Next sublesson:
3.4.2 — Reusable JSON Schema Validation Component.

## Week 1 — Lesson 3.4.2: Reusable JSON Schema Validation Component

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.4`.

### Starting checkpoint

- Branch: `feature/lesson-3.4`.
- Starting commit: `61b2805af367c638628386477cfcee17212083fa`.
- Previous verified regression: 891/891 passed.
- Starting checkpoint independently verified.

### Architecture and implementation

- Reusable JsonSchemaValidator using Draft202012Validator.
- Frozen SchemaViolation dataclass with path, keyword and message.
- SchemaConfigurationError derived from ValueError.
- SchemaValidationError derived from AssertionError.
- Immutable tuples of structured validation violations.
- Deterministic sorting with mixed string and integer path components.
- Schema validity verification during construction.
- Unsupported root draft rejection.
- Deep-copy isolation of caller-owned schemas.
- Library-managed local reference resolution.
- Explicit referencing.Registry without automatic remote retrieval.
- Lazy unresolved-reference error handling.
- Exception chaining preserved.
- assert_valid() delegates to validate().
- No new dependencies.

### TDD and implementation correction

- Initial test suite: 56 cases across 23 test functions.
- Independent test review identified required-field path,
  reference lifecycle, network isolation and ordering weaknesses.
- Test corrections applied before GREEN implementation.
- Executable RED: 53 failed, 3 passed in 0.24 seconds.
- Zero collection errors.
- Initial GREEN: 52 passed, 4 failed in 0.74 seconds.
- All four failures resulted from eager reference resolution.
- Removed unnecessary custom recursive reference traversal,
  manual registry resource registration and payload copying.
- Corrected GREEN: 56/56 passed in 0.38 seconds.
- Added four targeted reference regression cases.

### Additional regression coverage

- Literal ref properties inside const and examples.
- Unused unresolved references.
- Encountered unresolved nested references.
- Five additional non-persistent malformed schema
  declaration checks passed.

### Files created

- `exercises/api_testing/json_schema_validator.py`.
- `tests/test_json_schema_validator.py`.

### Final verification

- Targeted regression: 60/60 passed in 0.39 seconds.
- Full regression: 951/951 passed in 19.07 seconds.
- Failures: 0; errors: 0.
- Added 60 permanent regression cases.
- Dependency integrity and Python compilation passed.
- Tracked-file and staged whitespace validation passed.
- Independent implementation and test source review approved.
- Two new files and 561 insertions before documentation.
- Git line-ending normalization warning was non-blocking.
- No existing production files or dependencies modified.

### Accepted limitations

- Reference resolution is lazy.
- Compound-schema nested error contexts are not flattened.
- Optional format enforcement is not enabled.
- Diagnostic messages may contain payload values.
  Sensitive-data redaction must be considered before
  reporting and agent integration.

### Coding-agent usage

- Copilot used for initial test creation and GREEN implementation.
- Test corrections, production correction, additional
  regression coverage and documentation handled manually
  with ChatGPT assistance.
- Routine local verification performed by the student.

### Git finalization

- Implementation commit: `a4bba5b2a9348cfa633a5cccf53a47f2bd637f5f`.
- Four files changed; 754 insertions and 1 deletion.
- Push succeeded and the remote branch was independently verified.
- Commit parent, changed files and statistics verified.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Main remains unchanged at `93e222bb65747f6a1885bc2274c00667fc28ef7a`.

Lesson 3.4.2 is completed on `feature/lesson-3.4`.
Lesson 3.4 remains in progress and is not integrated into `main`.

Next sublesson:
3.4.3 — Business Rules and Semantic Validation.

## Week 1 — Lesson 3.4.3: Business Rules and Semantic Validation

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.4`.

### Starting checkpoint

- Branch: `feature/lesson-3.4`.
- Starting commit: `29197563cb45cb7b44fbe00026ed683a0668065b`.
- Previous verified regression: 951/951 passed.
- Clean working tree and starting commit verified.

### Learning outcomes

- Structural versus semantic validation.
- Intrinsic business rules versus contextual expectations.
- Resource identity and exact field comparisons.
- Cross-response consistency and PATCH preservation rules.
- Separation of application failures and invalid test configuration.
- Diagnostic ordering and redundant violation suppression.

### Architecture and implementation

- ItemSemanticValidator reuses JsonSchemaValidator and ITEM_SCHEMA.
- Frozen SemanticViolation with path, code and message.
- SemanticConfigurationError derives from ValueError.
- SemanticValidationError derives from AssertionError.
- Structural validation is a prerequisite for semantic checks.
- Test expectations are validated before payload validation.
- Strict integer representation for ID and quantity.
- Non-blank name and status validation.
- Optional expected_id and expected_fields parameters.
- Supported contextual fields: name, quantity and status.
- Exact comparisons without normalization or coercion.
- Deterministic violation ordering.
- Suppression of redundant contextual violations.
- Semantic diagnostic messages omit raw values.
- No unsupported status enumeration introduced.
- No new dependencies or generic rule engine.

### TDD progression

- Initial experiment: 10/10 expectations verified.
- Initial RED: 34 failed, 2 passed in 0.26 seconds.
- Initial GREEN: 36/36 passed in 0.33 seconds.
- Contextual RED: 26 failed, 36 passed in 1.03 seconds.
- Contextual GREEN: 62/62 passed in 0.66 seconds.
- Added 10 synthetic cross-response regression cases.
- Cross-response scenarios cover successful updates,
  idempotent updates, stale responses, unintended field
  changes, resource identity changes and normalization.

### Files created

- `exercises/api_testing/semantic_validator.py`.
- `tests/test_semantic_validator.py`.

### Final verification

- Targeted regression: 72/72 passed in 0.92 seconds.
- Full regression: 1023/1023 passed in 18.74 seconds.
- Failures: 0; errors: 0.
- Added 72 permanent regression cases.
- Dependency integrity and Python compilation passed.
- Tracked-file and staged whitespace checks passed.
- Independent production and test source review approved.
- Two new files and 616 insertions before documentation.
- Git line-ending normalization warning was non-blocking.
- No existing production files or dependencies modified.

### Accepted limitations

- ITEM_SCHEMA remains in the experiment module.
  Relocation may be considered during contract integration.
- Structural diagnostics may contain raw payload values.
- Cross-response tests use synthetic payloads.
  Live HTTP integration remains deferred to Lesson 3.4.7.
- Previously accepted JSON Schema limitations remain unchanged.

### Coding-agent usage

- Copilot usage: zero.
- Codex usage: zero.
- All implementation, tests and documentation were handled
  manually with ChatGPT assistance.
- Runtime verification performed by the student.

### Git finalization

- Implementation commit: `85ea4ecda1bd50651b787a69eab5e8bc4f558730`.
- Four files changed; 807 insertions and 1 deletion.
- Push succeeded and the remote branch was independently verified.
- Commit parent, changed files and statistics verified.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Main remains unchanged at `93e222bb65747f6a1885bc2274c00667fc28ef7a`.

Lesson 3.4.3 is completed on `feature/lesson-3.4`.
Lesson 3.4 remains in progress and is not integrated into `main`.

Next sublesson:
3.4.4 — Negative Responses and Error Contracts.

## Week 1 — Lesson 3.4.4: Negative Responses and Error Contracts

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.4`.

### Starting checkpoint

- Branch: `feature/lesson-3.4`.
- Starting commit: `e756d0a109eb430082fd66b31ff9b29d8686ddeb`.
- Previous verified regression: 1023/1023 passed.
- Clean working tree and starting commit verified.

### Learning outcomes

- Negative API testing and expected application rejection.
- Distinction between correct rejection and test failure.
- HTTP status and machine-readable error codes.
- Structural and semantic error contract validation.
- Exact versus optional error message expectations.
- Validation precedence and failure classification.
- Resource state preservation following rejected operations.

### Architecture and implementation

- ErrorContractValidator with validate, assert_valid
  and assert_response interfaces.
- Strict Draft 2020-12 ERROR_SCHEMA.
- Required error envelope, code and message fields.
- Additional properties prohibited at both object levels.
- Independent mapping of five supported application error codes:
  - invalid_json: HTTP 400.
  - invalid_payload: HTTP 400.
  - not_found: HTTP 404.
  - method_not_allowed: HTTP 405.
  - unsupported_media_type: HTTP 415.
- Reuses JsonSchemaValidator, SemanticViolation,
  SemanticConfigurationError and SemanticValidationError.
- Reuses assert_status_code, assert_content_type
  and parse_json_response.
- Invalid expectations rejected before response validation.
- Strict HTTP status type validation.
- Exact application error code comparisons.
- Optional exact error message comparisons.
- Deterministic semantic violation ordering.
- Redundant diagnostics suppressed.
- Semantic diagnostics omit raw payload values.
- Response-level validation follows a fail-fast pipeline.
- No new dependencies or modifications to existing components.

### TDD progression

- Practical API discovery: 6/6 scenarios verified.
- Schema experiment: 10/10 expectations verified.
- Core RED: 53 failed in 0.40 seconds.
- Core GREEN: 53/53 passed in 0.81 seconds.
- Extended RED: 16 failed, 53 passed in 1.09 seconds.
- Extended GREEN: 69/69 passed in 1.67 seconds.
- Added eight Flask integration regression cases.
- Final targeted regression: 77/77 passed in 1.71 seconds.

### Integration coverage

- Invalid quantity rejection.
- Malformed JSON rejection.
- Missing resource rejection.
- Unsupported HTTP method rejection.
- Unsupported request media type rejection.
- Empty PATCH rejection and validation precedence.
- Rejected PATCH preserves resource identity and field values.
- Correctly detects an incorrect expected application error code.
- ErrorContractValidator and ItemSemanticValidator used together.
- Flask test-client responses adapted to requests.Response
  through a test-only helper.

### Files created

- `exercises/api_testing/error_contract_validator.py`.
- `tests/test_error_contract_validator.py`.

### Final verification

- Full regression: 1100/1100 passed in 19.12 seconds.
- Failures: 0; errors: 0.
- Added 77 permanent regression cases.
- Dependency integrity and Python compilation passed.
- Tracked-file and staged whitespace checks passed.
- Independent production and test source review approved.
- Two new files and 934 insertions before documentation.
- Production implementation: 252 lines.
- Regression suite: 682 lines.
- Git line-ending normalization warning was non-blocking.

### Accepted limitations

- Validator is specific to the five supported item API error codes.
- Response-level validation requires application/json.
- Response-level validation stops at the first failed layer.
- Expectations are revalidated when assert_response delegates
  to assert_valid; this is intentional and non-blocking.
- Existing structural and HTTP assertion diagnostics
  are not universally redacted.
- JSON parsing retains the existing parser behavior.
- Flask integration is in-process, not network-level.
- Actual HTTP transport and HttpClient integration
  remain deferred to Lesson 3.4.7.

### Coding-agent usage

- Copilot usage: zero.
- Codex usage: zero.
- Implementation, tests and documentation were handled
  manually with ChatGPT assistance.
- Runtime verification performed by the student.

### Git finalization

- Implementation commit: `d71672daded4cdf702dd861c3dc3bf850d72af12`.
- Four files changed; 1179 insertions and 1 deletion.
- Push succeeded and the remote branch was independently verified.
- Commit parent, changed files and statistics verified.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Main remains unchanged at `93e222bb65747f6a1885bc2274c00667fc28ef7a`.

Lesson 3.4.4 is completed on `feature/lesson-3.4`.
Lesson 3.4 remains in progress and is not integrated into `main`.

Next sublesson:
3.4.5 — OpenAPI and Swagger.


## Week 1 — Lesson 3.4.5: OpenAPI and Swagger

Date: 2026-12-12

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.4`.

### Starting checkpoint

- Branch: `feature/lesson-3.4`.
- Starting commit: `26b21c3c0b2d97520ebfaf4bc36ee0f14f2b4368`.
- Previous verified regression: 1100/1100 passed.

### Learning outcomes

- OpenAPI 3.1 specification structure.
- Paths, operations and operation identifiers.
- Request bodies and response contracts.
- Reusable schemas, parameters, responses and examples.
- Component references and schema composition.
- Status-specific error contracts using allOf, enum and const.
- Formal specification validation versus semantic validation.
- Interactive API exploration using Swagger UI.
- Specification-driven regression testing.
- Optional tooling and dependency isolation.
- Reproducible dependency installation using lockfiles.

### Architecture and implementation

- OpenAPI 3.1 specification covering all six item CRUD operations.
- Seven reusable schemas.
- Explicit request, success and error response examples.
- Relative server URL supporting configurable local ports.
- Operation-level references to a reusable item_id parameter.
- Strict YAML parsing reused from Lesson 2.8.
- Draft 2020-12 schema validation.
- Flask-based Swagger UI launcher.
- Local assets without external CDN requirements.
- External Swagger validation disabled.
- Localhost-only server binding with debug disabled.
- Configurable port and assets directory.
- Meaningful missing-dependency diagnostics.
- Existing Flask service implementation unchanged.
- Optional Node.js tooling isolated under tools/swagger.

### Dependency management

- Added openapi-spec-validator 0.9.0.
- Added 12 pinned Python packages, including transitive dependencies.
- Existing Python package versions preserved.
- Total Python dependency count: 43.
- Swagger UI pinned to 5.36.0.
- npm package manifest and lockfile committed.
- Generated node_modules directory excluded from Git.
- npm installation scripts disabled using --ignore-scripts.
- Lockfile installation verified successfully.
- npm audit reported zero vulnerabilities.

### Exploratory testing findings

OAS-01 — Poor automatically generated examples.

- Added realistic explicit request and success response examples.
- Automated example validation passed.
- Final browser presentation verified successfully.

OAS-02 — Overly broad error contracts and incorrect examples.

- Introduced response-specific error schemas for HTTP 400, 404 and 415.
- Preserved common structural restrictions through allOf.
- Added correct error examples.
- Complete error code acceptance and rejection matrix passed.
- Final browser presentation verified successfully.

OAS-03 — Incorrect Swagger path parameter rendering.

- DELETE initially displayed an unexpected any parameter.
- Corrected using operation-level parameter references.
- Retained a single reusable parameter definition.
- Correct DELETE URL substitution verified.
- Successful POST 201 and DELETE 204 verified.
- Subsequent collection GET returned an empty list.
- Structural regression coverage added for all four
  parameterized operations.

### Regression coverage

OpenAPI specification: 76 permanent tests.

- Specification structure: 19.
- Request and success response validation: 18.
- Error examples: 3.
- Error code matrix: 18.
- Inherited structural restrictions: 8.
- Operation error response mappings: 10.

Swagger launcher: 16 permanent tests.

- Asset discovery and serving.
- Documentation and specification delivery.
- Missing assets and specification handling.
- Unknown asset and path traversal rejection.
- Existing API functionality preservation.
- Application instance isolation.

### Dependency isolation verification

- Temporarily renamed the installed node_modules directory.
- All 92 new regression tests passed without npm assets
  in 4.15 seconds.
- Launcher reported missing assets with installation instructions.
- Launcher exited with code 1 without a traceback.
- npm assets successfully restored.
- Pinned Swagger UI version verified.

### Files created

- `exercises/api_testing/openapi.yaml`.
- `exercises/api_testing/swagger_ui_demo.py`.
- `tests/test_openapi_specification.py`.
- `tests/test_swagger_ui_demo.py`.
- `tools/swagger/README.md`.
- `tools/swagger/package.json`.
- `tools/swagger/package-lock.json`.

### Files modified

- `.gitignore`.
- `README.md`.
- `requirements.txt`.

### Final technical verification

- Final Swagger browser acceptance: 6/6 passed.
- Exploratory findings OAS-01, OAS-02 and OAS-03 closed.

- Formal OpenAPI validation passed.
- Full regression: 1192/1192 passed in 27.26 seconds.
- Failures: 0; errors: 0.
- Added 92 permanent regression cases.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent implementation and test source review completed.
- File-ending formatting defects corrected.
- Staged whitespace validation passed after correction.
- Post-correction targeted regression: 92/92 passed in 3.84 seconds.
- Ten implementation files staged before course documentation.
- Implementation diff: 1574 insertions and 1 deletion.
- No generated npm dependencies staged.

### Accepted limitations

- JSON Schema integer validation does not guarantee strict
  integer representation.
- Application-specific semantic validation remains necessary.
- The OpenAPI document covers the item CRUD API rather than
  every experimental Flask endpoint.
- The specification documents application/json request bodies;
  Flask also accepts application/*+json.
- Method-not-allowed behavior remains covered by the existing
  error contract validator.
- Launcher regression tests use simulated static assets and
  do not execute browser JavaScript.
- Full runtime OpenAPI contract integration remains deferred
  to Lesson 3.4.7.
- Swagger UI is optional local development tooling,
  not a production deployment.

### Coding-agent usage

- Copilot usage: zero.
- Codex usage: zero.
- Implementation, tests and documentation handled manually
  with ChatGPT assistance.
- Runtime verification performed by the student.

### Git finalization

- Implementation commit: `f8f014b2b4dd61ebaf1da33fdebfa9ec45fb22f6`.
- Twelve files changed; 1949 insertions and 2 deletions.
- Push succeeded and remote branch independently verified.
- Previous checkpoint and single-commit progression verified.
- Changed files and statistics independently verified.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Main remains unchanged at `93e222bb65747f6a1885bc2274c00667fc28ef7a`.
- Lesson 3.4 remains in progress.
- No integration into main performed.

Lesson 3.4.5 is completed on `feature/lesson-3.4`.

Next sublesson:
3.4.6 — Practical API Testing with Postman and cURL.

## Week 1 — Lesson 3.4.6 — Practical API Testing with Postman and cURL

Date: 2026-12-12

Status: Completed, committed, pushed and independently verified.

### Starting checkpoint

- Branch: `feature/lesson-3.4`.
- Starting commit: `d9936f171e4b628e9c834e87226588d6c0b92dde`.
- Previous permanent regression baseline: 1192 tests.
- Lesson 3.4.5 completed and remotely verified.

### cURL practical testing

- Windows curl.exe version 8.23.0.
- Explicit executable usage to avoid PowerShell alias conflicts.
- HTTP request and response inspection.
- Response headers and verbose diagnostics.
- Transfer metrics.
- Complete CRUD resource lifecycle.
- Dynamic resource ID handling.
- HTTP error versus process exit-code behavior.
- Malformed JSON, invalid payload and unsupported media type.
- Unsupported HTTP method verification.
- Connection failure diagnostics.
- Final application state verification.
- Practical verification: 19/19 scenarios passed.

### Postman collection

- Postman Desktop 12.40.4.
- Collection format: v2.1.
- Local Development environment.
- Configurable base_url.
- Twelve ordered HTTP requests.
- Fifty-four distinct automated test definitions.
- Dynamic item_id collection variable.
- Pre-request variable cleanup.
- JavaScript response assertions.
- Structural and semantic response validation.
- Complete CRUD lifecycle and deletion verification.
- Negative request and error-contract validation.
- Final empty collection assertion.

### Runtime verification

- Original collection: 54/54 passed.
- Three consecutive iterations: 162/162 passed.
- Fresh import in a separate workspace: 54/54 passed.
- Total successful Collection Runner test executions: 270.
- No failures, skipped tests or execution errors in
  the successful collection runs.
- Dynamic resource IDs verified across executions.
- Independent cURL verification confirmed an empty final
  application state.

### Findings and corrective actions

- Accidental Postman Native Git integration was disconnected.
- Generated .postman and postman directories were removed.
- Repository cleanup independently checked through Git inventory
  and filesystem verification.
- Manual state-integrity assertion detected a leftover resource.
- Dedicated local API state was reset without weakening tests.
- PM-01: exported base_url was empty.
- PM-02: exporter account identifier was unnecessary.
- PM-03: export timestamp was unnecessary.
- Exported assets normalized and verified.
- An initial fresh-import run failed because no environment
  was selected.
- Selecting Local Development resolved the configuration error.
- Final fresh-import execution passed all 54 tests.

### Files created

- `tools/curl/README.md`.
- `tools/postman/README.md`.
- `tools/postman/qa-training-api.postman_collection.json`.
- `tools/postman/local.postman_environment.json`.

### Files modified

- `README.md`.

### Final technical verification

- Full Python regression: 1192/1192 passed in 33.66 seconds.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Export source review completed.
- Documentation source review completed.
- Staged whitespace validation passed.
- Five implementation files staged.
- Implementation diff: 1056 insertions.
- No new permanent Python test cases.
- No production Python changes.
- No additional Python or npm dependencies.
- No credentials or persisted runtime IDs in exported assets.

### Accepted limitations

- Postman requires explicit environment selection.
- Collection execution assumes a dedicated, initially empty
  local API instance.
- Interrupted executions may require a local API restart.
- Postman and cURL complement rather than replace pytest.
- Postman assertions are counted separately from Python tests.
- Newman and Postman CLI integration are outside this scope.
- Individual response times are diagnostic measurements,
  not performance benchmarks.

### Coding-agent usage

- Copilot usage: zero.
- Codex usage: zero.
- Implementation and documentation handled manually with
  ChatGPT assistance.
- Runtime verification performed by the student.

### Git finalization

- Implementation commit: `60a42d4ed58dab4f1b437d3122dde6706b046e98`.
- Seven files changed; 1323 insertions and 1 deletion.
- Push succeeded and remote branch independently verified.
- Previous checkpoint and single-commit progression verified.
- Changed files and statistics independently verified.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Main remains unchanged at `93e222bb65747f6a1885bc2274c00667fc28ef7a`.
- Lesson 3.4 remains in progress.
- No integration into main performed.

Lesson 3.4.6 is completed on `feature/lesson-3.4`.

Next sublesson:
3.4.7 — Contract Integration and Regression Verification.

## Week 1 — Lesson 3.4.7 — Contract Integration and Regression Verification

Date: 2026-12-12

Status: Completed, committed, pushed and independently verified.

### Starting checkpoint

- Branch: `feature/lesson-3.4`.
- Starting commit: `d0a43d957457ead3f0aab661d6fa850d70a93383`.
- Previous permanent regression baseline: 1192 tests.
- Lesson 3.4.6 completed and independently remotely verified.

### Shared HTTP integration infrastructure

- Relocated the existing crud_client fixture into tests/conftest.py.
- Preserved function-scoped application isolation.
- Preserved dynamic loopback port allocation.
- Preserved session ownership, proxy isolation and timeout settings.
- Preserved server shutdown and thread cleanup.
- Existing CRUD integration test logic remains unchanged.

### Reusable OpenAPI response validator

- Explicit documented operation and path-template selection.
- Exact expected HTTP status validation.
- Local response component reference resolution.
- Nested JSON Schema reference preservation.
- Remote reference retrieval prevention.
- Required response header presence validation.
- Documented response media type validation.
- JSON parsing and structural schema validation.
- Empty response body validation.
- Separate contract configuration and response validation errors.
- Reuse of existing response helpers and JsonSchemaValidator.

### Live contract integration

- Successful CRUD lifecycle covering all six documented operations.
- Eight HTTP exchanges in the successful lifecycle.
- OpenAPI structural and item semantic validation.
- Dynamic resource identity verification.
- Exact Location header verification.
- Persisted application state verification.
- Nine rejected-write scenarios across POST, PUT and PATCH.
- Four missing-resource scenarios.
- Separate unsupported-method HTTP 405 verification.
- Error code and exact message verification.
- Rejected requests preserve persisted application state.

### Controlled response violation detection

- Incorrect quantity data type.
- Floating-point representation of an integral quantity.
- Incorrect resource identity.
- Schema-valid but contextually incorrect error code.
- All four injected violations detected by the expected layers.
- Original responses preserved.
- Application implementation remains unchanged.

### Findings and corrective actions

- OAR-01: Explicit null response references were not rejected.
- Corrected reference presence and type handling.
- OAR-02: Invalid referenced component schemas could bypass
  initial schema-definition checks.
- Added early component schema validation.
- Added three corrective regression cases.
- Manual correction initially introduced an indentation error.
- Constructor reconstructed and duplicate code removed.
- Module import and targeted regression subsequently passed.
- EOF whitespace defect corrected before final source review.
- Coding-agent interpreter mismatch resolved using Python 3.12.

### Permanent regression inventory

- OpenAPI response validator: 23 new tests.
- Successful live contract integration: 1 new test.
- Negative live contract integration: 14 new tests.
- Controlled response violation detection: 4 new tests.
- Total new permanent tests: 42.
- Combined targeted regression: 56 tests.
- Final full regression: 1234/1234 passed in 28.17 seconds.

### Files created

- `exercises/api_testing/openapi_response_validator.py`.
- `tests/conftest.py`.
- `tests/test_api_contract_integration.py`.
- `tests/test_openapi_response_validator.py`.

### Files modified

- `tests/test_http_crud_integration.py`.

### Final technical verification

- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Full Python regression passed: 1234/1234.
- Staged whitespace validation passed.
- Independent staged source review completed.
- All four new Python files reconstructed from the staged diff.
- All four reconstructed Git blob hashes matched.
- Independent syntax verification passed.
- Five implementation files changed.
- Implementation diff: 1580 insertions and 56 deletions.
- No new dependencies.
- No changes to Flask service or OpenAPI specification.
- No outstanding blocking source review findings.

### Accepted limitations

- Runtime validator supports the project's required OpenAPI subset.
- Generic response header validation checks presence rather
  than complete header-value schemas.
- Location header value is verified by integration testing.
- Reference resolution is not exhaustive across unused schema branches.
- Runtime request-schema validation is outside scope.
- Empty JSON bodies exercise invalid_json in the reusable client.
- Raw malformed JSON was covered by previous practical exercises.
- Controlled response fault injection is not full mutation testing.

### Coding-agent usage

- Copilot used for initial validator and fixture infrastructure.
- Corrective changes and live integration implemented manually
  with ChatGPT assistance.
- Codex usage: zero.
- Runtime verification performed by the student.
- Independent staged source review performed by ChatGPT.

### Lesson 3.4 technical completion summary

- Starting permanent regression baseline: 864 tests.
- Final permanent regression baseline: 1234 tests.
- Total permanent tests added during Lesson 3.4: 370.
- Regression suite growth: approximately 42.8 percent.
- Postman test definitions: 54.
- Successful Postman Runner test executions: 270.
- cURL practical scenarios: 19.
- Swagger browser acceptance scenarios: 6.
- All planned Lesson 3.4 technical work completed.

### Git finalization

- Implementation commit: `3986689693a0d485ab02cdca2720d6e0c872f400`.
- Seven files changed; 1895 insertions and 57 deletions.
- Push succeeded and remote branch independently verified.
- Previous checkpoint and single-commit progression verified.
- Changed files and statistics independently verified.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Main remains unchanged at `93e222bb65747f6a1885bc2274c00667fc28ef7a`.
- All Lesson 3.4 technical work is completed.
- Lesson 3.4 pull request and main integration remain pending.

Lesson 3.4.7 is completed on `feature/lesson-3.4`.

Next action: Lesson 3.4 pull request, merge into main,
post-merge verification and feature branch cleanup.

Historical checkpoint note: The preceding Lesson 3.4 sublesson records describe their status before integration. Any pending-integration statements are historical; the consolidated integration record below is current.

## Lesson 3.4 — Integration Record

Date: 2026-12-12

Status: Lesson 3.4 is fully completed, committed, pushed,
merged into main and independently verified.
All seven sublessons are completed.

Current branch: `main`

### Pull request and merge

- Pull request: [#5](https://github.com/yevgenylevin/agentic-qa-framework/pull/5).
- Title: Complete Lesson 3.4 - API Contract Testing.
- Previous main baseline: `93e222bb65747f6a1885bc2274c00667fc28ef7a`.
- Final feature branch commit: `22b95bd90513ebb9e4a11abd8badedd57b82457f`.
- Merge commit: `42ebb3872db80f6d89ad6f0bfd4a353bad53f402`.
- Regular merge commit preserving all 14 feature branch commits.
- Merged changes: 29 files, 8371 insertions and 59 deletions.
- Pull request created and verified by ChatGPT.
- Merge performed by the student.
- Independent remote merge verification passed.
- No content differences between the final feature branch
  and merged main.

### Post-merge verification

- Local main synchronized using git pull --ff-only.
- Local and remote main commit hashes matched.
- Full regression: 1234/1234 passed in 31.45 seconds.
- Failures: zero.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Git whitespace validation passed.
- Working tree clean.

### Feature branch cleanup

- Local feature branch safely deleted using git branch -d.
- Remote feature branch deleted.
- Remote-tracking references pruned.
- Local and remote branch inventories verified.
- Independent GitHub verification confirmed remote branch removal.
- Main commit unchanged after cleanup.
- Complete feature branch history preserved.

### Lesson summary

- All seven technical sublessons completed.
- Starting permanent regression baseline: 864 tests.
- Final permanent regression baseline: 1234 tests.
- New permanent regression cases: 370.
- Regression suite growth: approximately 42.8 percent.
- Postman test definitions: 54.
- Successful Postman Runner test executions: 270.
- cURL practical scenarios: 19.
- Swagger browser acceptance scenarios: 6.
- No known blocking defects remain.
- Previously documented non-blocking limitations remain accepted.
- CI gates remain deferred to the planned CI/CD stage.

Lesson 3.4 is completed and integrated into main.
Pull request, merge, post-merge verification and feature
branch cleanup are complete.

Next curriculum lesson: pending explicit planning.
Do not begin implementation until the next lesson is established.

## Lesson 3.5 — API Authentication and Authorization

Planned and approved: 2026-12-12.

Status: IN PROGRESS.

### Starting checkpoint

- Lesson 3.4 fully completed and integrated into main.
- Previous verified commit: `121a03ad73cb9c36588e50df745f851e3c83baa2`.
- Permanent regression baseline: 1234 passing tests.
- Current branch: main.
- Future implementation branch: feature/lesson-3.5.
- No implementation or dependency changes authorized at this checkpoint.

### Objective

Extend the existing QA framework with reusable authentication
and authorization testing capabilities.

Reuse the existing HTTP client, credential management,
configuration infrastructure, Flask service, response validators,
OpenAPI contracts and integration fixtures wherever appropriate.

### Approved sublesson sequence

#### 3.5.1 - Authentication Fundamentals

- Authentication versus authorization.
- HTTP Basic Authentication.
- API keys.
- Bearer tokens.
- JWT structure and validation concepts.
- OAuth 2.0 concepts and testing principles.
- Authentication-related HTTP status codes.

#### 3.5.2 - Reusable Authentication Architecture

- Authentication strategy abstraction.
- Integration with the existing HTTP client.
- Basic Auth, API key and Bearer token strategies.
- Reuse existing credential management.
- Configuration-driven authentication.
- Dependency injection and isolated unit testing.
- Credential isolation between requests and clients.

#### 3.5.3 - Authenticated Local API

- Controlled Flask authentication endpoints.
- Synthetic test identities and roles.
- Protected resources.
- Credential verification.
- Deterministic application state.
- Preserve existing public CRUD contracts and regression tests.

#### 3.5.4 - Token Lifecycle

- Token issuance and validation.
- Valid, invalid, expired and revoked tokens.
- Malformed tokens and invalid signatures.
- Bounded JWT practical implementation.
- Deterministic expiration testing.
- No custom cryptographic algorithms.

#### 3.5.5 - Authorization Testing

- Role-based access control.
- Resource ownership.
- Horizontal and vertical access isolation.
- Authorized and unauthorized operations.
- HTTP 401 versus HTTP 403.
- Object-level authorization.
- Rejected operations preserve application state.

#### 3.5.6 - Credential Security and Negative Testing

- Missing and malformed credentials.
- Secret redaction.
- Credential leakage prevention.
- Diagnostic and exception safety.
- Cross-host redirect credential isolation.
- Selected defensive OWASP API Security scenarios.
- Testing restricted to the controlled local application.

#### 3.5.7 - Contract and Practical Tool Integration

- OpenAPI authentication security schemes.
- Authenticated response and error contracts.
- Swagger UI authentication.
- Representative authenticated Postman requests.
- Representative authenticated cURL requests.
- No duplication of the permanent Python regression suite.
- No committed credentials or runtime tokens.

#### 3.5.8 - Regression and Integration Verification

- Complete authenticated API lifecycle.
- Positive and negative integration scenarios.
- Authentication and authorization isolation.
- Full regression verification.
- Dependency integrity and compilation.
- Independent source and documentation review.
- Git whitespace validation.
- Feature branch pull request and regular merge.
- Post-merge verification and branch cleanup.

### Technology and scope decisions

- Python, Pytest, Requests and Flask remain the core stack.
- JWT receives bounded practical implementation.
- OAuth 2.0 remains conceptual at this stage.
- OpenAPI security schemes receive practical implementation.
- Postman, Swagger and cURL remain complementary tools.
- Reuse existing validated infrastructure.
- No production identity provider implementation.
- No custom cryptography.
- No paid external services.
- No unrelated security testing curriculum expansion.
- Any new dependency requires justification and verification.
- All security exercises use owned local test infrastructure.
- Existing regression tests must remain passing.

### Proposed subsequent curriculum direction

The following stages are directional rather than finalized
sublesson plans:

- Advanced API behavior and reliability.
- Database and SQL testing.
- Playwright UI automation.
- Integrated framework architecture.
- Reporting and diagnostics.
- Docker and CI/CD.
- Agentic AI and MCP.
- Final portfolio integration.

### Development governance

- Follow AGENTS.md.
- Preserve the existing coding-agent allowance policy.
- Use one feature branch for Lesson 3.5.
- Preserve separate sublesson commits and verification gates.
- Do not repeat previously verified material unnecessarily.
- Keep the portfolio framework as the primary deliverable.

### Session stopping checkpoint

- Lesson 3.5 planning completed.
- Lesson 3.5 implementation not started.
- No feature branch created.
- No source code or dependencies changed.
- Regression baseline remains 1234 tests.
- No coding-agent execution required for planning.

Next session:
1. Read AGENTS.md, COURSE_STATE.md and COURSE_NOTES.md.
2. Verify the local and remote repository checkpoint.
3. Confirm the existing regression baseline.
4. Create feature/lesson-3.5.
5. Begin Lesson 3.5.1 - Authentication Fundamentals.

Do not restart completed lessons or reconstruct this plan
from conversation history.

## Lesson 3.5.1 - Authentication Fundamentals

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Main commit: 61f69acfcb9d24b3411d53e25a8aa7a658444b6d.
- Local and remote starting commits matched.
- Python 3.12.1.
- Regression: 1234/1234 passed in 37.73 seconds.
- Feature branch created and verified.

### Completed scope

- Authentication versus authorization.
- Basic Authentication and Base64 encoding.
- API key and Bearer token mechanisms.
- JWT structure, claims and validation concepts.
- OAuth 2.0 and OpenID Connect distinctions.
- Authentication-related HTTP status codes.

### Practical verification

- Prepared Basic Auth, API key and Bearer requests.
- Verified synthetic credential encoding and header isolation.
- Decoded synthetic JWT header and payload.
- Demonstrated that decoding does not establish token validity.
- All practical assertions passed.
- No real credentials or external network requests used.
- Reviewed ten authentication and authorization scenarios.
- Explained expected HTTP statuses and their distinctions.
- Practical reinforcement planned in subsequent sublessons.

### Engineering impact

- No permanent Python source or test changes.
- No new dependencies.
- Regression baseline remains 1234 tests.
- Copilot usage: zero.
- Codex usage: zero.
- Additional regression not required for documentation-only changes.

Next sublesson:
3.5.2 - Reusable Authentication Architecture.

## Lesson 3.5.2 - Reusable Authentication Architecture

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.5.
- Starting commit: a5c40d816975a61612b5fbbd8da5e71932c1d743.
- Regression baseline: 1234 tests.

### Completed implementation

- Requests-compatible AuthenticationStrategy abstraction.
- BasicAuthStrategy, ApiKeyAuthStrategy and BearerTokenAuthStrategy.
- Existing SecretValue and credential loader integration.
- Configuration-driven authentication using credential references.
- Unified configuration validation extended.
- Per-request authentication and credential isolation.
- Case-insensitive authentication header collision detection.
- Ambient authentication override protection.
- Automatic redirects disabled for strategy-authenticated requests.
- Existing unauthenticated client behavior preserved.

### Findings and corrections

- AUTH-01: Reserved protocol headers accepted as API key headers.
  Corrected with case-insensitive reserved-header validation.
- AUTH-02: Public API key header name was mutable.
  Corrected with a read-only property.
- AUTH-03: An intermediate test attempted external DNS resolution
  because of a missing mock. Fixture corrected and module-level
  HTTP transport and netrc isolation added.
- Trailing blank line at EOF corrected.

### Verification

- Initial targeted regression: 435 passed in 8.09 seconds.
- Corrective authentication regression: 50 passed in 0.53 seconds.
- Final full regression: 1292/1292 passed in 26.69 seconds.
- New permanent tests: 58.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent source review and corrective review completed.

### Engineering impact

- Six implementation and test files changed.
- No new dependencies.
- No Flask service or OpenAPI contract changes.
- Copilot used for initial implementation.
- Corrective changes performed manually with ChatGPT assistance.
- Codex usage: zero.

### Accepted limitations

- Automatic redirects disabled for configured authentication.
- Broader transport security and diagnostic leakage testing
  deferred to Lesson 3.5.6.
- JWT validation and token lifecycle deferred to Lesson 3.5.4.
- OAuth 2.0 remains conceptual at this stage.

Next sublesson:
3.5.3 - Authenticated Local API.

## Lesson 3.5.3 - Authenticated Local API

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.5.
- Starting commit: 4b693d392f08a0f47043aff808b0587b4f66c73d.
- Regression baseline: 1292 tests.

### Completed implementation

- Separate server-side authentication verification module.
- Immutable synthetic viewer and admin identities.
- Distinct synthetic Basic, API key and Bearer credentials.
- Constant-time secret comparison using hmac.compare_digest.
- Protected endpoints:
  GET /auth/basic/me
  GET /auth/api-key/me
  GET /auth/bearer/me
- Consistent identity representation.
- HTTP 401 error contract and mechanism-specific challenges.
- Request-scoped authentication and mechanism isolation.
- Existing public endpoints and CRUD contracts preserved.
- Shared dynamic-port loopback server and client factory.
- Environment proxy and netrc isolation.
- Real HTTP verification of all three client strategies.

### Findings and corrections

- SRV-AUTH-01: Suspected permissive Basic Auth parsing.
  Not reproduced with installed Werkzeug 3.1.9.
  All five investigation scenarios passed.
  Three malformed Base64 regression cases retained.
- SRV-AUTH-02: Client factory could leave a session unclosed
  on construction failure. Corrected and tested.
- SRV-AUTH-03: Expected challenge constants imported from
  production implementation. Replaced with independent
  contract expectations.
- Added live HTTP authentication isolation coverage.

### Verification

- Initial targeted regression: 432 passed in 18.38 seconds.
- Controlled parsing investigation: 5/5 passed.
- Final full regression: 1333/1333 passed in 28.89 seconds.
- New permanent tests: 41.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent source and corrective review completed.
- Staged whitespace validation passed.
- Five implementation and test files changed.
- Implementation diff: 745 insertions and 28 deletions.

### Engineering impact

- No new dependencies.
- Existing public CRUD behavior preserved.
- No OpenAPI changes.
- Copilot used for initial implementation.
- Corrective changes performed manually with ChatGPT assistance.
- Codex usage: zero.

### Accepted limitations

- Credentials are deliberately synthetic and local-only.
- Bearer tokens are static.
- JWT lifecycle deferred to Lesson 3.5.4.
- Role-based authorization deferred to Lesson 3.5.5.
- Credential security verification continues in Lesson 3.5.6.
- OpenAPI authentication integration deferred to Lesson 3.5.7.

Next sublesson:
3.5.4 - Token Lifecycle.

## Lesson 3.5.4 - Token Lifecycle

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.5.
- Starting commit: 63f513b70eecf1edd54001d0d6567b9fd59bacb8.
- Regression baseline: 1333 tests.

### Completed implementation

- Dedicated TokenManager architecture.
- PyJWT 2.15.1 pinned in requirements.txt.
- HS256 signing with application-instance-specific keys.
- Required claims and fixed algorithm allowlist.
- Signature, issuer and audience verification.
- Strict claim types and temporal validation.
- Injectable clock for deterministic lifecycle testing.
- Fixed 300-second access-token lifetime.
- Unique token identifiers and server-side identity resolution.
- Thread-safe token-specific revocation.
- Lazy cleanup of expired revocation entries.
- Secret representation redaction.
- Protected token issuance response cache headers.
- New endpoints:
  POST /auth/token
  GET /auth/jwt/me
  POST /auth/token/revoke
- Real HTTP token lifecycle verification.
- Existing static authentication and public contracts preserved.

### Findings and corrections

- JWT-01: Temporal validation and revocation lookup occurred
  in separate critical sections, permitting incorrect acceptance
  during concurrent expiration and revocation cleanup.
- Deterministic regression reproduced the defect.
- Corrected by performing clock sampling, temporal validation,
  cleanup, revocation lookup and registration under one lock.
- Cryptographic verification remains outside the lock.
- Regression passed following correction.
- Independent issuer, audience and lifetime expectations added.
- Positive expiration and not-before boundary tests added.
- Final newline in service.py restored.

### Verification

- Dependency installation and HS256 smoke test passed.
- Initial targeted regression: 496 passed in 16.45 seconds.
- JWT-01 reproduction: one expected failure.
- Corrected token-manager regression: 39 passed in 0.20 seconds.
- Final full regression: 1395/1395 passed in 30.49 seconds.
- New permanent tests: 62.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent production, test and corrective reviews completed.
- Staged whitespace validation passed.
- Seven implementation, dependency and test files changed.
- Implementation diff: 990 insertions and 2 deletions.

### Engineering impact

- One approved dependency added: PyJWT 2.15.1.
- No unrelated dependency changes.
- No OpenAPI changes.
- Copilot used for initial implementation.
- All review corrections performed manually with ChatGPT assistance.
- Codex usage: zero.

### Accepted limitations

- Local synthetic training service, not a production identity provider.
- Signing keys and revocation state are nonpersistent.
- Expired revocation entries are removed lazily.
- Revocation does not cancel already authenticated requests.
- No refresh-token mechanism or OAuth server.
- Role-based authorization deferred to Lesson 3.5.5.
- Credential security verification continues in Lesson 3.5.6.
- OpenAPI authentication integration deferred to Lesson 3.5.7.

Next sublesson:
3.5.5 - Authorization Testing.

## Lesson 3.5.5 - Authorization Testing

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.5.
- Starting commit: 05aac27ccb26f45be99d158cbae354e2c6bf0a9a.
- Regression baseline: 1395 tests.

### Completed implementation

- Dedicated role-based authorization policy.
- Additional synthetic viewer identity with ID 303.
- Application-instance-local protected resources.
- JWT-only protected resource authentication.
- Role and resource-ownership permission enforcement.
- Vertical and horizontal privilege escalation prevention.
- Authentication before resource lookup.
- DELETE permission validation before resource lookup.
- Consistent 401, 403 and 404 response contracts.
- Duplicate Authorization header rejection.
- Role spoofing resistance across headers, query parameters,
  request bodies and additional signed JWT claims.
- Rejected-request state preservation.
- Thread-safe resource retrieval and deletion.
- Live HTTP authorization verification.
- Existing public CRUD and authentication contracts preserved.
- README documentation of authorization behavior.

### Verification

- Initial targeted regression: 507 passed in 12.57 seconds.
- Final full regression: 1449/1449 passed in 36.85 seconds.
- New permanent tests: 54.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent production and test reviews completed.
- Staged whitespace validation passed.
- Seven implementation, documentation and test files changed.
- Implementation diff: 433 insertions and 8 deletions.

### Engineering impact

- First implementation sublesson using Codex.
- One implementation round.
- No confirmed blocking defects during review.
- No manual corrective changes required.
- No additional coding-agent invocations.
- No new dependencies.
- No OpenAPI changes.

### Accepted limitations

- Protected resource state is intentionally in-memory.
- Existing foreign resources return 403 for viewers.
- Missing resources return 404 for authorized lookups.
- This resource-existence disclosure is a documented
  training contract, not a universal production policy.
- Credential security verification continues in Lesson 3.5.6.
- OpenAPI authentication integration deferred to Lesson 3.5.7.

Next sublesson:
3.5.6 - Credential Security and Negative Testing.

## Lesson 3.5.6 - Credential Security and Negative Testing

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.5.
- Starting commit: fc84b7b074e36eb3433f01a2d5d918df7749f67d.
- Regression baseline: 1449 tests.

### Completed implementation

- Mandatory HTTPS for strategy-authenticated HTTP clients.
- Mandatory TLS certificate verification.
- Explicit literal-IP loopback HTTP testing exception.
- Constructor and YAML configuration integration.
- Environment proxy, CA bundle and netrc isolation.
- Explicit session proxy rejection.
- Session security checks before each authenticated request.
- Expanded authentication and routing header collision protection.
- Automatic authenticated redirects remain disabled.
- Strategy credentials removed from prepared redirect requests.
- Specialized transport exceptions with sanitized diagnostics.
- Native authenticated transport exception chains removed.
- Strict compact JWT format validation.
- Negative transport and credential security regression coverage.
- Live HTTP credential leakage and resource preservation tests.
- Legacy unauthenticated client behavior preserved.
- README security policy and limitation documentation.

### Verification

- Targeted regression: 781 passed in 15.94 seconds.
- Full regression: 1481/1481 passed in 32.18 seconds.
- New permanent tests: 32.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent production and negative test reviews completed.
- Staged whitespace validation passed.
- Nine implementation, documentation and test files changed.
- Implementation diff: 453 insertions and 55 deletions.

### Engineering impact

- Codex implementation completed in one round.
- No confirmed blocking defects during independent review.
- No manual corrective changes required.
- No additional coding-agent invocations.
- No new dependencies or OpenAPI changes.

### Accepted limitations

- Transport guarantees apply to configured authentication strategies.
- Legacy manually supplied credential headers remain outside this policy.
- Prepared requests and successful token responses contain secrets.
- Debuggers, traceback locals, custom hooks and wire logs may expose data.
- Credentials must not be placed in URLs.
- Plaintext loopback HTTP is permitted only for explicit local testing.
- Security verification is bounded to the training service and tested
  diagnostic surfaces, not a comprehensive production security audit.

Next sublesson:
3.5.7 - Contract and Practical Tool Integration.

## Lesson 3.5.7 - Contract and Practical Tool Integration

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.5.
- Starting commit: 5e42835c7ae2be689383373de47c6de4b3d0ff97.
- Regression baseline: 1481 tests.

### Completed implementation

- Four OpenAPI authentication security schemes.
- Eight documented authentication and authorization operations.
- Six existing public CRUD operation contracts preserved.
- Reusable identity, token, resource and error schemas.
- Required authentication challenge and cache headers.
- Shared OpenAPI response validator fixture.
- Existing response validator reused without production changes.
- Live HTTP authentication contract verification.
- Swagger UI authentication documentation.
- Separate Postman authentication collection.
- Ten Postman requests and 23 named tests.
- Empty credential environment placeholders.
- Run-local JWT capture and cleanup.
- Existing CRUD Postman collection preserved.
- Authenticated cURL workflow documentation.
- Conceptual OAuth 2.0, PKCE and OpenID Connect coverage.

### Findings and corrections

- CONTRACT-AUTH-01: JWT response schema accepted a trailing newline.
- Permanent regression reproduced the defect.
- Corrected the pattern to require the actual end of the string.
- Corrective regression: three tests passed.
- Formal OpenAPI validation passed following correction.

### Verification

- Initial targeted regression: 563 passed in 15.51 seconds.
- Full regression: 1506/1506 passed in 39.86 seconds.
- New permanent tests: 25.
- Postman initial execution: 23/23 passed.
- Postman three consecutive iterations: 69/69 passed.
- Combined Postman assertion executions: 92/92.
- Zero Postman failures, skipped tests or execution errors.
- Swagger negative static authentication: three confirmed 401 responses.
- Swagger positive static authentication and JWT lifecycle:
  user-reported expected status results.
- cURL authentication lifecycle: Codex-reported successful execution.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent specification, test and practical asset reviews completed.
- Staged whitespace validation passed.
- Twelve implementation, test and documentation files changed.
- Implementation diff: 1273 insertions and 60 deletions.

### Engineering impact

- Codex implementation completed in one round.
- One confirmed minor contract defect corrected manually.
- No additional coding-agent invocations.
- No new Python or npm dependencies.
- No Flask service changes.
- No response validator production changes.

### Accepted limitations

- OAuth remains conceptual rather than implemented.
- OpenAPI security declarations describe but do not enforce authorization.
- Generic response validation checks required header presence;
  exact header values are verified separately.
- Swagger and Postman can expose credentials in local diagnostics.
- cURL execution was agent-reported, not independently repeated.
- Practical tool assertions are counted separately from pytest.

Next sublesson:
3.5.8 - Regression and Integration Verification.

## Lesson 3.5.8 - Regression and Integration Verification

Date: 2026-12-12

Status: Completed and integrated into main.

### Starting checkpoint

- Branch: feature/lesson-3.5.
- Starting commit: be3f9c2243c670ac004e8ad1041a6abb6270efe3.
- Regression baseline: 1506 tests.

### Final integration

- Added one consolidated live HTTP lifecycle regression.
- Independent JWT sessions for the same viewer.
- Token-specific revocation and session isolation.
- Administrator and viewer permission enforcement.
- Authentication before protected resource lookup.
- Protected resource deletion and public CRUD isolation.
- OpenAPI response contract validation.
- Existing production architecture reused without changes.

### Final verification

- Integrated lifecycle regression: 1 passed in 0.47 seconds.
- Full regression: 1507/1507 passed in 38.11 seconds.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Staged whitespace validation passed.
- One test file changed, 97 insertions.
- No new dependencies or production changes.
- No coding-agent invocation.

### Knowledge assessment

- Initial assessment: 4.5/8 (56.25 percent).
- Reinforcement: Base64 versus TLS, privilege escalation,
  redirect security and OAuth versus JWT.
- Focused reassessment: 4/4 correct.
- Knowledge acceptance completed following reinforcement.

## Lesson 3.5 - Consolidated Acceptance

All eight sublessons technically completed.

- 3.5.1 - Authentication Fundamentals.
- 3.5.2 - Reusable Authentication Architecture.
- 3.5.3 - Authenticated Local API.
- 3.5.4 - Token Lifecycle.
- 3.5.5 - Authorization Testing.
- 3.5.6 - Credential Security and Negative Testing.
- 3.5.7 - Contract and Practical Tool Integration.
- 3.5.8 - Regression and Integration Verification.

### Final engineering results

- Starting regression baseline: 1234 tests.
- Final regression baseline: 1507 tests.
- New permanent regression cases: 273.
- Regression test count increase: 22.1 percent.
- Four OpenAPI security schemes.
- Eight authenticated API operations.
- Six public CRUD operation contracts preserved.
- Postman authentication collection: 10 requests, 23 named tests.
- Postman authentication execution: 92/92 across four iterations.
- Swagger authentication workflow: user-reported successful.
- cURL authentication workflow: agent-reported successful.
- One new Python dependency: PyJWT 2.15.1.
- No new npm dependencies.
- No outstanding confirmed blocking defects.

### Scope and limitations

- Synthetic local authentication and authorization service.
- Not a production identity provider or OAuth server.
- OAuth 2.0 and OpenID Connect covered conceptually.
- In-memory signing keys, revocation and resource state.
- Explicit loopback exception for controlled local testing.
- Security guarantees bounded to documented training scope.

### Finalization

Technical and knowledge acceptance completed.
All eight sublesson commits independently remotely verified.
Pull request #6 merged into main using a regular merge commit.

- Merge commit: a2dd518a8177b2a949eb5cda2448719c573f22f6.
- Post-merge tree comparison: identical.
- Post-merge regression: 1507/1507 passed in 44.32 seconds.
- Dependency integrity and compilation passed.
- Working tree clean.

Lesson 3.5 is completed and integrated into main.
Next curriculum lesson: pending explicit planning and approval.

## Lesson 3.6 - Advanced API Testing and Reliability

Date: 2026-12-12

Status: IN PROGRESS.

### Starting checkpoint

- Lesson 3.5 completed and integrated into main.
- Starting commit: 19a119e0be3826b9dbfe79ec81d5ac94d1ed10f0.
- Regression baseline: 1507 passing tests.
- Active branch: feature/lesson-3.6.

### Objective

Complete advanced REST API testing capabilities before
progressing to database and SQL testing.

### Sublesson sequence

1. 3.6.1 - Pagination.
2. 3.6.2 - Filtering and Sorting.
3. 3.6.3 - Data-Driven API Testing.
4. 3.6.4 - Multi-Step Workflows.
5. 3.6.5 - API Reliability.
6. 3.6.6 - Advanced Idempotency and Concurrency.
7. 3.6.7 - Mocking and Service Virtualization.
8. 3.6.8 - Final API Integration.

### Scope

- Reuse existing validated framework components.
- Preserve existing CRUD and authentication contracts.
- Avoid redundant exercises and regression duplication.
- No unnecessary dependencies or paid services.
- Use deterministic local test infrastructure.
- Preserve authentication and transport security guarantees.
- Follow AGENTS.md and existing Git governance.
- Complete independent knowledge assessment.

### Current sublesson

All eight Lesson 3.6 sublessons technically completed.
Git integration completed; knowledge assessment deferred.

Implement page-based pagination through GET /items/paginated
using existing item storage. Preserve GET /items unchanged.
Cover offset-based and cursor-based pagination conceptually.

Lesson 3.6.1 technically completed.

## Lesson 3.6.1 - Pagination

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.6.
- Starting commit: 19a119e0be3826b9dbfe79ec81d5ac94d1ed10f0.
- Regression baseline: 1507 tests.

### Completed implementation

- Page-based pagination through GET /items/paginated.
- Shared locked collection snapshot.
- Existing GET /items contract preserved.
- Deterministic ascending ID ordering.
- Strict query parameter validation.
- Safe bounded integer conversion.
- Pagination metadata and navigation flags.
- Empty and out-of-range page handling.
- Reusable HttpClient query parameter support.
- Requests-based query encoding.
- OpenAPI request and response contracts.
- Independent complete collection traversal tests.
- Authentication and transport security preserved.
- README pagination documentation.

### Verification

- Targeted regression: 756 passed in 25.23 seconds.
- Full regression: 1536/1536 passed in 40.60 seconds.
- New permanent tests: 29.
- Formal OpenAPI validation passed.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent production and test reviews completed.
- Git whitespace validation passed.

### Engineering impact

- One Codex implementation invocation.
- No blocking defects identified during review.
- No corrective implementation changes required.
- No additional coding-agent invocations.
- No new dependencies.

### Accepted limitations

- Each request copies and sorts the collection.
- Changes between requests may affect traversal consistency.
- Maximum page size tested against an empty collection.
- Cross-field metadata relationships verified through tests.
- Offset-based and cursor-based pagination covered conceptually.

Next sublesson:
3.6.2 - Filtering and Sorting.

## Lesson 3.6.2 - Filtering and Sorting

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.6.
- Starting commit: 4cfe0fc14411e55be6083a7a91227720f2032370.
- Regression baseline: 1536 tests.

### Completed implementation

- Extended existing paginated collection endpoint.
- Exact case-sensitive status filtering.
- Unicode case-folded name substring matching.
- Inclusive quantity boundaries and combined filters.
- Safe bounded query integer parsing.
- Inverted quantity range rejection.
- Numeric and case-sensitive string sorting.
- Stable ascending ID tie-breaking in both directions.
- Filter, sort and paginate processing pipeline.
- Filtered collection metadata.
- Extended OpenAPI query parameter contracts.
- Independent expected record and ordering assertions.
- Complete filtered collection traversal.
- Existing CRUD and pagination defaults preserved.

### Verification

- Targeted regression: 429 passed in 19.59 seconds.
- Full regression: 1562/1562 passed in 45.40 seconds.
- New permanent tests: 26.
- Formal OpenAPI validation passed.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent production and test reviews completed.
- Git whitespace validation passed.
- Five implementation, test and README files changed.
- Implementation diff: 248 insertions and 20 deletions.

### Engineering impact

- One Codex implementation invocation.
- No blocking defects identified during review.
- No corrective implementation changes required.
- No additional coding-agent invocations.
- No new dependencies or HTTP client changes.

### Accepted limitations

- In-memory collection filtering and sorting.
- No Unicode normalization or locale-specific collation.
- Quantity filter bounds differ from CRUD storage bounds.
- Concurrent writes may affect traversal between pages.

Next sublesson:
3.6.3 - Data-Driven API Testing.

## Lesson 3.6.3 - Data-Driven API Testing

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.6.
- Starting commit: 0cd960229ee656432dbca2106a1a3001d6269492.
- Regression baseline: 1562 tests.

### Completed implementation

- Reusable declarative API dataset architecture.
- Shared YAML and JSON scenario representation.
- Existing strict parsers and field validators reused.
- Immutable scenarios and nested query parameters.
- Complete dataset validation before execution.
- Duplicate scenario and mapping key rejection.
- Restricted HTTP method and endpoint execution.
- Preservation of deliberately invalid query parameters.
- Independent expected result definitions.
- Pytest parametrization with declared scenario IDs.
- Eight external YAML API scenarios.
- Fresh application state for each scenario.
- Existing HTTP client and OpenAPI validator integration.
- Working-directory-independent dataset discovery.
- Scenario-specific assertion diagnostics.
- README execution and dataset documentation.

### Verification

- Targeted regression: 270 passed in 11.16 seconds.
- Full regression: 1611/1611 passed in 44.25 seconds.
- New permanent tests: 49.
- External YAML scenarios: 8/8 passed.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent production, test and README reviews completed.
- Git whitespace validation passed.
- Five implementation, test and documentation files changed.
- Implementation diff: 564 insertions.

### Engineering impact

- One Codex implementation invocation.
- No blocking defects identified during review.
- No corrective implementation changes required.
- No additional coding-agent invocations.
- No new dependencies.
- No Flask service, HTTP client or OpenAPI changes.
- Initial controlled declarative execution foundation
  for future agentic test planning.

### Accepted limitations

- Restricted to single-request GET /items/paginated scenarios.
- Supported expected HTTP statuses: 200 and 400.
- Successful assertions restricted to ordered IDs and totals.
- Dataset resource consumption is not explicitly bounded.
- Diagnostic redaction is limited to tested surfaces.
- Execution restrictions do not constitute a security sandbox.
- CSV implementation intentionally not duplicated.

Next sublesson:
3.6.4 - Multi-Step Workflows.

## Lesson 3.6.4 - Multi-Step Workflows

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.6.
- Starting commit: d7e25aae4be8c7a422de635daba2642a68865a83.
- Regression baseline: 1611 tests.

### Completed implementation

- Reusable declarative multi-step API workflow architecture.
- YAML and JSON workflow definitions.
- Existing strict parsers and field validators reused.
- Immutable nested request and expectation definitions.
- Complete dataset validation before execution.
- Restricted CRUD method and path combinations.
- Forward reference and variable redefinition prevention.
- Validated response ID extraction and capture.
- Fresh workflow-local execution context.
- Restricted resource ID substitution.
- Sequential request execution.
- Type-sensitive JSON response assertions.
- OpenAPI path-template validation.
- Fail-fast behavior and sanitized transport diagnostics.
- Caller-managed client lifecycle.
- Fixture-managed application cleanup.
- Two external declarative workflow scenarios.
- Complete CRUD lifecycle verification.
- Rejected replacement state preservation.
- Existing single-request dataset architecture preserved.

### Verification

- Targeted regression: 422 passed in 16.93 seconds.
- Full regression: 1654/1654 passed in 42.50 seconds.
- New permanent tests: 43.
- External YAML workflows: 2/2 passed.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent production, test and README reviews completed.
- Git whitespace validation passed.
- Five implementation, test and documentation files changed.
- Implementation diff: 681 insertions.

### Engineering impact

- One Codex implementation invocation.
- No blocking defects identified during review.
- No corrective implementation changes required.
- No additional coding-agent invocations.
- No new dependencies.
- No Flask service, HTTP client or OpenAPI changes.
- Stateful declarative execution foundation established
  for future agentic test planning.

### Accepted limitations

- One captured resource variable per workflow.
- Explicit top-level JSON null unsupported.
- No branching, loops, retries or parallel execution.
- Cleanup relies on isolated application fixtures.
- Dataset size and workflow length are not explicitly bounded.
- Execution restrictions assume validated definitions and
  trusted client infrastructure.
- Execution restrictions do not constitute a security sandbox.

Next sublesson:
3.6.5 - API Reliability.

## Lesson 3.6.5 - API Reliability

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.6.
- Starting commit: b546ef591df6ab6e0063358c89841249ee788468.
- Regression baseline: 1654 tests.

### Completed implementation

- Immutable opt-in HTTP retry policy.
- Bounded retry and attempt counts.
- Conservative GET-only automatic retries.
- Retryable HTTP status classification.
- Connect and read timeout recovery.
- Bounded exponential backoff.
- Configurable full jitter.
- Injectable sleep, randomness and UTC clock.
- Retry-After delta-seconds and HTTP-date handling.
- Server-requested delay cap enforcement.
- Intermediate response cleanup.
- Final response and exception contract preservation.
- Replayable query parameter and header snapshots.
- One-shot parameter replay prevention.
- Stacked transport retry prevention.
- Authenticated-session security checks before each attempt.
- Independent API retry configuration.
- Unified configuration validation and merging.
- Deterministic mocked retry verification.
- Live loopback transient failure recovery.

### Independent review correction

- Identified overly permissive HTTP-date weekday validation.
- Malformed weekday names could incorrectly influence retry delays.
- Corrected abbreviated and full weekday validation.
- Added three permanent malformed-date regression cases.
- Correction implemented without another coding-agent invocation.

### Verification

- Corrective targeted regression: 78/78 passed in 2.00 seconds.
- Full regression: 1732/1732 passed in 51.45 seconds.
- New permanent tests: 78.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent production, test and README reviews completed.
- Git whitespace validation passed.
- Six implementation, test and documentation files changed.
- Original Codex targeted regression summary not supplied.

### Engineering impact

- One initial coding-agent implementation invocation.
- One defect identified during independent review.
- One focused manual correction.
- No additional coding-agent invocations.
- No new dependencies installed.
- No Flask service or OpenAPI changes.
- Existing authentication and transport contracts preserved.
- Automatic retries remain disabled by default.

### Accepted limitations

- Automatic retries restricted to eligible GET requests.
- GET requests with JSON bodies are not retried.
- Non-replayable parameters receive one client attempt.
- Generic connection and TLS failures are not retried.
- HTTP timeouts apply independently to each attempt.
- No total-request deadline.
- Custom injected transports must honor the single-attempt contract.
- State-changing request retries deferred.

Next sublesson:
3.6.6 - Advanced Idempotency and Concurrency.

## Lesson 3.6.6 - Advanced Idempotency and Concurrency

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.6.
- Starting commit: ef5d1d80fd7fb83db62cf378833388b9f505dfba.
- Regression baseline: 1732 tests.

### Completed implementation

- Optional Idempotency-Key support for POST /items.
- Strict ASCII key validation and case-sensitive identity.
- Validated payload equivalence.
- Immutable request and response snapshots.
- Original HTTP 201 body and Location replay.
- Replay preservation after resource update and deletion.
- HTTP 409 conflicting payload rejection.
- Atomic key lookup, ID allocation and record insertion.
- Existing item synchronization lock reused.
- Application-instance-local idempotency storage.
- Capacity enforcement at 1024 successful keys.
- HTTP 503 rejection for new keys at capacity.
- Existing replay and conflict behavior preserved at capacity.
- Ordinary unkeyed creation preserved.
- Invalid and rejected requests consume no resource IDs.
- Extended OpenAPI header and error response contracts.
- Explicit caller-controlled replay.
- Automatic POST retry exclusion preserved.
- Threaded loopback concurrency verification.
- Server-side barrier synchronization.
- Independent HTTP sessions for concurrent workers.
- Worker exception propagation and fixture-managed cleanup.

### Verification

- Targeted regression: 468 passed in 44.90 seconds.
- Full regression: 1758/1758 passed in 51.30 seconds.
- New permanent tests: 26.
- Concurrent integration scenarios: 4/4 passed.
- Actual 1024-key capacity boundary verified.
- Formal OpenAPI validation passed.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Independent production, concurrency, test and README reviews completed.
- Git whitespace validation passed.
- Seven implementation, test and documentation files changed.
- Implementation diff: 508 insertions and 16 deletions.

### Engineering impact

- One Codex implementation invocation.
- No blocking defects identified during review.
- No corrective implementation changes required.
- No additional coding-agent invocations.
- No new dependencies.
- Existing HTTP client and retry eligibility preserved.
- Backend reliability and concurrent state verification established.

### Accepted limitations

- Idempotency records are local to one application instance.
- Records do not survive application restarts.
- Capacity bounds record count, not total memory consumption.
- No expiration, eviction or distributed synchronization.
- Duplicate-header detection depends on WSGI normalization.
- Concurrent tests cover exercised interleavings only.
- Declarative workflows do not expose idempotency headers.
- Automatic POST retries remain disabled.

Next sublesson:
3.6.7 - Mocking and Service Virtualization.

## Lesson 3.6.7 - Mocking and Service Virtualization

Date: 2026-12-12

Status: Technically completed. Remote verification follows push.

### Starting checkpoint

- Branch: feature/lesson-3.6.
- Starting commit: 112d2861a4fad1c5df69e825aaae34369307bb89.
- Regression baseline: 1758 tests.

### Completed implementation

- Reusable local HTTP service virtualization.
- Immutable interaction and scripted response definitions.
- Ordered method, path, query, header and JSON matching.
- Repeated query value ordering.
- Type-sensitive JSON comparison and strict parser reuse.
- Explicit JSON null versus omitted body expectations.
- JSON, raw text, empty and malformed responses.
- Atomic matching, sequence advancement and history recording.
- Unexpected request rejection without sequence consumption.
- Explicit missing and unexpected interaction verification.
- Immutable request history and independent instance state.
- Sanitized verification diagnostics.
- Suppressed Werkzeug access logging.
- Fixture-compatible loopback server lifecycle.
- Dynamic port allocation and bounded thread termination.

### Integration verification

Five live HTTP scenarios:

- Successful dependency request transmission.
- Transient recovery through HTTP 503, 429 and 200.
- Exact retry delays of 0.5 and 3 seconds without real waiting.
- Permanent HTTP 422 failure without retry.
- Malformed JSON response rejection.
- Unexpected interaction detection and diagnostic redaction.

### Acceptance evidence

- Targeted regression: 236/236 passed in 2.20 seconds.
- Full regression: 1792/1792 passed in 51.91 seconds.
- New permanent tests: 34.
- Live virtualization scenarios: 5/5 passed.
- Independent implementation, test and README reviews passed.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Git whitespace validation passed.
- Four implementation, test and documentation files changed.
- Implementation diff: 679 insertions.

### Engineering impact

- One Codex implementation invocation.
- No corrective implementation changes required.
- No additional coding-agent invocations.
- No new dependencies.
- Production Flask service, HttpClient and OpenAPI unchanged.

### Accepted limitations

- Local, finite, ordered, in-memory interaction scripts.
- Single-threaded HTTP server, not intended for load testing.
- No upstream forwarding or recording proxy.
- No low-level network fault injection.
- Unbounded request history.
- Explicit verify() invocation required.
- Direct history access exposes captured test data.
- Synthetic request and response data must be used.

Next sublesson:
3.6.8 - Final API Integration.

## Lesson 3.6.8 - Final API Integration

Date: 2026-12-12

Status: Technically completed.

- Starting commit: 87537f235de75af333a72cadd26efd5d79047c74.
- Starting regression: 1792 tests.
- Four cross-component loopback integration scenarios completed.
- Inventory lifecycle, idempotency and pagination verified.
- Declarative workflow and dataset interoperability verified.
- Configured authentication and dependency recovery verified.
- Retry exhaustion and problem JSON processing verified.
- Targeted regression: 561/561 passed in 45.41 seconds.
- Independent source and test reviews passed.
- Formal OpenAPI validation passed.
- No production changes or new dependencies.
- No corrective implementation required.

## Lesson 3.6 - Consolidated Technical Acceptance

Date: 2026-12-12

All eight technical sublessons completed.

| Sublesson | Passing regression | Added tests |
|---|---:|---:|
| Starting baseline | 1507 | 0 |
| 3.6.1 Pagination | 1536 | 29 |
| 3.6.2 Filtering and Sorting | 1562 | 26 |
| 3.6.3 Data-Driven API Testing | 1611 | 49 |
| 3.6.4 Multi-Step Workflows | 1654 | 43 |
| 3.6.5 API Reliability | 1732 | 78 |
| 3.6.6 Advanced Idempotency and Concurrency | 1758 | 26 |
| 3.6.7 Mocking and Service Virtualization | 1792 | 34 |
| 3.6.8 Final API Integration | 1796 | 4 |

Final acceptance evidence:

- Full regression: 1796/1796 passed in 61.65 seconds.
- Permanent tests added: 289.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Git whitespace validation passed.
- Independent implementation and test reviews completed.
- Eight Codex implementation invocations.
- Zero additional corrective agent invocations.
- One independently identified defect corrected in Lesson 3.6.5.
- No new dependencies.
- No outstanding blocking implementation defects.

Knowledge assessment:

- Deferred explicitly by the student on 2026-12-12.
- Assessment remains pending and has not been waived.
- Technical integration may proceed.
- Complete the deferred assessment in a future session.

Next actions:

- Final combined commit and push.
- Independent remote verification.
- Pull request and regular merge into main.
- Post-merge verification and feature branch cleanup.

Next curriculum lesson:
Lesson 4 - Database and SQL Testing.

## Lesson 3.6 - Final Integration Checkpoint

Date: 2026-12-12

Status: Technically completed, merged and independently verified.

- Pull request: #7.
- Final feature commit: 51128bef68843681f131596758f0a35fb2bd27df.
- Merge commit: b8ad691c9f0a988f8122b694b56d2765de6ae271.
- Regular merge preserving all eight sublesson commits.
- 29 changed files, 5247 insertions and 43 deletions.
- Independent remote merge verification passed.
- Local and remote tree comparisons confirmed identical content.
- Post-merge regression: 1796/1796 passed in 54.93 seconds.
- Dependency integrity passed.
- Local and remote feature branches deleted.
- Active branch: main.
- Working tree clean.

Lesson 3 - REST API Testing:

- All planned technical implementation completed.
- Lesson 3.6 knowledge assessment explicitly deferred.
- Assessment remains pending and must not be recorded as passed.

Next curriculum lesson:
Lesson 4 - Database and SQL Testing.

Resume with curriculum planning and Lesson 4.1.
Do not repeat completed REST API implementation.

## Lesson 4.1.1 - Database Initialization and Connection Lifecycle

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.1.
- Starting commit: d4481a2dcf57fa71071cf9850513006bf8385dc9.
- Starting regression: 1796 tests.
- Python 3.12.1 and SQLite 3.43.1.
- In-memory database isolation verified.
- File-based database persistence verified.
- Explicit commit and rollback verified.
- Successful and exceptional transaction contexts verified.
- Uncommitted changes discarded upon connection closure.
- Deterministic connection and temporary file cleanup verified.
- Closed-connection error handling verified.
- Targeted regression: 5/5 passed.
- Full regression: 1801/1801 passed in 80.63 seconds.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Python 3.12 or later required for explicit autocommit configuration.
- Educational SQLite demonstration, not a reusable database client.
- Existing Flask service and API contracts unchanged.

Next sublesson:
4.1.2 - Tables, Schemas and Data Types.

## Lesson 4.1.2 - Tables, Schemas and Data Types

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.1.
- Starting commit: 865e1bc25fecd05393160cfa0e66241b2ceec132.
- Starting regression: 1801 tests.
- SQLite table creation and schema metadata inspection.
- All five SQLite storage classes demonstrated.
- Declared types, type affinity and actual storage distinguished.
- Ordinary and STRICT INTEGER table behavior verified.
- Lossless numeric conversion verified.
- Incompatible STRICT values rejected.
- Python binding types and Boolean representation verified.
- NULL, empty text and zero distinguished.
- Signed 64-bit upper integer boundary verified.
- Parameterized SQL and isolated database fixtures.
- Targeted regression: 20/20 passed.
- Full regression: 1816/1816 passed in 51.40 seconds.
- New permanent tests: 15.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Python 3.12+ and SQLite 3.37+ required.
- Focused on INTEGER affinity and basic storage classes.
- Lower signed integer boundary not explicitly tested.
- Existing Flask service and API contracts unchanged.

Next sublesson:
4.1.3 - CRUD Operations.

## Lesson 4.1.3 - CRUD Operations

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.1.
- Starting commit: 92311c5260311101f6286245a5ddc32de1642c8f.
- Starting regression: 1816 tests.
- STRICT inventory table with integer primary key.
- Parameterized INSERT, SELECT, UPDATE and DELETE.
- Single and batch insertion verified.
- Cursor fetchone, fetchmany and fetchall behavior verified.
- Cursor exhaustion verified.
- Single-insert lastrowid and mutation rowcount verified.
- Missing-record mutations return zero affected rows.
- Unrelated record preservation verified.
- Committed CRUD changes persist after reconnecting.
- Rollback of insert, update and delete verified.
- Deterministic cursor, connection and temporary file cleanup.
- Targeted regression: 25/25 passed.
- Full regression: 1821/1821 passed in 55.64 seconds.
- New permanent tests: 5.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Demonstration assumes predictable IDs in a fresh database.
- Advanced business constraints deferred.
- Exercise-specific SQL, not a reusable database client.
- Existing Flask service and API contracts unchanged.

Next sublesson:
4.1.4 - Filtering, Sorting and NULL Handling.

## Lesson 4.1.4 - Filtering, Sorting and NULL Handling

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.1.
- Starting commit: a49b55bfe9b523605f36601cba4f91af4a8be9b2.
- Starting regression: 1821 tests.
- Parameterized SQL filtering and comparison operators.
- Logical operator precedence and explicit grouping.
- IN and inclusive BETWEEN boundaries verified.
- LIKE wildcards and ASCII versus Unicode behavior verified.
- Deterministic ascending and descending sorting.
- Unique ID tie-breaking and explicit NULL placement.
- LIMIT and OFFSET pagination verified.
- SQL three-valued logic verified.
- NULL equality, inequality and missing-value predicates.
- NOT IN behavior with NULL list entries verified.
- COALESCE preserves stored NULL, zero and empty text.
- Independent expected results and isolated databases.
- Targeted regression: 35/35 passed.
- Full regression: 1831/1831 passed in 79.61 seconds.
- New permanent tests: 10.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Fixed in-memory inventory dataset.
- SQLite default ASCII-only LIKE case folding.
- Pagination consistency verified against unchanged data.
- Existing Flask service and API contracts unchanged.

Next sublesson:
4.1.5 - Primary Keys, Foreign Keys and Constraints.

## Lesson 4.1.5 - Primary Keys, Foreign Keys and Constraints

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.1.
- Starting commit: c29e3cc2e5a52394e69c66d2c4a517c12425b835.
- Starting regression: 1831 tests.
- Related STRICT categories and inventory tables.
- Primary key, foreign key, UNIQUE and NOT NULL enforcement.
- Quantity and status CHECK constraints.
- DEFAULT values versus explicitly supplied NULL.
- Nullable UNIQUE and CHECK behavior verified.
- Rejected inserts and updates preserve existing data.
- RESTRICT and CASCADE deletion behavior verified.
- Unrelated parent and child records preserved.
- Per-connection foreign-key initialization verified.
- Active-transaction foreign-key configuration pitfall reproduced.
- Constraint metadata inspected through SQLite PRAGMAs.
- Foreign-key integrity checks and orphan detection verified.
- SQLite-specific constraint error codes validated.
- Targeted regression: 53/53 passed.
- Full regression: 1849/1849 passed in 82.01 seconds.
- New permanent tests: 18.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Fixed in-memory datasets and immediate constraints.
- Single-column keys.
- Duplicate non-NULL optional category codes not separately tested.
- Existing Flask service and API contracts unchanged.

Next sublesson:
4.1.6 - Parameterized Queries and SQL Injection Prevention.

## Lesson 4.1.6 - Parameterized Queries and SQL Injection Prevention

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.1.
- Starting commit: 47877dd81aa8567ba5b6d439f242fb9737c6d63a.
- Starting regression: 1849 tests.
- Positional and named SQL parameter binding.
- Single-element tuple and batch insertion verified.
- Special characters, Unicode and SQL-like literal data preserved.
- Dynamic IN placeholder generation and empty collection handling.
- Fixed identifier and sort-direction allowlists.
- Deterministic secondary sorting.
- Literal LIKE wildcard and escape-character handling.
- Parameter binding distinguished from wildcard escaping.
- Incorrect parameter counts and missing named parameters rejected.
- SQL trace verification confirms rejected sorting inputs execute no SQL.
- Database contents and schema preservation verified.
- Corrected name-order assertion independently validated.
- Targeted regression: 69/69 passed.
- Full regression: 1865/1865 passed in 82.69 seconds.
- New permanent tests: 16.
- Independent source, security and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- One expected sorting assertion corrected during development.
- No additional corrective implementation required.

Accepted limitations:

- Fixed synthetic in-memory datasets.
- SQLite-specific LIKE behavior.
- Dynamic IN collection size not explicitly bounded.
- Security verification limited to implemented query paths.
- Existing Flask service and API contracts unchanged.

Next sublesson:
4.1.7 - Integration Checkpoint.

## Lesson 4.1.7 - SQL Fundamentals Integration Checkpoint

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Starting commit: 4614a2cb2b94cb945683788c91a262ef16d34d84.
- Starting regression: 1865 tests.
- Four file-backed database integration scenarios completed.
- Persistent inventory lifecycle and STRICT conversion verified.
- Foreign-key enforcement reinitialized after reconnecting.
- Cross-table transaction rollback verified.
- Secure parameterized query composition verified.
- Literal LIKE matching and deterministic ordering verified.
- Rejected sorting inputs preserve records and schema.
- Persistent CASCADE behavior and unrelated record preservation verified.
- README database prerequisites and execution instructions added.
- Targeted database regression: 73/73 passed.
- Six standalone demonstrations passed.
- Full regression: 1869/1869 passed in 50.95 seconds.
- Independent integration source and README reviews passed.
- Python compilation and dependency integrity passed.
- No new dependencies or production changes.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Isolated SQLite databases and synthetic datasets.
- Secure query composition uses Python set intersection.
- API persistence integration deferred.

## Lesson 4.1 - Consolidated Technical Acceptance

Date: 2026-12-13

All seven technical sublessons completed.

| Sublesson | Passing regression | Added tests |
|---|---:|---:|
| Starting baseline | 1796 | 0 |
| 4.1.1 Connection Lifecycle | 1801 | 5 |
| 4.1.2 Schemas and Data Types | 1816 | 15 |
| 4.1.3 CRUD Operations | 1821 | 5 |
| 4.1.4 Filtering, Sorting and NULL | 1831 | 10 |
| 4.1.5 Keys and Constraints | 1849 | 18 |
| 4.1.6 Parameterized Queries | 1865 | 16 |
| 4.1.7 Integration Checkpoint | 1869 | 4 |

Final acceptance evidence:

- Full regression: 1869/1869 passed in 50.95 seconds.
- Database regression: 73/73 passed.
- Permanent tests added: 73.
- Six standalone database demonstrations passed.
- Independent implementation, security and test reviews completed.
- Dependency integrity passed.
- Python compilation passed with exit code 0.
- Seven Codex implementation invocations.
- Zero additional corrective agent invocations.
- One expected sorting assertion corrected during development.
- No new dependencies.
- No outstanding blocking implementation defects.
- Existing Flask service and HTTP client unchanged.

Knowledge assessment:

- Lesson 4.1 assessment pending.
- Previously deferred Lesson 3 assessment remains pending.

Next actions:

- Final combined commit and push.
- Independent remote verification.
- Pull request and regular merge into main.
- Post-merge verification and feature branch cleanup.

Next curriculum lesson:

Lesson 4.2 - Advanced SQL and Data Validation.

## Lesson 4.1 - Final Merge Checkpoint

Date: 2026-12-13

Status: Technically completed, merged and independently verified.

- Pull request: #8.
- Final feature commit: 8343625dd197cbea65145b9770f690390aefda77.
- Merge commit: 3046e5149c7062b6fae116dfaa1c8bf603e232a4.
- Regular merge preserving all seven sublesson commits.
- 17 changed files, 2251 insertions and 1 deletion.
- Independent remote merge verification passed.
- Local and remote tree comparisons confirmed identical content.
- Post-merge regression: 1869/1869 passed in 48.68 seconds.
- Dependency integrity passed.
- Active branch: main.
- Permanent database tests added: 73.
- Seven Codex implementation invocations.
- Zero additional corrective agent invocations.
- No new dependencies.

Outstanding knowledge assessments:

- Lesson 3 - REST API Testing.
- Lesson 4.1 - SQL Fundamentals.

Next curriculum lesson:
Lesson 4.2 - Advanced SQL and Data Validation.

## Portfolio Completion Priority

Date: 2026-12-13

Status: Agreed and effective immediately.

- Completing the technical portfolio is the primary objective.
- Mandatory knowledge assessments are suspended until
  portfolio completion.
- Outstanding Lesson 3 and Lesson 4.1 assessments are deferred.
- Lesson 4.1 assessment discontinued at the student's request.
- Transaction commit and rollback semantics identified for
  future review.
- Interview preparation will prioritize role-specific knowledge
  and technical requirements.
- Pull requests will be created automatically after technical
  acceptance and independent remote verification.
- Explicit authorization remains required for commits, pushes,
  merges and branch deletion.
- Existing engineering quality and verification gates remain
  mandatory.
- No technical curriculum reductions.

Continuation checkpoint:

- Active branch: main.
- Lesson 4.1 fully finalized.
- Latest verified regression: 1869/1869 passed.
- Lesson 4.2 has not started.
- Next lesson: 4.2 - Advanced SQL and Data Validation.

## Lesson 4.2.1 - SQL JOINs and Relational Data Validation

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.2.
- Starting commit: bb0471d.
- Starting regression: 1869 tests.
- INNER, LEFT, RIGHT, FULL OUTER and CROSS JOIN verified.
- Multi-table joins and relationship cardinality verified.
- One-to-many and many-to-many relationships verified.
- Legitimate duplicate projections verified.
- Deterministic ordering and explicit column aliases.
- Parameterized ON versus WHERE filtering verified.
- Missing relationships distinguished from invalid references.
- Isolated legacy dataset used for orphan detection.
- Foreign-key enforcement and integrity checks verified.
- SQLite 3.43.1 runtime compatibility verified.
- Targeted database regression: 80/80 passed.
- Full regression: 1876/1876 passed in 55.44 seconds.
- New permanent tests: 7.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Fixed synthetic in-memory datasets.
- Native RIGHT and FULL OUTER JOIN require SQLite 3.39.0.
- Connection context managers provide no transaction
  management under autocommit=True.
- Atomic dataset initialization is not required here.
- Existing API service and contracts unchanged.

Next sublesson:

4.2.2 - Aggregate Functions, GROUP BY and HAVING.

## Lesson 4.2.2 - Aggregate Functions, GROUP BY and HAVING

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.2.
- Starting commit: cc670aec742effa506da2ad87fb8f7f5564ffd7d.
- Starting regression: 1876 tests.
- COUNT(*), COUNT(column) and COUNT(DISTINCT column).
- SUM, AVG, MIN and MAX verified.
- Single-column and multi-column grouping verified.
- Parameterized WHERE and HAVING comparisons.
- Inclusive aggregate threshold boundaries verified.
- NULL, zero and empty-input aggregate semantics.
- Conditional aggregation using CASE.
- LEFT JOIN parent and child counting differences.
- Join multiplication defect reproduced.
- Incorrect supplier-based total: 30 units.
- Correct supplied-item total: 22 units.
- EXISTS preserves intended item-level cardinality.
- Repeated quantities preserved across distinct items.
- Independent expected results and approximate averages.
- Targeted database regression: 87/87 passed.
- Full regression: 1883/1883 passed in 48.31 seconds.
- New permanent tests: 7.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Fixed synthetic in-memory dataset.
- Existing autocommit behavior retained.
- Exercise-specific aggregation queries.
- Existing API service and contracts unchanged.

Next sublesson:

4.2.3 - Subqueries, EXISTS and NOT EXISTS.

## Lesson 4.2.3 - Subqueries, EXISTS and NOT EXISTS

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.2.
- Starting commit: 63ff1f3ab9f79afddd915c01eef6d89906c2a435.
- Starting regression: 1883 tests.
- Scalar, correlated and non-correlated subqueries verified.
- Subqueries in SELECT, WHERE and FROM clauses.
- Overall and category-specific average comparisons.
- Parameterized derived-table aggregate filtering.
- Deterministic scalar selection using ORDER BY and LIMIT.
- Empty scalar results correctly return NULL.
- SQLite-specific multirow scalar behavior documented.
- IN membership preserves inventory cardinality.
- Duplicate supplier links do not multiply membership results.
- Correlated EXISTS and NOT EXISTS verified.
- NOT IN with nullable subquery results reproduced.
- Removing NULL confirms the cause of NOT IN behavior.
- Valid missing relationships distinguished from orphaned records.
- Invalid non-NULL foreign-key references detected.
- Independent expected results and approximate averages.
- Targeted database regression: 94/94 passed.
- Full regression: 1890/1890 passed in 51.74 seconds.
- New permanent tests: 7.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Fixed synthetic in-memory datasets.
- SQLite-specific multirow scalar subquery semantics.
- Existing autocommit behavior retained.
- Exercise-specific subqueries.
- Existing API service and contracts unchanged.

Next sublesson:

4.2.4 - Common Table Expressions and Set Operations.

## Lesson 4.2.4 - Common Table Expressions and Set Operations

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.2.
- Starting commit: 05908ee2441b7efa5fbf34b274fc5b296b0ff97e.
- Starting regression: 1890 tests.
- Non-recursive and dependent CTEs verified.
- Parameterized row-level and aggregate filtering.
- Recursive hierarchy traversal verified.
- Requested depth and fixed maximum depth boundaries.
- Cyclic traversal bounded at depth 8.
- SQLite progress handler protects recursion regression.
- UNION and UNION ALL duplicate semantics verified.
- INTERSECT and bidirectional EXCEPT verified.
- Identical and mismatched dataset reconciliation.
- Duplicate-only discrepancies detected through multiplicity.
- NULL equality in compound set operations verified.
- NULL distinguished from numeric zero.
- Deterministic ordering and independent expected results.
- Transaction-managed reconciliation dataset.
- Targeted database regression: 101/101 passed.
- Full regression: 1897/1897 passed in 57.76 seconds.
- New permanent tests: 7.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Fixed synthetic in-memory datasets.
- Recursive traversal is depth-bounded, not cycle-deduplicated.
- Maximum depth does not independently bound total row count.
- Exercise-specific reconciliation queries.
- Existing API service and contracts unchanged.

Next sublesson:

4.2.5 - Window Functions.

## Lesson 4.2.5 - Window Functions

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.2.
- Starting commit: b3dbe7eb87f111b90e6e240541f0359a26f343d1.
- Starting regression: 1897 tests.
- ROW_NUMBER, RANK and DENSE_RANK verified.
- Ranking ties and deterministic secondary ordering.
- Partition boundary isolation verified.
- Running totals and moving averages verified.
- Explicit ROWS and RANGE window frames.
- Repeated timestamps and frame semantics verified.
- LAG and LEAD historical comparisons.
- Missing neighbors distinguished from zero values.
- Duplicate source references detected per item.
- Out-of-order event arrival handled correctly.
- Latest-event selection using CTE and ROW_NUMBER.
- Parameterized inclusive historical cutoff.
- Independent expected results and approximate averages.
- Targeted database regression: 106/106 passed.
- Full regression: 1902/1902 passed in 81.23 seconds.
- New permanent tests: 5.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Fixed synthetic in-memory datasets.
- Historical calculations include raw duplicate events.
- Duplicate detection does not automatically correct data.
- Latest-event queries exclude entities without qualifying events.
- Existing API service and contracts unchanged.

Next sublesson:

4.2.6 - Data Reconciliation and Integrity Validation.

## Lesson 4.2.6 - Data Reconciliation and Integrity Validation

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.2.
- Starting commit: 6ae369df0a82517e5120b965ed1715c857bdeea7.
- Starting regression: 1902 tests.
- Reusable reconcile_inventory() component implemented.
- Immutable structured findings and reconciliation results.
- Exact business identifier comparison.
- Missing and unexpected records detected.
- Field-level discrepancies and duplicate identifiers detected.
- Ambiguous duplicate records excluded from field comparison.
- NULL, zero and empty strings distinguished.
- Referential integrity and business-rule violations detected.
- Negative quantities and unsupported statuses validated.
- Equal aggregate totals do not conceal field mismatches.
- Exact Python integer quantity aggregation.
- Deterministic findings and category counts.
- Single read-only SQL statement.
- Caller transaction ownership and row factory preserved.
- Read-only execution verified using PRAGMA query_only.
- Empty snapshot behavior verified.
- Targeted database regression: 113/113 passed.
- Full regression: 1909/1909 passed in 60.68 seconds.
- New permanent tests: 7.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Requires documented inventory snapshot schema.
- Fixed inventory business rules.
- Field comparison requires unique identifiers on both sides.
- Totals include duplicate and invalid records.
- Integrity findings group distinct violations by identifier and source.
- Large-scale reconciliation performance not established.
- Existing API service and contracts unchanged.

Next sublesson:

4.2.7 - Indexes and Query Execution Plans.

## Lesson 4.2.7 - Indexes and Query Execution Plans

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.2.
- Starting commit: 984d51dbf7ad46eafe228c356ba1e58cfe98c697.
- Starting regression: 1909 tests.
- EXPLAIN QUERY PLAN inspection implemented.
- Deterministic dataset of 606 events across 13 warehouses.
- Table scans and indexed searches distinguished.
- Single-column and composite indexes verified.
- Composite-index leftmost-prefix behavior verified.
- Covering and non-covering index behavior verified.
- Index-assisted ordering and temporary sorting verified.
- Index creation, removal and PRAGMA metadata verified.
- Statement caching disabled for fresh plan inspection.
- Non-sargable date predicate compared with indexed range.
- Half-open timestamp boundaries and tied timestamps verified.
- Independent ordered query results preserved after indexing.
- Structural plan assertions without execution-time thresholds.
- No forced index selection.
- Targeted database regression: 118/118 passed.
- Full regression: 1914/1914 passed in 57.10 seconds.
- New permanent tests: 5.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- Fixed synthetic dataset and SQLite planner behavior.
- Execution plan diagnostic terminology may change.
- Planner choices depend on statistics and data distribution.
- Timestamp equivalence assumes fixed-width UTC representation.
- Structural improvements do not establish measured speed gains.
- Existing reconciliation component and API contracts unchanged.

Next sublesson:

4.2.8 - Advanced SQL Integration Checkpoint.

## Lesson 4.2.8 - Advanced SQL Integration Checkpoint

Date: 2026-12-13

Status: Technically completed. Remote verification and PR integration pending.

- Branch: feature/lesson-4.2.
- Starting commit: f319f226ab49d781beb1450268592e1c9b1f5437.
- Starting regression: 1914 tests.
- Integrated inventory validation workflow implemented.
- Expected inventory derived from opening stock and movement history.
- Inclusive historical cutoff verified.
- Relational joins, aggregation, CTEs and window functions integrated.
- Earliest eligible business event retained during deduplication.
- Discarded duplicate events independently fail validation.
- Latest retained movement determines inventory status.
- Existing reconcile_inventory() component reused.
- Private in-memory reconciliation staging.
- Simultaneous reconciliation and integrity discrepancies verified.
- Index-assisted movement access verified.
- Indexed and unindexed validation results identical.
- Source database read-only behavior verified.
- Caller-owned transaction and independent connection isolation verified.
- Explicit BEGIN and SQL ROLLBACK regression verified.
- Exception-safe transaction cleanup.
- README updated with advanced SQL capabilities and execution commands.
- SQLite 3.39 minimum documented for complete join coverage.
- Integration regression: 6/6 passed.
- Targeted database regression: 124/124 passed.
- Full regression: 1920/1920 passed in 53.39 seconds.
- All eight Lesson 4.2 standalone demonstrations passed.
- Independent source and corrective reviews passed.
- Python compilation and dependency integrity passed.
- New permanent tests: 6.
- No new dependencies.
- One implementation invocation and one corrective invocation.
- Original transaction regression passed through implicit transaction behavior.
- Corrective invocation made transaction ownership explicit.
- No outstanding defects.

### Lesson 4.2 consolidated technical acceptance

- All eight sublessons technically completed.
- Starting framework regression: 1869 tests.
- Final framework regression: 1920 tests.
- Starting database regression: 73 tests.
- Final database regression: 124 tests.
- Total new permanent tests: 51.
- Implementation agent invocations: 8.
- Corrective agent invocations: 1.
- No reported runtime regression failures.
- No new dependencies.
- Existing API contracts preserved.

Completed capabilities:

- Relational joins.
- Aggregation and grouped validation.
- Scalar and correlated subqueries.
- Common table expressions and recursive queries.
- Set operations and multiplicity reconciliation.
- Window functions and temporal validation.
- Reusable data reconciliation and integrity validation.
- Index metadata and structural query performance verification.
- Integrated historical inventory validation.

Accepted limitations:

- Deterministic synthetic SQLite datasets.
- Fixed inventory schema and business rules.
- Caller supplies the actual snapshot corresponding to the cutoff.
- Caller-managed read transaction required for consistent concurrent reads.
- Duplicate handling follows the documented earliest-event retention policy.
- Query plans depend on SQLite version, statistics and data distribution.
- Structural performance verification is not measured performance benchmarking.
- Large-scale reconciliation performance not established.

Next action:

Finalize feature branch, independently verify remote commit,
create and review the Lesson 4.2 pull request, and obtain merge authorization.

Next lesson after integration:

4.3.

## Lesson 4.2 - Final Integration Checkpoint

Date: 2026-12-13

Status: Completed, merged and independently verified.

- Pull request: #9.
- Final feature commit: 0726612e9e9b07eef989bcde8630492fc7ceefb6.
- Merge commit: 3b0e84afdc369674cc37ed56114683b2d9d33f98.
- Regular merge preserving all eight sublesson commits.
- 20 changed files, 3081 insertions and 2 deletions.
- Independent remote merge verification passed.
- Local and remote file comparisons confirmed identical contents.
- Post-merge regression: 1920/1920 passed in 50.02 seconds.
- Database regression: 124/124 passed before merge.
- Dependency integrity passed.
- Local and remote feature branches deleted.
- Active branch: main.
- Working tree clean.
- Total new permanent tests: 51.
- Implementation agent invocations: 8.
- Corrective agent invocations: 1.
- No outstanding technical defects.
- No new dependencies.
- All eight advanced SQL demonstrations completed.
- README updated.
- Knowledge assessment deferred until portfolio completion.

Next lesson:

4.3 - Reusable Database Client.

Starting regression baseline: 1920 tests.
Starting database regression baseline: 124 tests.

## Lesson 4.3.1 - Database Client Architecture and Connection Lifecycle

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.3.
- Starting commit: dcfeb6f8e39adf35be040789feca4c1d79fa6ceb.
- Starting regression: 1920 tests.
- Reusable DatabaseClient implemented.
- Explicit connection ownership and lifecycle management.
- Idempotent open and close operations.
- Context manager and nested-entry protection.
- Validated database paths, timeout and creation policy.
- SQLite URI modes rw and rwc enforce file creation policy.
- Special filename characters handled through Path.as_uri().
- Explicit autocommit=True preserved during initialization.
- Foreign-key enforcement verified for each connection.
- Partial initialization failure cleanup and recovery verified.
- File-backed persistence and in-memory isolation verified.
- Targeted database regression: 141/141 passed.
- Full regression: 1937/1937 passed in 85.63 seconds.
- New permanent tests: 17.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No corrective implementation required.

Accepted limitations:

- SQLite-specific implementation.
- Single-threaded client usage.
- Borrowed connection requires caller discipline.
- Managed query execution and transaction interfaces pending.

Next sublesson:

4.3.2 - Parameterized Query Execution and Structured Results.

## Lesson 4.3.2 - Parameterized Query Execution and Structured Results

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.3.
- Starting commit: a90032448908be0e0d01acc33a8e26c87efb8dfa.
- Starting regression: 1937 tests.
- DatabaseClient query(), execute() and execute_many() implemented.
- Immutable QueryResult and ExecutionResult objects.
- Positional and named parameter binding.
- Duplicate column labels and SQLite value types preserved.
- Empty result sets retain column metadata.
- SQL statement classification and RETURNING handling.
- Unsupported RETURNING execution rejected before modification.
- Conservative affected-row and insert identifier metadata.
- Batch execution and partial failure behavior verified.
- SQL-like input preserved as literal bound data.
- Cursor cleanup on success and failure verified.
- Native SQLite exceptions preserved.
- Caller-owned transactions preserved.
- Existing connection lifecycle contract preserved.
- Targeted database regression: 151/151 passed.
- Full regression: 1947/1947 passed in 53.43 seconds.
- New permanent tests: 10.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No separate corrective invocation required.

Accepted limitations:

- Statement classification supports a defined SQLite subset.
- SQL classifier is not a security boundary.
- Query results are fully materialized in memory.
- Autocommit batches may partially succeed.
- Insert identifiers are conservative when rowid remains unchanged.
- Managed transaction interface pending.

Next sublesson:

4.3.3 - Transactions, Atomic Operations and Rollback.

## Lesson 4.3.3 - Transactions, Atomic Operations and Rollback

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.3.
- Starting commit: 12d734ff58a4852f288661feb4fa64136b2220bf.
- Starting regression: 1947 tests.
- Managed DatabaseClient transaction() context implemented.
- Read-only in_transaction property implemented.
- Explicit SQL BEGIN, COMMIT and ROLLBACK.
- Explicit autocommit=True preserved.
- Managed transaction ownership enforced.
- Nested transaction entry rejected.
- Caller-owned transactions preserved.
- Atomic batch rollback verified.
- Independent connection visibility verified.
- BaseException cleanup and original exception preservation verified.
- Deferred foreign-key commit failure recovery verified.
- Automatic SQLite rollback detection implemented.
- Managed execution blocked after unexpected transaction termination.
- Rollback failure triggers connection disposal attempt.
- Connection closure rejected inside managed scopes.
- Client reuse following successful rollback verified.
- Targeted database regression: 163/163 passed.
- Full regression: 1959/1959 passed in 85.63 seconds.
- New permanent tests: 12.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No separate corrective invocation required.

Accepted limitations and follow-up:

- Nested transactions and savepoints are unsupported.
- Atomicity requires relevant failures to escape the managed scope.
- Borrowed connection transaction control remains caller-disciplined.
- Simultaneous rollback and connection closure failure may leave
  a compromised connection accessible.
- Address compromised connection protection and safe cleanup
  diagnostics in Lesson 4.3.4.

Next sublesson:

4.3.4 - Database Exceptions, Timeouts and Safe Diagnostics.

## Lesson 4.3.4 - Database Exceptions, Timeouts and Safe Diagnostics

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.3.
- Starting commit: 008f6aa746e200c5cdbfcb2d3044d500f875d8eb.
- Starting regression: 1959 tests.
- Reusable database error classification implemented.
- Immutable DatabaseDiagnostic objects.
- Explicit DatabaseOperation and DatabaseFailureCategory enums.
- Primary and extended SQLite error metadata preserved.
- Error names validated against known SQLite constants.
- Safe fallback classification for missing metadata.
- Native SQLite exceptions preserved.
- Safe diagnostics exclude raw exception messages and SQL values.
- Real SQLITE_BUSY and SQLITE_LOCKED scenarios verified.
- Busy timeout semantics demonstrated.
- Compromised-connection quarantine implemented.
- Access, execution and reopening blocked while compromised.
- Explicit connection disposal and recovery verified.
- Original exceptions preserved during cleanup failures.
- Safe diagnostic notes replace unrestricted cleanup messages.
- Residual compromised-connection issue from 4.3.3 resolved
  at the managed client interface level.
- Targeted database regression: 174/174 passed.
- Full regression: 1970/1970 passed in 57.22 seconds.
- New permanent tests: 11.
- Existing regression tests preserved without modification.
- Independent source and test reviews passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No separate corrective invocation required.

Accepted limitations:

- Native exceptions and tracebacks may contain sensitive data.
- Previously borrowed connection references cannot be revoked.
- Busy timeout is not a general query execution deadline.
- Generic SQLITE_ERROR remains classified as operational.
- No automatic retry or query cancellation mechanism.

Next sublesson:

4.3.5 - Configuration and Pytest Fixture Integration.

## Lesson 4.3.5 - Configuration and Pytest Fixture Integration

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.3.
- Starting commit: db27172c5e92206b93e76571be423e46c23a2ee5.
- Starting regression: 1970 tests.
- DatabaseClient integrated with unified configuration.
- Optional database configuration section implemented.
- Shared database configuration constraints and validation.
- Default database path: :memory:.
- Default busy timeout: 5.0 seconds.
- Default file creation policy: false.
- QA_DATABASE_PATH environment override.
- QA_DATABASE_TIMEOUT environment override.
- QA_DATABASE_CREATE_IF_MISSING environment override.
- Existing five-layer configuration precedence preserved.
- Relative database paths anchored to the base YAML directory.
- Backward compatibility with configurations lacking database settings.
- Reusable create_database_client() factory implemented.
- Factory returns validated, unopened clients.
- Explicit file creation protection preserved.
- Function-scoped memory_database_client fixture implemented.
- Function-scoped file_database_client fixture implemented.
- Fixtures isolated from ambient database configuration.
- Temporary file-backed database isolation verified.
- Connection closure and uncommitted transaction cleanup verified.
- Existing process-environment regression isolation extended.
- Targeted database regression: 191/191 passed.
- Configuration and HTTP regression: 629/629 passed.
- Full regression: 1987/1987 passed in 54.96 seconds.
- New permanent tests: 17.
- Independent source review of all 13 changed files passed.
- Python compilation and dependency integrity passed.
- Standalone demonstration passed.
- No new dependencies.
- One Codex implementation invocation.
- No separate corrective invocation required.

Accepted limitations:

- SQLite-specific configuration and factory.
- Connection ownership remains caller-managed outside fixtures.
- Configured filesystem paths are not a security sandbox.

Next sublesson:

4.3.6 - Final Database Client Integration Checkpoint.

## Lesson 4.3.6 - Final Database Client Integration Checkpoint

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.3.
- Starting commit: 5b7cccd9f0f9ebc3db25aaa704690c683f14900c.
- Starting regression: 1987 tests.
- End-to-end configured database client workflow implemented.
- Unified configuration and factory integration verified.
- Transactional schema initialization and batch insertion verified.
- Independent connection visibility verified.
- Failed restock transaction rolled back completely.
- Native primary-key violation and safe diagnostics verified.
- Successful transaction following failure recovery verified.
- Final persisted inventory verified after reopening.
- Existing inventory reconciliation component reused.
- Negative and positive reconciliation outcomes verified.
- Final expected and actual quantity totals: 9 and 9.
- Final reconciliation findings: 0.
- Memory and file-backed fixture isolation verified.
- Connection cleanup verified.
- README public interface and configuration documentation added.
- README executable example verified.
- All six database client demonstrations passed.
- Targeted database regression: 194/194 passed.
- Full regression: 1990/1990 passed in 61.19 seconds.
- New permanent tests: 3.
- Independent source and documentation reviews passed.
- Python compilation and dependency integrity passed.
- No existing implementation changes required.
- No new dependencies.
- One Codex implementation invocation.
- No separate corrective invocation required.

Lesson 4.3 technical summary:

- All six sublessons technically completed.
- Starting full regression: 1920 tests.
- Final full regression: 1990 tests.
- Starting database regression: 124 tests.
- Final database regression: 194 tests.
- Total new permanent tests: 70.
- Implementation agent invocations: 6.
- Separate corrective agent invocations: 0.
- Outstanding blocking technical defects: none identified.
- Previously documented limitations remain applicable.
- Knowledge assessment deferred until portfolio completion.

Next action:

Push and independently verify the final sublesson commit,
create and review the Lesson 4.3 pull request, and obtain
merge authorization.

## Lesson 4.3 - Final Integration Checkpoint

Date: 2026-12-13

Status: Technically completed, merged and independently verified.

- Pull request: #10.
- Final feature commit: 5386766da478272491476851178bc7492f962cc2.
- Merge commit: 1e1ccf2e676efd67953c8abc5c94fac496e5eb12.
- Regular merge preserving all six sublesson commits.
- 27 changed files, 2771 insertions and 5 deletions.
- Independent remote merge verification passed.
- Local and remote comparisons confirmed identical content.
- Post-merge regression: 1990/1990 passed in 75.68 seconds.
- Database regression: 194/194 passed.
- Dependency integrity passed.
- Local and remote feature branches deleted.
- Active branch: main.
- All six sublessons completed.
- Total new permanent tests: 70.
- Implementation agent invocations: 6.
- Separate corrective agent invocations: 0.
- No new dependencies.
- Outstanding blocking technical defects: none identified.
- Knowledge assessment deferred until portfolio completion.
- Lesson 4.3 closed.
- Next lesson: 4.4.

## QA-focused learning policy - Continuation checkpoint

Date: 2026-12-13

Status: Agreed and effective.

- Lesson 4.3 remains completed, merged and independently verified.
- Latest verified technical baseline: 1990/1990 passing tests.
- Database regression baseline: 194/194 passing tests.
- Active branch: main.
- Lesson 4.4 remains the next lesson and has not started.
- Continue database development at the current pace.
- Starting with Playwright, introduce detailed conceptual
  explanations and interactive practical learning for all
  core QA and automation topics.
- Keep frontend, backend and supporting application development
  rapid and predominantly coding-agent-driven.
- Prefer suitable existing open-source applications and
  components over unnecessary custom development.
- Do not treat application development as a separate learning
  objective unless directly relevant to QA.
- Formal knowledge assessments remain deferred.
- Existing technical acceptance and Git governance remain intact.

The complete binding learning and development policy is
recorded in AGENTS.md under QA-focused learning and
development policy.

Consult that policy when planning all remaining lessons.

## Lesson 4.4.1 - Persistent REST API and Test Architecture

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.4.
- Starting commit: da89e6e.
- Starting regression: 1990 tests.
- Optional persistent SQLite inventory backend implemented.
- Default in-memory application behavior preserved.
- Existing API routes and contracts preserved.
- Shared validation, filtering, sorting and pagination retained.
- SQLite STRICT schema and parameterized SQL implemented.
- Explicit immediate transactions serialize write operations.
- Inventory and idempotency records written atomically.
- Independent per-operation connection ownership.
- Persistent monotonic identifier generation.
- Idempotency replay preserved across deletion and reopening.
- Large integer quantities preserved without precision loss.
- JSON text edge cases supported.
- Reusable live HTTP integration fixtures implemented.
- Independent read-only database observer implemented.
- Temporary database isolation verified.
- Concurrent keyed requests verified across application instances.
- Idempotency capacity behavior verified.
- New persistence regression: 7/7 passed in 3.57 seconds.
- Targeted preliminary regression: 474/474 passed.
- Full regression: 1997/1997 passed in 86.41 seconds.
- New permanent tests: 7.
- Independent source and test review passed.
- Python compilation and dependency integrity passed.
- Git whitespace validation passed.
- No new dependencies.
- One Codex implementation invocation.
- No separate corrective invocation required.

Accepted limitations:

- SQLite writes are serialized.
- Pagination operates on a complete inventory snapshot.
- Generated SQLite identifiers have a signed 64-bit ceiling.
- Comprehensive cross-layer CRUD and transaction-failure
  verification remains scheduled for subsequent sublessons.

Next sublesson:

4.4.2 - API Creation and Database Verification.

## Lesson 4.4.2 - API Creation and Database Verification

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.4.
- Starting commit: 13557b54a90aa387486ea1a9051b831130ae64f1.
- Starting regression: 1997 tests.
- Reused existing live HTTP and independent SQL observer fixtures.
- Verified HTTP 201, response bodies and Location headers.
- Verified exact committed inventory records.
- Verified zero and signed 64-bit quantity boundaries.
- Verified SQLite integer-to-text storage transition.
- Verified exact API integer type preservation.
- Verified Unicode and SQL-like text preservation.
- Verified distinct IDs for identical unkeyed requests.
- Verified independently persisted idempotency records.
- Verified replay preserves both database tables.
- Verified previously committed record integrity.
- Targeted persistence regression: 12/12 passed in 5.96 seconds.
- Full regression: 2002/2002 passed in 87.01 seconds.
- New permanent tests: 5.
- Independent source review passed.
- Python compilation and dependency integrity passed.
- Git whitespace validation passed.
- No production implementation changes.
- No existing test modifications.
- No new dependencies.
- One Codex implementation invocation.
- No separate corrective invocation required.

Accepted limitations:

- Physical storage-type assertions are SQLite-specific.
- Update, deletion and rollback coverage remains scheduled
  for subsequent sublessons.

Next sublesson:

4.4.3 - Update and Deletion Consistency.

## Lesson 4.4.3 - Update and Deletion Consistency

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.4.
- Starting commit: 36cf73c896aaa43a722c20fdc590c9446831afe3.
- Starting regression: 2002 tests.
- Live PUT replacement verification implemented.
- Sequential PATCH field-isolation verification implemented.
- Stable resource identifiers verified.
- Bidirectional SQLite integer/text quantity transitions verified.
- Exact committed database values independently verified.
- Updated state persistence after reopening verified.
- HTTP 204 and empty response body verified.
- Physical record deletion verified.
- GET 404 before and after reopening verified.
- Unrelated record preservation verified.
- Original keyed creation response preserved after modification.
- Replay does not revert current inventory state.
- Persistent idempotency record integrity verified.
- Identifier allocation remains correct after replay.
- Targeted persistence regression: 15/15 passed in 10.17 seconds.
- Full regression: 2005/2005 passed in 82.27 seconds.
- New permanent tests: 3.
- Independent source review passed.
- Python compilation and dependency integrity passed.
- Git whitespace validation passed.
- No production implementation changes.
- No existing test modifications.
- No new dependencies.
- One coding-agent implementation invocation.
- No separate corrective invocation required.

Accepted limitations:

- Physical storage assertions are SQLite-specific.
- New mutation tests cover sequential successful operations.
- Failure, rollback and reconciliation coverage remains
  scheduled for subsequent sublessons.

Next sublesson:

4.4.4 - Failed Operations and Transaction Integrity.

## Lesson 4.4.4 - Failed Operations and Transaction Integrity

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.4.
- Starting commit: b630c8294637815c9ff92d36208bbb1fe16f68e6.
- Starting regression: 2005 tests.
- Invalid POST, PUT and PATCH state preservation verified.
- Missing-resource mutation rejection verified.
- Idempotency conflict state preservation verified.
- Independent inventory and idempotency snapshots verified.
- SQLite identifier sequence preservation verified.
- Genuine SQLite failure injection implemented using triggers.
- Conditional idempotency trigger verifies preceding inventory INSERT.
- Multi-statement transaction rollback verified.
- Database-level update and deletion rejection verified.
- Intended SQLite exception origin verified through caplog.
- HTTP 500 response information protection verified.
- Trigger cleanup guaranteed through context-manager finally.
- Existing committed records preserved.
- Recovery after trigger removal verified.
- Previously failed idempotency key successfully reused.
- Correct identifier allocation after rollback verified.
- Persistent inventory regression: 25/25 passed in 14.79 seconds.
- Related database regression: 28/28 passed in 0.96 seconds.
- Full regression: 2015/2015 passed in 83.14 seconds.
- New permanent tests: 10.
- Independent source review passed.
- Python compilation and dependency integrity passed.
- Git whitespace validation passed.
- No production implementation changes.
- No existing test modifications.
- No new dependencies.
- One coding-agent implementation invocation.
- No separate corrective invocation required.

Accepted limitations:

- Injected database failures cover SQLite statement aborts.
- Commit-time and filesystem failures are outside this checkpoint.
- Internal application log confidentiality has not been
  comprehensively audited.

Next sublesson:

4.4.5 - Cross-layer Reconciliation and Isolation.

## Lesson 4.4.5 - Cross-layer Reconciliation and Isolation

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.4.
- Starting commit: 15ce5c4aa4229f9d2dae82b695012fa8ce9b502c.
- Starting regression: 2015 tests.
- Existing reconcile_inventory() component reused.
- Independent API and SQLite collection reconciliation verified.
- Complete paginated collection reconciliation verified.
- Explicit pagination metadata and identifier ordering verified.
- Filtering and descending quantity sorting verified.
- Identifier ordering across equal quantities verified.
- Test-only SQLite quantity conversion adapter implemented.
- Exact aggregate quantities beyond signed 64-bit range verified.
- Missing, duplicate and unexpected record detection verified.
- Field and aggregate quantity mismatch detection verified.
- Reconciliation after update and deletion verified.
- Separate live application and database isolation verified.
- Cross-environment mutation protection verified.
- Persistent inventory regression: 28/28 passed in 17.33 seconds.
- Database reconciliation regression: 16/16 passed in 0.30 seconds.
- Full regression: 2018/2018 passed in 63.04 seconds.
- New permanent tests: 3.
- Independent source review passed.
- Python compilation and dependency integrity passed.
- Git whitespace validation passed.
- No production implementation changes.
- No existing test modifications.
- No new dependencies.
- One coding-agent implementation invocation.
- No separate corrective invocation required.

Accepted limitations:

- Pagination verification assumes stable data between requests.
- Concurrent writes during pagination remain outside this scope.
- Test-only SQLite converter registration is process-wide,
  with restoration managed by the monkeypatch fixture.

Next sublesson:

4.4.6 - Final Integration Checkpoint.

## Lesson 4.4.6 - Final Integration Checkpoint

Date: 2026-12-13

Status: Technically completed. Remote verification follows push.

- Branch: feature/lesson-4.4.
- Starting commit: 20d95b7cf2b253681e858408476c7d2818026813.
- Starting regression: 2018 tests.
- End-to-end persistent inventory lifecycle verified.
- Genuine SQLite keyed creation failure injected.
- Transaction rollback and committed-state preservation verified.
- Application restart following rollback verified.
- Previously failed idempotency key successfully reused.
- Correct identifier allocation after restart verified.
- Persistent inventory and idempotency records verified.
- Final API and database reconciliation passed.
- Final expected and actual quantity totals: 11 and 11.
- Final reconciliation findings: 0.
- Default in-memory backend compatibility preserved.
- Fixture cleanup and transaction ownership reviewed.
- README architecture, usage and fixture documentation added.
- README executable example verified.
- Persistent inventory regression: 29/29 passed in 19.38 seconds.
- Database regression: 196/196 passed in 3.66 seconds.
- Full regression: 2019/2019 passed in 74.11 seconds.
- New permanent tests: 1.
- Independent source and documentation reviews passed.
- Python compilation and dependency integrity passed.
- Git whitespace validation passed.
- No production implementation changes.
- No new dependencies.
- One coding-agent implementation invocation.
- No separate corrective invocation required.

Lesson 4.4 technical summary:

- All six sublessons technically completed.
- Starting full regression: 1990 tests.
- Final full regression: 2019 tests.
- Total new permanent tests: 29.
- Persistent inventory regression: 29/29 passed.
- Coding-agent implementation invocations: 6.
- Separate corrective invocations: 0.
- New dependencies: 0.
- Outstanding blocking technical defects: none identified.
- Knowledge assessment deferred until portfolio completion.

Accepted limitations:

- SQLite writes are serialized.
- Generated identifiers have a signed 64-bit ceiling.
- Pagination reads a complete inventory snapshot per request.
- Predictable pagination assumes stable data between requests.
- Physical storage assertions are SQLite-specific.
- Commit-time and filesystem failures remain outside end-to-end
  fault coverage.
- Internal application log confidentiality has not been
  comprehensively audited.
- Test-only SQLite converter registration remains process-wide,
  with fixture-managed restoration.

Next action:

Push and independently verify the final sublesson commit,
create and review the Lesson 4.4 pull request, and obtain
merge authorization.

## Lesson 4.4 - Final Integration Checkpoint

Date: 2026-12-13

Status: Technically completed, merged and independently verified.

- Pull request: #11.
- Final feature commit: 91d249c11fead50af11cd79053e010eeec1fb333.
- Merge commit: 52bae855a58aa7f969fbb204db5f0db74ef9fec2.
- Regular merge preserving all six sublesson commits.
- 12 changed files, 1855 insertions and 117 deletions.
- Independent remote merge verification passed.
- Local and remote tree comparisons confirmed identical content.
- Post-merge regression: 2019/2019 passed in 85.35 seconds.
- Persistent inventory regression: 29/29 passed.
- Database regression: 196/196 passed.
- Dependency integrity passed.
- Local and remote feature branches deleted.
- Active branch: main.
- All six sublessons completed.
- Total new permanent tests: 29.
- Coding-agent implementation invocations: 6.
- Separate corrective invocations: 0.
- No new dependencies.
- Outstanding blocking technical defects: none identified.
- Previously documented limitations remain applicable.
- Knowledge assessment deferred until portfolio completion.
- Lesson 4.4 closed.
- Next lesson: 4.5.

## Lesson 4.5.1 - Practical Database Diagnostics

Date: 2026-12-13

Status: Completed locally. Remote verification follows push.

- Branch: feature/lesson-4.5.
- Starting commit: d426ca5d75fc298b07ac15e6d20103702c9fbc73.
- Regression baseline: 2019 passing tests.
- Python SQLite CLI version: 3.43.1.
- Isolated temporary database created through the Flask API.
- Four inventory records and four idempotency records verified.
- Expected and actual total quantity: 25.
- Grouped aggregation verified.
- STRICT schema, column definitions and primary keys inspected.
- Unique idempotency index verified.
- Integer quantity storage verified.
- Primary-key search and status table scan inspected.
- Database integrity check returned ok.
- Foreign-key check returned no violations.
- No foreign-key relationship exists between these tables.
- README practical diagnostic workflow added.
- DBeaver retained as optional complementary tooling.
- No production code changes.
- No new tests or dependencies.
- No coding-agent invocation required.

Next: Lesson 4.5.2 - Final Database Module Acceptance.

## Lesson 4.5.2 - Final Database Module Acceptance

Date: 2026-12-13

Status: Technically completed. Integration pending.

- Branch: feature/lesson-4.5.
- Starting commit: 694ddb6d78134b0101e297e781f96daa12799946.
- Database-related regression: 223/223 passed in 21.44 seconds.
- Full regression: 2019/2019 passed in 70.77 seconds.
- Python compilation passed with exit code 0.
- Dependency integrity passed.
- Git whitespace validation passed.
- Practical database diagnostics completed.
- Temporary diagnostic database removed.
- Database architecture and usage documented in README.
- No production code changes.
- No new permanent tests.
- No new dependencies.
- No coding-agent invocations required.
- Outstanding blocking technical defects: none identified.

Database module technical coverage:

- SQL fundamentals and secure parameter binding.
- Relational joins, aggregation, subqueries and CTEs.
- Set operations and window functions.
- Data reconciliation and business-rule validation.
- Indexes and query execution plans.
- Reusable database client and configuration.
- Transaction management and error diagnostics.
- Persistent REST API and database integration.
- Idempotency, rollback and restart recovery.
- Independent SQLite CLI inspection.

Previously documented technical limitations remain applicable.
DBeaver remains optional and has not been exercised.
Formal knowledge assessment remains deferred until portfolio
completion.

All five database lessons are technically completed.

Next action: commit, push, independently verify and integrate
Lesson 4.5 into main.

Next major module: Lesson 5 - Playwright UI Automation.

## Lesson 4 - Final Database Module Integration Checkpoint

Date: 2026-12-13

Status: Technically completed, merged and independently verified.

- Final lesson: 4.5.
- Pull request: #12.
- Final feature commit: 7b78098222958965f1bac089bf1be7e99a0e81ed.
- Merge commit: 2c765fdcb9eb1e236e2c5e9675994ae2c80541ff.
- Regular merge preserving both sublesson commits.
- Three changed documentation files.
- 197 insertions and 3 deletions.
- Independent remote merge verification passed.
- Local and remote integration content verified.
- Database-related regression: 223/223 passed.
- Full post-merge regression: 2019/2019 passed in 69.82 seconds.
- Dependency integrity passed.
- Local and remote feature branches deleted.
- Active branch: main.
- All five database lessons technically completed.
- Previously documented limitations remain applicable.
- Outstanding blocking technical defects: none identified.
- Formal knowledge assessment deferred until portfolio completion.

Next module: Lesson 5 - Playwright UI Automation.

Apply the previously agreed QA-focused learning methodology:
conceptual explanation, interactive exploration, practical test
design and implementation, with coding-agent delegation of
non-core application development.

Lesson 5 has not started.

## Lesson 5.1.1 - Playwright Architecture

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.1.
- Starting commit: 7525f783635cfa7a0d38c29275e8bca99e9d8578.
- Previous full regression baseline: 2019 passing tests.
- Python 3.12.1 and Playwright 1.65.3 verified.
- Dependency integrity passed.
- Existing headed Chromium smoke test passed.
- Playwright, BrowserType, Browser, BrowserContext and Page
  architecture explained.
- Manual synchronous browser lifecycle explored.
- Browser, context and page resource ownership verified.
- Exploratory lifecycle observations: 12/12 verified.
- Automated lifecycle experiment: 5/5 scenarios passed.
- TargetClosedError observed and handled through the public
  Playwright Error interface.
- Headed and headless execution exercised.
- Function-scoped browser fixture and guaranteed cleanup
  implemented.
- Added tests/test_playwright_lifecycle.py.
- Five new permanent lifecycle regression tests.
- Combined targeted regression: 6/6 passed in 4.46 seconds.
- Regression exit code: 0.
- Expected full regression count: 2024.
- No new dependencies.
- No coding-agent invocations.
- No blocking technical defects identified.
- Full regression deferred until the lesson integration gate.

Next: Lesson 5.1.2 - Browser Engines and Launch Configuration.

## Lesson 5.1.2 - Browser Engines and Launch Configuration

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.1.
- Starting commit: 0d5f68d85fd4c8e6fb5092d98171ff9011d8c757.
- Chromium, Firefox and WebKit engine differences explained.
- Browser engines versus commercial browser distributions
  discussed.
- Browser, context and page configuration levels distinguished.
- Browser startup, interaction, navigation and assertion
  timeouts distinguished.
- Firefox and WebKit browser binaries installed.
- Chromium version: 159.0.8154.6.
- Firefox version: 159.0.
- WebKit version: 27.2.
- Existing smoke test executed across all three engines.
- Cross-browser regression: 3/3 passed in 5.17 seconds.
- Manual browser engine verification: 3/3 passed.
- Browser executable paths and user-agent strings inspected.
- User-agent identification limitations explained.
- Active Playwright package and CLI version: 1.65.3.
- Browser inventory reports 1.65.2 in a shared browser cache.
  Exact cause unconfirmed; no operational failure observed.
- Existing unified configuration architecture reviewed.
- Configuration-driven browser execution: 3/3 passed.
- Environment-based engine selection and timeout conversion
  verified for Chromium, Firefox and WebKit.
- Configured interaction timeouts: 5000, 10000 and 15000 ms.
- Browser startup and resource cleanup verified.
- Browser channels and custom launch options discussed but
  not exercised.
- Actual timeout enforcement deferred to synchronization testing.
- No redundant configuration infrastructure introduced.
- No production code changes.
- No new permanent tests or Python dependencies.
- Expected full regression count remains 2024.
- No coding-agent invocations.
- No blocking technical defects identified.

Next: Lesson 5.1.3 - Browser Contexts and Test Isolation.

## Lesson 5.1.3 - Browser Contexts and Test Isolation

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.1.
- Starting commit: 99d886b28ccca294f17fac24482d001ee31f91b3.
- Cookies, local storage and session storage explained.
- Same-origin state sharing and context isolation explored.
- Storage persistence after reload and page replacement verified.
- Fresh context storage isolation verified.
- Manual storage experiment: 18/18 observations verified.
- Synthetic authentication-state leakage reproduced.
- RED-GREEN isolation experiment: 4/4 scenarios verified.
- Playwright web-first assertion diagnostics investigated.
- Browser-state isolation distinguished from backend isolation.
- Genuine execution-order-dependent framework defect identified
  in the Lesson 5.1.1 lifecycle fixture.
- RED regression: 1 passed, 5 setup errors, exit code 1.
- Root cause: duplicate synchronous Playwright runtime
  initialization within an active asyncio event loop.
- Corrected fixture to reuse the plugin-managed Playwright
  runtime while retaining independently launched browsers.
- Removed UTF-8 BOM from the lifecycle test file.
- GREEN smoke-first regression: 6/6 passed in 2.83 seconds.
- GREEN lifecycle-first regression: 6/6 passed in 2.66 seconds.
- Configuration integration regression: 7/7 passed in 2.89 seconds.
- Introduced the pytest-playwright new_context fixture.
- Added tests/test_playwright_isolation.py.
- Six permanent browser-state isolation regression tests.
- Corrected a source-generation escaping defect that caused
  a Python syntax error and Pytest collection failure.
- Final combined targeted regression: 13/13 passed in 4.76 seconds.
- Regression and compilation exit codes: 0.
- Expected full regression count: 2030.
- Permanent isolation tests verified on Chromium.
- Synthetic authentication does not represent production
  authentication security testing.
- No new dependencies.
- No coding-agent invocations.
- No outstanding blocking technical defects identified.
- Full regression deferred until the lesson integration gate.

Next: Lesson 5.1.4 - Pages, Navigation and Lifecycle.

## Lesson 5.1.4 - Pages, Navigation and Lifecycle

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.1.
- Starting commit: df3bc461fa656e549b84eaec671547c13c211a94.
- Navigation milestones and application readiness explained.
- HTTP error responses distinguished from navigation exceptions.
- HTTP 200, 404 and 500 response handling verified.
- Initial synthetic redirect experiment exposed a request
  interception limitation and DNS resolution failure.
- Replaced synthetic redirect infrastructure with a real
  loopback HTTP server.
- HTTP 302 redirect chain and final HTTP 200 verified.
- Browser history, back, forward and reload behavior verified.
- Corrected navigation experiment: 8/8 scenarios passed.
- Advanced navigation experiment: 6/6 scenarios passed.
- Network failure and navigation timeout exceptions investigated.
- Observed continued backend processing after browser timeout.
- DOMContentLoaded and complete resource loading distinguished.
- Popup event handling, ownership and closure verified.
- Reused existing HTTP server lifecycle infrastructure.
- Added live_http_server fixture to tests/conftest.py.
- Added tests/test_playwright_navigation.py.
- Introduced controlled threading.Event synchronization
  instead of fixed server-side delays in permanent tests.
- Initial combined regression: 22 passed, 1 failed.
- Identified Chromium internal error-page navigation race.
- Related upstream reference: microsoft/playwright#35944.
- Corrected network failure test to verify requestfailed
  events and recover through a replacement page in the
  existing browser context.
- Immediate same-page network failure recovery is not
  guaranteed or covered by the corrected regression.
- Cross-browser network failure recovery: 3/3 passed
  in 6.35 seconds.
- Final combined Playwright regression: 23/23 passed
  in 11.92 seconds.
- Regression and compilation exit codes: 0.
- Ten new permanent regression tests.
- Expected full regression count: 2040.
- No new dependencies.
- No coding-agent invocations.
- No outstanding blocking technical defects identified.
- Full regression deferred until the lesson integration gate.

Next: Lesson 5.1.5 - Synchronous versus Asynchronous Execution.

## Lesson 5.1.5 - Synchronous versus Asynchronous Execution

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.1.
- Starting commit: c5c63a6d45879a01b27c497868a38bf4925a6c57.
- Synchronous and asynchronous Playwright APIs explained.
- Coroutines, await, event loops, concurrency and parallelism
  distinguished.
- Python execution experiment: 3/3 scenarios passed.
  - Synchronous sequential: 3.003 seconds.
  - Asynchronous sequential: 3.031 seconds.
  - Asynchronous concurrent: 1.014 seconds.
  - Observed concurrent speedup: 2.99x.
- Playwright execution experiment: 3/3 scenarios passed.
- Nine browser navigations verified.
  - Synchronous sequential: 3.246 seconds.
  - Asynchronous sequential: 3.108 seconds.
  - Asynchronous concurrent: 1.099 seconds.
  - Observed concurrent speedup: 2.83x.
- Used isolated browser contexts and a threaded loopback server.
- Experimental performance measurements are workload-specific.
- Runtime ownership experiment: 4/4 scenarios passed.
- Windows ProactorEventLoop observed.
- Synchronous initialization inside a running asyncio loop
  correctly rejected.
- Asynchronous initialization inside the loop verified.
- Synchronous API operational after event loop termination.
- Root cause of the Lesson 5.1.3 runtime defect independently
  demonstrated.
- All experiment exit codes: 0.
- Retain synchronous Playwright as the primary framework API.
- Introduce asynchronous workloads only when justified.
- Process-based parallel test execution deferred to a later module.
- No permanent tests added for exploratory execution experiments.
- Expected full regression count remains 2040.
- No production or test source changes.
- No new dependencies.
- No coding-agent invocations.
- No outstanding blocking technical defects identified.

Next: Lesson 5.1.6 - Pytest Integration and Fixture Lifecycle.

## Lesson 5.1.6 - Pytest Integration and Fixture Lifecycle

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.1.
- Starting commit: e4fd1e4664f24e621a6a474754210a0ab897dd58.
- Inspected installed pytest-playwright 0.10.0 fixture source.
- Session-scoped runtime and browser ownership confirmed.
- Function-scoped context and page lifecycle confirmed.
- Plugin-managed artifact recording lifecycle investigated.
- Fixture setup and teardown ordering observed using --setup-show.
- Fixture lifecycle experiment: 3/3 passed in 2.33 seconds.
- Browser reuse and independent context identities verified.
- Cookie isolation and automatic context cleanup verified.
- All tracked contexts closed before browser teardown.
- Confirmed duplicate-keyword limitation in new_context when
  explicit factory arguments conflict with inherited options.
- Configuration precedence experiment: 6/6 passed
  in 2.77 seconds.
- Extended plugin defaults through fixture overriding.
- Per-test marker overrides and configuration inheritance verified.
- Session defaults preserved after per-test overrides.
- Command-line launch configuration verified.
- Indirect launch parametrization verified.
- Browser recreation after session-scoped parameter changes
  observed.
- Combined temporary fixture regression: 9/9 passed.
- All experiment exit codes: 0.
- Temporary experiment source removed automatically.
- Git working tree clean after experiments.

Framework fixture conventions:

- Prefer plugin-managed page, context and new_context fixtures.
- Reuse the plugin-managed Playwright runtime.
- Explicitly own independently launched browsers and contexts.
- Preserve plugin defaults and artifact-management lifecycle.
- Extend browser_context_args for project-wide context settings.
- Use markers for per-test context overrides.
- Avoid conflicting inherited and explicit context keywords.
- Use plugin CLI options for normal browser selection.
- Reserve indirect launch parametrization for justified scenarios.
- Do not patch third-party plugin internals.
- Defer application-specific configuration integration until
  concrete application requirements are established.

- No permanent tests added for third-party fixture experiments.
- Expected full regression count remains 2040.
- No production or test source changes.
- No new dependencies.
- No coding-agent invocations.
- No outstanding blocking technical defects identified.

Next: Lesson 5.1.7 - Inspector, Code Generation and Debugging.

## Lesson 5.1.7 - Inspector, Code Generation and Debugging

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.1.
- Starting commit: 789c5e2d2627b8f1744d8e0b5f90585ba6696c03.
- Headed Chromium and Playwright Inspector launched.
- Interactive page.pause breakpoints demonstrated.
- Both breakpoints resumed successfully.
- Automated login workflow and expected status verified.
- Inspector experiment exit code: 0.
- Detailed locator picking and individual step-over operations
  not independently confirmed.
- Codegen exercised against a temporary local HTML application.
- Python Pytest interaction code generated.
- Semantic locators, redundant operations, unused imports,
  missing assertions and non-portable navigation reviewed.
- Codegen process returned exit code -1 on a subsequent run.
- Clean Codegen termination not independently verified.
- Deliberate synthetic application defect introduced.
- Expected username validation assertion passed.
- Incorrect welcome message assertion failed as intended.
- RED phase: 1 failed in 4.82 seconds, exit code 1.
- Locator resolution, retry diagnostics and ARIA snapshot reviewed.
- Failure screenshot generated: 8042 bytes.
- Trace archive generated: 24637 bytes.
- Video recording generated: 37081 bytes.
- Trace Viewer usage discussed; detailed visual inspection
  not independently verified.
- Application defect corrected without changing assertions.
- GREEN phase: 1 passed in 1.42 seconds, exit code 0.
- Failure-only diagnostic artifact retention verified.
- RED artifacts preserved separately from GREEN output.
- Experimental source and artifacts kept outside repository.
- No permanent tests added.
- Expected full regression count remains 2040.
- No new dependencies.
- No coding-agent invocations.
- No outstanding blocking framework defects identified.

Next: Lesson 5.1.8 - Integration and Regression Verification.

## Lesson 5.1.8 - Integration and Regression Verification

Date: 2026-12-14

Status: Pre-merge integration gate passed.

- Branch: feature/lesson-5.1.
- Starting commit: 6f191043d5497c1c4d553e754a886771d187d01c.
- Original main baseline: 2019 passing tests.
- Seven sublesson commits independently verified remotely.
- Pre-checkpoint branch diff: six files, 1256 insertions.
- Expected source and documentation changes confirmed.
- Git whitespace validation passed.
- Cross-browser regression: 51/51 passed in 44.04 seconds.
  - Chromium: 17/17.
  - Firefox: 17/17.
  - WebKit: 17/17.
- Cross-browser coverage includes smoke, context isolation
  and navigation tests.
- Independently launched lifecycle and configuration tests
  excluded from the browser parametrization matrix.
- Complete project regression: 2040/2040 passed
  in 82.91 seconds.
- Compilation of exercises and tests passed.
- Dependency integrity passed.
- All verification exit codes: 0.
- Working tree clean after verification.
- Twenty-one new permanent regression tests:
  - Browser lifecycle: 5.
  - Browser context isolation: 6.
  - Browser navigation: 10.
- Reusable loopback HTTP server fixture introduced.
- Synchronous Playwright retained as the primary API.
- Plugin-managed fixture ownership established.
- No new dependencies.
- No coding-agent invocations.
- No outstanding blocking framework defects identified.

Documented limitations:

- Duplicate context keywords in pytest-playwright 0.10.0.
- Immediate same-page recovery after network failure is
  not guaranteed.
- Clean Codegen termination and detailed visual Trace Viewer
  inspection not independently verified.
- Experimental performance measurements are workload-specific.

Next: Pull request, merge and post-merge verification.

## Lesson 5.1 - Final Integration Checkpoint

Date: 2026-12-14

Status: Technically completed, merged and independently verified.

- Pull request: #13.
- Final feature commit: 02dd6dbedfe3357280af9512c7963c1d6950ea46.
- Merge commit: 0a0507f8fde2b2faf2862e788377f1c8e19d3a08.
- Regular merge preserving all eight sublesson commits.
- Six changed files, 1354 insertions, zero deletions.
- Independent remote merge verification passed.
- Remote feature and merged tree hashes identical.
- Local main synchronized with remote main.
- Local feature and merged tree comparison passed.
- Pre-merge regression: 2040/2040 passed in 82.91 seconds.
- Post-merge regression: 2040/2040 passed in 80.27 seconds.
- Cross-browser regression: 51/51 passed in 44.04 seconds.
- Chromium, Firefox and WebKit: 17/17 each.
- Dependency integrity passed.
- Twenty-one permanent regression tests introduced.
- No new dependencies.
- No coding-agent invocations.
- No outstanding blocking framework defects identified.
- Formal knowledge assessment deferred under course policy.

Current baseline: 2040 passing regression tests.

Next: Lesson 5.2 - Application Under Test.

## Lesson 5.2.1 - Application Evaluation and Selection

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.2.
- Starting commit: b20d74c.
- Previous full regression baseline: 2040 passing tests.
- Evaluated GAD, Toolshop and RealWorld Conduit.
- Selected GAD as the external application under test.
- Application version: 2.9.0.
- Upstream repository:
  https://github.com/jaktestowac/gad-gui-api-demo
- Docker Engine 28.5.2 verified.
- Docker Compose 2.40.3 verified.
- Linux/amd64 image compatibility verified.
- Published image digest verified:
  sha256:99a12df54e28e8730bcc3c154e8409c7c141799e0634d85b37918ab56e2f015a
- Temporary container: qa-gad-evaluation.
- Localhost-only port binding: 127.0.0.1:3000.
- Application homepage visually verified.
- Six application modules identified.
- Initial HTTP request failed during application startup.
- Subsequent homepage request returned HTTP 200.
- Startup readiness distinguished from container running state.
- Health endpoint /api/health/dbcheck returned HTTP 200.
- Health response status OK and result.isOk true.
- Database structure and integrity checks passed.
- No missing tables, missing keys or invalid objects reported.
- Container running with zero restarts.
- No built-in Docker healthcheck or image labels provided.
- Additional WebSocket listener on port 3010 observed.
- WebSocket port not published to host.
- Existing Jenkins and Kubernetes infrastructure left unchanged.
- Application source will remain an external dependency.
- Permanent deployment will use an immutable image digest.
- Readiness polling will replace arbitrary startup delays.
- Health endpoint behavior after data mutations remains
  to be investigated.
- Existing regression suite must remain independent of GAD.
- No production or test source changes.
- No new permanent tests.
- No new dependencies.
- No coding-agent invocations.
- Expected full regression count remains 2040.
- No blocking technical defects identified.

Next: Lesson 5.2.2 - Local Deployment and Version Pinning.

## Lesson 5.2.2 - Local Deployment and Version Pinning

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.2.
- Starting commit: 60770b7.
- Created tools/gad/compose.yaml and tools/gad/README.md.
- Dedicated Compose project: agentic-qa-gad.
- Service: gad.
- GAD v2.9.0 pinned by immutable image digest.
- Linux/amd64 platform explicitly configured.
- Localhost-only port binding preserved.
- Native Docker healthcheck implemented using Node.js HTTP.
- Internal Node.js runtime: v20.20.2.
- Healthcheck interval: 5 seconds.
- Individual healthcheck timeout: 3 seconds.
- Healthcheck retries: 5.
- Initialization grace period: 60 seconds.
- Compose readiness timeout: 120 seconds.
- Automatic restart disabled.
- Static Compose configuration validation passed.
- Initial deployment failed because the evaluation
  container occupied port 3000.
- HTTP 200 from the previous container demonstrated
  misleading endpoint validation.
- Port ownership independently verified.
- Evaluation container and failed deployment removed.
- Corrected deployment succeeded without configuration changes.
- Successful fresh deployment durations: 15.12 and 14.89 seconds.
- Stop/start lifecycle verified.
- Running-container restart verified.
- Container identity preserved across stop/start and restart.
- Complete recreation verified with changed container identity.
- Immutable image reference preserved across recreation.
- Unsupported start --wait option identified and corrected.
- Docker stop returned exit code 0.
- Container shutdown returned exit code 1 with npm SIGTERM.
- No OOM termination or Docker runtime error reported.
- Subsequent startup and health recovery passed.
- Graceful shutdown and application data preservation
  not independently verified.
- No persistent storage mounts configured.
- Last verified application state: running and healthy.
- Healthcheck verifies HTTP availability, not complete
  functional or database correctness.
- No new Python dependencies or permanent regression tests.
- No coding-agent invocations.
- Expected full regression count remains 2040.
- No outstanding blocking infrastructure defects identified.

Next: Lesson 5.2.3 - Application Architecture and Functional Exploration.

## Lesson 5.2.3 - Application Architecture and Functional Exploration

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.2.
- Starting commit: 26e8a15.
- GAD v2.9.0 deployment verified healthy.
- Packaged upstream source revision:
  4de3bb9742ebe4c332d1b3f43c0e97d06e2ed08b.
- Inspected application dependencies, directory structure,
  entry point, routing and database organization.
- Identified Express, JSON Server, LowDB, JWT, WebSocket,
  feature flags and configurable defect infrastructure.
- Main and module-specific JSON databases identified.
- Seven predefined database datasets identified.
- Packaged GPL v3 license conflicts with ISC package metadata.
- Application remains a separate external dependency.
- Swagger UI availability verified.
- OpenAPI specification: 3.0.1.
- API specification version: 1.3.3.
- Documented API paths: 136.
- Read-only API exploration: 12/12 requests completed.
- Ten HTTP 200 responses, one HTTP 201 and one HTTP 401.
- Observed baseline: 59 articles, 227 comments and 77 books.
- Preliminary user, article, comment and book entity
  relationships established.
- Referential integrity enforcement remains unverified.
- Identified state-changing operations exposed through GET.
- Delegated representative functional exploration to Codex.
- Used synchronous Python Playwright and isolated
  Chromium browser contexts.
- Guest article search, reading and comment navigation verified.
- Guest Book Shop search and book details verified.
- Authentication restrictions observed for protected Book Shop
  functionality.
- Login and registration interfaces mapped.
- Five negative login scenarios explored.
- Login failures consistently returned HTTP 302 followed
  by a generic invalid-credentials message.
- Representative Practice Pages explored:
  semantic locators, dynamic elements, multi-step forms,
  alerts, iframes, uploads and drag-and-drop.
- Book Shop Business Requirements page identified.
- Documented and inferred business workflows distinguished
  from directly observed behavior.
- Potential data integrity finding: seeded comment predates
  its parent article.
- Potential usability finding: empty login lacks
  field-specific guidance.
- API semantics anomaly: restoration list returns HTTP 201.
- Initial Book Shop JavaScript error attributed to an
  experimental network restriction and excluded from findings
  after successful corrected repetitions.
- No confirmed functional defects established.
- Codex reported retaining 20 temporary screenshots.
- Screenshot contents not independently reviewed by ChatGPT.
- Temporary scripts removed and browser contexts closed.
- No business records modified, as reported.
- Successful authentication, registration submission,
  session persistence, authenticated roles and write
  authorization remain unverified.
- No permanent application or test source changes.
- No new dependencies or permanent regression tests.
- One Codex exploratory task completed.
- Expected full regression count remains 2040.
- No outstanding blocking framework defects identified.

Next: Lesson 5.2.4 - Browser DevTools.

## Lesson 5.2.4 - Browser DevTools

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.2.
- Starting commit: 4d5aa45.
- Performed interactive browser DevTools experiments.
- Inspected Articles search input and its HTML attributes.
- Identified two input elements with distinct test identifiers:
  search-input and title-input.
- Compared five CSS selectors.
- Four specific search selectors matched exactly one element.
- Generic input selector matched two elements.
- Distinguished locator uniqueness from stability.
- Verified HTML value attribute and defaultValue remained
  empty while the live DOM value contained Testing.
- Corrected experimental JavaScript ReferenceError.
- Inspected seven successful Fetch/XHR requests.
- Identified separate article and author retrieval requests.
- Observed five feature configuration requests.
- Verified server-side search and pagination request parameters.
- Page size: 6.
- Sort field: date.
- Sort direction: DESC.
- Search parameter: q=Testing.
- Verified pagination changed _page from 1 to 2 while
  preserving other query parameters.
- Inspected six returned article records.
- All six IDs unique and dates sorted descending.
- Search term present in title or body of all six records.
- Exact search field coverage and case sensitivity
  remain to be independently verified.
- Second-page response contents not independently verified.
- Guest Local Storage and Session Storage empty
  before and after reload.
- No JavaScript-readable cookies observed before reload.
- Corrected distinction between browser JavaScript
  and Python Playwright API execution contexts.
- Executed temporary automated Chromium diagnostics.
- Search test identifier matched exactly one element.
- Browser context contained zero cookies.
- Local Storage and Session Storage contained zero keys.
- Zero console messages, JavaScript exceptions,
  failed network requests and HTTP errors captured.
- Diagnostic results limited to initial navigation snapshot.
- IndexedDB and authenticated storage behavior unverified.
- Browser resources closed.
- No permanent source or test changes.
- No new dependencies or coding-agent invocations.
- Expected full regression count remains 2040.
- No outstanding blocking framework defects identified.

Next: Lesson 5.2.5 - Requirements, Risk Analysis and Test Design.

## Lesson 5.2.5 - Requirements, Risk Analysis and Test Design

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.2.
- Starting commit: f145e71.
- Extracted 20 published Book Shop requirement groups.
- Identified 10 high, 5 medium and 5 low declared priorities.
- Performed static requirements review and ambiguity analysis.
- Established provisional risk scoring using impact and likelihood.
- Applied equivalence partitioning and boundary value analysis.
- Designed customer order creation decision table.
- Retrieved order statuses, roles, authors and genres.
- All four reference-data requests returned HTTP 200.
- Identified seven order states and six configured transitions.
- Identified 43 unconfigured state pairs including seven same-state pairs.
- Delegated read-only implementation investigation to Codex.
- Role identifiers reported as ordinary IDs, not bitmask flags.
- Implementation defines active orders as new orders.
- Identified differing customer, coordinator and admin behavior.
- Reviewed payment, coupon, inventory and cost implementation.
- Identified ten additional source-supported defect hypotheses.
- Prioritized cross-account access and transactional integrity.
- Created tools/gad/TEST_DESIGN.md.
- Established initial traceability for all 20 requirement groups.
- Distinguished normative requirements from implementation-derived
  characterization scenarios.
- Defined proposed API, UI and integration testing coverage.
- No authenticated business operations exercised.
- No business-record mutations performed.
- No confirmed runtime defects established by source investigation.
- Codex source findings reviewed but not independently reproduced.
- No new dependencies or permanent regression tests.
- One Codex investigation task completed in this sublesson.
- Cumulative Lesson 5.2 Codex tasks: two.
- Expected full regression count remains 2040.
- No outstanding blocking framework defects identified.

Next: Lesson 5.2.6 - Test Data Management and Environment Isolation.

## Lesson 5.2.6 - Test Data Management and Environment Isolation

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.2.
- Starting commit: 9094fab.
- Established database fingerprints and restoration inventory.
- Identified seven supported restoration operations.
- Delegated isolated environment investigation to Codex.
- Disposable GAD instance used localhost port 3002.
- Existing development instance on port 3000 preserved.
- Verified all seven restoration operations.
- All seven settled datasets matched their seed logically.
- All datasets contained 27 collections.
- Default dataset reproduced across two settled restorations.
- Identified asynchronous restoration persistence behavior.
- Bounded fingerprint verification resolved transient mismatches.
- Main restoration replaces the entire configured main database.
- Separate module database hashes remained unchanged.
- Default selected as the standard Book Shop dataset.
- Tiny contains missing references and expected field keys.
- Empty lacks Book Shop reference data.
- Database health does not establish baseline equality.
- Synthetic user registration and bearer authentication verified.
- Book Shop account creation and default reader role verified.
- Created and independently retrieved one synthetic order.
- Default restoration removed all three synthetic records.
- Previous token and fresh login returned HTTP 401 after restore.
- Registration response included a password field requiring review.
- Development container identity and database hashes preserved.
- Disposable container removed and port released.
- Existing development instance remained healthy.
- Staff role provisioning and authenticated browser storage
  remain unverified.
- Concurrent writes and active module mutation cleanup unverified.
- Created tools/gad/TEST_DATA.md.
- Established disposable environment and fixture readiness policy.
- No permanent framework or regression test changes.
- No new dependencies.
- One Codex investigation task completed in this sublesson.
- Cumulative Lesson 5.2 Codex tasks: three.
- Expected full regression count remains 2040.
- No outstanding blocking framework defects identified.

Next: Lesson 5.2.7 - Framework Integration and Initial Smoke Tests.

## Lesson 5.2.7 - Framework Integration and Initial Smoke Tests

Date: 2026-12-14

Status: Technically completed locally. Remote verification follows push.

- Branch: feature/lesson-5.2.
- Starting commit: 5f2e6a6.
- Implemented reusable GAD integration package.
- Implemented disposable Docker environment management.
- Implemented container ownership and local daemon safeguards.
- Implemented default dataset verification and restoration.
- Implemented synthetic reader provisioning.
- Reused existing HTTP client and bearer authentication.
- Implemented isolated pytest integration fixtures.
- Preserved default regression independence from Docker.
- Implemented six initial integration smoke tests.
- Initial infrastructure verification: 17/17 passed.
- Initial Chromium smoke verification: 6/6 passed.
- Independent source review identified four findings.
- Corrected Docker daemon identity verification.
- Corrected fail-closed dataset readiness handling.
- Corrected native HTTP exception sanitization.
- Corrected browser search response synchronization.
- Independent correction review passed.
- Final infrastructure verification: 24/24 passed.
- Corrected initial Chromium smoke suite: 6/6 passed.
- Completed guided negative article search exercise.
- Verified empty API response and disappearance of stale UI results.
- Targeted negative search test: 1/1 passed in 7.72 seconds.
- No fixed browser sleeps introduced.
- Development GAD instance preserved during agent verification.
- No new dependencies.
- Staff provisioning and concurrent execution remain unverified.
- Live Unix socket execution remains unverified.
- Two Codex implementation and correction tasks completed.
- Cumulative Lesson 5.2 Codex tasks: five.
- Expected default regression count: 2064.
- Separate GAD smoke test count: seven.
- Expected combined test inventory: 2071.
- No outstanding blocking implementation findings.

Next: Lesson 5.2.8 - Integration and Regression Verification.

## Lesson 5.2.8 - Integration and Regression Verification

Date: 2026-12-14

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-5.2.
- Starting baseline: b20d74c.
- Pre-checkpoint feature commit: 863762f.
- Seven preceding sublesson commits preserved.
- Pre-checkpoint change inventory:
  13 files, 2158 insertions, zero deletions.
- Dependency integrity passed.
- Python compilation passed.
- Full regression: 2064/2064 passed in 103.59 seconds.
- Previous regression baseline: 2040.
- Added 24 Docker-independent infrastructure tests.
- Added seven separate GAD integration smoke tests.
- Chromium smoke suite: 7/7 passed in 16.58 seconds.
- Firefox and WebKit suite: 10/10 passed in 36.42 seconds.
- Four browser-independent integration tests.
- Three browser-dependent scenarios verified across all
  three browser engines.
- Nine successful browser-specific executions.
- Combined unique test inventory: 2071.
- Independent implementation and correction reviews passed.
- All four implementation review findings resolved.
- Git whitespace validation passed.
- Disposable container cleanup verified.
- Development GAD remains healthy.
- No new dependencies.
- Cumulative Lesson 5.2 Codex tasks: five.
- No outstanding blocking implementation findings.

Remaining limitations:
- Authenticated browser workflows remain unverified.
- Staff-role provisioning remains unverified at runtime.
- Concurrent GAD execution remains unsupported.
- Live Linux Unix socket execution remains unverified.
- Detailed Book Shop business-rule tests remain planned.

Next: Remote checkpoint verification, pull request,
regular merge and post-merge verification.

## Lesson 5.2 - Final Integration Checkpoint

Date: 2026-12-14

Status: Technically completed, merged and independently verified.

- Pull request: #14.
- Final feature commit: ae5a91b5066342604038009d68d25f77385b3922.
- Merge commit: 112465acb87ea5b89ecf9818fd04e66105d8bd76.
- Regular merge preserving all eight sublesson commits.
- 13 changed files, 2216 insertions, zero deletions.
- Independent remote merge verification passed.
- Remote feature and merged content identical.
- Local main synchronized with remote main.
- Local feature and merged content comparison passed.
- Pre-merge regression: 2064/2064 in 103.59 seconds.
- Post-merge regression: 2064/2064 in 90.44 seconds.
- Chromium integration suite: 7/7 passed.
- Firefox and WebKit integration suite: 10/10 passed.
- Dependency integrity passed.
- Disposable container cleanup verified.
- Development GAD remains healthy.
- Local and remote feature branches removed.
- Active branch: main.
- New dependencies: zero.
- Cumulative Lesson 5.2 Codex tasks: five.
- No outstanding blocking framework defects.

Current baseline:
- 2064 default regression tests.
- Seven separate GAD integration tests.
- 2071 unique tests in total.
- Three browser engines verified.

Next: Lesson 5.3.

## Lesson 5.3.1 - Playwright Locator Strategies

Date: 2026-12-14

Status: Implemented and verified locally. Changes are uncommitted.

- Branch `feature/lesson-5.3`, starting commit `6f99fdd`.
- Added eight offline scenarios in `tests/test_playwright_locators.py`
  using existing synchronous Playwright fixtures and deterministic HTML.
- Covered semantic, CSS and relative XPath selectors, text matching,
  chaining and filters, strictness and positional selection, DOM
  replacement, visibility, accessible names, and test-ID configuration.
- All 24 new browser-specific executions passed across Chromium,
  Firefox and WebKit. The targeted Playwright regression passed all
  78 cases across two runs. The first run passed 54 cases, and Firefox
  crashed during page creation in 24 cases. The Firefox-only rerun
  outside the sandbox passed 24/24 in 44.62 seconds.
- Python compilation, dependency integrity and Git whitespace checks
  passed. No dependencies added. No GAD or full regression run.
- Expected inventory is 2072 default tests and seven separate GAD tests.
- Accelerated Playwright work uses compact, risk-based exercises and
  targeted verification while preserving established regression gates.
  Portfolio completion and agentic QA capabilities remain the priorities.
- No outstanding code defects identified in the targeted cases.

## Lesson 5.3.2 - Practical GAD Locator Strategies

Date: 2026-12-14

Status: Implemented and verified locally. Changes are uncommitted.

- Branch `feature/lesson-5.3`, starting commit `faaf702`.
- Inspected live navigation, article cards, catalog, search and sort
  controls, and the login form using disposable GAD v2.9.0.
- Strengthened the existing article search and Orders sign-in smoke
  coverage with exact headings, record identity, and scoped actions.
- Added one catalog scenario for search, sorting, and opening the
  intended book after reordering. Reused the guest fixture and the
  filtered response matcher across browser scenarios.
- Confirmed that the clickable book title is a heading that cannot
  receive focus directly. Recorded this accessibility limitation
  separately from unverified business-rule hypotheses.
- GAD integration matrix passed 16/16 in 49.88 seconds. Four browser
  scenarios passed on Chromium, Firefox, and WebKit, and four API or
  infrastructure scenarios ran once. No framework failures observed.
- Compilation, dependency integrity, and Git whitespace checks passed.
  No new dependencies or fixture changes. Full regression deferred to 5.3.3.
- No disposable containers remained. The development container kept
  its identity, start time, and main database hash, and dbcheck was OK.
- Collection verified 2072 default tests and eight separate GAD tests,
  for 2080 unique tests.

## Lesson 5.3.3 - Integration and Regression Verification

Date: 2026-12-14

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-5.3.
- Starting baseline: 6f99fdd.
- Pre-checkpoint feature commit: 5d23f1f.
- Two implementation commits independently verified remotely.
- Four changed files, 393 insertions and 30 deletions.
- Independent source reviews passed.
- Full regression: 2072/2072 passed in 131.78 seconds.
- Previous default regression baseline: 2064.
- Eight new default regression tests.
- One additional GAD integration test.
- Eight separate GAD integration tests.
- Combined unique test inventory: 2080.
- All eight new locator scenarios passed on three browser engines.
- Targeted Playwright verification: 78/78 across two runs.
- GAD integration matrix: 16/16 passed in 49.88 seconds.
- Dependency integrity passed.
- Python compilation passed.
- Git whitespace validation passed.
- No new dependencies.
- Two Codex implementation tasks completed.
- No outstanding blocking implementation findings.

Known limitations:

- Initial Firefox sandbox page-creation crashes were resolved
  by a successful rerun without source changes.
- Exact crash root cause remains unconfirmed.
- GAD clickable book headings cannot receive focus directly.
- API-derived UI expectations do not independently verify
  backend search correctness.

Next: Remote checkpoint verification, pull request,
regular merge and post-merge verification.

## Lesson 5.3 - Final Integration Checkpoint

Date: 2026-12-14

Status: Technically completed, merged and independently verified.

- Pull request: #15.
- Final feature commit: 87e738bfc1bd2077af5c79c0cb3d60b90db68247.
- Merge commit: 362829f83473abdb6bd29bf4a2f11fdc81d49bc7.
- Regular merge preserving all three sublesson commits.
- Four changed files, 449 insertions and 30 deletions.
- Independent remote merge verification passed.
- Remote comparison confirmed zero file differences.
- Local main synchronized with remote main.
- Local feature and merged tree hashes identical.
- Tree: 77e89614fbf944bf37bd691d1030e0be9986a751.
- Pre-merge regression: 2072/2072 in 131.78 seconds.
- Post-merge regression: 2072/2072 in 128.38 seconds.
- Dependency integrity passed.
- Eight new default regression tests.
- One additional GAD integration test.
- Eight separate GAD integration tests.
- GAD cross-browser matrix: 16/16 passed.
- No new dependencies.
- Two Codex implementation tasks completed.
- No outstanding blocking implementation findings.
- Formal knowledge assessment deferred.

Current baseline:
- 2072 default regression tests.
- Eight separate GAD integration tests.
- 2080 unique tests in total.

Next: Lesson 5.4 - Actions, Assertions and Synchronization.

## Lesson 5.4.1 - Playwright Actions, Assertions and Automatic Waiting

Date: 2026-12-14

Status: Implemented and verified locally. Changes are uncommitted.

- Branch `feature/lesson-5.4`, starting commit `517d969`.
- Added seven offline scenarios in `tests/test_playwright_actions.py`
  using deterministic HTML and the existing synchronous page fixture.
- Covered keyboard, pointer and selection actions, actionability,
  trial and forced clicks, web-first assertions, explicit wait states,
  and bounded failures with unchanged business state.
- Verified that a completed action can lead to a business rejection.
  Verified that forcing a click can deliver it to the overlay.
- Targeted action and locator matrix passed 45/45 in 41.33 seconds.
  All seven new scenarios and eight existing locator scenarios passed
  in Chromium, Firefox, and WebKit.
- Compilation, dependency integrity, and Git whitespace checks passed.
  No dependency or fixture changes. No GAD execution or full regression.
- Collection verified 2079 default tests and eight separate GAD tests,
  for 2087 unique cases. Full regression remains deferred to 5.4.3.
- No outstanding defects in the targeted cases. Advanced interactions
  remain deferred to Lesson 5.5.

## Lesson 5.4.2 - Practical GAD Interactions and Synchronization

Date: 2026-12-14

Status: Implemented and verified locally. Changes are uncommitted.

- Branch `feature/lesson-5.4`, starting commit `872d6f6`.
- Inspected the live registration form and article pager in disposable
  GAD v2.9.0. Added synthetic registration and article pagination
  scenarios using the existing fixtures.
- Registration waits for avatar selection, correlates the submitted
  form with its POST, and verifies HTTP 201 and the success UI. A
  duplicate returns HTTP 409. The user ID and database hash remained
  unchanged after rejection. The fixture dataset was restored on exit.
- Pagination checks the request parameters, distinct adjacent page IDs,
  and the rendered titles on both Next and Previous. The existing
  article search now waits for initial results before submitting.
- Confirmed application defect. Successful registration echoes the
  submitted password. The probe logged only the boolean comparison.
- Initial matrix recorded 18 passing cases and four test failures.
  Three were caused by a pre-registration lookup expecting HTTP 200
  when GAD returns 404 for a missing user. One WebKit article-search
  response wait timed out. The exact cause remains unconfirmed.
- Final matrix passed 22/22 in 83.44 seconds. Six browser scenarios
  passed on Chromium, Firefox, and WebKit, and four other cases ran once.
- Compilation, dependency integrity, and Git whitespace passed. No
  infrastructure changes or new dependencies. No full regression run.
- Development GAD retained its identity, start time, and database hash.
  Its dbcheck returned HTTP 200 OK. No disposable containers remained.
- Collection verified 2079 default tests and ten separate GAD tests,
  for 2089 unique cases. Full regression remains deferred to 5.4.3.

## Lesson 5.4.3 - Integration and Regression Verification

Date: 2026-12-14

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-5.4.
- Starting baseline: 517d969.
- Pre-checkpoint feature commit: 1b8b710.
- Two implementation commits independently verified remotely.
- Five changed files, 517 insertions and one deletion.
- Independent source reviews passed.
- Full regression: 2079/2079 passed in 107.77 seconds.
- Previous default regression baseline: 2072.
- Seven new default regression tests.
- Two additional GAD integration tests.
- Ten separate GAD integration tests.
- Combined unique test inventory: 2089.
- Targeted action and locator matrix: 45/45 in 41.33 seconds.
- Final GAD integration matrix: 22/22 in 83.44 seconds.
- Chromium, Firefox and WebKit verification passed.
- Dependency integrity passed.
- Python compilation passed.
- Git whitespace validation passed.
- Disposable environment cleanup verified.
- Development GAD environment preserved.
- No new dependencies.
- Two Codex implementation tasks completed.
- No outstanding blocking framework findings.

Known limitations and findings:

- Confirmed GAD registration password exposure defect.
- Initial missing-user lookup assumption corrected.
- Initial WebKit search timeout root cause remains unconfirmed.
- Pagination verifies API-to-UI consistency, not independent
  backend ordering correctness.
- Database fingerprints establish observed persisted state,
  not the absence of transient writes.
- Future diagnostic infrastructure must protect credentials
  potentially captured in browser artifacts.

Next: Remote checkpoint verification, pull request,
regular merge and post-merge verification.

## Navigation Timeout Recovery - Corrective Checkpoint

Date: 2026-12-14

Status: Correction implemented and verified locally.

- Branch: fix/navigation-timeout-recovery.
- Starting merge commit: 6c5e3d6.
- Lesson 5.4 post-merge regression initially recorded
  2078 passes and one Chromium navigation failure.
- Local and remote merge integrity checks passed.
- Existing Lesson 5.1 timeout recovery test exposed
  competing navigation operations after timeout.
- Corrected recovery to use a replacement page within
  the original browser context.
- Preserved timeout validation and server synchronization.
- Explicitly verified browser connectivity, HTTP 200,
  destination URL, page title and replacement page cleanup.
- Repeated recovery verification: 9/9 across three runs
  covering Chromium, Firefox and WebKit.
- Complete navigation matrix: 30/30 in 58.75 seconds.
- Full regression: 2079/2079 in 127.78 seconds.
- Compilation, dependency integrity and whitespace passed.
- Independent source review passed.
- No new dependencies, fixed sleeps or automatic retries.
- Test inventory unchanged: 2089 unique tests.
- Correction implemented manually without Codex.
- Immediate same-page recovery remains unverified.

Next: Commit, remote verification, corrective PR,
merge and final Lesson 5.4 closure.

## Lesson 5.4 - Final Integration Checkpoint

Date: 2026-12-14

Status: Completed, merged, corrected and verified.

- Lesson pull request: #16.
- Original merge commit: 6c5e3d6.
- Corrective pull request: #17.
- Correction commit: 49e8029.
- Final merge commit: 26c6c15.
- Independent remote verification passed.
- Local and remote main synchronized.
- Identical correction and merged tree hashes.
- Final tree: cf81522af9f7015d7f57a73136949b9ebe5ede61.
- Initial post-merge navigation failure investigated
  and corrected without Codex.
- Final post-merge regression: 2079/2079 in 102.14 seconds.
- Dependency integrity passed.
- GAD integration inventory: ten separate tests.
- Combined inventory: 2089 unique tests.
- No outstanding blocking framework findings.
- Known application defects and limitations retained.
- Active branch: main.

Next: Lesson 5.5 - Advanced UI Interactions.

## Lesson 5.5.1 - Dialogs and Iframes

Date: 2026-12-14

Status: Implemented and verified locally.

- Branch: feature/lesson-5.5.
- Starting baseline: 4b077ba.
- Added tests/test_playwright_advanced_interactions.py.
- Three deterministic offline browser scenarios.
- Confirmation acceptance and rejection verify business state.
- Alert and prompt handling verify dialog metadata and outcomes.
- Iframe actions verify isolation between parent and child documents.
- Existing popup lifecycle coverage retained without duplication.
- Cross-browser verification: 9/9 in 10.14 seconds.
- Compilation, dependency integrity and source review passed.
- No new dependencies, fixed sleeps or automatic retries.
- Implemented manually without Codex.
- Expected default inventory: 2082 tests.
- Expected combined inventory: 2092 unique tests.
- Full regression deferred to Lesson 5.5.4.

Next: Lesson 5.5.2 - Uploads, Downloads and Drag-and-Drop.

## Lesson 5.5.2 - Uploads, Downloads and Drag-and-Drop

Date: 2026-12-14

Status: Implemented and verified locally.

- Branch: feature/lesson-5.5.
- Starting commit: 91ddb61.
- Added tests/test_playwright_file_interactions.py.
- Four deterministic offline browser scenarios.
- File selection verifies filename, size and exact content.
- Clearing the input verifies removal of application state.
- Dynamic file chooser uses a synthetic in-memory payload.
- Download verifies suggested filename, successful completion
  and exact downloaded bytes.
- Drag-and-drop verifies task movement without duplication.
- Cross-browser verification: 12/12 in 12.12 seconds.
- Compilation, dependency integrity and source review passed.
- No new dependencies, fixed sleeps or automatic retries.
- Implemented manually without Codex.
- Expected default inventory: 2086 tests.
- Expected combined inventory: 2096 unique tests.
- Server-side file validation remains outside current scope.
- Full regression deferred to Lesson 5.5.4.

Next: Lesson 5.5.3 - Practical GAD Advanced Interactions.

## Lesson 5.5.3 - Practical GAD Advanced Interactions

Date: 2026-12-14

Status: Implemented and verified locally on `feature/lesson-5.5`.
Starting commit `fc08ae3`. Changes are uncommitted.

- Added three GAD v2.9.0 scenarios for profile self-deletion,
  article import and JSON export, and the local Swagger popup and iframe.
- Dismissal and rejected file selection preserved the database
  fingerprint. Independent API reads verified deletion, publication,
  and export content.
- The Files module remains disabled by default. WebKit's local HTTP
  limitations and the existing registration password exposure are
  recorded in `COURSE_NOTES.md`.
- Chromium, Firefox and WebKit matrix passed 31/31 in 95.90 seconds.
  Compilation, dependency integrity, and Git whitespace passed.
- No disposable containers remained. The healthy development container
  retained its identity, start time and seven database fingerprints.
- Inventory is 2086 default tests and 13 GAD tests, or 2099 unique tests.
  Full default regression remains deferred to Lesson 5.5.4.

## Lesson 5.5.4 - Integration and Regression Verification

Date: 2026-12-14

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-5.5.
- Starting baseline: 4b077ba.
- Pre-checkpoint feature commit: bb26e0d.
- Three implementation commits independently verified remotely.
- Seven changed files, 777 insertions and 37 deletions.
- Independent source reviews passed.
- Full regression: 2086/2086 in 142.19 seconds.
- Previous default regression baseline: 2079.
- Seven new default tests and three new GAD tests.
- Combined inventory: 2099 unique tests.
- Dialog and iframe matrix: 9/9 in 10.14 seconds.
- File interaction matrix: 12/12 in 12.12 seconds.
- Final GAD matrix: 31/31 in 95.90 seconds.
- Chromium, Firefox and WebKit verification passed.
- Compilation, dependency integrity and whitespace passed.
- Disposable environment cleanup verified.
- Development environment preserved.
- No new dependencies.
- Two manual implementation sublessons.
- One Codex implementation task.
- No outstanding blocking framework findings.

Known limitations:

- GAD registration password exposure remains.
- Complete credential redaction remains unverified.
- WebKit login UI limitation remains unresolved.
- API-assisted authentication does not validate the login UI.
- Nested and cross-origin frames were not exercised.
- Separate GAD Files module remains disabled by default.

Next: Remote verification, pull request, regular merge
and post-merge verification.

## Lesson 5.5 - Final Integration Checkpoint

Date: 2026-12-14

Status: Completed, merged and verified.

- Pull request: #18.
- Final feature commit: 3cd123e.
- Merge commit: 25a14f0.
- Regular merge preserving all four sublesson commits.
- Seven changed files, 835 insertions and 37 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree: ddee5ab618f65b6a1a5284a431d6cd4e8b9f7ad1.
- Pre-merge regression: 2086/2086 in 142.19 seconds.
- Post-merge regression: 2086/2086 in 137.49 seconds.
- GAD cross-browser matrix: 31/31.
- Separate GAD inventory: 13 tests.
- Combined inventory: 2099 unique tests.
- Dependency integrity passed.
- Two manual implementation sublessons.
- One Codex implementation task.
- No outstanding blocking framework findings.
- Known security and compatibility limitations retained.
- Active branch: main.

Next: Lesson 5.6 - Page Object Model and Test Architecture.

## Lesson 5.6.1 - Page Object Model Foundations

Date: 2026-12-14

Status: Implemented and verified locally on `feature/lesson-5.6`.
Starting commit `340e386`. Changes are uncommitted.

- Added a fixture-independent `ArticlesPage` that wraps an existing
  Playwright `Page` and handles article list navigation, search response
  synchronization, and card and link selectors.
- Extracted the GET response matcher unchanged. Migrated the two article
  search scenarios while retaining their test IDs, initial-results
  checks, and explicit business assertions.
- Both scenarios passed on Chromium, Firefox, and WebKit (6/6 in
  35.35 seconds). Compilation, dependency integrity, and whitespace passed.
- Disposable cleanup verified. The healthy development container kept
  its identity, start time, and seven database hashes.
- Inventory remains 2086 default tests and 13 GAD tests (2099 unique).
  Full regression remains deferred to Lesson 5.6.4.

## Lesson 5.6.2 - Reusable Components and Workflows

Date: 2026-12-14

Status: Implemented and verified locally on `feature/lesson-5.6`.
Starting commit `cb71382`. Changes are uncommitted.

- `ArticlesPage` and the new `BooksPage` compose shared GAD search
  controls. Catalog sorting and details stay in `BooksPage`. Pagination
  stays in `ArticlesPage` as its sole consumer.
- Refactored catalog sorting and article pagination with the original
  assertions and request correlation. Existing search scenarios use
  the same `ArticlesPage` public methods.
- Four scenarios passed on Chromium, Firefox, and WebKit (12/12 in
  59.83 seconds). Compilation, dependency integrity, and whitespace passed.
- Disposable cleanup verified. The healthy development instance retained
  its container identity, start time, and seven database hashes.
- Inventory remains 2086 default tests and 13 GAD tests (2099 unique).
  Full regression remains deferred to Lesson 5.6.4.

## Lesson 5.6.3 - Practical Workflow Refactoring

Date: 2026-12-14

Status: Implemented and verified locally on `feature/lesson-5.6`.
Starting commit `a72258e`. Changes are uncommitted.

- `RegistrationPage` handles the registration form and exact response
  correlation through the existing `register_user` callable.
- `ArticleImportPage` handles file interaction. `ArticleDetailPage`
  supplies shared detail locators and JSON download synchronization.
  Tests retain business checks, independent API reads, and test data.
- Account deletion and Swagger stay inline. Fixture lifecycles and the
  WebKit login workaround remain in place. Complete credential redaction
  remains unverified.
- The full Chromium, Firefox, and WebKit GAD matrix passed 31/31 in
  105.01 seconds. Compilation, dependency integrity, and whitespace passed.
- Disposable cleanup verified. The healthy development GAD retained its
  container identity, start time, and seven database hashes.
- Inventory remains 2086 default tests and 13 GAD tests (2099 unique).
  Full default regression remains deferred to Lesson 5.6.4.

## Lesson 5.6.4 - Architecture Verification and Integration

Date: 2026-12-14

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-5.6.
- Starting baseline: 340e386.
- Pre-checkpoint feature commit: 7f80e58.
- Three implementation commits independently verified.
- Thirteen changed files, 430 insertions and 149 deletions.
- Five concrete page objects and one reusable search component.
- Shared GET response matcher extracted without semantic changes.
- Composition preferred over inheritance.
- Browser and environment lifecycle ownership preserved.
- Business assertions and independent verification preserved.
- Initial missing-import regression corrected.
- Sublesson 5.6.1 matrix: 6/6 in 35.35 seconds.
- Sublesson 5.6.2 matrix: 12/12 in 59.83 seconds.
- Final GAD matrix: 31/31 in 105.01 seconds.
- Full default regression: 2086/2086 in 105.66 seconds.
- Combined inventory unchanged: 2099 unique tests.
- Compilation, dependency integrity and whitespace passed.
- Disposable cleanup and development isolation verified.
- No new dependencies.
- No outstanding blocking framework findings.

Known limitations:

- GAD registration password exposure remains.
- Complete credential redaction remains unverified.
- WebKit login workaround remains unchanged.
- GET response matcher requires HTTP 200.
- Article pagination assumes default date-descending order.
- Account deletion and Swagger interactions remain inline.

Next: Remote verification, pull request, regular merge
and post-merge verification.

## Lesson 5.6 - Final Integration Checkpoint

Date: 2026-12-14

Status: Completed, merged and verified.

- Pull request: #19.
- Final feature commit: bc150ff.
- Merge commit: c8274d3.
- Regular merge preserving all four sublesson commits.
- Thirteen changed files, 508 insertions and 149 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree: b471f9affb692b65bffe21cd4531160a305f7729.
- Pre-merge regression: 2086/2086 in 105.66 seconds.
- Post-merge regression: 2086/2086 in 115.32 seconds.
- Final GAD cross-browser matrix: 31/31.
- Five concrete page objects and one reusable component.
- Existing business assertions and fixture ownership preserved.
- Combined inventory unchanged: 2099 unique tests.
- Dependency integrity passed.
- No new dependencies.
- No outstanding blocking framework findings.
- Known security and compatibility limitations retained.
- Active branch: main.

Next: Lesson 5.7 - Authentication and Browser State Management.

## Lesson 5.7.1 - Server-Side Sessions and Cookie Behavior

Date: 2026-12-14

Status: Implemented and verified locally.

- Branch: feature/lesson-5.7.
- Starting baseline: bb03632.
- Reused existing loopback HTTP server infrastructure.
- Added tests/test_playwright_server_sessions.py.
- Two permanent synthetic authentication scenarios.
- Verified server-issued cookie attributes, HttpOnly
  behavior, path enforcement and authenticated requests.
- Verified logout removes the browser cookie and
  invalidates the server-side session.
- Previously copied session cookies were rejected after
  server-side invalidation.
- Initial matrix: 5/6 in 15.56 seconds.
- WebKit reported SameSite=None instead of Lax.
- Second matrix: 5/6 in 17.89 seconds.
- WebKit response inspection did not expose Set-Cookie.
- Introduced independent server-generated header verification.
- Retained strict behavioral assertions across all engines.
- Final matrix: 6/6 in 18.03 seconds, two warnings.
- Chromium, Firefox and WebKit: 2/2 each.
- WebKit returned zero Set-Cookie headers through response
  inspection and reported SameSite=None.
- Root causes and actual cross-site SameSite enforcement
  remain unverified.
- Diagnostic warnings contain no session identifiers.
- Complete diagnostic credential redaction remains unverified.
- HTTPS Secure cookie behavior and session expiration
  were not exercised.
- Compilation, dependency integrity and whitespace passed.
- No new dependencies or coding-agent invocations.
- Expected inventory: 2088 default and 13 GAD tests,
  totaling 2101 unique tests.
- Full regression deferred to Lesson 5.7.4.

Next: Lesson 5.7.2 - Storage State and Authenticated Fixtures.

## Lesson 5.7.2 - Storage State and Authenticated Fixtures

Date: 2026-12-14

Status: Implemented and verified locally.

- Branch: feature/lesson-5.7.
- Starting commit: 578bbfe.
- Extended tests/test_playwright_server_sessions.py.
- Reused existing synthetic authentication server.
- Introduced function-scoped authenticated_state fixture.
- Authentication snapshots retained in memory only.
- Original authenticated context explicitly closed.
- Verified authenticated context restoration.
- Verified local storage restoration and session
  storage exclusion.
- Independent anonymous context remained unauthorized.
- Server-side logout invalidated the restored session.
- Previously captured authentication state was rejected
  after server-side invalidation.
- Restored preferences were not treated as authentication.
- One new permanent regression test.
- Combined cross-browser regression: 9/9 in 29.83 seconds.
- Chromium, Firefox and WebKit: 3/3 each.
- Two existing WebKit diagnostic warnings reproduced.
- Complete credential redaction remains unverified.
- IndexedDB, session expiration and cross-browser
  snapshot transfer were not exercised.
- Compilation, dependency integrity and whitespace passed.
- No new dependencies or coding-agent invocations.
- Expected inventory: 2089 default and 13 GAD tests,
  totaling 2102 unique tests.
- Full regression deferred to Lesson 5.7.4.

Next: Lesson 5.7.3 - Practical GAD Authentication.

## Lesson 5.7.3 - Practical GAD Authentication

Date: 2026-12-14

Status: Implemented and verified locally on `feature/lesson-5.7`.
Starting commit `b9a2aa4`. Changes are uncommitted for review.

- GAD's login CSP contains `upgrade-insecure-requests`. Chromium sent
  the HTTP form POST and reached `/welcome`. WebKit upgraded the POST
  and scripts to HTTPS, which the local HTTP guard blocked. API-assisted
  login remains explicit and uses GAD's real login handler.
- The function-scoped authenticated fixture owns the synthetic browser
  account and closes its guarded context before restoring the seed.
  Registration, account deletion, article, and independent API assertions
  remain in place.
- One new scenario verifies in-memory state restoration, anonymous
  isolation, and logout. Logout cleared the seven auth cookies, while the
  pre-logout bearer still received HTTP 200 and its snapshot still restored
  access. The password echo and logout revocation gap remain in pinned GAD.
- Full GAD matrix passed 34/34 in 125.86 seconds (30 browser executions
  and four browser-independent executions). After tightening the login
  diagnostics, all nine executions using the authenticated fixture passed
  in 52.49 seconds. Compilation, `pip check`, and Git whitespace passed.
- No disposable containers remained. The healthy development container
  retained its identity, start time, and seven database hashes.
- Collected 2089 default and 14 GAD tests (2103 unique). Full default
  regression remains deferred to Lesson 5.7.4. Complete redaction and
  session expiration remain unverified.

## Lesson 5.7.4 - Integration and Regression

Date: 2026-12-14

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-5.7.
- Starting baseline: bb03632.
- Pre-checkpoint feature commit: 5df6fbe.
- Three implementation commits independently verified.
- Six changed files, 758 insertions and 64 deletions.
- Three new synthetic authentication regression tests.
- One new GAD authentication characterization test.
- Reusable guarded browser and authenticated fixtures.
- Function-scoped authentication and dataset ownership.
- In-memory storage state restoration verified.
- Synthetic server-side session invalidation verified.
- GAD logout revocation gap characterized.
- WebKit login CSP incompatibility investigated.
- API-assisted GAD authentication retained.
- Final synthetic cross-browser matrix: 9/9 in 29.83 seconds.
- Full GAD matrix: 34/34 in 125.86 seconds.
- Subsequent authenticated fixture regression: 9/9
  in 52.49 seconds.
- Full default regression: 2089/2089 in 122.85 seconds.
- Combined inventory: 2103 unique tests.
- Compilation, dependency integrity and whitespace passed.
- Independent source reviews passed.
- Disposable cleanup and development isolation verified.
- No new dependencies.
- One Codex-assisted sublesson.
- No outstanding blocking framework findings.

Known limitations:

- GAD registration password exposure remains.
- GAD logout does not immediately revoke tested credentials.
- Native WebKit login remains incompatible with the HTTP guard.
- WebKit Set-Cookie inspection and SameSite metadata
  discrepancies remain unresolved.
- Complete diagnostic credential redaction remains unverified.
- Token expiration, HTTPS Secure cookie behavior and actual
  cross-site SameSite enforcement remain unverified.

Next: Remote verification, pull request, regular merge
and post-merge verification.

## Lesson 5.7 - Final Integration Checkpoint

Date: 2026-12-14

Status: Completed, merged and verified.

- Pull request: #20.
- Final feature commit: 32f58f5.
- Merge commit: 694ba22.
- Regular merge preserving all four sublesson commits.
- Six changed files, 852 insertions and 64 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree: 2569d7d2089183a883de2f06ea1958527a3eed4a.
- Pre-merge regression: 2089/2089 in 122.85 seconds.
- Post-merge regression: 2089/2089 in 145.28 seconds.
- Synthetic cross-browser matrix: 9/9.
- Full GAD matrix: 34/34.
- Subsequent authenticated fixture regression: 9/9.
- Combined inventory: 2103 unique tests.
- Four new permanent authentication tests.
- Reusable guarded browser and authenticated fixtures.
- GAD logout revocation gap characterized.
- WebKit login CSP incompatibility investigated.
- Known security and browser inspection limitations retained.
- Dependency integrity passed.
- No new dependencies.
- No outstanding blocking framework findings.
- Active branch: main.

End-of-day checkpoint:
- Chapter 5 technical completion: 7/10 lessons.
- Portfolio implementation estimated at 55-60 percent.
- Formal knowledge assessments remain deferred.
- Next session starts with Lesson 5.8.
- Preserve the accelerated portfolio-first workflow.

Next: Lesson 5.8 - Network Testing and Debugging.

## Lesson 5.8.1 - Network Observation and Request Interception

Date: 2026-12-14

Status: Implemented and verified locally.

- Branch: feature/lesson-5.8.
- Starting baseline: c5f06ce.
- Added tests/test_playwright_network.py.
- Reused existing loopback HTTP server infrastructure.
- Two permanent synthetic browser network scenarios.
- Verified request method, JSON payload, response status,
  response body and request lifecycle event ordering.
- Independently verified actual server-received payloads.
- Verified outgoing header modification through interception.
- Verified normal network behavior after interception removal.
- Cross-browser verification: 6/6 in 18.08 seconds.
- Chromium, Firefox and WebKit: 2/2 each.
- Compilation and dependency integrity passed.
- No new dependencies, fixed sleeps or automatic retries.
- Implemented manually without Codex.
- Expected inventory: 2091 default and 14 GAD tests,
  totaling 2105 unique tests.
- Full regression deferred to Lesson 5.8.4.

Next: Lesson 5.8.2 - API Mocking and Network Failure Simulation.

## Lesson 5.8.2 - API Mocking and Network Failure Simulation

Date: 2026-12-14

Status: Implemented and verified locally.

- Branch: feature/lesson-5.8.
- Starting commit: 6d49536.
- Extended tests/test_playwright_network.py.
- Added three permanent regression cases.
- Implemented explicit HTTP and network error handling
  in the synthetic application.
- Verified mocked HTTP 201 and HTTP 503 responses.
- Distinguished HTTP errors from transport failures.
- Verified requestfinished and requestfailed behavior.
- Independently verified backend isolation during mocking.
- Verified same-page recovery after interception removal.
- Combined cross-browser verification: 15/15 in 30.66 seconds.
- Chromium, Firefox and WebKit: 5/5 each.
- Compilation, dependency integrity and whitespace passed.
- No new dependencies, fixed sleeps or automatic retries.
- Implemented manually without Codex.
- Malformed response bodies and partial response failures
  remain outside the current coverage.
- Expected inventory: 2094 default and 14 GAD tests,
  totaling 2108 unique tests.
- Full regression deferred to Lesson 5.8.4.

Next: Lesson 5.8.3 - Practical GAD Network Testing and Debugging.

## Lesson 5.8.3 - Practical GAD Network Testing and Debugging

Date: 2026-12-14

Status: Implemented and verified locally on `feature/lesson-5.8`.
Starting commit `c144c29`. Changes are uncommitted.

- Added three disposable GAD article search scenarios. The mock verifies
  the exact request and rendered record, then restores genuine results.
  An independent API read and database fingerprint check confirm that
  the synthetic record was not persisted.
- HTTP 503 completes with an HTTP response. A transport abort emits
  `requestfailed` without a response. Both characterize the pinned
  application defect of stale results and no error feedback. The same
  explicit search action recovers on the original page after unroute.
- Initial targeted matrix passed 7/9 in 87.00 seconds. WebKit reports
  generic Playwright page errors. The final tests observe browser
  `unhandledrejection` to verify the underlying error consistently.
- The complete Chromium, Firefox, and WebKit matrix passed 43/43 in
  117.82 seconds. Compilation, `pip check`, and Git whitespace passed.
- No disposable containers remained. Development container identity,
  start time, health, and seven database hashes matched the baseline.
- Collected 2094 default and 17 GAD tests (2111 unique). Full default
  regression remains deferred to Lesson 5.8.4.

## Lesson 5.8.4 - Integration and Regression Verification

Date: 2026-12-14

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-5.8.
- Starting baseline: c5f06ce.
- Pre-checkpoint feature commit: f3b627a.
- Three implementation commits independently verified.
- Four changed files, 698 insertions and zero deletions.
- Independent source reviews passed.
- Five new default network regression tests.
- Three new GAD network integration tests.
- Previous default regression baseline: 2089.
- Full default regression: 2094/2094 in 162.74 seconds.
- Separate GAD inventory: 17 tests.
- Combined inventory: 2111 unique tests.
- Synthetic cross-browser matrix: 15/15 in 30.66 seconds.
- Full GAD matrix: 43/43 in 117.82 seconds.
- Chromium, Firefox and WebKit verification passed.
- Request lifecycle and header interception verified.
- Mocked responses and backend isolation verified.
- HTTP and transport failure distinction verified.
- Same-page recovery verified.
- Exact interception scope and network guard preserved.
- Compilation, dependency integrity and whitespace passed.
- Disposable cleanup and development isolation verified.
- Two manual implementation sublessons.
- One Codex implementation task.
- No new dependencies.
- No outstanding blocking framework findings.

Known limitations:

- GAD search failures leave stale results without feedback.
- GAD registration password exposure remains.
- GAD logout credential revocation gap remains.
- WebKit pageerror reporting differs from other engines.
- Unhandled rejection observation does not independently
  correlate errors with individual network requests.
- Malformed and partial response failures remain untested.
- Complete diagnostic credential redaction remains unverified.

Next: Remote verification, pull request, regular merge
and post-merge verification.

## Lesson 5.8 - Final Integration Checkpoint

Date: 2026-12-14

Status: Completed, merged and verified.

- Pull request: #21.
- Final feature commit: ea6327a.
- Merge commit: 243827d.
- Regular merge preserving all four sublesson commits.
- Four changed files, 745 insertions and zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree: c86e66f35de3b957e4a235c34e9512843b09f14c.
- Pre-merge regression: 2094/2094 in 162.74 seconds.
- Post-merge regression: 2094/2094 in 136.27 seconds.
- Synthetic cross-browser matrix: 15/15.
- Full GAD cross-browser matrix: 43/43.
- Separate GAD inventory: 17 tests.
- Combined inventory: 2111 unique tests.
- Eight new permanent network testing cases.
- Network observation, interception and mocking verified.
- HTTP and transport failure recovery verified.
- GAD stale search results and missing error feedback documented.
- Exact interception scope and network guard preserved.
- Dependency integrity passed.
- Two manual implementation sublessons.
- One Codex implementation task.
- No new dependencies.
- No outstanding blocking framework findings.
- Known application defects and diagnostic limitations retained.
- Active branch: main.

Next: Lesson 5.9.

## Lesson 5.9.1 - Parallel Execution and Worker Isolation

Date: 2026-12-14

Status: Implemented and verified locally.

- Branch: feature/lesson-5.9.
- Starting baseline: c4d2779.
- Added pinned pytest-xdist 3.9.0 and execnet 2.1.2.
- Both dependencies are MIT licensed.
- Host resources: eight logical CPUs and 7.7 GB RAM.
- Sequential browser matrix: 24/24 in 38.90 seconds.
- Two-worker browser matrix: 24/24 in 44.94 seconds.
- Browser matrix execution time increased by 15.5 percent.
- Two known WebKit diagnostic warnings reproduced.
- Full two-worker regression: 2094/2094 in 78.46 seconds.
- Previous sequential baseline: 136.27 seconds.
- Preliminary full regression speedup: 1.74x.
- Preliminary execution time reduction: 42.4 percent.
- Sequential comparison predates xdist installation.
- Exact resource contention and startup costs unmeasured.
- GAD parallel execution guard rejected distributed
  execution as expected.
- Sequential execution remains the default.
- Two-worker execution supported for default regression.
- GAD execution remains strictly sequential.
- Four-worker execution deferred due to available RAM.
- Dependency integrity and whitespace validation passed.
- No new permanent tests.
- No Codex usage.
- Inventory unchanged: 2094 default and 17 GAD tests,
  totaling 2111 unique tests.

Next: Lesson 5.9.2 - Parameterized and Data-Driven UI Testing.

## Lesson 5.9.2 - Parameterized and Data-Driven UI Testing

Date: 2026-12-14

Status: Implemented and verified locally.

- Branch: feature/lesson-5.9.
- Starting commit: 9d12106.
- Added tests/data/ui_quantity_cases.yaml.
- Added tests/test_playwright_data_driven.py.
- Reused existing strict YAML parser.
- Nine permanent parameterized UI regression cases.
- Covered equivalence partitions and quantity boundaries.
- Verified validation messages and resulting UI state.
- Rejected submissions created no inventory entries.
- Verified unique case IDs and deterministic collection.
- Default collection: 9/9 in 0.06 seconds.
- Two-worker cross-browser matrix: 27/27 in 20.42 seconds.
- Chromium, Firefox and WebKit: 9/9 each.
- Separate sequential browser matrix not executed.
- Compilation and dependency integrity passed.
- No new dependencies, fixed sleeps or automatic retries.
- Implemented manually without Codex.
- Dataset loader remains local to the test module.
- Server-side validation remains outside this exercise.
- Expected inventory: 2103 default and 17 GAD tests,
  totaling 2120 unique tests.
- Full regression deferred to Lesson 5.9.4.

Next: Lesson 5.9.3 - Flaky-Test Prevention and Execution Optimization.

## Lesson 5.9.3 - Flaky-Test Prevention and Execution Optimization

Date: 2026-12-14

Status: Stability verification completed.

- Branch: feature/lesson-5.9.
- Starting commit: 2e98714.
- Selected four timing-sensitive browser scenarios.
- Exercised navigation failure recovery, navigation timeout
  recovery, delayed resource loading and retrying assertions.
- Three repeated two-worker cross-browser matrices.
- Run 1: 12/12 in 19.50 seconds.
- Run 2: 12/12 in 21.76 seconds.
- Run 3: 12/12 in 16.74 seconds.
- Combined stability verification: 36/36 in 58.00 seconds.
- No observed intermittent failures.
- Firefox setup and navigation durations varied.
- Exact causes of execution-time variation remain unmeasured.
- Synchronization audit found no wait_for_timeout,
  time.sleep or networkidle matches in the inspected paths.
- One intentional forced-click demonstration retained.
- No automatic retries introduced.
- No implementation corrections required.
- No new dependencies or permanent tests.
- No Codex usage.
- Repeated successful execution does not prove absence
  of flakiness.
- Expected inventory unchanged: 2103 default and
  17 GAD tests, totaling 2120 unique tests.

Next: Lesson 5.9.4 - Integration and Regression Verification.

## Lesson 5.9.4 - Integration and Regression Verification

Date: 2026-12-14

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-5.9.
- Starting baseline: c4d2779.
- Pre-checkpoint feature commit: 3abbdaa.
- Three sublesson commits independently verified.
- Five changed files, 305 insertions and zero deletions.
- Added pytest-xdist 3.9.0 and execnet 2.1.2.
- Added nine permanent data-driven UI regression cases.
- Sequential regression: 2103/2103 in 113.67 seconds.
- Parallel regression: 2103/2103 in 74.39 seconds.
- Two-worker execution saved 39.28 seconds.
- Measured time reduction: 34.6 percent.
- Measured speedup: 1.53x.
- Sequential GAD regression: 17/17 in 49.89 seconds.
- Combined inventory: 2120 unique tests.
- Data-driven cross-browser matrix: 27/27.
- Repeated stability verification: 36/36.
- GAD distributed execution guard verified.
- Synchronization and execution-duration audits completed.
- Sequential execution remains the default.
- Two-worker execution recommended for large regressions.
- GAD execution remains strictly sequential.
- Compilation, dependency integrity and whitespace passed.
- Independent source and remote comparison reviews passed.
- No automatic retries introduced.
- No Codex usage throughout Lesson 5.9.
- No outstanding blocking framework findings.

Known limitations:

- Performance measurements are single-run comparisons.
- Four-worker execution remains untested.
- Repeated execution cannot prove absence of flakiness.
- Data-driven UI validation uses a synthetic frontend.
- Expected-state assertions depend on the expected message.
- Existing GAD defects and WebKit limitations remain unchanged.
- Full GAD cross-browser matrix not repeated in this lesson.

Next: Remote verification, pull request, regular merge
and post-merge verification.

## Lesson 5.9 - Final Integration Checkpoint

Date: 2026-12-14

Status: Completed, merged and verified.

- Pull request: #22.
- Final feature commit: aeaf3f2.
- Merge commit: ace8f33.
- Regular merge preserving all four sublesson commits.
- Five changed files, 351 insertions and zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree: d44e35869a4c0712ca48b63bdb20aeca95bcb1bd.
- Pre-merge sequential regression: 2103/2103 in 113.67 seconds.
- Pre-merge parallel regression: 2103/2103 in 74.39 seconds.
- Post-merge parallel regression: 2103/2103 in 84.91 seconds.
- Sequential GAD regression: 17/17.
- Combined inventory: 2120 unique tests.
- Nine new permanent data-driven UI tests.
- Data-driven cross-browser matrix: 27/27.
- Repeated stability verification: 36/36.
- Added pytest-xdist 3.9.0 and execnet 2.1.2.
- Sequential execution remains the default.
- Two-worker execution verified and recommended for
  large local regressions.
- GAD execution remains strictly sequential.
- Dependency integrity passed.
- No automatic retries introduced.
- No Codex usage throughout Lesson 5.9.
- Known limitations retained.
- No outstanding blocking framework findings.
- Active branch: main.

Next: Lesson 5.10 - End-to-End Business Workflows.

## Lesson 5.10.1 - API-Driven Preparation and UI Verification

Date: 2026-12-14

Status: Implemented and verified locally.

- Branch: feature/lesson-5.10.
- Starting baseline: d8037ac.
- Added integration_tests/gad/test_business_workflows.py.
- Reused existing synthetic account, browser context,
  HTTP client, page objects and dataset restoration.
- Authenticated API article creation and modification verified.
- Anonymous UI search and article rendering verified.
- Independent API reads verified content and ownership.
- Record identity, owner and creation date preserved.
- Database fingerprint changes verified.
- UI reload and search consistency after modification verified.
- Chromium: 1/1 in 15.58 seconds.
- Firefox and WebKit: 2/2 in 26.05 seconds.
- Combined cross-browser verification: 3/3.
- Compilation and dependency integrity passed.
- No new dependencies or Codex usage.
- Direct database field inspection remains outside this test.
- Expected inventory: 2103 default and 18 GAD tests,
  totaling 2121 unique tests.

Next: Lesson 5.10.2 - Complete Article Lifecycle.

## Lesson 5.10.2 - Complete Article Lifecycle

Date: 2026-12-14

Status: Implemented and verified locally.

- Branch: feature/lesson-5.10.
- Starting commit: 345568a.
- Extended ArticlesPage and ArticleDetailPage.
- Added one complete article lifecycle regression.
- Three implementation files changed.
- 135 insertions and five deletions before checkpoint.
- UI-driven creation, modification and deletion verified.
- Exact POST 201, PUT 200 and DELETE 200 responses verified.
- Independent API reads confirmed content, identity and owner.
- Deletion dismissal preserved UI, API record and fingerprint.
- Confirmed deletion removed public API and search visibility.
- Public article retrieval returned HTTP 404.
- Cross-browser matrix: 3/3 in 45.97 seconds.
- Chromium, Firefox and WebKit passed.
- Dataset restoration and disposable cleanup succeeded.
- Development container identity, start time, health
  and seven database hashes remained unchanged.
- Independent source review passed.
- Compilation, dependency integrity and whitespace passed.
- Existing 5.10.1 scenario preserved.
- No new dependencies or application defects observed.
- One Codex implementation task.
- Physical deletion and related records remain unverified.
- Absence of a DELETE request on dismissal not explicitly tested.
- Expected inventory: 2103 default and 19 GAD tests,
  totaling 2122 unique tests.

Next: Lesson 5.10.3 - Multi-User Business Workflows.

## Lesson 5.10.3 - Multi-User Business Workflows

Date: 2026-12-14

Status: Implemented and verified locally.

- Branch: feature/lesson-5.10.
- Starting commit: afab337.
- Three implementation files changed.
- 175 insertions and 37 deletions before checkpoint.
- Introduced shared test-scoped account ownership.
- ExitStack manages independent browser and API sessions.
- Resources close before one final dataset restoration.
- Existing authenticated_gad interface preserved.
- Independent authenticated browser identities verified.
- Non-owner edit, title-edit and delete controls hidden.
- Unauthorized PUT and DELETE returned HTTP 401.
- Complete API record and database fingerprint unchanged.
- Authorized UI modification returned HTTP 200.
- Article identity and ownership preserved.
- Cross-user state consistency verified after reload.
- Cross-browser matrix: 3/3 in 33.20 seconds.
- Existing affected Chromium scenarios: 6/6 across runs.
- Corrected browser response-body race after publication.
- Creation status retained; article ID retrieved independently.
- Dataset restoration and disposable cleanup succeeded.
- Development container identity, start time, health
  and seven database hashes remained unchanged.
- Independent source review passed.
- Compilation, dependency integrity and whitespace passed.
- No new dependencies or authorization defects observed.
- One Codex implementation task.
- Partial provisioning failure cleanup reviewed structurally.
- Explicit failure injection remains untested.
- Expected inventory: 2103 default and 20 GAD tests,
  totaling 2123 unique tests.

Next: Lesson 5.10.4 - Final Integration and Regression.

## Lesson 5.10.4 - Final Integration and Regression

Date: 2026-12-14

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-5.10.
- Starting baseline: d8037ac.
- Pre-checkpoint feature commit: fa715fd.
- Three implementation commits independently verified.
- Six changed files before final documentation.
- 548 insertions and 41 deletions before final documentation.
- Added three permanent GAD business workflow scenarios.
- API-driven preparation and UI verification completed.
- Complete UI-driven article lifecycle verified.
- Multi-user authorization and state consistency verified.
- Shared account mutation ownership implemented.
- ExitStack-based resource management implemented.
- Publication response-body race corrected.
- Full default regression: 2103/2103 in 68.79 seconds.
- Full GAD cross-browser matrix: 52/52 in 208.18 seconds.
- Combined inventory: 2123 unique tests.
- Chromium, Firefox and WebKit verified.
- Compilation and dependency integrity passed.
- Independent source and remote comparison reviews passed.
- Git whitespace validation passed.
- Portfolio README updated with Chapter 5 coverage.
- No new dependencies.
- Two Codex implementation tasks throughout Lesson 5.10.
- No outstanding blocking framework findings.

Known limitations:

- Article deletion coverage establishes public invisibility,
  not physical removal.
- Multi-user authorization coverage is limited to the
  tested article ownership operations.
- Partial provisioning failure cleanup was reviewed
  structurally but not explicitly fault-injected.
- Existing GAD defects and WebKit limitations remain.
- Complete diagnostic credential redaction remains unverified.

Next: Remote verification, pull request, regular merge,
post-merge verification and formal Chapter 5 completion.

## Lesson 5.10 - Final Integration Checkpoint

Date: 2026-12-14

Status: Completed, merged and verified.

- Pull request: #23.
- Final feature commit: 30d82aa.
- Merge commit: 32221c1.
- Regular merge preserving all four sublesson commits.
- Seven changed files, 662 insertions and 41 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree: 7987333dda0b61794915075b98ef6c1929ae6a60.
- Pre-merge default regression: 2103/2103 in 68.79 seconds.
- Post-merge default regression: 2103/2103 in 70.17 seconds.
- Sequential GAD regression: 20/20 in 47.85 seconds.
- Full GAD cross-browser matrix: 52/52 in 208.18 seconds.
- Combined inventory: 2123 unique tests.
- Three new permanent business workflow scenarios.
- Multi-user authentication and authorization verified.
- Shared dataset mutation ownership implemented.
- ExitStack resource management implemented.
- Publication synchronization race corrected.
- Portfolio README updated.
- Compilation and dependency integrity passed.
- No new dependencies.
- Two Codex implementation tasks throughout Lesson 5.10.
- Known limitations retained.
- No outstanding blocking framework findings.
- Active branch: main.

## Chapter 5 - Playwright Automation Completion

Date: 2026-12-14

Status: All ten lessons completed, merged and verified.

- Browser lifecycle and isolation.
- Locators and synchronization.
- Advanced browser interactions.
- Page Object Model architecture.
- Authentication and storage state.
- Network interception and failure simulation.
- Data-driven UI automation.
- Parallel execution and stability verification.
- Cross-browser integration testing.
- End-to-end business workflows.
- Independent API and backend verification.
- Multi-user authorization and state consistency.
- Disposable GAD environment and dataset restoration.
- Final verified inventory: 2123 unique tests.
- All mandatory integration gates passed.
- Known application defects and limitations documented.
- Comprehensive diagnostic credential redaction remains
  outside the completed chapter.

Next: Chapter 6.

## Lesson 6.1.1 - Architecture Inventory

Date: 2026-12-15

Status: Documentation completed and reviewed.

- Starting QA commit: a386bb4.
- Active branch: feature/lesson-6.1.
- DevOps reference commit: 3df260a.
- DevOps reference repository preserved unchanged.
- Local DevOps push URL disabled.
- Permanent cross-repository reuse policy added to AGENTS.md.
- Architecture inventory: docs/architecture-inventory.md.
- All 99 referenced source paths validated by Codex.
- Existing configuration, fixtures, dependencies and execution
  boundaries documented.
- DevOps reuse candidates and limitations classified.
- No executable source changes or new dependencies.
- Historical default regression baseline: 2103/2103.
- Regression not repeated for documentation-only changes.
- One Codex assessment task.

Next: Lesson 6.1.2 - Architectural Gaps and Technical Debt.

## Lesson 6.1.2 - Architectural Gaps and Technical Debt

Date: 2026-12-15

Status: Documentation completed and reviewed.

- Starting commit: b18f068.
- Active branch: feature/lesson-6.1.
- DevOps reference commit: 3df260a.
- Architecture gap analysis: docs/architecture-gap-analysis.md.
- Eight technical debt findings: ARCH-001 through ARCH-008.
- Critical: 0; high: 2; medium: 4; low: 1; deferred: 1.
- 43 source paths and 52 Python symbol references validated.
- No module-level import cycles detected across 197 modules.
- Credential protection and diagnostic consistency prioritized.
- Existing GAD sequential execution constraint preserved.
- Existing framework and DevOps reuse candidates identified.
- DevOps reference repository unchanged.
- No executable changes or new dependencies.
- Historical default regression baseline: 2103/2103.
- Regression not repeated for documentation-only changes.
- One Codex assessment task.

Next: Lesson 6.1.3 - Target Architecture and Dependency Boundaries.

## Lesson 6.1.3 - Target Architecture and Dependency Boundaries

Date: 2026-12-15

Status: Documentation completed and reviewed.

- Starting commit: 1cf67c0.
- Active branch: feature/lesson-6.1.
- DevOps reference commit: 3df260a.
- Target architecture: docs/target-architecture.md.
- All eight architectural findings mapped to acceptance criteria.
- 45 referenced paths and 30 Python symbol references validated.
- Logical responsibility and dependency boundaries established.
- Existing configuration precedence preserved.
- Deterministic fixture behavior and safety controls preserved.
- Default opt-in parallelism and sequential GAD execution retained.
- Windows verified baseline; Linux proposed validation target.
- Resource ownership and failure cleanup contract defined.
- Phase-aware diagnostic and artifact ownership contract defined.
- Credential-bearing captures restricted by default.
- Proposed diagnostic retention: seven days normal, 24 hours
  private opt-in local captures.
- Future CI/CD and agentic execution contracts established.
- DevOps adaptation decisions documented.
- DevOps reference repository unchanged.
- No executable changes or new dependencies.
- Historical default regression baseline: 2103/2103.
- Regression not repeated for documentation-only changes.
- One Codex architecture task.

Next: Lesson 6.1.4 - Incremental Migration Strategy.

## Lesson 6.1.4 - Incremental Migration Strategy

Date: 2026-12-15

Status: Documentation completed and reviewed.

- Starting commit: 1804724.
- Active branch: feature/lesson-6.1.
- DevOps reference commit: 3df260a.
- Migration plan: docs/architecture-migration-plan.md.
- All eight architectural findings assigned primary owners.
- All nine remaining Chapter 6 lessons mapped.
- 54 referenced source paths validated.
- Implementation dependencies and acceptance criteria defined.
- Mandatory security gate between Lessons 6.7 and 6.8.
- Compatibility and rollback strategies established.
- Risk-based targeted verification and full integration
  regression gates preserved.
- Specific DevOps reference paths identified for future reuse.
- Linux support remains subject to execution evidence.
- Interrupted-run recovery remains separately scoped.
- GAD sequential execution preserved.
- DevOps reference repository unchanged.
- No executable changes or new dependencies.
- Historical default regression: 2103/2103.
- Historical sequential GAD regression: 20/20.
- Historical GAD browser matrix: 52/52 executions.
- Regression not repeated for documentation-only changes.
- One Codex architecture task.

Next: Lesson 6.1.5 - Final Integration and Verification.

## Lesson 6.1.5 - Architecture Integration Checkpoint

Date: 2026-12-15

Status: Pre-merge technical acceptance completed.

- Active branch: feature/lesson-6.1.
- Starting lesson commit: a386bb4.
- Last architecture implementation commit: 3e15c45.
- Four preceding sublesson commits preserved.
- Six changed documentation files.
- 557 insertions, zero deletions before this checkpoint.
- Architecture inventory reviewed.
- Eight architectural findings documented.
- Target architecture accepted.
- Incremental migration plan accepted.
- All nine remaining Chapter 6 lessons mapped.
- Cross-repository reuse policy established.
- Mandatory credential protection gate established.
- Pre-merge default regression: 2103/2103 in 147.51 seconds.
- Dependency integrity passed.
- Python compilation passed.
- Git whitespace validation passed.
- No executable changes or new dependencies.
- Historical sequential GAD regression: 20/20.
- Historical GAD browser matrix: 52/52 executions.
- GAD regression not repeated for documentation-only changes.
- DevOps reference remains unchanged at 3df260a.
- DevOps working tree clean and push URL disabled.
- Four Codex assessment and architecture tasks in Lesson 6.1.
- Final integration verification performed without Codex.
- Proposed architecture capabilities remain subject to
  implementation and runtime acceptance.

Next: Lesson 6.1 pull request and merge verification.

## Lesson 6.1 - Final Integration Checkpoint

Date: 2026-12-15

Status: Completed, merged and verified.

- Pull request: #24.
- Final feature commit: f6a853e.
- Merge commit: 44a75a3.
- Regular merge preserving all five sublesson commits.
- Six changed files, 593 insertions, zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree: cabf5a7127d0d98f8f708e8faaf5f676c6a71870.
- Pre-merge default regression: 2103/2103 in 147.51 seconds.
- Post-merge default regression: 2103/2103 in 125.87 seconds.
- Historical sequential GAD regression: 20/20.
- Historical GAD browser matrix: 52/52 executions.
- Compilation and dependency integrity passed.
- Architecture inventory, gap analysis, target architecture
  and migration plan completed.
- Eight architectural findings assigned implementation owners.
- Permanent cross-repository reuse policy established.
- DevOps reference remains unchanged at 3df260a.
- Four Codex tasks used throughout Lesson 6.1.
- No executable changes or new dependencies.
- Proposed capabilities remain subject to implementation
  and runtime verification.
- Active branch: main.

Next: Lesson 6.2 - Centralized Configuration Management.

## Lesson 6.2.1 - Execution Settings Contract and Typed Model

Date: 2026-12-15

Status: Implemented, targeted tests passed and source reviewed.

- Starting commit: d2bb85b.
- Active branch: feature/lesson-6.2.
- DevOps reference commit: 3df260a.
- Added execution_settings.py.
- Added test_execution_settings.py.
- Introduced frozen, slotted settings models:
  BrowserSettings, ProfileExecutionSettings and
  DefaultSuiteExecution.
- Existing unified configuration loader preserved.
- Shared supported browser and environment choices centralized.
- Existing validation mechanisms reused.
- Browser timeout milliseconds preserved without double conversion.
- Invalid Boolean values rejected for integer fields.
- Requested profile parallelism separated from explicit
  worker selection.
- Immutable configuration snapshots established.
- Credential-bearing and unrelated configuration excluded.
- Existing pytest, GAD, HTTP, database and CSV behavior retained.
- DevOps environment separation patterns reviewed.
- No Helm configuration copied.
- Eight changed files before checkpoint documentation.
- Seven changed Python files compiled.
- Targeted regression: 250/250 in 7.67 seconds.
- Source review and whitespace validation passed.
- No new dependencies.
- DevOps reference repository unchanged.
- Full regression deferred to lesson integration gate.
- One Codex implementation task.

Next: Lesson 6.2.2 - Configuration Precedence and CLI Integration.

## Lesson 6.2.2 - Configuration Precedence and CLI Integration

Date: 2026-12-15

Status: Implemented, targeted tests passed and source reviewed.

- Starting commit: edf8bec.
- Active branch: feature/lesson-6.2.
- DevOps reference commit: 3df260a.
- Added shared root conftest.py.
- Added pytest_configuration.py.
- Added test_pytest_configuration.py.
- Introduced explicit --qa-profile and --qa-env-file options.
- Existing five-layer configuration loader reused.
- Typed immutable profile settings exposed through pytest stash.
- Profile resolution performed before collection.
- Help and collection-only behavior verified.
- No-profile invocations preserve existing execution behavior.
- Explicit runtime override adapter established.
- Existing timeout units and validation preserved.
- Configuration errors handled without raw input disclosure.
- Legacy and explicit xdist smoke checks passed.
- Profile parallelism does not activate workers.
- Controller and workers currently resolve settings independently.
- Cross-process consistency requires further verification
  before effective browser integration in Lesson 6.2.3.
- Browser and GAD resource behavior unchanged.
- CSV CLI compatibility preserved.
- README.md and COURSE_NOTES.md updated.
- Targeted regression: 183/183 in 17.68 seconds.
- Default collection: 2157 tests.
- GAD collection: 20 tests without Docker startup.
- Compilation, source review and whitespace checks passed.
- No new dependencies.
- DevOps reference repository unchanged.
- Full regression deferred to lesson integration gate.
- One Codex implementation task.

Next: Lesson 6.2.3 - Browser Configuration Integration.

## Lesson 6.2.3 - Browser Configuration Integration

Date: 2026-12-15

Status: Implemented, source reviewed and locally verified.

- Starting commit: 011c5cf.
- Active branch: feature/lesson-6.2.
- DevOps reference commit: 3df260a.
- Profile-driven Playwright browser selection implemented.
- Effective immutable browser settings exposed through
  get_effective_browser_settings().
- Explicit browser options override profile selection.
- Ordered browser matrices and duplicate selections preserved.
- Standard pytest argument sources supported.
- Profile headless preference and explicit headed override
  integrated with plugin-managed browser launches.
- Page-level operation and navigation timeouts implemented.
- API request and context-wide timeout budgets preserved.
- Explicit per-operation timeout precedence verified.
- Controller-resolved settings transported to xdist workers.
- Worker-side snapshot validation implemented.
- Conflicting worker configuration inputs tested.
- No credential values transported.
- Profile parallelism does not activate workers.
- GAD context timeout integration implemented.
- GAD routing, service worker, WebSocket and storage-state
  restrictions preserved.
- Independent educational browser exercises unchanged.
- Targeted regression: 132/132 in 40.55 seconds.
- Chromium and WebKit xdist smoke checks passed in 5.66 seconds.
- Local Firefox smoke: 1/1 in 7.35 seconds.
- Local Docker accessibility verified: version 28.5.2.
- Live sequential GAD with staging profile and Chromium:
  20/20 in 69.57 seconds.
- Earlier Codex Firefox and Docker failures did not reproduce
  in the normal local environment.
- Six changed files before checkpoint documentation.
- Compilation, source review and whitespace checks passed.
- No new dependencies.
- DevOps reference repository unchanged.
- Full regression and GAD browser matrix deferred to
  lesson integration gate.
- Live headed launch remains independently unverified.
- One Codex implementation task.

Next: Lesson 6.2.4 - Fixture Safety and Configuration Isolation.

## Lesson 6.2.4 - Fixture Safety and Configuration Isolation

Date: 2026-12-15

Status: Implemented, targeted tests passed and source reviewed.

- Starting commit: a715544.
- Active branch: feature/lesson-6.2.
- DevOps reference commit: 3df260a.
- DefaultSuiteExecution integrated with pytest execution.
- get_default_suite_execution() exposes established mode
  and initial resolved worker pool size.
- Native xdist worker-selection semantics preserved.
- Auto, logical, worker caps and explicit --tx verified.
- Profile parallelism cannot activate workers.
- Controller rejects distributed GAD after collection
  and before scheduling selected tests.
- Existing GAD fixture-level guard retained.
- Directory, individual-item and mixed-suite selection tested.
- Deselected GAD items do not block valid distribution.
- Sequential GAD browser matrices preserved.
- Collection-only behavior preserved.
- Actual local HTTP fixture isolation verified.
- Actual private SQLite fixture isolation verified.
- Conflicting profile, dotenv, proxy and synthetic
  credential inputs tested.
- Unrelated HTTP client behavior preserved.
- Compose-pinned GAD image and platform verified.
- Controller-authoritative browser snapshot preserved.
- Existing resource ownership controls retained.
- Targeted regression: 181/181 in 56.52 seconds.
- Additional fixture checks: 2/2 in 2.68 seconds.
- Sequential and explicit xdist smoke checks passed.
- Six changed files before checkpoint documentation.
- Compilation, source review and whitespace checks passed.
- No new dependencies.
- DevOps reference repository unchanged.
- No new diagnostic capture.
- Live GAD verification deferred to integration gate.
- Full regression and complete GAD browser matrix deferred.
- Partial cleanup and diagnostic risks remain assigned
  to their existing curriculum lessons.
- One Codex implementation task.

Next: Lesson 6.2.5 - Safe Effective Settings Projection.

## Lesson 6.2.5 - Safe Effective Settings Projection

Date: 2026-12-15

Status: Implemented, targeted tests passed and source reviewed.

- Starting commit: aa3590d.
- Active branch: feature/lesson-6.2.
- DevOps reference commit: 3df260a.
- Added typed SafeEffectiveSettings, SafeBrowserDefaults
  and SafeExecutionMode projection schemas.
- Added project_safe_effective_settings().
- Added get_safe_effective_settings() pytest interface.
- Explicit allowlisted field construction implemented.
- Existing immutable execution settings reused.
- Fresh JSON-compatible nested output returned.
- Ordered browser selections and duplicates preserved.
- Page timeout explicitly represented in milliseconds.
- Requested and effective settings remain distinct.
- Unavailable profile-aware settings represented by None.
- Execution remains unavailable until established.
- Initial worker pool size distinguished from concurrency.
- Exact output schema and JSON serialization verified.
- Projection mutation cannot modify internal settings.
- Invalid input errors do not echo supplied values.
- Synthetic credential, URL and filesystem sentinels excluded.
- Controller and worker projection consistency verified.
- Conflicting worker-local configuration tested.
- Sequential, distributed and collection-only behavior tested.
- No automatic logging, reporting or artifact creation.
- README.md and COURSE_NOTES.md updated.
- Targeted regression: 154/154 in 65.35 seconds.
- Six changed files before checkpoint documentation.
- Compilation, source review and whitespace checks passed.
- No new dependencies.
- DevOps reference repository unchanged.
- Framework-wide diagnostic security remains assigned
  to Lessons 6.7 and 6.8.
- Full regression and live GAD matrix deferred to
  the final integration gate.
- One Codex implementation task.

Next: Lesson 6.2.6 - Final Integration and Regression.

## Lesson 6.2.6 - Final Integration and Regression

Date: 2026-12-15

Status: Pre-merge integration gate passed.

- Active branch: feature/lesson-6.2.
- Starting main commit: d2bb85b.
- Verified implementation commit:
  c2d83c91be991468587e17f537460394ca73411c.
- Verified implementation tree:
  ce5d4a667cdec5ae9acf50de8a7e4ec74db72858.
- Five substantive sublesson commits completed.
- Fifteen changed files before final checkpoint.
- Cumulative changes: 1941 insertions, 14 deletions.
- Independent remote commit and tree verification passed.
- Dependency integrity and compilation passed.
- Full default regression: 2191/2191 in 156.38 seconds.
- Full staging-profile xdist regression with two workers:
  2191/2191 in 179.04 seconds.
- Live sequential GAD browser matrix with staging profile:
  52/52 in 219.32 seconds.
- Chromium, Firefox and WebKit verified.
- GAD diagnostic capture explicitly disabled.
- Live headed Chromium smoke: 1/1 in 6.83 seconds.
- Outstanding headed-browser verification closed.
- Docker version: 28.5.2.
- Total integration gate executions: 4435 passed.
- Default test inventory increased from 2103 to 2191.
- Added 88 default-suite test cases.
- GAD inventory remains 20 cases, with 52 matrix executions.
- Profile-aware parallel regression completed successfully
  but was slower than the default sequential invocation.
- No isolated performance comparison performed.
- Configuration precedence and execution contract accepted.
- Safe settings projection accepted.
- Fixture-owned safety constraints preserved.
- Existing default and legacy execution behavior retained.
- No new dependencies.
- No new diagnostic capture.
- QA and DevOps working trees clean.
- DevOps reference unchanged at:
  3df260acbe84bc0861f15ddace997cd3002974b5.
- No additional Codex task required for this checkpoint.
- ARCH-004 configuration implementation accepted.
- Resource lifecycle risks remain assigned to Lesson 6.3.
- Credential-bearing diagnostic risks remain assigned
  to Lessons 6.7 and 6.8.

Next: Pull request, regular merge, post-merge regression
and final Lesson 6.2 checkpoint.

## Lesson 6.2 - Final Integration Checkpoint

Date: 2026-12-15

Status: Completed, merged and verified.

- Pull request: #25.
- Final feature commit:
  a460191823e874f31d6807a1e785165c34fe2a51.
- Merge commit:
  e15f4f0e0ec24be4787e40e27b2d445b07d862c3.
- Regular merge preserving all six sublesson commits.
- Fifteen changed files, 1993 insertions, 14 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  3d56194cbe6261b58dc6c0a3a612e3ddba62cdeb.
- Pre-merge default regression:
  2191/2191 in 156.38 seconds.
- Profile-aware xdist regression:
  2191/2191 in 179.04 seconds.
- Live GAD cross-browser matrix:
  52/52 in 219.32 seconds.
- Live headed Chromium:
  1/1 in 6.83 seconds.
- Post-merge default regression:
  2191/2191 in 158.29 seconds.
- Total integration and post-merge executions:
  6626 passed, zero failures.
- Default inventory increased by 88 test cases.
- Current inventory: 2191 default and 20 GAD cases.
- Complete GAD matrix: 52 executions.
- Dependency integrity and compilation passed.
- Whitespace validation passed.
- No new dependencies.
- Five Codex implementation tasks.
- Typed immutable execution settings completed.
- Configuration precedence and CLI integration completed.
- Profile-aware Playwright execution completed.
- Controller-authoritative worker settings completed.
- Fixture safety and configuration isolation completed.
- Safe effective settings projection completed.
- ARCH-004 configuration contract accepted.
- ARCH-003 and ARCH-005 remain assigned to Lesson 6.3.
- ARCH-001 and ARCH-002 retain their diagnostic
  and reporting lesson ownership.
- DevOps reference unchanged at:
  3df260acbe84bc0861f15ddace997cd3002974b5.
- QA and DevOps working trees clean.

Next: Lesson 6.3 - Environment and Resource Management.

Stopping point: Lesson 6.2 completed.
Lesson 6.3 not started.

## Lesson 6.3.1 - Resource Lifecycle and Ownership

Date: 2026-12-15

Status: Design and practical experimentation completed.

- Starting commit: 460018d.
- Active branch: feature/lesson-6.3.
- DevOps reference commit: 3df260a.
- Starting regression baseline: 2191 default tests.
- Python 3.12.1 and Docker 28.5.2 verified.
- Dependency integrity passed.
- Existing environment, dataset and account lifecycle reviewed.
- Partial provisioning failure reproduced experimentally.
- Reverse-order resource cleanup confirmed.
- Restoration failure masking reproduced.
- Pytest setup, call and teardown semantics verified.
- Intentional pytest result: one failure and one error.
- Resource lifecycle contract established in
  docs/gad-resource-lifecycle.md.
- No production implementation changes.
- No new permanent tests or dependencies.
- No coding-agent invocations.
- DevOps reference repository unchanged.

Next: Lesson 6.3.2 - Partial Provisioning Failures.

## Lesson 6.3.2 - Partial Provisioning Failures

Date: 2026-12-15

Status: Implemented, source reviewed and locally verified.

- Starting commit: 1162f47.
- Active branch: feature/lesson-6.3.
- DevOps reference commit: 3df260a.
- Separate ExitStack ownership per provisioning attempt.
- Successful resource ownership transferred using pop_all().
- Failed provisioning resources close immediately.
- Previously completed accounts remain owned by the test.
- Further provisioning through the same callable is rejected
  after a failed attempt.
- Reverse-order resource cleanup verified.
- Single dataset restoration and readiness verified.
- Original provisioning exception identity preserved when
  cleanup and restoration succeed.
- RED: 4 passed, 1 intentional failure in 0.23 seconds.
- GREEN: 44/44 passed in 14.01 seconds.
- Five new permanent regression cases.
- Four affected GAD tests collected.
- Live multi-account Chromium integration: 1/1 in 15.05 seconds.
- Diagnostic capture disabled during live verification.
- Dependency integrity and compilation passed.
- Independent source review passed.
- Whitespace validation passed.
- No new dependencies.
- DevOps reference repository unchanged.
- Full regression deferred to the lesson integration gate.
- Combined cleanup and restoration failures remain assigned
  to Lesson 6.3.3.
- One Codex implementation task.

Next: Lesson 6.3.3 - Cleanup and Restoration Failures.

## Lesson 6.3.3 - Cleanup and Restoration Failures

Date: 2026-12-15

Status: Implemented, source reviewed and locally verified.

- Starting commit: a04031d.
- Active branch: feature/lesson-6.3.
- DevOps reference commit: 3df260a.
- Shared operation and cleanup lifecycle implemented.
- Original exception identity preserved for single failures.
- Combined failures preserved through BaseExceptionGroup.
- Primary failure retained as the first group member.
- Reverse-order resource cleanup preserved.
- Remaining cleanup attempts continue after closure failures.
- Shared dataset mutation and resource ownership implemented.
- Restoration permission consumed before ownership verification.
- At most one restoration attempt per mutation.
- Failed closure or restoration quarantines the dataset.
- Successful restoration cannot clear existing quarantine.
- Subsequent verification cannot clear quarantine.
- API and browser account lifecycle behavior aligned.
- Registration resources close before dataset restoration.
- Combined container operation and removal failures preserved.
- Interruption exception objects preserved.
- Native pytest call and teardown reporting verified.
- RED: 1 passed, 9 failed and 1 teardown error in 2.90 seconds.
- GREEN: 54/54 passed in 11.12 seconds.
- Ten new permanent regression cases.
- Default inventory: 2206 tests.
- GAD inventory: 20 tests.
- Live Chromium GAD regression: 3/3 in 17.58 seconds.
- Diagnostic capture disabled during live verification.
- All eight changed files independently source reviewed.
- Dependency integrity and compilation passed.
- Whitespace validation passed.
- No new dependencies.
- DevOps reference repository unchanged.
- Full regression and browser matrix deferred.
- Comprehensive diagnostic sanitization remains assigned
  to Lessons 6.7 and 6.8.
- Abrupt process termination recovery remains assigned
  to Lesson 6.3.4.
- One Codex implementation task.

Next: Lesson 6.3.4 - Interrupted Execution and Recovery.

## Lesson 6.3.4 - Interrupted Execution and Recovery

Date: 2026-12-15

Status: Implemented, source reviewed and locally verified.

- Starting commit: 76311dd.
- Active branch: feature/lesson-6.3.
- DevOps reference commit: 3df260a.
- Atomic recovery record established before container creation.
- Full container ID recorded before startup.
- Recovery metadata excluded from Git.
- Docker endpoint and daemon identity recorded.
- Read-only recovery inspection implemented.
- Explicit termination confirmation required for removal.
- Fresh ownership and isolation verification required.
- Removal restricted to the verified full container ID.
- Creation and removal interruption windows covered.
- Failed or uncertain removal retains recovery evidence.
- Repeated recovery of absent containers performs no removal.
- No automatic orphan detection or bulk deletion.
- Targeted regression: 73/73 in 13.38 seconds.
- Nineteen new permanent regression cases.
- Default inventory: 2225 tests.
- GAD inventory: 20 tests.
- Live Windows abrupt-termination experiment passed.
- Dedicated Python owner and launcher termination verified.
- Same disposable container verified before and after termination.
- Explicit recovery removal succeeded.
- Final inspection confirmed container absence.
- Development container identity, start time and running
  state preserved.
- Docker version: 28.5.2.
- Dependency integrity and compilation passed.
- Independent source review passed.
- No new dependencies.
- DevOps reference repository unchanged.
- Host-loss durability is not guaranteed.
- Linux portability remains unverified.
- Full regression deferred to the lesson integration gate.
- One Codex implementation task.

Next: Lesson 6.3.5 - Environment Provisioning and Portability.

## Lesson 6.3.5 - Environment Provisioning and Portability

Date: 2026-12-15

Status: Implemented, source reviewed and runtime verified.

- Starting commit: a7f64ef.
- Active branch: feature/lesson-6.3.
- DevOps reference commit: 3df260a.
- Fresh Windows checkout and virtual environment verified.
- All 46 pinned dependencies installed.
- Ubuntu 24.04.5 LTS installed under WSL2.
- Independent native Linux filesystem checkout established.
- Linux browser binaries and system libraries provisioned.
- Docker Desktop WSL integration verified without sudo.
- Windows Python: 3.12.1.
- Linux Python: 3.12.3.
- Windows SQLite: 3.43.1.
- Linux SQLite: 3.45.1.
- Docker Engine: 28.5.2.
- Docker Compose: 2.40.3-desktop.1.
- Playwright Python package and CLI: 1.65.3.
- Linux bundled Playwright driver: 1.65.2.
- Browser revision compatibility verified.
- Initial Linux regression: 2224 passed, 1 failed in 133.02 seconds.
- Interpreter-dependent malformed IPv6 URL assertion corrected.
- HTTP session creation remains prohibited for malformed input.
- No production code changes.
- Windows authentication regression: 57/57 in 0.55 seconds.
- Linux authentication regression: 57/57 in 0.47 seconds.
- Windows default regression: 2225/2225 in 166.54 seconds.
- Linux default regression: 2225/2225 in 132.20 seconds.
- Windows Chromium GAD regression: 20/20 in 73.51 seconds.
- Linux GAD browser matrix: 52/52 in 161.95 seconds.
- Live interrupted-process recovery verified on both platforms.
- Successful final cross-platform regression executions: 4522.
- Default inventory unchanged at 2225 tests.
- Environment provisioning guide created and linked.
- Public repository disclosure boundaries preserved.
- No new dependencies or paid infrastructure.
- Windows verification reused existing OS, browser cache and Docker.
- Native Linux, ARM, containerized runners and hosted CI remain unverified.
- Host-loss recovery durability remains unverified.
- Two Codex tasks: portability correction and documentation.
- Five cumulative coding-agent tasks in Lesson 6.3.

Next: Lesson 6.3.6 - Final Integration and Regression.

## Lesson 6.3.6 - Pre-Merge Integration Checkpoint

Date: 2026-12-15

Status: Integration accepted; merge pending.

- Base main commit: 460018d6dd171415112e31d31ca86ecb1d3d0f20.
- Verified feature commit: 1c0f37e8ee151f4449c20633b2142ea83620d336.
- Five preceding sublesson commits preserved.
- Fifteen changed files before this checkpoint.
- 1504 insertions and 61 deletions before this checkpoint.
- Default inventory increased from 2191 to 2225.
- Thirty-four new permanent regression cases.
- Sequential regression: 2225/2225 in 163.86 seconds.
- Two-worker staging regression: 2225/2225 in 174.99 seconds.
- GAD Chromium, Firefox and WebKit: 52/52 in 144.54 seconds.
- Total pre-merge integration executions: 4502.
- Zero integration failures.
- Diagnostic capture explicitly disabled.
- Dependency integrity passed.
- Compilation passed.
- Branch-level whitespace validation passed.
- Development container identity and state preserved.
- DevOps reference unchanged at 3df260a.
- Windows and Ubuntu WSL2 runtime acceptance established.
- Interrupted-process recovery verified on both platforms.
- ARCH-003 lifecycle and recovery acceptance established.
- ARCH-005 portability evidence established for tested modes.
- Native Linux hosts, ARM, hosted CI and containerized
  runners remain unverified.
- Host-loss recovery durability remains unverified.
- ARCH-001 and ARCH-002 remain assigned to Lessons 6.7 and 6.8.
- No new dependencies.
- No additional infrastructure expenditure.
- Five coding-agent tasks across Lesson 6.3.
- No additional coding-agent task for final integration.

Next: Pull request, regular merge and post-merge verification.

## Lesson 6.3 - Final Integration Checkpoint

Date: 2026-12-15

Status: Completed, merged and verified.

- Pull request: #26.
- Final feature commit:
  b04d052d314818682ead8ec9c421bfac160f137b.
- Merge commit:
  8cd0eea565916288794afcb53d99c0d96f49f192.
- Regular merge preserving all six sublesson commits.
- Fifteen changed files, 1543 insertions, 61 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  c028f49b6ee27018cd6c62e5a8d9d344a85c90a2.
- Pre-merge sequential regression: 2225/2225 in 163.86 seconds.
- Pre-merge parallel staging regression: 2225/2225 in 174.99 seconds.
- Pre-merge GAD browser matrix: 52/52 in 144.54 seconds.
- Post-merge sequential regression: 2225/2225 in 174.67 seconds.
- Total integration executions: 6727, zero failures.
- Post-merge dependency integrity passed.
- Default inventory increased from 2191 to 2225.
- Thirty-four new permanent regression cases.
- Resource ownership and partial provisioning failure handling verified.
- Cleanup failure preservation and dataset quarantine verified.
- Explicit interrupted-process recovery verified.
- Fresh Windows and Ubuntu WSL2 provisioning verified.
- Native Linux, ARM, containerized runners and hosted CI remain unverified.
- Recovery records are not tamper-proof or host-loss durable by guarantee.
- No new dependencies or paid infrastructure.
- Five coding-agent tasks across Lesson 6.3.

Next: Lesson 6.4 - Fixture Architecture and Dependency Management.

## Lesson 6.4.1 - Fixture Inventory and Dependency Mapping

Date: 2026-12-15

Status: Architecture baseline reviewed and documented.

- Starting commit: d42a51a.
- Active branch: feature/lesson-6.4.
- Reviewed root, default and GAD conftest implementations.
- Twenty-four shared fixture definitions inventoried.
- Default collection: 2225 in 0.92 seconds.
- GAD matrix collection: 52 in 0.03 seconds.
- No direct core-to-test imports found by initial static search.
- Intentional cross-suite fault-test fixture imports reviewed.
- Representative fixture dependencies inspected.
- Playwright and GAD setup and teardown plans reviewed.
- Lazy GAD browser initialization confirmed in the execution plan.
- Existing resource ownership and isolation boundaries retained.
- Fixture architecture documented in docs/fixture-architecture.md.
- No production code changes.
- No new dependencies or permanent regression cases.
- No coding-agent invocation.

Next: Lesson 6.4.2 - Fixture Scopes and Isolation Boundaries.

## Lesson 6.4.2 - Fixture Scopes and Isolation Boundaries

Date: 2026-12-15

Status: Runtime verified and documented.

- Starting commit: e775632.
- Module-scoped mutable fixture experiment:
  1 passed, 1 intentionally failed in 0.48 seconds.
- Function-scoped correction: 2/2 in 0.27 seconds.
- API, database and Playwright regression: 24/24 in 3.90 seconds.
- Reverse-order API workflow execution: 2/2 in 0.85 seconds.
- Existing fixture scopes and isolation boundaries retained.
- Fixture scope and isolation contract documented.
- No production code changes.
- No new permanent regression cases or dependencies.
- Default inventory remains 2225.
- No coding-agent invocation.

Next: Lesson 6.4.3 - Dependency Injection and Fixture Composition.

## Lesson 6.4.3 - Dependency Injection and Fixture Composition

Date: 2026-12-15

Status: Runtime verified and documented.

- Starting commit: fc3a07a.
- Dependency injection experiment: 2/2 in 0.18 seconds.
- Fixture caching and dependency identity verified.
- Independent function-scoped state verified.
- Reverse-order teardown verified.
- HTTP, database and GAD composition boundaries reviewed.
- Authentication and GAD infrastructure regression:
  116/116 in 3.54 seconds.
- Existing dependency injection mechanisms retained.
- No additional dependency injection framework required.
- No production code changes.
- No new permanent regression cases or dependencies.
- Default inventory remains 2225.
- No coding-agent invocation.

Next: Lesson 6.4.4 - API, Database and Browser Fixture Consistency.

## Lesson 6.4.4 - API, Database and Browser Fixture Consistency

Date: 2026-12-15

Status: Implemented, source reviewed and runtime verified.

- Starting commit: 693b0ea.
- API and database configuration isolation verified.
- GAD browser configuration and safety restrictions verified.
- Configuration regression: 2/2 in 3.60 seconds.
- Live Chromium GAD smoke regression: 9/9 in 18.88 seconds.
- Added tests/test_architecture_boundaries.py.
- Standard-library AST-based dependency direction enforcement.
- Absolute, relative, aliased and multiline imports covered.
- Repository-relative violation diagnostics implemented.
- Four new permanent regression cases: 4/4 in 0.29 seconds.
- Default inventory increased from 2225 to 2229.
- Collection: 2229 in 1.25 seconds.
- Compilation passed for 304 Python files.
- Independent source review passed.
- Static analysis limitations documented.
- Existing fixture interfaces and scopes preserved.
- Intentional GAD fault-test fixture imports retained.
- No production code changes or new dependencies.
- One Codex implementation task.

Next: Lesson 6.4.5 - Worker Isolation and Cross-Platform Compatibility.

## Lesson 6.4.5 - Worker Isolation and Cross-Platform Compatibility

Date: 2026-12-15

Status: Runtime verified and documented.

- Starting commit: a4d2c93.
- Two-worker session fixture experiment: 4/4 in 1.60 seconds.
- Independent worker processes and fixture caches verified.
- Windows architecture and worker regression:
  12/12 in 20.50 seconds.
- Ubuntu WSL2 architecture and worker regression:
  12/12 in 15.62 seconds.
- Ubuntu WSL2 live Chromium GAD smoke:
  9/9 in 20.89 seconds.
- Existing provisioning environments reused.
- Controller settings propagation and GAD worker rejection verified.
- Existing fixture scopes and execution restrictions retained.
- No production code changes or new permanent regression cases.
- Default inventory remains 2229.
- No new dependencies or infrastructure expenditure.
- No additional coding-agent invocation.
- One cumulative coding-agent task in Lesson 6.4.

Next: Lesson 6.4.6 - Final Integration and Regression.

## Lesson 6.4.6 - Final Integration and Regression

Date: 2026-12-15

Status: Pre-merge integration acceptance passed.

- Starting commit: ff92cf6.
- Default sequential regression: 2229/2229 in 163.49 seconds.
- Parallel staging regression: 2229/2229 in 172.56 seconds.
- GAD cross-browser regression: 52/52 in 145.36 seconds.
- Total pre-merge regression: 4510/4510.
- Combined regression runtime: 481.41 seconds.
- Chromium, Firefox and WebKit verified.
- Trace, video and screenshot capture disabled.
- Python compilation passed.
- Dependency integrity passed.
- Git whitespace validation passed.
- Windows and Ubuntu WSL2 fixture contracts verified.
- Four permanent architectural regression tests added.
- Existing fixture interfaces, scopes and ownership preserved.
- Pre-existing interrupted disposable container identified.
- Recovery ownership verified using the retained record.
- Explicit full-ID recovery removal succeeded.
- All three inspected recovery records report absent containers.
- Recovery evidence retained.
- Development container left untouched and stopped.
- Original interruption cause not established.
- DevOps reference repository unchanged at 3df260a.
- No production code changes or new dependencies.
- One cumulative coding-agent task.

Next: Pull request, merge verification and post-merge regression.

## Lesson 6.4 - Final Integration Checkpoint

Date: 2026-12-15

Status: Completed, merged and verified.

- Pull request: #27.
- Final feature commit:
  c3ccf071acccc7a604c6e6b340ee47d3dff951b9.
- Merge commit:
  4cb891ffaf5c4356a0fc46cf30335e768f0537a0.
- Regular merge preserving all six sublesson commits.
- Three changed files, 430 insertions, zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  c38afe4936a79ac10d965298aaaf57b3508603ee.
- Pre-merge default regression: 2229/2229 in 163.49 seconds.
- Parallel staging regression: 2229/2229 in 172.56 seconds.
- GAD cross-browser regression: 52/52 in 145.36 seconds.
- Post-merge default regression: 2229/2229 in 166.05 seconds.
- Total integration regression: 6739/6739.
- Four new permanent architectural regression tests.
- Fixture dependency direction enforcement implemented.
- Windows and Ubuntu WSL2 compatibility verified.
- Existing fixture interfaces and ownership preserved.
- Interrupted disposable resource successfully recovered.
- Recovery evidence retained; interruption cause unconfirmed.
- No production code changes.
- No new dependencies.
- One cumulative coding-agent task.

Next: Lesson 6.5 - Test Data Management.

## Lesson 6.5.1 - Test Data Inventory and Ownership Contracts

Date: 2026-12-16

Status: Architecture reviewed, documented and baseline verified.

- Starting commit: 110b932.
- Active branch: feature/lesson-6.5.
- Default inventory: 2229 tests.
- Test data ownership contract established.
- API dataset and workflow immutability reviewed.
- UI dataset mutability improvement identified.
- Inventory seed duplication risk identified.
- Existing synthetic identity generation retained.
- GAD restoration and quarantine boundaries preserved.
- Module-local database restoration limitation retained.
- Targeted regression: 60/60 in 15.68 seconds.
- Dependency integrity passed.
- No production code changes.
- No new permanent regression cases or dependencies.
- No coding-agent invocation.

Next: Lesson 6.5.2 - Deterministic Test Data Generation.

## Lesson 6.5.2 - Deterministic Test Data Generation

Date: 2026-12-16

Status: Implemented, source reviewed and runtime verified.

- Starting commit: 4ab0c42.
- Seeded pseudorandom generation experiment passed.
- Distinct UUID generation demonstrated.
- Shared mutable dictionary contamination reproduced.
- Frozen dataclass mutation rejection verified.
- Immutable QuantityCase definitions implemented.
- Existing YAML validation and browser assertions preserved.
- DATA-001 resolved.
- Chromium, Firefox and WebKit scenarios: 27/27.
- Eight new permanent dataset regression cases: 8/8.
- Combined targeted regression: 35/35 in 18.75 seconds.
- Default inventory increased from 2229 to 2237.
- Collection: 2237 in 1.09 seconds.
- Compilation and dependency integrity passed.
- Source review and whitespace validation passed.
- Existing GAD identity and credential generation preserved.
- No production application changes or new dependencies.
- No coding-agent invocation.

Next: Lesson 6.5.3 - Seed Data and Dataset Validation.

## Lesson 6.5.3 - Seed Data and Dataset Validation

Date: 2026-12-16

Status: Implemented, source reviewed and runtime verified.

- Starting commit: 7884f2e.
- Initial targeted baseline: 51/51 in 3.06 seconds.
- Authoritative inventory seed source established.
- Duplicate preparation values eliminated.
- Immutable module-scoped seed snapshots implemented.
- Function-scoped application isolation preserved.
- Empty inventory precondition enforced.
- Creation responses and Location headers validated.
- Complete API-visible inventory independently verified.
- Existing workflow and pagination semantics preserved.
- Standalone pagination preparation remains independent
  of PATCH execution.
- Nonempty inventory rejection regression passed.
- Controlled state inconsistency detection regression passed.
- DATA-002 resolved.
- Two new permanent regression cases.
- Final targeted regression: 57/57 in 8.49 seconds.
- Default inventory increased from 2237 to 2239.
- Collection: 2239 in 1.06 seconds.
- Compilation and dependency integrity passed.
- Source review and whitespace validation passed.
- No production application changes or new dependencies.
- No coding-agent invocation.

Next: Lesson 6.5.4 - Mutation Boundaries, Isolation and Restoration.

## Lesson 6.5.4 - Mutation Boundaries, Isolation and Restoration

Date: 2026-12-16

Status: Implemented, source reviewed and live verified.

- Starting commit: dc4a44c.
- Existing GAD lifecycle and mutation contracts reused.
- Infrastructure regression: 59/59 in 2.79 seconds.
- Docker Engine: 28.5.2.
- One new permanent API-only GAD regression.
- Two consecutive mutation and restoration cycles verified.
- Synthetic account isolation verified.
- Mutation readiness guard verified.
- Database fingerprint change and restoration verified.
- Removed synthetic account absence verified.
- Previous bearer authentication rejected after restoration.
- Initial live execution exposed an incorrect HTTP 200
  expectation for nonexistent user lookup.
- Lookup handling corrected for observed HTTP 404 behavior.
- Corrected live regression: 1/1 in 6.52 seconds.
- Full sequential cross-browser GAD matrix:
  53/53 in 138.99 seconds.
- GAD matrix increased from 52 to 53 executions.
- Default regression inventory unchanged at 2239.
- Collection: 2239 in 2.26 seconds.
- Compilation and dependency integrity passed.
- Disposable container cleanup verified.
- Stopped development container left untouched.
- Module-local restoration limitation retained.
- Token behavior after user ID reassignment remains unverified.
- Authenticated diagnostic capture disabled.
- No framework implementation changes or new dependencies.
- No coding-agent invocation.

Next: Lesson 6.5.5 - Parallel Execution Compatibility.

## Lesson 6.5.5 - Parallel Execution Compatibility

Date: 2026-12-16

Status: Compatibility verified and documented.

- Starting commit: 3683c09.
- Sequential targeted regression: 74/74 in 11.27 seconds.
- Two-worker load regression: 74/74 in 10.24 seconds.
- Two-worker loadscope regression: 31/31 in 8.33 seconds.
- Total successful targeted executions: 179.
- Equivalent parallel execution reduced elapsed time by 9.1%.
- Immutable scenario and seed compatibility verified.
- Function-scoped application isolation preserved.
- Existing GAD distributed execution guard verified.
- Distributed GAD negative experiment rejected with exit code 4.
- No GAD tests executed during the negative experiment.
- No disposable container remained.
- Stopped development container left untouched.
- Dependency integrity passed.
- Default inventory unchanged at 2239.
- Sequential GAD matrix unchanged at 53 executions.
- No new permanent regression cases.
- No framework implementation changes or new dependencies.
- No coding-agent invocation.

Next: Lesson 6.5.6 - Final Integration and Verification.

## Lesson 6.5.6 - Final Integration and Verification

Date: 2026-12-16

Status: Full pre-merge technical acceptance passed.

- Starting commit: da1c561.
- Chapter baseline: 110b932.
- Five preceding sublesson commits verified.
- Seven cumulative changed files before final documentation.
- DATA-001 and DATA-002 resolved.
- Immutable UI scenario definitions implemented.
- Shared inventory seed definitions implemented.
- Seed preconditions and API-visible state validation enforced.
- Repeated live GAD mutation and restoration verified.
- Existing GAD sequential execution guard preserved.
- Ten new permanent default regression tests.
- One new permanent API-only GAD regression.
- Default sequential regression: 2239/2239 in 218.44 seconds.
- Sequential staging regression: 2239/2239 in 216.68 seconds.
- Four-worker staging regression: 2239/2239 in 144.92 seconds.
- Sequential cross-browser GAD matrix: 53/53 in 178.63 seconds.
- Total successful pre-merge executions: 6770.
- Four-worker staging elapsed time reduced by 33.1%.
- Explicit xdist worker selection required for parallel execution.
- Cumulative source review passed.
- Compilation and dependency integrity passed.
- Git whitespace validation passed.
- Disposable container cleanup verified.
- Development container left untouched.
- Existing restoration and authentication limitations retained.
- No outstanding known regression failures.
- No production application changes.
- No new dependencies.
- No coding-agent invocations throughout Lesson 6.5.

Next: Pull request, regular merge and post-merge verification.

## Lesson 6.5 - Final Integration Checkpoint

Date: 2026-12-16

Status: Completed, merged and verified.

- Pull request: #28.
- Final feature commit:
  9636e127debf63b55fe16648737fb800dea850ab.
- Merge commit:
  0fe0470ae9492338363d1e4cb0bcb381796bc37a.
- Regular merge preserving all six sublesson commits.
- Seven changed files, 788 insertions, 26 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  5fd52bbe3c71daa2c707f3f6d223bdb01d0f8620.
- Pre-merge default regression: 2239/2239 in 218.44 seconds.
- Sequential staging regression: 2239/2239 in 216.68 seconds.
- Four-worker staging regression: 2239/2239 in 144.92 seconds.
- GAD cross-browser regression: 53/53 in 178.63 seconds.
- Post-merge default regression: 2239/2239 in 213.46 seconds.
- Total integration regression: 9009/9009.
- Ten new permanent default regression tests.
- One new permanent API-only GAD regression.
- Immutable UI scenario definitions implemented.
- Shared inventory seed definitions implemented.
- Seed preconditions and resulting state validation enforced.
- DATA-001 and DATA-002 resolved.
- Repeated live GAD mutation and restoration verified.
- Immediate post-restoration authentication rejection verified.
- Existing restoration and authentication limitations retained.
- Parallel execution compatibility verified.
- Sequential GAD restriction preserved.
- Disposable environment cleanup verified.
- Development container left untouched.
- No outstanding known regression failures.
- No production application changes.
- No new dependencies.
- No coding-agent invocations.

Next: Lesson 6.6 - Reusable Abstractions.

## Lesson 6.6.1 - Abstraction Inventory and Reuse Assessment

Date: 2026-12-16

Status: Architecture reviewed, documented and baseline verified.

- Starting commit: 207e04d.
- Active branch: feature/lesson-6.6.
- Default inventory: 2239 tests.
- Collection: 2239 in 1.11 seconds.
- Existing reusable components and consumers reviewed.
- Component dependency boundaries reviewed.
- Reusable components contract established.
- REUSE-001: local HTTP session construction candidate.
- REUSE-002: existing database factory retained.
- REUSE-003: browser response synchronization candidate.
- REUSE-004: existing CSV adapter retained.
- REUSE-005: additional abstraction deferred without evidence.
- Targeted component regression: 396/396 in 8.68 seconds.
- Dependency integrity passed.
- No source implementation changes.
- No new permanent regression cases or dependencies.
- No coding-agent invocation.

Next: Lesson 6.6.2 - Reusable HTTP Client Components.

## Lesson 6.6.2 - Reusable HTTP Client Components

Date: 2026-12-16

Status: Implemented and technically verified.

- Starting commit: c1605d0.
- REUSE-001 resolved.
- Shared create_local_session factory implemented.
- Six existing consumers migrated.
- Repeated environment-independent session construction consolidated.
- Independent session headers and cookies verified.
- Ambient proxy and CA configuration isolation verified.
- Default redirect behavior preserved.
- GAD zero-redirect and zero-retry policies preserved.
- Existing authenticated session hardening retained.
- Existing public HttpClient interface preserved.
- Four new permanent default regression tests.
- HTTP component regression: 386/386 in 11.53 seconds.
- GAD infrastructure regression: 60/60 in 2.87 seconds.
- Live GAD cross-browser regression: 53/53 in 211.77 seconds.
- Total targeted executions: 499/499.
- Default inventory: 2243 tests.
- Collection: 2243 in 2.17 seconds.
- Disposable container cleanup verified.
- Development container left untouched.
- No outstanding known regression failures.
- No new dependencies.
- No coding-agent invocation.

Next: Lesson 6.6.3 - Database Client Abstractions.

## Lesson 6.6.3 - Database Client Abstractions

Date: 2026-12-16

Status: Existing abstraction reviewed and verified.

- Starting commit: 3aa075d.
- REUSE-002 accepted without implementation changes.
- Existing configuration and database factory retained.
- Database client interfaces and ownership preserved.
- Immutable result contracts retained.
- 21 database regression modules verified.
- Database regression: 194/194 in 2.46 seconds.
- Standalone configuration demonstration passed.
- Standalone integration demonstration passed.
- Configured busy timeout: 250 milliseconds.
- Independent committed-state observation verified.
- Transaction rollback and recovery verified.
- Persistent inventory reconciliation: zero findings.
- All demonstration clients closed.
- Default regression inventory unchanged: 2243 tests.
- Dependency integrity passed.
- No new permanent regression cases.
- No new dependencies.
- No coding-agent invocation.

Next: Lesson 6.6.4 - Page Objects and Reusable Browser Components.

## Lesson 6.6.4 - Page Objects and Reusable Browser Components

Date: 2026-12-16

Status: Implemented and technically verified.

- Starting commit: 9227408.
- REUSE-003 resolved.
- Shared expect_get_response helper implemented.
- Four existing browser operations migrated.
- Three existing page components reuse the helper.
- Existing response matching predicate preserved.
- Response expectation ordering verified.
- Search origin capture ordering preserved.
- Action failure and timeout propagation verified with doubles.
- Existing domain-specific locators and POST operations retained.
- Caller-owned browser resources preserved.
- Thirteen new permanent default regression cases.
- Targeted regression: 73/73 in 3.17 seconds.
- Live GAD cross-browser regression: 53/53 in 283.25 seconds.
- Total targeted executions: 126/126.
- Default inventory: 2256 tests.
- Collection: 2256 in 2.69 seconds.
- Disposable container cleanup verified.
- Development container left untouched.
- Dependency integrity passed.
- No outstanding known regression failures.
- No universal page base class.
- No new dependencies.
- No coding-agent invocation.

Next: Lesson 6.6.5 - Data-driven Adapters and Interoperability.

## Lesson 6.6.5 - Data-driven Adapters and Interoperability

Date: 2026-12-16

Status: Existing abstraction reviewed and verified.

- Starting commit: 223075d.
- REUSE-004 accepted without implementation changes.
- Existing CSV adapter and mini-framework interfaces retained.
- Six CSV and data-driven regression modules verified.
- Targeted regression: 85/85 in 6.94 seconds.
- Direct and integrated execution equivalence verified.
- Mixed dataset: one passed and two intentionally failed cases.
- Mixed dataset pass rate: 33.33 percent.
- Mixed dataset exit code: 1.
- Successful dataset exit code: 0.
- Normalized result fields and summary counts verified.
- Temporary dataset cleanup completed.
- Default regression inventory unchanged: 2256 tests.
- Dependency integrity passed.
- No new permanent regression cases.
- No new dependencies.
- No coding-agent invocation.

Next: Lesson 6.6.6 - Final Integration and Verification.

## Lesson 6.6.6 - Final Integration and Verification

Date: 2026-12-16

Status: Pre-merge integration completed and verified.

- Starting commit: 2c2fb76.
- Lesson baseline: 207e04d.
- Five preceding sublesson commits independently verified.
- Feature branch divergence before checkpoint: 0 behind, 5 ahead.
- Sixteen changed files before checkpoint.
- 683 insertions and 61 deletions before checkpoint.
- REUSE-001 and REUSE-003 resolved.
- REUSE-002 and REUSE-004 accepted without implementation changes.
- REUSE-005 intentionally deferred.
- Two focused reusable helpers introduced.
- Six HTTP consumers and four browser operations migrated.
- Existing public interfaces and ownership contracts preserved.
- Seventeen new permanent default regression cases.
- Default inventory increased from 2239 to 2256 tests.
- Sequential default regression: 2256/2256 in 174.98 seconds.
- Four-worker staging regression: 2256/2256 in 173.44 seconds.
- Live GAD cross-browser regression: 53/53 in 150.55 seconds.
- Final integration executions: 4565/4565.
- Cumulative targeted executions: 1300/1300.
- Cumulative pre-merge executions: 5865/5865.
- Parallel compatibility verified without significant speedup.
- Disposable container cleanup verified.
- Development container left untouched.
- Dependency integrity passed.
- No outstanding known regression failures.
- No new dependencies.
- No coding-agent invocation.

Remaining: pull request, regular merge, independent merge
verification, post-merge regression and branch cleanup.

Next major lesson: 6.7 - Logging and Diagnostics.

## Lesson 6.6 - Final Integration Checkpoint

Date: 2026-12-16

Status: Completed, merged and verified.

- Pull request: #29.
- Final feature commit:
  b13563afdf76d897bc32cc1ab3e7927a904ca5f1.
- Merge commit:
  1c59f2a80ea46abc847237f45de68a441ff5e317.
- Regular merge preserving all six sublesson commits.
- Sixteen changed files, 763 insertions, 61 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  1f840a376a431be9787c7c7b08e99321ea6c1bd7.
- REUSE-001 and REUSE-003 resolved.
- REUSE-002 and REUSE-004 accepted without modification.
- REUSE-005 intentionally deferred.
- Two focused reusable helpers introduced.
- Six HTTP consumers and four browser operations migrated.
- Seventeen new permanent default regression cases.
- Default inventory increased from 2239 to 2256 tests.
- Targeted regression executions: 1300/1300.
- Pre-merge sequential regression: 2256/2256 in 174.98 seconds.
- Pre-merge parallel staging: 2256/2256 in 173.44 seconds.
- Pre-merge live GAD: 53/53 in 150.55 seconds.
- Post-merge default regression: 2256/2256 in 194.47 seconds.
- Total lesson regression executions: 8121/8121.
- Parallel compatibility verified without significant speedup.
- Disposable environment cleanup verified before merge.
- Dependency integrity passed.
- No outstanding known regression failures.
- No new dependencies.
- No coding-agent invocations.

Next: Lesson 6.7 - Logging and Diagnostics.

Mandatory security gate remains required before Lesson 6.8.


## Issue Management Governance Checkpoint

Date: 2026-12-16

Status: Historical issue import completed.
Documentation governance established on the documentation branch.

- Starting main checkpoint: ff6f8d6.
- Retrospective coverage: Chapters 1 through 6.6.
- Forty GitHub issues created and independently verified.
- Thirty-four historical issues closed.
- Six issues remain open.
- Historical issue identifiers and original evidence preserved.
- No historical commits rewritten.
- Related findings consolidated to avoid duplication.
- External application defects remain independently tracked.
- Issue #66 assigned to Lesson 6.7 security diagnostics.
- Issue #67 assigned to Lesson 6.8 artifact management.
- Issue #68 assigned to Lesson 6.9 maintainability.
- Issue #69 retains conditional restoration verification.
- Issues #64 and #65 track external GAD application behavior.
- Existing GitHub labels used.
- Custom labels and milestones deferred.
- Issue management strategy documented.
- AGENTS.md governance extended.
- README.md issue management links established.
- No implementation changes or new dependencies.
- No coding-agent invocation.
- Existing course structure and acceptance gates preserved.

Next: Lesson 6.7.1 - Logging and Diagnostics Inventory.
Related issue: #66.

## Lesson 6.7.1 - Logging and Diagnostics Inventory

Date: 2026-12-16

Status: Inventory completed and baseline verified.

- Starting commit: 84d8c0a.
- Active branch: feature/lesson-6.7.
- Related GitHub issue: #66 (ARCH-001).
- Dependent GitHub issue: #67 (ARCH-002).
- Tracked Python files scanned: 307.
- Diagnostic mechanisms and existing components reviewed.
- Lexical inventory limitations documented.
- DIAG-001 through DIAG-005 established.
- Diagnostic architecture and security contract documented.
- Python standard logging selected for reuse.
- Existing credential and resource contracts preserved.
- Official documentation and curriculum references reviewed.
- Default inventory: 2256 tests.
- Collection: 2256 in 3.34 seconds.
- Targeted security and infrastructure regression:
  93/93 in 7.32 seconds.
- Dependency integrity passed.
- No implementation changes.
- No new permanent regression cases or dependencies.
- No coding-agent invocation.
- Issue #66 remains open.

Next: Lesson 6.7.2 - Structured Logging and Safe Event Contracts.

## Lesson 6.7.2 - Structured Logging and Safe Event Contracts

Date: 2026-12-16

Status: Implementation completed and technically verified.

- Related GitHub issue: #66.
- Finding: DIAG-001.
- Practical structured logging experiment completed.
- Dedicated diagnostics package introduced.
- Immutable DiagnosticEvent model implemented.
- Strict categorical field and duration validation implemented.
- Explicit JSON-compatible event projection implemented.
- Standard logging integration through qa.diagnostics.
- Structured LogRecord metadata verified using caplog.
- Existing logging configuration preserved.
- No persistent diagnostic files introduced.
- Twenty-two permanent regression cases added.
- Diagnostic event regression: 22/22 in 0.25 seconds.
- Combined targeted regression: 157/157 in 79.18 seconds.
- Total successful test executions: 179.
- Default inventory increased from 2256 to 2278.
- Collection: 2278 in 1.19 seconds.
- Compilation and dependency integrity passed.
- No new dependencies.
- No coding-agent invocation.
- Production event integration remains pending.
- Comprehensive sensitive-data protection remains pending.
- Issue #66 remains open.

Next: Lesson 6.7.3 - Sensitive-Data Protection and Redaction.

## Lesson 6.7.3 - Sensitive-Data Protection and Redaction

Date: 2026-12-16

Status: Implementation completed and technically verified.

- Related GitHub issue: #66.
- Findings: DIAG-002 and DIAG-003.
- Controlled synthetic security experiments completed.
- Unbounded duration validation weakness reproduced.
- Mutable structured severity weakness reproduced.
- RED verification: 23 passed and 4 intentional failures.
- Maximum diagnostic duration established: 86400000 ms.
- Fixed allowlisted structured severity implemented.
- GREEN verification: 27/27 in 0.12 seconds.
- Sensitive-input rejection verified across all event fields.
- SecretValue object rejection verified.
- Active exception content excluded from emitted events.
- Native logging metadata limitation documented.
- No real credential disclosure established.
- Twelve permanent regression cases added.
- Extended diagnostic regression: 34/34 in 0.24 seconds.
- Combined security regression: 207/207 in 8.75 seconds.
- Default inventory increased from 2278 to 2290.
- Collection: 2290 in 1.18 seconds.
- Compilation and dependency integrity passed.
- No generic redaction utility introduced.
- No new dependencies.
- No coding-agent invocation.
- Issue #66 remains open.
- Mandatory security acceptance gate remains pending.

Next: Lesson 6.7.4 - Phase-Aware Failure and Cleanup Diagnostics.

## Lesson 6.7.4 - Phase-Aware Failure and Cleanup Diagnostics

Date: 2026-12-16

Status: Implementation completed and technically verified.

- Related GitHub issue: #66.
- Dependent reporting issue: #67.
- Findings: DIAG-003 and DIAG-004.
- Synthetic phase attribution experiment completed.
- Five scenario matrices and fourteen phase reports verified.
- Native pytest disclosure boundary reproduced.
- Bounded failure summary model implemented.
- Exception-group ordering and truncation verified.
- Existing GAD primary and secondary exception preservation verified.
- Validated phase event model implemented.
- Shared diagnostic logger extended.
- Opt-in --qa-diagnostics plugin registered.
- Default diagnostic activation remains disabled.
- Native pytest report outcomes preserved.
- Ten scenarios verified across three subprocess execution modes.
- Enabled subprocess emitted 28 approved phase events.
- Diagnostic emitter failure did not replace native test outcomes.
- Credential loader and authenticated transport boundary tests added.
- Final targeted regression: 220/220 in 72.70 seconds.
- Forty-six permanent regression cases added.
- Default inventory increased from 2290 to 2336.
- Collection: 2336 in 1.44 seconds.
- Compilation and dependency integrity passed.
- Diagnostic completeness tracking deferred to Lesson 6.8.
- No persistent diagnostic reporting introduced.
- No new dependencies.
- No coding-agent invocation.
- Issue #66 remains open.
- Mandatory security acceptance gate remains pending.

Next: Lesson 6.7.5 - Diagnostic Context and Parallel Execution Isolation.

## Lesson 6.7.5 - Diagnostic Context and Parallel Execution Isolation

Date: 2026-12-16

Status: Implementation completed and technically verified.

- Related GitHub issues: #66 and #67.
- Finding: DIAG-004.
- Initial two-worker context propagation experiment passed.
- Validated immutable DiagnosticContext implemented.
- Internally generated UUID version 4 identities implemented.
- Controller-to-worker run identity propagation implemented.
- Independent worker process identities established.
- Per-execution test identities established.
- Pytest stash-based context ownership implemented.
- Test protocol context cleanup verified.
- Phase event contract extended with optional context.
- Approved report metadata projection implemented.
- Sequential and parallel event correlation verified.
- Separate invocation identity isolation verified.
- Missing and malformed worker identities safely handled.
- Diagnostic emitter failure preserves valid report projection.
- Sensitive parametrized test identifiers excluded.
- Unintended Playwright fixture parametrization corrected.
- Extended subprocess integration: 9/9 in 12.59 seconds.
- Parallel diagnostic regression: 111/111 in 14.70 seconds.
- Final targeted regression: 253/253 in 75.62 seconds.
- Thirty-three permanent regression cases added.
- Default inventory increased from 2336 to 2369.
- Final collection: 2369 in 0.90 seconds.
- Compilation and dependency integrity passed.
- No persistent diagnostic artifacts introduced.
- No new dependencies.
- No coding-agent invocation.
- Issues #66 and #67 remain open.
- Mandatory security acceptance gate remains pending.

Next: Lesson 6.7.6 - Capture Restrictions and Mandatory Security Acceptance.

## Lesson 6.7.6 - Capture Restrictions and Mandatory Security Acceptance

Date: 2026-12-16

Status: Implementation completed; pre-merge security acceptance passed.

- Related GitHub issues: #66 and #67.
- Related findings: DIAG-002, DIAG-003 and DIAG-005.
- Installed pytest-playwright capture interfaces investigated.
- Explicit capture activation gap reproduced.
- Browser and API tracing boundaries reviewed.
- Failure-only recording limitations established.
- Default-deny capture policy implemented.
- Policy enforced independently of diagnostic activation.
- CLI, environment and INI configuration paths verified.
- Unowned plugin output-directory deletion disabled.
- Existing output preservation verified.
- Capture policy regression: 25/25 in 24.58 seconds.
- Combined diagnostic regression: 136/136 in 37.97 seconds.
- Authenticated browser security matrix: 3/3 in 10.67 seconds.
- Combined security regression: 315/315 in 57.54 seconds.
- Full sequential regression: 2395/2395 in 191.88 seconds.
- Full parallel diagnostic regression: 2395/2395 in 185.59 seconds.
- GAD browser matrix: 53/53 in 170.91 seconds.
- GAD output directory preservation passed.
- No unexpected GAD output entries.
- Full pre-merge integration executions: 4843/4843.
- Twenty-six permanent regression cases added.
- Default inventory increased from 2369 to 2395.
- Lesson 6.7 added 139 permanent regression cases.
- Final collection: 2395 in 1.33 seconds.
- Compilation and dependency integrity passed.
- No new dependencies.
- No coding-agent invocation.
- No persistent diagnostic collector introduced.
- Raw authenticated capture remains prohibited.
- Issues #66 and #67 remain open.

Next: Lesson 6.7 pull request, merge and post-merge security acceptance.

## Lesson 6.7 - Final Integration Checkpoint

Date: 2026-12-16

Status: Completed, merged and verified.

- Pull request: #71.
- Final feature commit:
  b549a7e00aecb12ee2bbfe3a05c41d02c7c4e7ed.
- Merge commit:
  c76a7c91eb2dfe5e0ede7570b70d3f936713a661.
- Regular merge preserving all six sublesson commits.
- Twenty changed files, 3368 insertions, 2 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  f835fb1475dd39158db458c4300343505415225a.
- Pre-merge sequential regression:
  2395/2395 in 191.88 seconds.
- Pre-merge parallel diagnostic regression:
  2395/2395 in 185.59 seconds.
- Pre-merge GAD browser matrix:
  53/53 in 170.91 seconds.
- Post-merge sequential regression:
  2395/2395 in 241.04 seconds.
- Post-merge targeted security regression:
  171/171 in 37.17 seconds.
- Post-merge authenticated browser security matrix:
  3/3 in 6.97 seconds.
- Final integration executions: 7412/7412.
- Execution count includes repeated test cases across modes.
- Dependency integrity passed.
- Default inventory increased from 2256 to 2395.
- Total permanent regression cases added: 139.
- No new dependencies.
- No coding-agent invocation.
- Mandatory 6.7 security acceptance gate passed.
- Issue #66 acceptance criteria satisfied.
- Issue #67 remains open for Lesson 6.8.
- Raw authenticated capture remains prohibited.
- Native unrestricted output remains outside the safe contract.

Lesson 6.8 may proceed with approved diagnostic reporting
and independently verified artifact policy enforcement.

Next: Lesson 6.8 - Reporting and Failure Artifacts.

## Lesson 6.8 - Final Integration Checkpoint

Date: 2026-12-16

Status: Completed, merged and independently verified.

- Pull request: #72.
- Baseline commit:
  128334e000f191f41c6e8b72795a083ad4d86055.
- Final feature commit:
  c264af7f4dd94ef4a8ff27008319bb2daed5588d.
- Merge commit:
  1378e81288a54bd717b76d9979b4688f5cb6e979.
- Regular merge preserving all seven feature commits.
- Twenty-eight changed files, 3948 insertions, 15 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  e73a2211bdd71ef34e61172cb4e267236d7bc76d.
- Feature-to-main diff empty.
- Default collection: 2583 tests.
- Pre-merge sequential regression:
  2578 passed, 5 skipped in 280.03 seconds.
- Repeat sequential regression:
  2578 passed, 5 skipped in 288.34 seconds.
- Pre-merge parallel regression (2 workers, load):
  2578 passed, 5 skipped in 184.78 seconds.
- Dedicated reporting and persistence verification:
  168 passed, 5 skipped in 73.48 seconds.
- Diagnostic security regression:
  243 passed in 45.98 seconds.
- Authenticated browser security:
  3 passed in 10.80 seconds.
- GAD sequential three-browser matrix:
  53 passed in 154.99 seconds.
- Post-merge default regression:
  2578 passed, 5 skipped in 366.16 seconds.
- All final regression and security exit codes: 0.
- Dependency integrity and Git whitespace checks passed.

Implemented:
- Safe versioned execution reports and completeness semantics.
- Controller-owned sequential and xdist report aggregation.
- Secure atomic run-owned report publication.
- Cross-process publication and cleanup coordination.
- Explicit seven-day retention and ownership-checked cleanup.
- Eligible structured failure evidence.
- Backward-compatible v1/v2 publication manifests.
- Early native pytest debug trace prevention.
- Correct accounting of native failures without usable evidence.
- Architecture and documentation reconciliation.

Both integration audit findings resolved and independently verified.

Remaining limitations:
- Native Linux qualification beyond verified WSL2 paths.
- Conditional platform-specific test skips.
- Binary browser artifact eligibility.
- XFAIL and XPASS classification limitations.
- Unsupported xdist scheduling modes.
- Hard termination and host-loss durability.
- Partial cleanup recovery.
- External publication.
- Automatic scheduled cleanup.
- GitHub Actions integration.

Raw authenticated artifact capture remains prohibited.
Native debug prevention applies to supported invocations loading
the repository diagnostics plugin.
GAD integration remains sequential.

Next: Lesson 6.9.

## Lesson 6.9.1 - Framework Maintainability Inventory

Date: 2026-12-16

Status: Local acceptance completed.

- Feature branch: feature/lesson-6.9.
- Baseline commit: 0537cf5.
- Created docs/framework-maintainability-inventory.md.
- Recorded five maintainability findings: MAINT-001 through MAINT-005.
- Python 3.12.1 and pinned dependency versions verified.
- Dependency integrity passed.
- Installed packages reported by pip freeze match requirements.txt.
- Playwright browser inventory verified.
- Repository and optional tooling boundaries reviewed.
- Default collection: 2583 tests in 1.35 seconds.
- No runtime behavior changes.
- No new dependencies.
- No coding-agent invocation.
- Full regression not repeated for this documentation-only sublesson.
- No new GitHub issues required.

Next: Lesson 6.9.2 - Reproducible Installation and Clean-Checkout Validation.

## Lesson 6.9.2 - Reproducible Installation and Clean-Checkout Validation

Date: 2026-12-16

Status: Local acceptance completed.

- Feature branch: feature/lesson-6.9.
- Verified checkout commit:
  506350e2d74ec81cec4d4c50906597d3c36c4281.
- Fresh independent Windows repository clone.
- Independent Python 3.12.1 virtual environment.
- pip 23.2.1 successfully installed all 46 pinned packages.
- Dependency integrity and exact pip freeze comparison passed.
- Playwright package and CLI 1.65.3.
- Playwright bundled driver 1.65.2.
- Chromium, Firefox and WebKit available.
- Local .env and Swagger node_modules absent.
- Default collection: 2583 tests in 5.28 seconds.
- API, database and CLI verification: 28 passed in 4.71 seconds.
- Three-browser isolation verification: 18 passed in 26.76 seconds.
- Total targeted executions: 46/46 passed.
- All targeted test exit codes: 0.
- Isolated checkout tracked working tree clean.
- Updated docs/environment-provisioning.md.
- Historical Windows and WSL2 evidence preserved.
- MAINT-001 through MAINT-003 addressed within accepted scope.
- Existing pip and browser caches reused.
- No runtime changes.
- No new dependencies.
- No coding-agent invocation.
- Full regression, GAD and WSL2 qualification not repeated.
- Native Linux and hosted CI remain unqualified.

Next: Lesson 6.9.3 - Framework Extension Contracts and Dependency Boundaries.

## Lesson 6.9.3 - Framework Extension Contracts and Dependency Boundaries

Date: 2026-12-16

Status: Local acceptance completed.

- Feature branch: feature/lesson-6.9.
- Baseline commit: 78b70dc.
- Reviewed existing extension surfaces and architecture contracts.
- Preliminary prohibited import search returned no matches.
- Existing AST architecture regression: 4/4 in 0.46 seconds.
- Architecture regression exit code: 0.
- No prohibited static imports detected.
- Created docs/framework-extension-guide.md.
- Linked the extension guide from README.md.
- Consolidated existing extension and dependency rules.
- Preserved fixture ownership, configuration and security contracts.
- MAINT-004 addressed.
- Dynamic imports and complete dependency-cycle detection remain
  outside the existing enforcement scope.
- No runtime changes.
- No new dependencies.
- No coding-agent invocation.
- Full regression not repeated for this documentation-only sublesson.

Next: Lesson 6.9.4 - Practical Framework Extension.

## Lesson 6.9.4 - Practical Framework Extension

Date: 2026-12-16

Status: Local acceptance completed.

- Feature branch: feature/lesson-6.9.
- Baseline commit: b72cc74.
- Reviewed existing CRUD, pagination, idempotency and
  persistent inventory integration coverage.
- Selected filtered pagination consistency across mutations
  to avoid duplicating existing business scenarios.
- Added two parameterized permanent regression cases.
- Status transition removes an item from filtered results.
- Quantity transition removes an item from filtered results.
- Verified page redistribution and pagination metadata.
- Verified transition from two matching records to one
  and subsequently to an empty filtered collection.
- Verified preservation of unrelated inventory records.
- Reused crud_client, openapi_validator and _read_page.
- New scenarios: 2/2 in 1.66 seconds.
- Sequential targeted regression: 58/58 in 8.77 seconds.
- Two-worker load regression: 58/58 in 8.68 seconds.
- Total targeted executions: 118/118.
- All test exit codes: 0.
- Default collection: 2585 tests.
- No application or core framework changes.
- No fixture changes.
- No new dependencies.
- No coding-agent invocation.
- Full regression deferred to the lesson integration gate.

Next: Lesson 6.9.5 - CI/CD and Agentic Execution Readiness.

## Lesson 6.9.5 - CI/CD and Agentic Execution Readiness

Date: 2026-12-16

Status: Local acceptance completed.

- Feature branch: feature/lesson-6.9.
- Baseline commit: 9bb2da7.
- Reviewed existing execution and reporting interfaces.
- Successful parallel experiment: 2/2 in 3.83 seconds.
- Two observed xdist worker identities.
- Successful execution native exit code: 0.
- Controlled sequential experiment: 1 passed and
  1 intentionally failed in 0.33 seconds.
- Controlled failure native exit code: 1.
- Both experiments successfully published version 2 artifacts.
- Report and failure evidence schema versions verified.
- SHA-256 artifact integrity verified for both runs.
- Run identity consistency verified.
- Coverage and completeness verified for both runs.
- Failure attribution, call phase and assertion category verified.
- Selected raw test and exception content exclusions verified.
- Both temporary consumer validation exit codes: 0.
- Temporary failure test module removed.
- Created docs/execution-readiness.md.
- Linked execution readiness guide from README.md.
- MAINT-005 addressed within local readiness scope.
- All five maintainability findings addressed within lesson scope.
- Temporary consumer scripts are not production validators.
- Hosted CI, external publication and actual agent execution
  remain deferred.
- No permanent runtime changes.
- No new permanent regression cases.
- No new dependencies.
- No coding-agent invocation.
- No new GitHub issues required.

Next: Lesson 6.9.6 - Final Integration and Regression.

## Lesson 6.9.6 - Final Integration and Regression

Date: 2026-12-16

Status: Pre-merge acceptance completed.

- Feature branch: feature/lesson-6.9.
- Baseline main commit: 0537cf5.
- Pre-integration feature commit: dd186ce.
- Five accepted sublesson commits.
- Seven changed files before final checkpoint.
- 728 insertions and 9 deletions.
- All five maintainability findings addressed within scope.
- Dependency integrity: passed.
- Python compilation: passed.
- Whitespace validation: passed.
- Default collection: 2585 tests in 1.21 seconds.
- Sequential regression: 2580 passed, 5 skipped
  in 302.57 seconds.
- Two-worker load regression: 2580 passed, 5 skipped
  in 199.81 seconds.
- Parallel execution duration reduced by approximately 34%.
- GAD Chromium, Firefox and WebKit matrix:
  53/53 passed in 187.96 seconds.
- All regression exit codes: 0.
- No unexpected regression failures.
- Docker container inventory unchanged before and after GAD.
- Pre-existing stopped container preserved.
- Working tree clean before checkpoint.
- Two permanent regression scenarios added during Lesson 6.9.
- No application or core framework implementation changes.
- No new dependencies.
- No coding-agent invocations.
- No new GitHub issues required.
- Hosted CI and actual agent execution remain deferred.
- Fresh-checkout verification completed in Lesson 6.9.2.
- Pull request and post-merge acceptance pending.

## Lesson 6.9 - Final Integration Checkpoint

Date: 2026-12-16

Status: Completed, merged and independently verified.

- Pull request: #73.
- Baseline commit:
  0537cf5f5b24f2ae6c67c26e89d6b9c2ac1d4627.
- Final feature commit:
  ce344522102102cd1528bc2f52061399eeb44d46.
- Merge commit:
  090f1734e220f50eeda88ec515241f18e69ecb0d.
- Regular merge preserving all six sublesson commits.
- Seven changed files, 766 insertions and 9 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  60613c429090d89224255957f0fc34da4f0c9f52.
- Pre-merge sequential regression:
  2580 passed, 5 skipped in 302.57 seconds.
- Pre-merge parallel regression:
  2580 passed, 5 skipped in 199.81 seconds.
- GAD cross-browser regression:
  53/53 passed in 187.96 seconds.
- Post-merge parallel regression:
  2580 passed, 5 skipped in 195.13 seconds.
- All integration regression exit codes: 0.
- Total integration executions: 7793 passed, 15 skipped.
- Default regression inventory: 2585 tests.
- All five maintainability findings addressed within scope.
- Fresh Windows checkout installation verified.
- Framework extension contract documented.
- Two permanent regression scenarios added.
- Successful and failed automated report consumption verified.
- No unexpected regression failures.
- No new dependencies.
- No application or core framework implementation changes.
- No coding-agent invocations.
- No new GitHub issues required.
- Hosted CI and actual agent execution remain deferred.
- Feature branch and validation checkout cleanup pending.

Next: Lesson 6.10 - Final Chapter 6 Integration and Acceptance.

## Lesson 6.10.1 - Architecture Findings and Evidence Reconciliation

Date: 2026-12-16

Status: Local acceptance completed.

- Feature branch: feature/lesson-6.10.
- Baseline commit: e86afd8.
- Default collection: 2585 tests in 1.33 seconds.
- Collection exit code: 0.
- Reviewed original architecture gap analysis.
- Reconciled all eight architecture findings.
- Seven findings accepted within their verified scopes.
- ARCH-008 remains intentionally deferred.
- Reviewed final integration checkpoints for Lessons 6.2-6.9.
- Reviewed five outstanding GitHub issues.
- Issues #67 and #68 require closure criteria reconciliation.
- Issues #64, #65 and #69 remain open.
- Created docs/chapter-6-acceptance.md.
- Preserved existing security and portability limitations.
- Established final Chapter 6 acceptance gates.
- No runtime changes.
- No new dependencies.
- No coding-agent invocation.
- No new GitHub issues.
- Full regression deferred to the final integration gate.

Next: Lesson 6.10.2 - Configuration, Dependencies and Execution Entry Points.

## Lesson 6.10.2 - Configuration, Dependencies and Execution Entry Points

Date: 2026-12-16

Status: Local acceptance completed.

- Python 3.12.1 and Playwright 1.65.3.
- All 46 pinned dependencies match installed versions.
- Dependency integrity passed.
- Configuration and architecture regression:
  21/21 passed in 2.90 seconds.
- Execution settings and CLI regression:
  96/96 passed in 62.89 seconds.
- Total targeted regression:
  117/117 passed in 65.79 seconds.
- Standalone CSV CLI execution verified.
- Five scenarios: 3 passed, 2 expected failures, 0 errors.
- JSON and CSV result consistency verified.
- Expected native CLI exit code: 1.
- Acceptance script exit code: 0.
- Temporary output cleanup verified.
- Historical fresh-checkout evidence reused.
- Issue #68 acceptance criteria satisfied.
- Issue closure pending final Chapter 6 acceptance.
- Chapter 6 acceptance register updated.
- No runtime changes.
- No new dependencies.
- No coding-agent invocation.
- No unexpected failures.

Next: Lesson 6.10.3 - Resource Lifecycle and Fixture Integration.

## Lesson 6.10.3 - Resource Lifecycle and Fixture Integration

Date: 2026-12-16

Status: Local acceptance completed.

- Infrastructure regression: 60/60 in 6.57 seconds.
- Fixture and isolation regression: 12/12 in 8.64 seconds.
- Live dataset restoration: 1/1 in 15.27 seconds.
- Total regression: 73/73 in 30.48 seconds.
- All successful regression exit codes: 0.
- Distributed GAD execution rejected in 2.46 seconds.
- Expected rejection exit code: 4.
- No tests executed during rejected invocation.
- Resource ownership and cleanup contracts verified.
- Partial provisioning and exception preservation verified.
- Dataset quarantine and fixture isolation verified.
- Repeated live mutation and restoration verified.
- Disposable environment cleanup verified.
- Development container preserved.
- Historical interrupted-process recovery evidence reused.
- ARCH-003 acceptance reconfirmed.
- Issue #69 remains open within its existing scope.
- Chapter 6 acceptance register updated.
- No runtime changes.
- No new dependencies.
- No coding-agent invocation.
- No unexpected failures.

Next: Lesson 6.10.4 - Integrated Diagnostic and Security Acceptance.

## Lesson 6.10.4 - Integrated Diagnostic and Security Acceptance

Date: 2026-12-16

Status: Local acceptance completed.

- Diagnostic security regression:
  243/243 in 54.67 seconds.
- Reporting regression:
  168 passed, 5 skipped in 79.58 seconds.
- Repeated reporting regression:
  168 passed, 5 skipped in 91.09 seconds.
- Authenticated browser security:
  3/3 in 10.03 seconds.
- Live authenticated GAD reporting:
  2/2 in 14.76 seconds.
- Total successful regression executions: 584.
- Total skipped executions: 10.
- All successful regression exit codes: 0.
- Platform-specific skip reasons reconciled.
- Version 2 publication and artifact digests verified.
- Execution coverage and completeness verified.
- Controlled live GAD failure-phase experiment passed.
- Three intentional failed executions correctly attributed.
- Setup, call and teardown evidence verified.
- Expected native failure experiment exit code: 1.
- Acceptance script exit code: 0.
- Synthetic exception text exclusion verified.
- Temporary test module removed.
- Disposable environment cleanup verified.
- Development container preserved.
- ARCH-001 and ARCH-002 acceptance reconfirmed.
- Issue #67 acceptance criteria satisfied.
- Issue closure pending final Chapter 6 acceptance.
- Existing diagnostic security restrictions preserved.
- Chapter 6 acceptance register updated.
- No permanent runtime changes.
- No new dependencies.
- No coding-agent invocation.
- No unexpected failures.

Next: Lesson 6.10.5 - Architecture Acceptance and Subsequent Chapter Handoff.

## Lesson 6.10.5 - Architecture Acceptance and Subsequent Chapter Handoff

Date: 2026-12-16

Status: Local acceptance completed.

- Reconciled supported execution modes.
- Preserved historical WSL2 qualification boundaries.
- Consolidated Docker and CI/CD handoff requirements.
- Preserved future agentic and MCP execution restrictions.
- Preserved read-only DevOps reference policy.
- ARCH-008 remains intentionally deferred.
- GitHub Actions implementation remains in CI/CD curriculum.
- Issues #67 and #68 eligible for closure after final acceptance.
- Issues #64, #65 and #69 remain open.
- Cumulative targeted regression: 774 successful executions.
- Platform-dependent skipped executions: 10.
- Three controlled GAD failure scenarios verified.
- No unexpected regression failures.
- Chapter 6 acceptance register updated.
- README acceptance register link established.
- No additional regression executions.
- No runtime changes.
- No new dependencies.
- No coding-agent invocation.

Next: Lesson 6.10.6 - Final Integration, Regression and Chapter 6 Closure.

## Lesson 6.10.6 - Pre-Merge Integration Acceptance

Date: 2026-12-16

Status: All pre-merge acceptance gates passed.

- Verified feature revision:
  deb42e5517ec4c871c9b9c6ada96b2ad32508ce1.
- Baseline revision:
  e86afd8453fe4df1253431099023110467ddd16b.
- Dependency integrity passed.
- Python compilation passed.
- Git whitespace validation passed.
- Default collection: 2585 in 3.35 seconds.
- Sequential default regression:
  2580 passed, 5 skipped in 381.93 seconds.
- Parallel default regression:
  2580 passed, 5 skipped in 237.94 seconds.
- Sequential Chromium GAD:
  21/21 in 52.66 seconds.
- Complete GAD browser matrix:
  53/53 in 195.97 seconds.
- Repeated GAD browser matrix:
  53/53 in 183.77 seconds.
- Total successful pre-merge executions: 5287.
- Total skipped pre-merge executions: 10.
- Total regression duration: 1052.27 seconds.
- All regression exit codes: 0.
- Platform-specific skip reasons reconciled.
- Disposable environment cleanup verified.
- Development container preserved.
- Cumulative targeted successful executions: 774.
- Cumulative successful Lesson 6.10 executions: 6061.
- Cumulative skipped executions: 20.
- Three controlled GAD failure scenarios verified.
- No unexpected regression failures.
- No permanent runtime changes.
- No new dependencies.
- No coding-agent invocation.
- Chapter 6 pre-merge acceptance completed.

Next: Lesson 6.10 pull request, merge and post-merge acceptance.

## Lesson 6.10 - Final Integration Checkpoint

Date: 2026-12-16

Status: Completed, merged and independently verified.

- Pull request: #74.
- Baseline commit:
  e86afd8453fe4df1253431099023110467ddd16b.
- Final feature commit:
  91e1706d2da16b4eee929cb9bf6986352c4b3046.
- Merge commit:
  57efb00de2b8f6e0c9d9fe545ea56ed82c89a854.
- Regular merge preserving all six sublesson commits.
- Three changed files, 509 insertions, zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  5584d44145ffd65e2621550f0cd29fa92239a423.
- Targeted regression: 774 passed, 10 skipped.
- Pre-merge regression: 5287 passed, 10 skipped.
- Post-merge regression:
  2580 passed, 5 skipped in 266.69 seconds.
- Total successful regression executions: 8641.
- Total platform-dependent skipped executions: 25.
- All successful regression exit codes: 0.
- Three controlled GAD failure scenarios verified.
- No unexpected failures.
- Issues #67 and #68 closed.
- Issues #64, #65 and #69 remain open.
- No permanent runtime changes.
- No new dependencies.
- No coding-agent invocation.

## Chapter 6 - Final Architecture Acceptance

Status: Technically completed and accepted.

- All ten Chapter 6 lessons completed.
- Seven architecture findings accepted within documented scope.
- ARCH-008 intentionally deferred to Docker and CI/CD.
- Default collection: 2585 tests.
- Accepted default regression: 2580 passed, 5 skipped.
- Accepted GAD browser matrix: 53/53.
- Security, reporting and resource ownership contracts preserved.
- Architecture acceptance register finalized.
- Subsequent chapter handoff completed.
- DevOps reference repository remains unchanged.
- Feature branch cleanup pending.

Next: Chapter 7 - Docker curriculum.

## Chapter 7 - Curriculum Planning Checkpoint

Date: 2026-12-16.

Status: Curriculum planned; technical execution not started.

- Starting baseline: 384740f.
- Chapter 6 completed and accepted.
- Chapter 6 feature branch cleanup completed.
- Local and remote main synchronized at planning start.
- Default regression: 2580 passed, 5 skipped.
- GAD browser matrix: 53/53 passed.
- Seven lessons and 37 sublessons planned.
- Completed Chapter 7 sublessons: 0.
- Detailed curriculum: docs/chapter-7-plan.md.
- Dedicated runner architecture remains subject to review.
- Containerized GAD execution remains conditional.
- ARCH-008 remains open for Docker and CI/CD qualification.
- Issues #64, #65 and #69 remain open.
- No implementation or runtime changes.
- No additional dependencies.
- No container operations.
- No coding-agent invocation.
- DevOps reference repository remains unchanged.

Next: Lesson 7.1.1 - Existing Docker infrastructure inventory.

## Lesson 7.1.1 - Existing Docker Infrastructure Inventory

Date: 2026-12-17.

Status: Technical inventory completed.

- Branch: feature/lesson-7.1.
- Baseline: aeb27b92.
- Docker Engine 28.5.2 and Compose 2.40.3 verified.
- Linux AMD64 Docker server verified.
- Pinned GAD image inspected successfully.
- No remaining disposable GAD containers found.
- Python dependency integrity passed.
- Existing Compose, lifecycle and recovery contracts reviewed.
- DevOps reference inspected at 3df260a.
- Inventory: docs/docker-infrastructure-inventory.md.
- Runner image architecture remains undecided.
- No runtime changes or new dependencies.
- No container mutations.
- No coding-agent invocation.

Next: Lesson 7.1.2 - Containers, Images, Layers and Isolation.

## Lesson 7.1.2 - Containers, Images, Layers and Isolation

Date: 2026-12-17.

Status: Technical acceptance completed.

- Branch: feature/lesson-7.1.
- Baseline: 1fb52e6.
- Pinned GAD image: 12 filesystem layers.
- Initial experimental execution: exit 0.
- Restart persistence: EEXIST, expected exit 1.
- Fresh-container isolation: exit 0.
- PID 1 and loopback-only networking observed.
- No mounts or privileged execution.
- Docker CLI invocation failure distinguished from
  container process failure.
- Original image identity and layer count preserved.
- All experimental containers removed.
- Development GAD container untouched.
- No new dependencies or permanent runtime changes.
- No coding-agent invocation.

Next: Lesson 7.1.3 - Host-based versus Containerized QA Execution.

## Lesson 7.1.3 - Host-based versus Containerized QA Execution

Date: 2026-12-17.

Status: Technical acceptance completed.

- Branch: feature/lesson-7.1.
- Baseline: f62056e.
- Native and proposed containerized execution models compared.
- Windows runtime and three browser executable paths verified.
- Targeted regression: 67 passed, 5 skipped in 7.30 seconds.
- All five skip reasons accounted for.
- Platform-specific security comparison baseline established.
- Existing native execution retained.
- Containerized default regression remains planned.
- Containerized GAD remains conditional.
- Runner image selection remains pending.
- No new dependencies or permanent runtime changes.
- No container builds or coding-agent invocation.

Next: Lesson 7.1.4 - Runner Image Selection and Architecture Decision.

## Lesson 7.1.4 - Runner Image Selection and Architecture Decision

Date: 2026-12-17.

Status: Architecture decision completed.

- Branch: feature/lesson-7.1.
- Baseline: e09f6af.
- Official Playwright Python 1.65.3 Noble image selected.
- Version tag and Linux AMD64 manifest verified.
- AMD64 manifest digest recorded.
- ARM64 availability observed but not qualified.
- Custom glibc-based Linux image retained as fallback.
- Alpine rejected for browser compatibility.
- Native execution retained.
- Runtime compatibility remains subject to Lesson 7.2.
- Decision: docs/docker-runner-architecture.md.
- No image downloads, builds or runtime changes.
- No new dependencies or coding-agent invocation.

Next: Lesson 7.1.5 - Architecture Review and Acceptance.

## Lesson 7.1.5 - Architecture Review and Acceptance

Date: 2026-12-17.

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-7.1.
- Lesson baseline: aeb27b92.
- Pre-acceptance feature commit: 46d5825.
- Four preceding sublessons independently verified.
- Architecture and execution contract accepted.
- Official Playwright 1.65.3 Noble AMD64 image selected.
- Implementation order and security boundaries established.
- Default regression: 2580 passed, 5 skipped in 402.82 seconds.
- GAD browser matrix: 53 passed in 157.40 seconds.
- Total successful pre-merge regression executions: 2633.
- No unexpected failures.
- Dependency integrity, compilation and whitespace passed.
- Independent source and documentation review passed.
- Disposable GAD cleanup verified.
- DevOps repository remains unchanged.
- ARCH-008 remains open.
- No runner image built.
- No permanent runtime changes or new dependencies.
- No coding-agent invocation.

Next: Lesson 7.1 pull request, merge and post-merge acceptance.

## Lesson 7.1 - Final Integration Checkpoint

Date: 2026-12-17.

Status: Completed, merged and independently verified.

- Pull request: #75.
- Baseline commit:
  aeb27b92f6ca4bc1e95da4210fe3d819917874d3.
- Final feature commit:
  c434f550ffc8ed39006fdcec56c9f6612394c4d2.
- Merge commit:
  2792bb7d4e46820f3c6655d8f6e829ebe3b724ed.
- Regular merge preserving all five sublesson commits.
- Four changed files, 472 insertions, zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  f929bd3243c8e5675b0df1686a5061dd3b8c5c7a.
- Pre-merge default regression:
  2580 passed, 5 skipped in 402.82 seconds.
- Pre-merge GAD browser matrix:
  53 passed in 157.40 seconds.
- Post-merge parallel default regression:
  2580 passed, 5 skipped in 240.90 seconds.
- No unexpected failures.
- Architecture accepted for implementation.
- No permanent runtime changes or new dependencies.
- No coding-agent invocation.
- DevOps reference repository unchanged.
- ARCH-008 remains open.
- Feature branch cleanup follows this checkpoint.

Next: Lesson 7.2 - Reproducible QA Runner Image.

## Lesson 7.2.1 - Dockerfile Instructions and Build Lifecycle

Date: 2026-12-17.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.2.
- Baseline: 1fa95e5.
- Initial multi-stage Dockerfile created.
- Preliminary allowlist-based .dockerignore created.
- Pinned Playwright 1.65.3 Noble AMD64 base built.
- Initial base acquisition and extraction: 2113.4 seconds.
- Reported image size: 1047501404 bytes.
- Container Python: 3.12.3.
- Linux x86_64 architecture verified.
- Working directory: /workspace.
- Network-isolated execution passed with exit code 0.
- Native framework and requirements remain unchanged.
- Dependency, browser and build-context qualification pending.
- Full regression deferred to the lesson integration gate.
- No coding-agent invocation.

Next: Lesson 7.2.2 - Python and Playwright Provisioning.

## Lesson 7.2.2 - Python and Playwright Provisioning

Date: 2026-12-17.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.2.
- Baseline: c393cf4.
- Independent dependency stage established.
- Base image build cache successfully reused.
- Dependency build-context transfer: 980 bytes.
- Dependency installation: 144.1 seconds.
- All 46 pinned dependency versions verified.
- Dependency integrity passed.
- Playwright 1.65.3 verified.
- Chromium 159.0.8154.6 verified.
- Firefox 159.0 verified.
- WebKit 27.2 verified.
- Browser launch and HTML assertions: 3/3 passed.
- Network-isolated execution verified.
- All verification exit codes: 0.
- Runtime privilege and sandbox qualification deferred.
- Framework source not yet copied into the image.
- No new dependencies or coding-agent invocation.

Next: Lesson 7.2.3 - Build Context, Caching and Dependency Layers.

## Lesson 7.2.3 - Build Context, Caching and Dependency Layers

Date: 2026-12-17.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.2.
- Baseline: 9c703ae.
- Clean Git archive used for controlled build-context verification.
- 18 synthetic exclusion probes created.
- All 389 expected framework files present.
- No unexpected files in the image workspace.
- All 18 exclusion probes absent.
- Initial full build-context transfer: 3.06 MB.
- Source-only rebuild transfer: 66.55 kB.
- Base and dependency cache reuse verified.
- Modified source content verified.
- Eight filesystem layers independently compared.
- Seven unchanged layers and one changed source layer.
- Initial layer-comparison script corrected and reverified.
- Arbitrary untracked files in permitted directories remain
  outside the current exclusion guarantee.
- No permanent framework or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.2.4 - Image Pinning and Reproducibility.

## Lesson 7.2.4 - Image Pinning and Reproducibility

Date: 2026-12-17.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.2.
- Verified source revision: cc00de6.
- Immutable Playwright Noble AMD64 base digest preserved.
- Clean Git snapshot used for both builds.
- Git revision recorded in image metadata.
- Cached build: 3.95 seconds.
- Cache-disabled build: 77.21 seconds.
- Cached build approximately 19.5 times faster.
- Reported image sizes: 1118820722 and 1118819997 bytes.
- All 389 source file contents independently reconciled.
- Source fingerprint:
  4d851d27bb428a1952c28f561c2e9cd8ffe56e375af58231f703025aba3a001c.
- Python 3.12.3 and Linux AMD64 verified.
- All 46 required dependency versions verified in both images.
- 52 installed Python distributions in each image.
- Package name/version fingerprint:
  f6e34fb069e2fa385361b16d85a0c8c356f358ac7b57e5f9ecd6f08b0c723c79.
- Dependency integrity passed for both images.
- Browser launch and rendering verification: 6/6 passed.
- Functional reproducibility demonstrated within tested scope.
- Byte-identical image and package artifact reproducibility
  not established.
- No permanent framework or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.2.5 - Runner Image Verification and Integration.

## Lesson 7.2.5 - Runner Image Verification and Integration

Date: 2026-12-17.

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-7.2.
- Lesson baseline: 1fa95e5.
- Runner integration candidate: c60e510.
- Clean committed-source image build passed.
- Container default collection: 2585 tests in 2.40 seconds.
- Representative container regression:
  23/23 in 18.85 seconds.
- Repeated container regression:
  23/23 in 15.87 seconds.
- Native default regression:
  2580 passed, 5 skipped in 160.37 seconds.
- Native GAD browser matrix:
  53/53 in 135.40 seconds.
- All regression and collection exit codes: 0.
- Dependency integrity and compilation passed.
- Preliminary runner documentation created.
- Native execution contracts preserved.
- Full container regression qualification remains in Lesson 7.5.
- No core framework or dependency changes.
- No coding-agent invocation.
- ARCH-008 remains open.

Next: Lesson 7.2 pull request, merge and post-merge acceptance.

## Lesson 7.2 - Final Integration Checkpoint

Date: 2026-12-17.

Status: Completed, merged and independently verified.

- Pull request: #76.
- Baseline commit:
  1fa95e5993b1110da61d0ae8c9f4b4b7bcf0784d.
- Final feature commit:
  b11114a2deef4b1ae996e0125a305d72c1030594.
- Merge commit:
  44d0722940946ee6adf02d3893030cad1defd0c6.
- Regular merge preserving five sublesson commits
  and one documentation correction.
- Five changed files, 274 insertions, three deletions.
- Independent remote merge verification passed.
- Verified identical feature and merge tree:
  ac8a981f640f2be59dafc1a1c80a6823498632b3.
- Native pre-merge default regression:
  2580 passed, 5 skipped in 160.37 seconds.
- Native GAD regression:
  53 passed in 135.40 seconds.
- Native post-merge default regression:
  2580 passed, 5 skipped in 152.89 seconds.
- Container representative regression:
  46 successful executions across two runs.
- Default container collection: 2585 tests.
- Total successful regression executions: 5259.
- All regression exit codes: 0.
- Reproducible runner image preliminarily qualified.
- No core framework or dependency changes.
- DevOps reference repository unchanged.
- No coding-agent invocation.
- ARCH-008 remains open.
- Full container regression qualification remains in Lesson 7.5.

Next: Lesson 7.3 - Container Networking and Orchestration.

## Lesson 7.3.1 - Bridge Networking, DNS and Port Publishing

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.3.
- Baseline: 2324cdb.
- Existing runner image reused without rebuilding.
- Same-network DNS and HTTP connectivity verified.
- Cross-network DNS isolation verified.
- Direct cross-network TCP connection blocked by timeout.
- Both container probe exit codes: 0.
- Dynamic loopback port publishing verified.
- Host HTTP response: 200.
- Experimental resource cleanup completed.
- Original Docker network inventory restored.
- Networking documentation created.
- No runtime or dependency changes.
- No coding-agent invocation.
- Full regression deferred to the lesson integration gate.

Next: Lesson 7.3.2 - Host and Container Loopback Boundaries.

## Lesson 7.3.2 - Host and Container Loopback Boundaries

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.3.
- Baseline: 138aa19.
- Container-local loopback HTTP connectivity verified.
- Peer-container DNS resolution verified.
- Two expected peer TCP connection refusals verified.
- Expected host RemoteDisconnected verified.
- Controlled application binding comparison completed.
- Original network and published host port preserved
  across the comparison.
- Peer and host HTTP connectivity restored.
- All four Python probe exit codes: 0.
- Experimental resources removed.
- Networking documentation extended.
- No runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.3.3 - Compose Orchestration and Health Checks.

## Lesson 7.3.3 - Compose Orchestration and Health Checks

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.3.
- Baseline: 63699ef.
- Docker Compose 2.40.3-desktop.1 verified.
- Existing GAD configuration reviewed read-only.
- Disposable two-service Compose experiment completed.
- Configuration validation exit code: 0.
- Two expected initialization health-check failures.
- Successful health check preceded probe startup.
- Probe and Compose exit codes: 0.
- Synthetic service shutdown exit code: 137.
- Docker OOMKilled false.
- Graceful synthetic shutdown not established.
- Independent up --wait verification passed in 16 seconds.
- Application running and healthy after readiness.
- Experimental Compose resources removed.
- Existing GAD development container preserved.
- No permanent runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.3.4 - GAD Topology and Ownership Constraints.

## Lesson 7.3.4 - GAD Topology and Ownership Constraints

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.3.
- Baseline: 8fb6318.
- Existing GAD ownership implementation reviewed.
- Native Docker authority verified.
- Containerized Docker access refused as expected.
- Docker CLI and default socket absent from runner.
- Authenticated transport policy checks: 5/5.
- Native GAD lifecycle checks: 7/7.
- All four probe exit codes: 0.
- Disposable container and recovery record removed.
- Development container preserved.
- Native-host sequential GAD topology retained.
- Containerized GAD remains unqualified.
- Existing security and ownership contracts preserved.
- No runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.3.5 - Networking Failure Investigation and Acceptance.

## Lesson 7.3.5 - Networking Failure Investigation and Acceptance

Date: 2026-12-18.

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-7.3.
- Lesson baseline: 2324cdb.
- Tested feature revision: c52024e.
- Controlled Compose readiness failure reproduced.
- Expected Compose exit code: 1.
- Unhealthy dependency prevented probe execution.
- Endpoint diagnostic checks completed successfully.
- Diagnostic probe exit code: 0.
- Configuration-only network exposure checks passed.
- Experimental resources and files removed.
- Development container preserved.
- Dependency integrity and compilation passed.
- Git whitespace validation passed.
- Native parallel default regression:
  2580 passed, 5 skipped in 159.91 seconds.
- Native sequential GAD browser matrix:
  53 passed in 134.66 seconds.
- Total pre-merge regression: 2633 passed, 5 skipped.
- Total regression duration: 294.57 seconds.
- Both regression exit codes: 0.
- Platform-specific skip reasons reconciled.
- No unexpected failures.
- Native-host sequential GAD retained.
- Containerized GAD remains unqualified.
- No runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.3 pull request, merge and post-merge acceptance.

## Lesson 7.3 - Final Integration Checkpoint

Date: 2026-12-18.

Status: Completed, merged and independently verified.

- Pull request: #77.
- Baseline commit:
  2324cdb71ff05d6d1b4bbd5585a39589b2edf032.
- Final feature commit:
  dd7408d48cce48e04153369414a4608bc137c584.
- Merge commit:
  01157a80071f076483474e3c82dfdc87a431562e.
- Regular merge preserving all five sublesson commits.
- Three changed files, 368 insertions, zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  9e9a4d762486a8a39eb9e487fa0a42d9db4da590.
- Pre-merge parallel default regression:
  2580 passed, 5 skipped in 159.91 seconds.
- Pre-merge sequential GAD browser matrix:
  53 passed in 134.66 seconds.
- Post-merge sequential default regression:
  2580 passed, 5 skipped in 264.37 seconds.
- Total successful regression executions: 5213.
- Total platform-dependent skipped executions: 10.
- Total regression duration: 558.94 seconds.
- All regression exit codes: 0.
- No unexpected failures.
- Networking and orchestration acceptance completed.
- Native-host sequential GAD retained.
- Containerized GAD remains unqualified.
- Graceful synthetic service shutdown not established.
- Existing ownership and security contracts preserved.
- No runtime or dependency changes.
- No coding-agent invocation.
- ARCH-008 remains open.
- Feature branch cleanup follows this checkpoint.

Next: Lesson 7.4 - Storage, Configuration and Security.

## Lesson 7.4.1 - Bind Mounts, Volumes and Ephemeral Storage

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.4.
- Baseline: ea551e6.
- Existing Linux AMD64 runner image reused.
- Four storage mechanisms verified.
- Container restart and removal behavior verified.
- Bind-mounted data independently verified from Windows.
- Read-only mount negative checks: 4/4.
- All four Python verification exit codes: 0.
- Experimental containers, volume and directory removed.
- Existing GAD development container preserved.
- Storage strategy documented.
- No runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.4.2 - Configuration Injection and Secret Handling.

## Lesson 7.4.2 - Configuration Injection and Secret Handling

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.4.
- Baseline: d3b6605.
- Environment injection metadata exposure demonstrated.
- Mounted credential absent from environment metadata.
- Configuration precedence verified.
- Existing credential loading and redaction verified.
- Credential precedence and rejection checks: 3/3.
- Original runner configuration checks: 3/3.
- Image metadata and history sentinel checks passed.
- All four Python verification exit codes: 0.
- Experimental containers and temporary files removed.
- Existing GAD development container preserved.
- No runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.4.3 - Non-Root Execution and Privilege Boundaries.

## Lesson 7.4.3 - Non-Root Execution and Privilege Boundaries

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.4.
- Baseline: 2eb328e.
- Root and pwuser identity probes passed.
- Workspace and temporary storage permissions verified.
- Docker socket absent in both modes.
- Effective and bounding capabilities reduced to zero.
- No-new-privileges and seccomp filtering verified.
- Three browser engines launched successfully as pwuser.
- Chromium sandbox launch limitation reproduced.
- User namespace creation rejected.
- Restricted non-root Playwright regression:
  18 passed in 15.87 seconds.
- Full non-root regression remains unqualified.
- Existing runner architecture retained.
- No runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.4.4 - Safe Report Persistence and Retention.

## Lesson 7.4.4 - Safe Report Persistence and Retention

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.4.
- Baseline: e647119.
- Restricted non-root report publication verified.
- Sequential and parallel volume-backed reports published.
- Manifest versions 1 and 2 verified.
- Report identities, permissions and digests verified.
- Seven-day retention boundary verified.
- Two expired reports safely removed.
- Incomplete publication preserved.
- Windows-backed bind mount publication verified.
- Independent Windows report inspection passed.
- Different Linux user access rejected.
- Read-only publication failure safely isolated.
- Total targeted Pytest executions: 5 passed.
- All four Pytest exit codes: 0.
- Experimental containers, volume and directory removed.
- Existing GAD development container preserved.
- No runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.4.5 - Security Verification and Integration.

## Lesson 7.4.5 - Security Verification and Integration

Date: 2026-12-18.

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-7.4.
- Lesson baseline: ea551e6.
- Tested feature revision: 2fa5b13.
- Security runner build successful.
- Build-context exclusion probes: 6/6.
- Framework files inspected: 392.
- Synthetic sentinel exclusion verified.
- Image revision label verified.
- Container security regression:
  238 passed, 1 skipped in 54.72 seconds.
- Authenticated browser security:
  3 passed, 1 skipped in 10.63 seconds.
- Windows junction skip independently confirmed.
- Dependency integrity and compilation passed.
- Native parallel default regression:
  2580 passed, 5 skipped in 195.30 seconds.
- Native sequential GAD browser matrix:
  53 passed in 194.70 seconds.
- Total pre-merge regression: 2633 passed, 5 skipped.
- Total native regression duration: 390.00 seconds.
- All regression exit codes: 0.
- No unexpected failures.
- Experimental resources removed.
- Existing security and ownership contracts preserved.
- Remaining qualification limitations documented.
- No runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.4 pull request, merge and post-merge acceptance.

## Lesson 7.4 - Final Integration Checkpoint

Date: 2026-12-18.

Status: Completed, merged and independently verified.

- Pull request: #78.
- Baseline commit:
  ea551e6332b31ffb73d5d276ed044ddd20d20af0.
- Final feature commit:
  c864a2ca2bbf5930c555edac25f65aee3202813b.
- Merge commit:
  47cb9211cc726279a2612a98e7a01f7859131427.
- Regular merge preserving all five sublesson commits.
- Four changed files, 563 insertions, two deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  962c099e7719a10d26c7c0e624b7dfa874502b00.
- Pre-merge parallel default regression:
  2580 passed, 5 skipped in 195.30 seconds.
- Pre-merge sequential GAD browser matrix:
  53 passed in 194.70 seconds.
- Post-merge sequential default regression:
  2580 passed, 5 skipped in 323.89 seconds.
- Total successful native regression executions: 5213.
- Total platform-dependent skipped executions: 10.
- Total native regression duration: 713.89 seconds.
- All regression exit codes: 0.
- No unexpected failures.
- Storage, configuration and security acceptance completed.
- Existing Chapter 6 security contracts preserved.
- Remaining runner qualification limitations documented.
- Native-host sequential GAD retained.
- No runtime or dependency changes.
- No coding-agent invocation.
- ARCH-008 remains open.
- Feature branch cleanup follows this checkpoint.

Next: Lesson 7.5 - Containerized Regression Execution.

## Lesson 7.5.1 - Default Sequential Regression

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.5.
- Baseline: 20c9e42.
- Clean committed-source runner build passed.
- Build duration: 3.0 seconds.
- Image revision verified.
- Linux AMD64, Python 3.12.3 and Playwright 1.65.3.
- Dependency integrity passed.
- Default collection: 2585 tests in 2.70 seconds.
- Container sequential regression:
  2584 passed, 1 skipped in 180.64 seconds.
- Expected Windows junction skip.
- Collection and regression exit codes: 0.
- Container OOMKilled: false.
- No unexpected failures.
- Regression qualification register created.
- No runtime or dependency changes.
- No coding-agent invocation.
- Parallel and parity qualification pending.

Next: Lesson 7.5.2 - Parallel Execution and Resource Budgets.

## Lesson 7.5.2 - Parallel Execution and Resource Budgets

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.5.
- Baseline: d37071e.
- Existing runner image reused.
- Two xdist workers with load scheduling.
- CPU ceiling: 2 CPU equivalents.
- Memory ceiling: 3 GiB.
- Additional swap disabled.
- Private shared memory: 512 MiB.
- Effective cgroup limits independently verified.
- Parallel regression:
  2584 passed, 1 skipped in 130.34 seconds.
- Expected Windows junction skip.
- Exit codes: 0.
- OOMKilled: false.
- Sequential and parallel outcomes identical.
- Observed regression duration reduction: 27.8 percent.
- No unexpected failures.
- No runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.5.3 - Browser Matrix Qualification.

## Lesson 7.5.3 - Browser Matrix Qualification

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.5.
- Baseline: 6a9836f.
- Existing runner reused.
- Ten Playwright modules selected.
- Collection: 181 tests in 0.26 seconds.
- Chromium, Firefox and WebKit: 56 executions each.
- Five fixed Chromium lifecycle scenarios.
- Eight browser-independent dataset scenarios.
- Sequential browser regression:
  181 passed, 1 warning in 115.10 seconds.
- No failures or skips.
- Collection and regression exit codes: 0.
- OOMKilled: false.
- Historical WebKit Set-Cookie inspection warning reproduced.
- Existing security and behavioral assertions preserved.
- No runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.5.4 - Conditional GAD Execution Qualification.

## Lesson 7.5.4 - Conditional GAD Execution Qualification

Date: 2026-12-18.

Status: Local acceptance completed within recorded scope.

- Branch: feature/lesson-7.5.
- Baseline: 030b46a.
- Runner Docker CLI and socket absence reconfirmed.
- Isolation verification exit code: 0.
- Native-host sequential GAD retained.
- Native GAD regression exit code: 0.
- Subsequent three-browser collection:
  53 tests in 0.06 seconds.
- Collection exit code: 0.
- Original Docker container inventory unchanged.
- Two historical recovery records preserved.
- Recovery inspections: 2/2 passed.
- No corresponding containers found.
- No new recovery records.
- Detailed regression counts and duration unavailable
  because the terminal output was cleared.
- Exact GAD regression results will be reconfirmed
  during Lesson 7.5.6.
- Containerized GAD remains unqualified.
- No runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.5.5 - Host versus Container Regression Parity.

## Lesson 7.5.5 - Host versus Container Regression Parity

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.5.
- Baseline: 62173c5.
- Native and container collection: 2585 identities each.
- Case-sensitive collection differences: 0.
- All six distinct platform-specific skip scenarios reconciled.
- Native targeted regression:
  67 passed, 5 skipped in 6.12 seconds.
- Container targeted regression:
  71 passed, 1 skipped in 2.76 seconds.
- Both successful regression exit codes: 0.
- Both successful reporting probes passed.
- Two controlled assertion failures verified.
- Both controlled pytest exit codes: 1.
- Both controlled failure reporting probes passed.
- Version 2 publications and artifact digests verified.
- Coverage and report completeness verified.
- Test outcomes and publication outcomes remain independent.
- No unexpected failures.
- No permanent runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.5.6 - Runner Qualification and Acceptance.

## Lesson 7.5.6 - Runner Qualification and Acceptance

Date: 2026-12-18.

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-7.5.
- Lesson baseline: 20c9e42.
- Tested feature revision: 302a47f.
- Five preceding sublessons independently verified.
- Native and container dependency integrity passed.
- Native and container Python compilation passed.
- Git whitespace validation passed.
- Native parallel regression:
  2580 passed, 5 skipped in 142.50 seconds.
- Container parallel regression:
  2584 passed, 1 skipped in 129.52 seconds.
- Native sequential GAD browser matrix:
  53 passed in 148.43 seconds.
- Total pre-merge regression:
  5217 passed, 6 expected skips.
- Total regression duration: 420.45 seconds.
- All regression exit codes: 0.
- Container OOMKilled: false.
- Detailed GAD regression evidence reconfirmed.
- Original container and recovery inventories preserved.
- Supported runner execution modes documented.
- README and runner documentation updated.
- No unexpected failures.
- No runtime, dependency or test modifications.
- No coding-agent invocation.
- ARCH-008 remains open.

Next: Lesson 7.5 pull request, merge and post-merge acceptance.

## Lesson 7.5 - Final Integration Checkpoint

Date: 2026-12-18.

Status: Completed, merged and independently verified.

- Pull request: #79.
- Baseline commit:
  20c9e425fff8370bf5fbbe81f92dfdb12a938d74.
- Final feature commit:
  0ec702333be81990d7d6cbe80489f0e5bb4380e5.
- Merge commit:
  c66af5bea929ff135623b707a5d548fa22f5e53f.
- Regular merge preserving all six sublesson commits.
- Four changed files, 511 insertions and 7 deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  8110f4c541e8c5c76f124ce09c00f7cfbea2110e.
- Pre-merge native parallel regression:
  2580 passed, 5 skipped in 142.50 seconds.
- Pre-merge container parallel regression:
  2584 passed, 1 skipped in 129.52 seconds.
- Pre-merge native GAD browser matrix:
  53 passed in 148.43 seconds.
- Post-merge native parallel regression:
  2580 passed, 5 skipped in 156.89 seconds.
- Total successful integration executions: 7797.
- Total expected skipped executions: 11.
- Total integration regression duration: 577.34 seconds.
- All regression exit codes: 0.
- No unexpected failures.
- Linux AMD64 sequential and parallel regression qualified.
- Synthetic cross-browser container execution qualified.
- Native and container regression parity established.
- Native-host sequential GAD retained.
- Existing ownership and security contracts preserved.
- No runtime, dependency or test modifications.
- No coding-agent invocation.
- ARCH-008 remains open.
- Feature branch cleanup follows this checkpoint.

Next: Lesson 7.6 - Image Security and Troubleshooting.

## Lesson 7.6.1 - Image Inspection and Dependency Provenance

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.6.
- Baseline: 356ec96.
- Existing Lesson 7.5 runner identified by full image ID.
- Five historical base layers matched.
- Build history verification passed for both images.
- Historical dependency layers differ.
- Initial requirements Git blob mismatch reproduced.
- CRLF conversion independently established as root cause.
- Archive file identity and normalized Git blob verified.
- All 46 pinned requirements matched in both images.
- 52 installed Python distributions per image.
- 508 installed system packages per image.
- Python and system inventory fingerprints matched.
- Browser executable presence checks: 6/6 passed.
- Dependency integrity checks: 2/2 passed.
- Both final inventory inspection exit codes: 0.
- Dependency name/version inventory equivalence accepted.
- Formal provenance attestation and byte-identical
  reproducibility remain unverified.
- Security register: docs/docker-image-security.md.
- No image rebuild, runtime or dependency changes.
- No coding-agent invocation.

Next: Lesson 7.6.2 - Vulnerability Scanning.

## Lesson 7.6.2 - Vulnerability Scanning

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.6.
- Baseline: 6069627.
- Official portable Trivy 0.77.0 acquired.
- Release archive SHA-256 verification passed.
- DevOps scanning pattern reviewed read-only.
- Isolated vulnerability database acquisition passed.
- Database schema 2 and freshness verified.
- Exact Lesson 7.6.1 runner image scanned.
- Scan duration: 71.79 seconds.
- Scan execution exit code: 0.
- Structured report schema 2 and image identity verified.
- Total vulnerability findings: 1090.
- Critical: 0; high: 14; medium: 1019; low: 57.
- Ubuntu: 1087; Python: 3; Node.js: 0 findings.
- OS package count: 508.
- Runtime Python inventory coverage: 52/52.
- Python scanner records: 89.
- Additional name/version pairs: 14.
- Repeated package records: 23.
- Database fingerprint unchanged after scanning.
- Third-party SBOM detection limitations documented.
- Vulnerability applicability and security policy pending.
- Raw report and scanner retained outside the repository.
- No runtime, framework dependency or test changes.
- No coding-agent invocation.

Next: Lesson 7.6.3 - Vulnerability Classification and Scan Policy.

## Lesson 7.6.3 - Vulnerability Classification and Scan Policy

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.6.
- Baseline: 701e605.
- Five distinct high-severity vulnerability identifiers
  investigated across 14 scanner records.
- Official Ubuntu and Python advisories reviewed.
- All 13 affected OS package versions independently verified.
- GStreamer ESM fix availability established.
- Setuptools SBOM-derived discrepancy investigated.
- Embedded setuptools wheel versions identified.
- Both setuptools 70.3.0 scanner layer records associated
  with historical base layers.
- Seven SBOM metadata files inspected.
- Older affected executable component not located.
- Setuptools finding remains unresolved.
- Explicit vulnerability and exception policy established.
- Database freshness check passed at 5.03 hours.
- Critical-only control: zero findings, exit code 0.
- High/Critical gate: 14 findings, exit code 42.
- Missing-image scan: exit code 1, no report.
- Original discovery report integrity preserved.
- Security risk tracked in GitHub issue #80 (SEC-IMG-001).
- Strict security acceptance blocked.
- Existing functional qualification scope retained.
- Automated CI enforcement deferred to Chapter 8.
- No package upgrade, image rebuild or approved exception.
- No runtime changes or coding-agent invocation.

Next: Lesson 7.6.4 - Container Failure Investigation.

## Lesson 7.6.4 - Container Failure Investigation

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.6.
- Baseline: d87c019.
- Existing qualified runner reused.
- Ownership-aware experimental cleanup established.
- Invalid entrypoint failure reproduced.
- Startup operation exit code: 1.
- Startup container process exit code: 127.
- Explicit process failure verified with exit code 7.
- Execution deadline and forced termination verified.
- Docker stop exit code: 0.
- Forced termination process exit: 137, OOMKilled false.
- Controlled memory exhaustion reproduced.
- Effective memory ceiling: 64 MiB, zero additional swap.
- OOM process exit: 137, OOMKilled true.
- Chromium control launch and page assertion passed.
- Chromium version: 159.0.8154.6.
- Missing browser executable failure reproduced.
- Browser control exit code: 0.
- Browser failure exit code: 1.
- Both browser experiments: OOMKilled false.
- Six owned experimental containers removed.
- Original container inventory preserved.
- No unexpected failures.
- Issue #80 remains open.
- No runtime, dependency or framework test changes.
- No coding-agent invocation.

Next: Lesson 7.6.5 - Cleanup, Recovery and Security Acceptance.

## Lesson 7.6.5 - Cleanup, Recovery and Security Acceptance

Date: 2026-12-18.

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-7.6.
- Lesson baseline: 356ec96.
- Tested feature revision: e94ae65.
- Four preceding sublessons independently verified.
- Abrupt controller termination reproduced with exit 23.
- Independent recovery ownership verification passed.
- Owned interrupted container recovered.
- Synthetic recovery record and directory removed.
- Controlled pytest failure: one expected failure in 0.04s.
- Controlled test exit code: 1, OOMKilled false.
- Runtime source equivalence with existing image verified.
- Native and container dependency integrity passed.
- Native and container compilation passed.
- Native parallel regression:
  2580 passed, 5 skipped in 154.87 seconds.
- Container parallel regression:
  2584 passed, 1 skipped in 146.52 seconds.
- Native sequential GAD browser matrix:
  53 passed in 147.41 seconds.
- Total regression: 5217 passed, 6 expected skips.
- Total regression duration: 448.80 seconds.
- All regression exit codes: zero.
- Container regression OOMKilled: false.
- Original container inventory preserved.
- Six historical recovery record identities and
  SHA-256 fingerprints unchanged.
- Scanner database and report fingerprints reconfirmed.
- Owned temporary scanner directory removed.
- README and runner documentation updated.
- No unexpected failures.
- Security assessment procedures verified.
- Strict image security acceptance blocked under issue #80.
- No approved vulnerability exceptions.
- No runtime, dependency or test changes.
- No coding-agent invocation.
- ARCH-008 remains open.

Next: Lesson 7.6 pull request, merge and post-merge acceptance.

## Lesson 7.6 - Final Integration Checkpoint

Date: 2026-12-18.

Status: Completed, merged and independently verified.

- Pull request: #81.
- Baseline commit:
  356ec968d28a871e00f714800582722627069048.
- Final feature commit:
  b0be712b58053ceddbc30ffc31df2cd70deb8310.
- Merge commit:
  703f24a5a70fc389695d9035e39bb78ff60612cb.
- Regular merge preserving all five sublesson commits.
- Four changed files, 804 insertions and one deletion.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Feature and merged tree hashes identical.
- Verified tree:
  1dfb2077e2aba712babc6dbf438de17db034df94.
- Pre-merge native parallel regression:
  2580 passed, 5 skipped in 154.87 seconds.
- Pre-merge container parallel regression:
  2584 passed, 1 skipped in 146.52 seconds.
- Pre-merge native GAD browser matrix:
  53 passed in 147.41 seconds.
- Post-merge native parallel regression:
  2580 passed, 5 skipped in 163.37 seconds.
- Total successful integration executions: 7797.
- Total expected skipped executions: 11.
- Total integration regression duration: 612.17 seconds.
- No unexpected regression failures.
- Image inspection and dependency inventory verified.
- Vulnerability scanning and classification completed.
- Strict security policy behaviour verified.
- Container failure diagnostics and recovery verified.
- Existing resource ownership contracts preserved.
- Functional regression qualification retained.
- Unconditional image security acceptance blocked.
- Issue #80 (SEC-IMG-001) remains open.
- No approved vulnerability exceptions.
- No runtime, dependency or test modifications.
- No image rebuild or coding-agent invocation.
- ARCH-008 remains open.
- Feature branch cleanup follows this checkpoint.

Next: Lesson 7.7 - Final Integration and CI/CD Handoff.

## Lesson 7.7.1 - Requirements and Architecture Reconciliation

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.7.
- Baseline:
  fd74b495332ad705f1a50f58d9f33199eb1ac70e.
- Local and remote baseline identities matched.
- Initial working tree clean.
- Independent source change reconciliation passed.
- Chapter 7 change inventory: 13 files,
  3736 insertions and zero deletions.
- Existing runtime, tests and pinned dependencies unchanged.
- Chapter 7 requirements reconciled.
- Chapter 6 architecture contracts preserved.
- Historical functional qualification retained.
- Acceptance register: docs/chapter-7-acceptance.md.
- Outstanding issues #64, #65, #69 and #80 retained.
- Unconditional image security acceptance blocked.
- No approved vulnerability exceptions.
- ARCH-008 remains open.
- Final Chapter 7 acceptance gates established.
- GitHub Actions implementation deferred to Chapter 8.
- No runtime changes, image rebuild or coding-agent
  invocation.

Next: Lesson 7.7.2 - Reproducible Clean-Build Verification.

## Lesson 7.7.2 - Reproducible Clean-Build Verification

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.7.
- Source revision:
  ed0cdbb054fd6c3558df0d306edab68796d535a5.
- Independent clean checkout verified.
- Committed source integrity: 397/397 files.
- Raw Git blob mismatches: zero.
- Cache-disabled clean build passed in 45.67 seconds.
- Clean image ID:
  sha256:e5a85c83b0dfcbd317e3eb3fc7582b2cec4a3aade0c5bb4bd5587a7236c0888f.
- Image source revision and platform verified.
- Five historical base layers matched.
- Python and OS dependency inventories equivalent.
- All 46 pinned requirements verified.
- Dependency integrity passed.
- Runtime source equivalence: 360/360 files.
- Native and container collection: 2585 identities each.
- Collection differences: zero.
- Browser startup and page assertions: 3/3 passed.
- All verification exit codes: zero.
- Original container inventory preserved.
- Previous runner preserved.
- Owned temporary build directory removed.
- Clean runner retained for Lesson 7.7.3.
- No runtime, dependency or test modifications.
- No coding-agent invocation.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 7.7.3 - Full Regression and Security Acceptance.

## Lesson 7.7.3 - Full Regression and Security Acceptance

Date: 2026-12-18.

Status: Local technical verification completed.
Functional acceptance passed; unconditional image
security acceptance blocked.

- Branch: feature/lesson-7.7.
- Baseline: 5d03d5c.
- Clean runner image identity verified.
- Native and container dependency integrity passed.
- Native and container compilation passed.
- Native parallel regression:
  2580 passed, 5 skipped in 159.97 seconds.
- Clean container parallel regression:
  2584 passed, 1 skipped in 136.94 seconds.
- Native sequential GAD matrix:
  53 passed in 141.85 seconds.
- Total regression: 5217 passed, 6 expected skips.
- Total regression duration: 438.76 seconds.
- All regression exit codes: zero.
- Container OOMKilled: false.
- Trivy 0.77.0 acquisition and integrity verified.
- Fresh database acquisition and freshness verified.
- Database fingerprint matched Lesson 7.6.
- Exact clean runner vulnerability scan passed
  as a discovery procedure in 72.31 seconds.
- Vulnerability records: 1090.
- Critical: 0; high: 14; medium: 1019; low: 57.
- Historical severity and ecosystem counts matched.
- Five historical high-severity identifiers reproduced.
- Strict security gate exit code: 42.
- Blocking finding reconciliation differences: zero.
- Final security evidence integrity passed.
- Original container and recovery inventories preserved.
- Owned temporary scanner artifacts removed.
- Both runner images retained.
- Unconditional image security acceptance blocked.
- Issue #80 and ARCH-008 remain open.
- No approved vulnerability exceptions.
- No runtime, dependency or test modifications.
- No coding-agent invocation.

Next: Lesson 7.7.4 - Supported Execution Mode Matrix.

## Lesson 7.7.4 - Supported Execution Mode Matrix

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.7.
- Baseline: ea69b12.
- Supported execution environments reconciled.
- Historical and current runner qualifications distinguished.
- Native and container browser matrix documented.
- Qualified parallel resource budget documented.
- Platform-specific skip reconciliation retained.
- Reporting and security applicability documented.
- Unsupported and deferred execution modes retained.
- Acceptance register and README updated.
- Unconditional image security acceptance blocked.
- Issue #80 and ARCH-008 remain open.
- No runtime, dependency or test modifications.
- No additional regression or coding-agent invocation.

Next: Lesson 7.7.5 - GitHub Actions Readiness Contract.

## Lesson 7.7.5 - GitHub Actions Readiness Contract

Date: 2026-12-18.

Status: Local technical acceptance completed.

- Branch: feature/lesson-7.7.
- Baseline: dfbcae9.
- CI/CD contract: docs/github-actions-readiness.md.
- Existing execution and reporting contracts reviewed.
- DevOps Jenkinsfile reviewed read-only.
- Regression entry points and resource budgets retained.
- Hosted execution qualification requirements documented.
- Image scanning and strict gate semantics documented.
- Safe artifact handling and retention requirements retained.
- CI trust and permission boundaries defined.
- Chapter 7 acceptance register updated.
- No GitHub Actions workflows introduced.
- No registry publication or GitOps writeback.
- Issue #80 and ARCH-008 remain open.
- No runtime, dependency or test modifications.
- No additional regression or coding-agent invocation.

Next: Lesson 7.7.6 - Final Integration and Chapter 7 Closure.

## Lesson 7.7.6 - Final Integration and Chapter 7 Closure

Date: 2026-12-18.

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-7.7.
- Lesson baseline: fd74b49.
- Verified pre-acceptance revision: 81ab81e.
- Five preceding sublessons independently verified.
- Local and remote feature branches synchronized.
- Final source change inventory reconciled.
- Runtime source comparison exit code: zero.
- Documentation references: 16/16 valid.
- Git whitespace validation passed.
- Mandatory full regression completed in 7.7.3.
- Total pre-merge regression: 5217 passed, 6 expected skips.
- Total regression duration: 438.76 seconds.
- No unexpected regression failures.
- Clean runner functionally qualified.
- Strict image security gate verified with exit code 42.
- Unconditional image security acceptance blocked.
- Issue #80 and ARCH-008 remain open.
- No approved vulnerability exceptions.
- Chapter 8 readiness contract established.
- No runtime, dependency or test modifications.
- No GitHub Actions workflows introduced.
- No coding-agent invocation.

Next: Lesson 7.7 pull request, merge and post-merge acceptance.


## Lesson 7.7 - Final Integration Checkpoint

Date: 2026-12-18.

Status: Completed, merged and independently verified.

- Pull request: #82.
- Baseline commit:
  fd74b495332ad705f1a50f58d9f33199eb1ac70e.
- Final feature commit:
  3eb71188e141f49a9a3599635aa5fc73ce17793d.
- Merge commit:
  baeac87c30f2b204f9cf99791640ce705affd841.
- Regular merge preserving six sublesson commits.
- Four documentation files changed.
- 1140 insertions, zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Verified identical feature and merge tree:
  40d77b8357d2b69f7a33b37499757a40f98e2e20.
- Post-merge source differences: zero.
- Pre-merge native regression: 2580 passed, 5 skipped.
- Pre-merge container regression: 2584 passed, 1 skipped.
- Native sequential GAD: 53 passed.
- No unexpected regression failures.
- Duplicate post-merge regression omitted with explicit
  user approval under the risk-based regression policy.
- Functional container qualification remains valid.
- Image security acceptance and promotion remain blocked.
- Issue #80 and ARCH-008 remain open.
- No vulnerability exceptions approved.
- No coding-agent invocation.
- No GitHub Actions workflows introduced.

Chapter 7 is complete within its documented functional
and security acceptance boundaries.

Next: Chapter 8 - CI/CD.

## Chapter 8 - Planning Checkpoint

Date: 2026-12-18.

Status: Curriculum approved; implementation not started.

- Baseline: 4b45cce.
- Local and remote main identities matched.
- Initial working tree clean.
- Chapter 7 acceptance retained.
- Planned lessons: 7.
- Planned sublessons: 36.
- Completed sublessons: 0.
- CI/CD readiness contract reviewed.
- Risk-based regression policy retained.
- No executable changes.
- No additional regression required.
- No coding-agent invocation.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.1.1 - Existing CI/CD Infrastructure Inventory.

## Lesson 8.1.1 - Existing CI/CD Infrastructure Inventory

Date: 2026-12-18.

Status: Local acceptance completed.

- Branch: feature/lesson-8.1.
- Baseline: 860a1b7.
- Initial working tree clean.
- Independent remote repository inventory completed.
- No existing workflows or workflow runs.
- No main branch protection enabled.
- No repository rulesets returned.
- Existing execution interfaces reviewed.
- Dockerfile and pytest discovery verified.
- Repository Actions settings inspected read-only.
- DevOps Jenkinsfile reviewed read-only.
- CI/CD inventory: docs/ci-cd-architecture.md.
- Hosted execution remains unqualified.
- No repository settings changes.
- No runtime, test or dependency changes.
- No additional regression required.
- No coding-agent invocation.

Next: Lesson 8.1.2 - Workflow Lifecycle, Events, Jobs and Runners.

## Lesson 8.1.2 - Workflow Lifecycle, Events, Jobs and Runners

Date: 2026-12-18.

Status: Local acceptance completed.

- Branch: feature/lesson-8.1.
- Baseline: 80c9ffe.
- Workflow lifecycle and event semantics reviewed.
- Job dependencies and runner isolation reviewed.
- Jenkins and GitHub Actions concepts reconciled.
- Manual dispatch availability constraint identified.
- Cross-job resource isolation documented.
- Failure propagation principles established.
- Official GitHub documentation reviewed.
- No executable workflows introduced.
- No repository settings changes.
- No runtime, test or dependency changes.
- No additional regression required.
- No coding-agent invocation.

Next: Lesson 8.1.3 - Runner Selection and Execution Topology.

## Lesson 8.1.3 - Runner Selection and Execution Topology

Date: 2026-12-18.

Status: Local acceptance completed.

- Branch: feature/lesson-8.1.
- Baseline: 581590d.
- Official hosted runner specifications reviewed.
- Standard ubuntu-24.04 x64 runner selected.
- Alternative runner strategies evaluated.
- Three-job execution topology established.
- Container build, regression and scan colocated.
- Independent functional and security outcomes retained.
- Existing container resource budgets retained.
- Native two-worker regression selected.
- Sequential GAD execution preserved.
- Hosted environment qualification remains pending.
- No paid runners or external registry required.
- No executable workflows introduced.
- No repository settings changes.
- No runtime, test or dependency changes.
- No additional regression required.
- No coding-agent invocation.

Next: Lesson 8.1.4 - Trust Boundaries, Permissions and Pipeline Design.

## Lesson 8.1.4 - Trust Boundaries, Permissions and Pipeline Design

Date: 2026-12-18.

Status: Local acceptance completed.

- Branch: feature/lesson-8.1.
- Baseline: af7d7a4.
- GitHub CLI 2.108.0 installed.
- GitHub CLI authentication completed.
- Existing Git remote connectivity verified.
- Repository Actions permissions restricted.
- Full-length action SHA enforcement enabled.
- Checkout and Setup Python allowlist verified.
- Repository retention reduced to 30 days.
- All external contributor approval policy verified.
- Read-only default workflow permissions preserved.
- Automated pull request creation and approval disabled.
- Final settings verified through authenticated REST API.
- Initial workflow trust boundaries established.
- Public CI diagnostic and artifact boundaries retained.
- Required integration checks remain deferred.
- No executable workflows introduced.
- No framework runtime, test or dependency changes.
- No additional regression required.
- No coding-agent invocation.

Next: Lesson 8.1.5 - Architecture Review and Acceptance.

## Lesson 8.1.5 - Architecture Review and Acceptance

Date: 2026-12-18.

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-8.1.
- Lesson baseline: 860a1b7.
- Verified pre-acceptance revision: 9464739.
- Four preceding sublessons independently verified.
- Local and remote feature branch synchronized.
- Pre-acceptance changes: two documentation files,
  374 insertions and zero deletions.
- Git whitespace validation passed.
- Dependency integrity passed.
- Python compilation passed.
- Git for Windows upgraded through WinGet to address
  the expiring-token credential compatibility warning.
- CI/CD architecture and implementation order accepted.
- Repository security configuration verified.
- Existing Chapter 7 acceptance boundaries preserved.
- No runtime, test or dependency modifications.
- No executable workflows introduced.
- Historical regression evidence retained under the
  risk-based regression policy.
- No duplicate full regression required.
- No coding-agent invocation.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.1 pull request, merge and integration verification.

## Lesson 8.1 - Final Integration Checkpoint

Date: 2026-12-18.

Status: Completed, merged and independently verified.

- Pull request: #83.
- Baseline commit:
  860a1b79a3bba0376aa66ba9d436cf36a697266e.
- Final feature commit:
  1d5b61c372fc44a36e2e55fd557d5619da7bce36.
- Merge commit:
  08d64453df3a4fc809b0951e074f23c204f658b5.
- Regular merge preserving five sublesson commits.
- Three documentation files changed.
- 453 insertions, zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Verified identical feature and merge tree:
  cf57674c81b4f64018e36e0a3a1b47570e814ba4.
- Post-merge source differences: zero.
- Dependency integrity and compilation passed.
- Repository Actions security configuration verified.
- GitHub CLI installed and authenticated.
- Git upgraded and subsequent push completed without
  the previous expiring-token compatibility warning.
- CI/CD architecture accepted.
- No executable changes or workflows introduced.
- Historical regression evidence retained under the
  risk-based regression policy.
- No duplicate regression required.
- No coding-agent invocation.
- Hosted execution remains unqualified.
- Issue #80 and ARCH-008 remain open.
- Feature branch cleanup follows this checkpoint.

Next: Lesson 8.2.1 - Initial Workflow and Hosted Runner Inspection.

## Lesson 8.2.1 - Initial Workflow and Hosted Runner Inspection

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.2.
- Baseline: 43ce2de.
- Tested commit:
  ca2b863c6cea5764e3cdd4831b789e3ea178604a.
- First executable GitHub Actions workflow introduced.
- Workflow: .github/workflows/native-regression.yml.
- Workflow run: 50457072407.
- Job: 155687940420.
- Independent remote commit and execution verification passed.
- All workflow steps completed successfully.
- Checkout v7.0.1 pinned to verified immutable commit SHA.
- Restricted feature branch push trigger verified.
- Read-only token permissions verified.
- Checkout credential removal verified.
- Hosted commit identity and clean checkout verified.
- Hosted runner: Ubuntu 24.04.5 LTS, x86-64.
- Runner version: 2.338.2.
- Runner image: 20261129.29.1.
- Available CPUs: 4.
- Total memory: 15 GiB.
- Available memory: 14 GiB.
- Available filesystem space: 85 GiB.
- Preinstalled Python: 3.12.3.
- Git: 2.56.1.
- No artifacts published.
- No framework runtime, dependency or test changes.
- No additional regression required.
- No coding-agent invocation.
- Hosted regression qualification remains pending.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.2.2 - Python and Playwright Provisioning.

## Lesson 8.2.2 - Python and Playwright Provisioning

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.2.
- Baseline: ee60883.
- Tested commit:
  cc28a9d90f715e81bb04e5b89d39b9c6fa954994.
- Workflow run: 50457487921.
- Job: 155689211110.
- Independent remote execution verification passed.
- Setup Python v7.1.0 immutable SHA verified.
- Python 3.12.16 provisioned successfully.
- Isolated virtual environment verified.
- pip 25.0.1.
- All 46 pinned requirements installed successfully.
- Independent installation log reconciliation:
  46 exact name/version matches, zero mismatches.
- Playwright 1.65.3 verified.
- Browser system dependency installation passed.
- Chromium 159.0.8154.6: PASS.
- Firefox 159.0: PASS.
- WebKit 27.2: PASS.
- Headless synthetic page assertions: 3/3 passed.
- All workflow steps completed successfully.
- Observed job log duration: 51.65 seconds.
- No GitHub Actions warning or error annotations.
- No artifacts published.
- No dependency caching enabled.
- No framework runtime, dependency or test changes.
- No local regression or coding-agent invocation.
- Dependency integrity and compilation acceptance pending.
- Hosted regression qualification remains pending.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.2.3 - Dependency and Compilation Verification.

## Lesson 8.2.3 - Dependency and Compilation Verification

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.2.
- Baseline: 9436bac.
- Tested commit:
  8b8019f959c31402f2daf057d8b7299f660e78d0.
- Workflow run: 50458468524.
- Job: 155692300219.
- Independent remote commit and execution verification passed.
- Previous provisioning checkpoint independently verified.
- Python 3.12.16 reconfirmed.
- Dependency integrity: no broken requirements found.
- Installed dependency version reconciliation: 46/46.
- Dependency count derived from committed requirements.
- Python compilation passed.
- Clean repository state after compilation verified.
- Fail-fast gate ordering established.
- Chromium, Firefox and WebKit smoke checks: 3/3.
- All workflow steps completed successfully.
- Observed job log duration: 60.83 seconds.
- No artifacts published.
- No framework runtime, dependency or test changes.
- No local regression or coding-agent invocation.
- Hosted full regression remains pending.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.2.4 - Default Hosted Regression and Skip Reconciliation.

## Lesson 8.2.4 - Default Hosted Regression and Skip Reconciliation

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.2.
- Baseline: a52075b.
- Tested commit:
  28ec81b322f7c29491841925f8ac01ac81d042e2.
- Workflow run: 50459688997.
- Job: 155696162678.
- Independent remote commit and execution verification passed.
- CI-only console output adapter introduced.
- Local adapter self-test and compilation passed.
- Hosted console output self-test passed.
- Synthetic stdout and stderr sentinels absent from CI logs.
- Raw pytest console output withheld.
- Native regression: 2584 passed, 1 expected skip.
- Total expected test outcomes: 2585.
- Unexpected failures and skips: zero.
- Pytest warnings: zero.
- Native pytest exit code: zero.
- Windows junction skip reconciled.
- Regression duration: 98.89 seconds.
- Observed complete job log duration: 173.72 seconds.
- Additional local Windows regression:
  2580 passed, 5 expected skips in 158.41 seconds.
- Hosted Linux outcome counts match container baseline.
- All workflow steps completed successfully.
- No artifacts published.
- No framework runtime, dependency or test modifications.
- No coding-agent invocation.
- Controlled failure propagation acceptance pending.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.2.5 - Failure Propagation and Acceptance.

## Lesson 8.2.5 - Failure Propagation and Acceptance

Date: 2026-12-19.

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-8.2.
- Baseline: 0fe798f.
- Controlled failure commit:
  d2d0cf7a6b05559495ae4f84a893637473aadbc5.
- Controlled failure run: 50460471274.
- Controlled failure job: 155698650910.
- Local and hosted failure probes verified.
- Native pytest exit code: 1.
- Expected GitHub Actions failure verified.
- Subsequent regression skipped.
- Synthetic diagnostic sentinel absent from public logs.
- Temporary failure experiment removed.
- Restored workflow blob matched qualified workflow.
- Restored source commit:
  12784052695f9c41c4bcbf969022d31c374addbd.
- Restoration run: 50460593995.
- Attempt 1 failed during dependency provisioning.
- Playwright Linux wheel SHA-256 mismatch detected.
- Official expected SHA-256:
  e1615b0858acfc20ca2b81bfdb74a0792a5e614889f296300d222446a55a77bf.
- Rejected download SHA-256:
  4cee8a0c88bedbe00d050a0c13706459d5b54bc2742f00506ceff5636273b7f7.
- Independent official wheel metadata and provenance verified.
- Independent HTTPS wheel download matched expected SHA-256.
- Temporary verification download removed.
- One unchanged-source retry authorized.
- Restore run attempt 2, job 155700057695: SUCCESS.
- Package checksum failure did not recur.
- Original download discrepancy root cause unconfirmed.
- No integrity checks or dependency versions changed.
- Dependency integrity and compilation passed.
- Browser smoke checks: 3/3 passed.
- Safe console output self-test passed.
- Native hosted regression: 2584 passed, 1 expected skip.
- Native pytest exit code: 0.
- Pytest warnings: zero.
- Regression duration: 105.85 seconds.
- Observed complete job log duration: 179.34 seconds.
- No unexpected regression failures.
- No artifacts published.
- Native hosted regression qualification accepted.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Next: Lesson 8.2 pull request, merge and integration verification.

## Lesson 8.2 - Final Integration Checkpoint

Date: 2026-12-19.

Status: Completed, merged and independently verified.

- Pull request: #84.
- Baseline commit:
  43ce2de5ec22a104d27182082793ccf6734df1be.
- Final feature commit:
  1ec11d7130fb0db59d4d02862d3c54f0440b353a.
- Merge commit:
  7c199f7f11dc7d3113e22eab9432b0255f70deb5.
- Regular merge preserving all 11 lesson commits.
- Three changed files, 563 insertions and zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Verified identical feature and merge tree:
  cb4197d7fe9adaa806ce7f1fad4468194c4aa732.
- Post-merge source differences: zero.
- Native hosted regression qualified.
- First successful hosted run: 2584 passed, 1 expected skip.
- Final successful hosted run: 2584 passed, 1 expected skip.
- Final regression duration: 105.85 seconds.
- Controlled assertion failure propagation verified.
- Package integrity failure correctly rejected.
- Independent integrity verification and unchanged-source retry passed.
- Original package download discrepancy root cause unconfirmed.
- Safe CI console output qualification accepted.
- No artifacts published.
- Documentation-only CI rerun omitted with explicit approval.
- No duplicate post-merge regression required.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.
- Feature branch cleanup follows this checkpoint.

Next: Lesson 8.3.1 - Automated Runner Image Build.

## Lesson 8.3.1 - Automated Runner Image Build

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.3.
- Baseline: 3dfd8fe.
- Tested commit:
  7343d08ab3390012c7623ebe9f07f2033d069305.
- Workflow: .github/workflows/container-regression.yml.
- Workflow run: 50461968214.
- Job: 155703381045.
- Independent remote commit and execution verification passed.
- Restricted feature branch push trigger established.
- Read-only workflow permissions verified.
- Immutable checkout action retained.
- Hosted Ubuntu 24.04.5 LTS, Linux AMD64.
- Runner image: 20261129.29.1.
- Docker client and server: 28.0.4.
- Local Docker Unix socket endpoint verified.
- Hosted resources: 4 CPUs, 15 GiB memory, 85 GiB free disk.
- Existing Dockerfile and Docker ignore policy retained.
- Digest-pinned Playwright base image retrieved.
- Uncached multi-stage runner image build passed.
- 45 Python packages installed.
- One pinned package already satisfied: packaging 26.4.
- Existing root-user pip warning observed.
- Resulting image ID:
  sha256:bfe7569d538ee013b6bf378a8c5e6a4c544d72527071bd1a226cb451e229706c.
- Local image tag: agentic-qa-runner:ci-50461968214-1.
- Image ID existence verification passed.
- Build duration: approximately 39.07 seconds.
- Observed complete job log duration: 41.13 seconds.
- All workflow steps completed successfully.
- No regression executed.
- No registry publication or artifacts.
- No framework runtime, dependency or test changes.
- No coding-agent invocation.
- Container source verification and regression remain pending.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.3.2 - Image Identity and Committed Source Verification.

## Lesson 8.3.2 - Image Identity and Committed Source Verification

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.3.
- Baseline: 8af09d8.
- Tested commit:
  c6409c66aeb71536fea05231d7d1a736aacc9308.
- Workflow run: 50462595545.
- Job: 155705373356.
- Independent remote commit and execution verification passed.
- CI-only committed source verifier introduced.
- Local verifier compilation and manifest inspection passed.
- Expected committed source files: 398.
- Hosted image build passed.
- Verified image ID:
  sha256:b749186c426dc6f5fa0478fc1082c057a095259e1711236739b5dfc3060ab577.
- Image ID and local tag identity verified.
- Linux AMD64 architecture verified.
- Committed revision label verified.
- Working directory and default command verified.
- Source inspected using a stopped container.
- Container networking disabled and root filesystem read-only.
- Committed Git blobs compared byte-for-byte.
- Verified committed source files: 398/398.
- Unexpected source files: zero.
- Temporary container removal verified.
- Clean repository state verified.
- Source inspection duration: approximately 0.64 seconds.
- Observed complete job log duration: 39.98 seconds.
- All workflow steps completed successfully.
- No regression executed.
- No artifacts or registry publication.
- No framework runtime, dependency or test changes.
- No coding-agent invocation.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.3.3 - Container Regression and Resource Budgets.

## Lesson 8.3.3 - Container Regression and Resource Budgets

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.3.
- Baseline: 5795c40.
- Tested commit:
  35added4dd4f02335f281d27448048308a871ce8.
- Workflow run: 50463031389.
- Job: 155706728441.
- Independent remote commit and execution verification passed.
- CI-only container regression adapter introduced.
- Existing native CI output projection reused.
- Local compilation and output self-test passed.
- Verified image ID:
  sha256:6274f814243b936b4346e26bcd898446971beac55662fe0870fc1259f4b73fc6.
- Committed source verification: 398/398 files.
- Actual regression container resource configuration verified.
- CPU limit: 2.
- Memory limit: 3 GiB.
- Combined memory and swap limit: 3 GiB.
- Private shared memory: 512 MiB.
- Networking disabled.
- Init enabled and privileged execution disabled.
- External mounts: zero.
- Parallel execution: two xdist workers, load distribution.
- Container regression: 2584 passed, 1 expected skip.
- Windows junction skip reconciled.
- Unexpected failures and skips: zero.
- Pytest warnings: zero.
- Container exit code: 0.
- Docker attach exit code: 0.
- OOM termination: false.
- Regression duration: 95.54 seconds.
- Observed complete job log duration: 138.38 seconds.
- Raw pytest console output withheld.
- Synthetic disclosure sentinels absent from CI logs.
- Regression container cleanup passed.
- All workflow steps completed successfully.
- No artifacts or registry publication.
- No framework runtime, dependency or test changes.
- No local regression or coding-agent invocation.
- Minimum viable resources and peak consumption unmeasured.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.3.4 - Build Caching and Reproducibility.

## Lesson 8.3.4 - Build Caching and Reproducibility

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.3.
- Baseline: 7e4db61.
- Tested commit:
  5d0087da96fdc5bcf3af07452fa48f4272a03814.
- Workflow run: 50463678174.
- Job: 155708785646.
- Independent remote commit and execution verification passed.
- Temporary build cache qualification experiment introduced.
- Existing Dockerfile and dependency pins retained.
- Initial cold build: approximately 37.67 seconds.
- Original image ID:
  sha256:b057c49c7625cfb64cac3530779db8d6246b5ac4ea406a65c547e627fad79b46.
- Warm build duration: 114 milliseconds.
- Cached build steps: 4.
- Warm and original image IDs identical.
- Independent uncached rebuild: 7895 milliseconds.
- Existing pinned base image reused.
- Rebuilt image ID:
  sha256:2dee7bdb325091af68717c0aec0a1b11b6575d79d91e08d6da9c17b3401c20ee.
- Independent image IDs differed.
- Exact image ID discrepancy cause not investigated.
- Image configuration parity verified.
- Committed source files: 398/398 in both images.
- Unexpected source files: zero.
- Exact dependency pins: 46/46 in both images.
- Dependency consistency verified.
- Installed Python distribution inventory parity verified.
- Source and dependency reproducibility accepted.
- Bit-for-bit image reproducibility not established.
- Temporary inspection container and experimental image tags removed.
- Original qualified image retained for regression.
- Resource budget and safe console output verified.
- Hosted regression: 2584 passed, 1 expected skip.
- Regression duration: 85.52 seconds.
- Container and Docker attach exit codes: zero.
- OOM termination: false.
- Pytest warnings: zero.
- Regression container cleanup passed.
- Observed complete job log duration: 136.12 seconds.
- All workflow steps completed successfully.
- No external cache export, artifacts or registry publication.
- No framework runtime, dependency or test changes.
- No coding-agent invocation or local regression.
- Persistent cross-run caching remains deferred.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.3.5 - Container CI Qualification.

## Lesson 8.3.5 - Container CI Qualification

Date: 2026-12-19.

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-8.3.
- Baseline: e5e4c70.
- Controlled failure commit:
  f826138c06b5cc15ff45c23752410c272981e896.
- Controlled failure run: 50464338500.
- Controlled failure job: 155710839171.
- Local synthetic assertion failure verified.
- Hosted controlled assertion failure verified.
- Container exit code: 1.
- Docker attach exit code: 1.
- GitHub Actions process exit code: 1.
- Expected workflow failure verified.
- Diagnostic sentinel absent from public logs.
- Regression container cleanup passed.
- Subsequent normal regression skipped.
- Temporary cache experiment and failure experiment removed.
- Restored workflow matched qualified execution except job name.
- Reusable controlled failure probe retained.
- Final tested commit:
  c6d0030643db8dfcfc658c5c03c4297099affe2c.
- Final workflow run: 50464502769.
- Final job: 155711364095.
- Independent remote commit and execution verification passed.
- Verified image ID:
  sha256:b83ff145cefbc02c673c3f474e6399010f32d70d7d2b4e3121f4bdc9051146c9.
- Single uncached image build passed.
- Image identity verification passed.
- Committed source files: 398/398.
- Unexpected source files: zero.
- Safe console output self-test passed.
- Qualified container resource configuration preserved.
- Container regression: 2584 passed, 1 expected skip.
- Windows junction skip reconciled.
- Container and Docker attach exit codes: zero.
- OOM termination: false.
- Pytest warnings: zero.
- Final regression duration: 100.36 seconds.
- Observed complete job log duration: 142.56 seconds.
- Regression container cleanup passed.
- All workflow steps completed successfully.
- No raw pytest output or diagnostic sentinel disclosed.
- No artifacts, external cache export or registry publication.
- Three successful full hosted container regressions verified.
- Containerized hosted regression qualification accepted.
- Source and dependency reproducibility accepted.
- Bit-for-bit image reproducibility not established.
- Persistent cross-run caching remains deferred.
- Image security acceptance remains blocked.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Next: Lesson 8.3 pull request, merge and integration verification.

## Lesson 8.3 - Final Integration Checkpoint

Date: 2026-12-19.

Status: Completed, merged and independently verified.

- Pull request: #85.
- Baseline commit:
  3dfd8fe0320d807a0813a7dae0ca181acf4fe080.
- Final feature commit:
  338db7882cd58da952d1d56900c057cc09dcc9d4.
- Merge commit:
  e1249e1e8671058386313286fec450d41b9b2150.
- Regular merge preserving all 11 lesson commits.
- Four changed files, 762 insertions and zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Verified identical feature and merge tree:
  0359c77f3cdfc55c31732ccd84f2c4056c5cf1fe.
- Post-merge source differences: zero.
- Automated image construction qualified.
- Image identity and 398 committed source files verified.
- All 46 dependency pins verified.
- Container resource budgets qualified.
- Three successful hosted container regressions verified.
- Final hosted regression: 2584 passed, 1 expected skip.
- Final regression duration: 100.36 seconds.
- Controlled failure propagation and cleanup verified.
- Safe console output qualification accepted.
- Warm build cache reuse verified.
- Source and dependency reproducibility accepted.
- Bit-for-bit image reproducibility not established.
- Persistent external caching remains deferred.
- Temporary qualification experiments removed.
- Documentation-only CI rerun omitted with explicit approval.
- No duplicate post-merge regression required.
- No artifacts or registry publication.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.
- Feature branch cleanup follows this checkpoint.

Next: Lesson 8.4.1 - Hosted Docker Environment Qualification for GAD.

## Lesson 8.4.1 - Hosted Docker Environment Qualification

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.4.
- Baseline: 821a408.
- Tested commit:
  b0950451113893cd70cedfa6ea49caa53a764036.
- Workflow: .github/workflows/gad-integration.yml.
- Workflow run: 50466659454.
- Job: 155718211305.
- Independent remote commit and execution verification passed.
- Restricted feature branch push trigger established.
- Read-only workflow permissions verified.
- Immutable checkout action retained.
- Hosted Ubuntu 24.04.5 LTS, Linux AMD64.
- Runner version: 2.338.2.
- Runner image: 20261129.29.1.
- Docker client and server: 28.0.4.
- Docker Compose: 2.38.2.
- Docker connection overrides absent.
- Local Unix socket endpoint verified.
- Docker daemon identity format verified.
- Default Docker bridge network verified.
- Committed GAD Compose configuration validation passed.
- Hosted resources: 4 CPUs, 15 GiB memory, 89 GiB free disk.
- Observed complete job log duration: 6.69 seconds.
- All workflow steps completed successfully.
- No GAD image pulled or container created.
- No regression executed.
- No artifacts published.
- No framework runtime, dependency or test changes.
- No local regression or coding-agent invocation.
- GAD provisioning and readiness acceptance pending.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.4.2 - GAD Provisioning and Readiness.

## Lesson 8.4.2 - GAD Provisioning and Readiness

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.4.
- Baseline: 27dacef.
- Tested commit:
  78ee8df85186b42a69814fe64170d1a828ac9fd0.
- Workflow run: 50467049547.
- Job: 155719431708.
- Independent remote commit and execution verification passed.
- Existing hosted Docker qualification reconfirmed.
- CI-only GAD provisioning adapter introduced.
- Existing DisposableGad and DefaultDataset reused.
- Python 3.12.16 provisioned successfully.
- Isolated Python environment verified.
- Dependency integrity passed.
- Exact dependency pins verified: 46/46.
- Python compilation passed.
- Playwright 1.65.3 verified.
- Native and GAD output self-tests passed.
- Digest-pinned GAD image retrieved.
- Linux AMD64 image architecture verified.
- Verified image ID:
  sha256:cf311b60b0bc17f225c04538a77beba742bc47a96fa5f93be4eed876ccd53d83.
- Disposable container ownership verified.
- Dynamic loopback port isolation verified.
- HTTP readiness verified.
- Recovery record identity reconciliation passed.
- Default database fingerprint verified.
- Required reference dataset verified.
- Owned container removal verified.
- Container absence verified by ID and ownership label.
- Recovery record cleanup verified.
- Provisioning process exit code: 0.
- Provisioning and cleanup duration: 16.28 seconds.
- Observed complete job log duration: 34.11 seconds.
- All workflow steps completed successfully.
- Raw GAD output withheld.
- Synthetic disclosure sentinel absent from CI logs.
- No dataset mutation or restoration experiment executed.
- No Playwright browsers installed.
- No regression executed.
- No artifacts published.
- No framework runtime, dependency or test changes.
- No local regression or coding-agent invocation.
- Failure-path cleanup acceptance pending.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.4.3 - Sequential Cross-Browser Regression.

## Lesson 8.4.3 - Sequential Cross-Browser Regression

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.4.
- Baseline: 0fb69f4.
- Tested commit:
  55fe152a45d6357fe09446e7b06c012dde86899a.
- Workflow run: 50467502705.
- Job: 155720849030.
- Independent remote commit and execution verification passed.
- CI-only GAD regression adapter introduced.
- Existing safe console output projection reused.
- Local compilation and collection self-test passed.
- Hosted dependency integrity and compilation passed.
- Exact dependency pins verified: 46/46.
- GAD provisioning and readiness reconfirmed.
- GAD image identity unchanged from previous checkpoint.
- Provisioning duration: 16.11 seconds.
- Playwright browser provisioning passed.
- Chromium 159.0.8154.6: PASS.
- Firefox 159.0: PASS.
- WebKit 27.2: PASS.
- Browser smoke checks: 3/3.
- GAD collection self-test passed.
- Sequential execution enforced with -n 0.
- Browser traces, recordings and screenshots disabled.
- Pre-regression resource inspection passed.
- Collection exit code: 0.
- Total collected tests: 53.
- Chromium cases: 16.
- Firefox cases: 16.
- WebKit cases: 16.
- Browser-independent cases: 5.
- Native hosted GAD regression: 53 passed.
- Unexpected failures and skips: zero.
- Pytest warnings: zero.
- Native pytest exit code: 0.
- Collection and execution counts reconciled.
- Regression duration: 84.50 seconds.
- Observed complete job log duration: 187.73 seconds.
- Post-regression container and recovery record cleanup verified.
- All workflow steps completed successfully.
- Raw pytest output withheld.
- Synthetic disclosure sentinels absent from CI logs.
- No artifacts published.
- No framework runtime, dependency or test changes.
- No local regression or coding-agent invocation.
- Controlled failure and interruption acceptance pending.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.4.4 - Failure Handling and Resource Cleanup.

## Lesson 8.4.4 - Failure Handling and Resource Cleanup

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.4.
- Baseline: 7968e61.
- Tested commit:
  60eab0c9e86538d338c94fff6cd90dc050608405.
- Workflow run: 50468135649.
- Job: 155722846038.
- Independent remote commit and execution verification passed.
- CI-only controlled GAD failure adapter introduced.
- Local compilation and output self-test passed.
- Hosted dependency integrity and compilation passed.
- GAD provisioning and readiness reconfirmed.
- Hosted controlled failure output self-test passed.
- Synthetic account provisioning and assertion failure verified.
- Controlled pytest outcomes: 1 failed, 1 passed.
- Controlled pytest exit code: 1.
- Dataset restoration after assertion failure verified.
- Fixture-owned resource cleanup verified.
- Dedicated interruption process ownership verified.
- Dedicated process termination confirmed.
- Post-interruption recovery identity verified.
- Recovery without termination confirmation refused.
- Explicit owned-container recovery passed.
- Recovered container absence verified.
- Exact recovery evidence retained on the hosted runner.
- No automatic destructive recovery introduced.
- GitHub Actions process exit code: 1.
- Expected workflow failure verified.
- Subsequent browser provisioning and regression skipped.
- Synthetic disclosure sentinel absent from public CI logs.
- Raw diagnostic output withheld.
- Controlled experiment duration: approximately 7 seconds.
- Observed complete job log duration: 45.46 seconds.
- No artifacts published.
- No framework runtime, dependency or permanent test changes.
- No local regression or coding-agent invocation.
- Arbitrary runner cancellation and host-loss recovery unqualified.
- Temporary controlled failure workflow experiment remains to be removed.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.

Next: Lesson 8.4.5 - GAD CI Qualification.

## Lesson 8.4.5 - GAD CI Qualification

Date: 2026-12-19.

Status: Pre-merge technical acceptance completed.

- Branch: feature/lesson-8.4.
- Baseline: 68a17be.
- Final tested commit:
  19d9eb618a5c3d69206ef383d3c6d227afc4e5b3.
- Final workflow run: 50468429439.
- Final job: 155723703926.
- Independent remote commit and execution verification passed.
- Temporary controlled failure experiment removed.
- Restored workflow matched previously qualified workflow exactly.
- Verified workflow blob:
  55e32425ed8f36a3f28d3e7d90fa9fd6f750a7a0.
- Reusable controlled failure adapter retained.
- Hosted Docker environment qualification reconfirmed.
- Exact dependency pins verified: 46/46.
- Dependency integrity and compilation passed.
- GAD image identity unchanged.
- GAD provisioning and readiness passed.
- Provisioning duration: 25.21 seconds.
- Default dataset verification passed.
- Browser smoke checks: 3/3.
- Safe console output self-tests passed.
- Sequential collection: 53 tests.
- Chromium cases: 16.
- Firefox cases: 16.
- WebKit cases: 16.
- Browser-independent cases: 5.
- Final sequential GAD regression: 53 passed.
- Unexpected failures and skips: zero.
- Pytest warnings: zero.
- Native pytest exit code: 0.
- Regression duration: 97.97 seconds.
- Observed complete job log duration: 195.16 seconds.
- Pre-regression and post-regression resource checks passed.
- All workflow steps completed successfully.
- Raw GAD and pytest output withheld.
- Synthetic disclosure sentinels absent from CI logs.
- Two successful full hosted GAD regressions verified.
- Controlled assertion failure and dataset restoration accepted.
- Controlled interruption and explicit recovery accepted.
- Hosted GAD integration qualification accepted.
- Arbitrary runner cancellation and host-loss recovery unqualified.
- No artifacts published.
- No framework runtime, dependency or permanent test changes.
- No local regression or coding-agent invocation.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Next: Lesson 8.4 pull request, merge and integration verification.

## Lesson 8.4 - Final Integration Checkpoint

Date: 2026-12-19.

Status: Completed, merged and independently verified.

- Pull request: #86.
- Baseline commit:
  821a40806923be57aa1776418be4d5965b7f90f0.
- Final feature commit:
  7d0308acfa3933e9cb76ee0560d8c4906794e705.
- Merge commit:
  7e1d193290db0eadd0092405f73feeb4d756a635.
- Regular merge preserving all 10 lesson commits.
- Five changed files, 1205 insertions and zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Verified identical feature and merge tree:
  a89b9100149b31d72f98234a558146fd12e553e5.
- Post-merge source differences: zero.
- Hosted Docker environment qualified.
- Digest-pinned GAD image and provisioning qualified.
- Loopback isolation and default dataset readiness verified.
- Two successful hosted GAD regressions verified.
- Final hosted GAD regression: 53 passed, zero skips.
- Final regression duration: 97.97 seconds.
- Cross-browser coverage: 16 cases per browser.
- Browser-independent cases: 5.
- Controlled assertion failure propagation verified.
- Dataset restoration following failure verified.
- Dedicated interrupted process recovery qualified.
- Unconfirmed recovery correctly refused.
- Owned resource cleanup verified.
- Safe CI console output qualification accepted.
- Temporary controlled failure experiment removed.
- Documentation-only CI rerun omitted with explicit approval.
- No duplicate post-merge regression required.
- No artifacts published.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- Arbitrary runner cancellation and host-loss recovery unqualified.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.
- Feature branch cleanup follows this checkpoint.

Next: Lesson 8.5.1 - Structured Report Consumption.

## Lesson 8.5.1 - Structured Report Consumption

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.5.
- Baseline commit:
  179f8a01b97d6344b51b1fcc1ebed77d07d0af1c.
- Tested commit:
  9ef6b56fa784f404a0188a8cf29216a3ac86833a.
- Workflow run: 50471647389.
- Job: 155733865733.
- Independent remote commit and execution verification passed.
- Two new CI-only files introduced.
- Existing SafeRunReport model and controller interface reused.
- Existing reporting schema version 1 preserved.
- Targeted local baseline: 11 passed in 15.00 seconds.
- Local structured consumption qualification: 9/9 passed.
- Hosted Ubuntu 24.04.5 LTS x64 verified.
- Python 3.12.16 provisioned.
- Exact dependency pins verified: 46/46.
- Dependency integrity and compilation passed.
- Hosted structured consumption qualification: 9/9 passed.
- Sequential and two-worker consumption verified.
- Passing and failing session evidence verified.
- Native pytest exit codes 0, 1 and 5 preserved.
- Empty collection correctly identified.
- Collection-only execution correctly classified as incomplete.
- Missing projections correctly classified as incomplete.
- Known failure preserved in incomplete execution evidence.
- Disabled reporting correctly classified as unavailable.
- Test outcome, evidence completeness and publication status
  represented independently.
- Synthetic disclosure exclusion checks passed.
- Raw pytest failure output withheld.
- Report persistence remained disabled.
- Published workflow artifacts: zero.
- Complete hosted job duration: 17 seconds.
- All workflow steps completed successfully.
- No full regression repeated.
- Existing qualified regression baselines preserved.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- In-memory consumption qualification limited to controlled scenarios.
- Explicit inconsistency and consumer-error fault injection
  remain unqualified.
- Persisted report schema and manifest validation remain deferred.
- External artifact transfer remains deferred.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Next: Lesson 8.5.2 - Publication Manifest and Integrity Validation.

## Lesson 8.5.2 - Publication Manifest and Integrity Validation

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.5.
- Baseline commit:
  dbb9491e5731f207a7b087416b6fd0ddf39d1df1.
- Tested commit:
  37bad0e7f6af45eb3b419cc56d5ef31bf0a67a8c.
- Workflow run: 50472962781.
- Job: 155737995931.
- Independent remote commit and execution verification passed.
- Two CI-only modules introduced.
- Existing reporting qualification workflow extended.
- Existing storage, coordination and serialization helpers reused.
- Targeted local baseline: 16 passed in 11.84 seconds.
- Initial local validation experiment: 4/4 passed.
- Local publication qualification: 25/25 passed.
- Local compilation passed.
- Hosted Ubuntu 24.04.5 LTS x64 verified.
- Exact dependency pins verified: 46/46.
- Dependency integrity and compilation passed.
- Existing structured consumption qualification: 9/9 passed.
- Hosted actual pytest publication scenarios: 8/8 passed.
- Hosted publication mutation checks: 14/14 passed.
- Hosted coordination and snapshot checks: 3/3 passed.
- Hosted POSIX symbolic-link rejection: PASS.
- Total hosted controlled scenarios: 35/35 passed.
- Finalized version 2 manifest required.
- Exact run identity and ownership verification accepted.
- Exact approved run-owned file inventory enforced.
- Both payload SHA-256 digests verified.
- Both payloads matched trusted canonical in-memory projections.
- Unsupported manifest versions rejected.
- Missing, unexpected and malformed files rejected.
- Manifest path injection rejected.
- Invalid root and owner records rejected.
- Incorrect run identity and future timestamp rejected.
- Coherently modified report and failure evidence rejected.
- Hard-link and POSIX symbolic-link substitution rejected.
- Active controller validation correctly refused.
- Immutable validated snapshot isolation verified.
- No modification of publication contents by the validator.
- Passing, failing and incomplete publication evidence verified.
- Publication allocation failure preserved native test failure.
- Native test outcome and publication validation remained independent.
- Raw pytest failure output withheld.
- Synthetic disclosure exclusion checks passed.
- External artifact inventory: zero.
- Complete hosted job duration: 25 seconds.
- All workflow steps completed successfully.
- Windows symbolic-link creation remains unqualified.
- Validation requires trusted current in-memory report evidence.
- Arbitrary offline report ingestion remains out of scope.
- Manifest integrity does not establish publisher authenticity.
- External artifact transfer remains deferred.
- No full regression repeated.
- Existing qualified regression baselines preserved.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Next: Lesson 8.5.3 - Secure Artifact Transfer.

## Lesson 8.5.3 - Secure Artifact Transfer

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.5.
- Baseline commit:
  706cd57e9a8f42546c153364d0ab69778e8e0986.
- Tested commit:
  63200982eeeca8c8b0559cd57888e6ab2ce1b0c2.
- Workflow run: 50474652444.
- Job: 155743227576.
- Workflow attempt: 1.
- Independent remote commit and execution verification passed.
- Explicit approval obtained for one synthetic public-repository
  artifact with one-day retention.
- Official upload-artifact v7.0.2 source revision reviewed.
- Authorized immutable upload action commit:
  cf430e030ddbb5b0abf93d22962f4752f3646cd9.
- Exact action revision added to the repository allowlist.
- Existing action permissions, SHA pinning and read-only token
  permissions preserved.
- Repository-wide retention remained 30 days.
- Two CI-only transfer modules introduced.
- Existing publication validation and secure filesystem helpers reused.
- Initial local staging qualification: 5/5 passed.
- Repeatable local transfer qualification: 10/10 passed.
- Local compilation passed.
- Pre-commit workflow YAML quoting defect identified and corrected.
- Corrected workflow blob independently verified:
  ca54e785cc163062f6c8cd2e62af42c33d2b270c.
- Hosted dependency integrity and compilation passed.
- Exact dependency pins verified: 46/46.
- Existing structured report consumption: 9/9 passed.
- Existing publication qualification: 26/26 passed.
- Hosted transfer qualification: 10/10 passed.
- Total hosted controlled scenarios: 45/45 passed.
- Exact approved transfer inventory verified.
- Existing staging destination preserved.
- Staged snapshot isolated from source mutation.
- Invalid publication refused before staging.
- Incorrect run identity refused before staging.
- Modified staged payload correctly rejected.
- Independent staged size and digest reconciliation passed.
- Passing, failing and incomplete synthetic staging verified.
- Unsupported publication rejected before transfer.
- Native test outcome preserved independently of transfer readiness.
- Approved passing synthetic artifact preparation passed.
- Exactly one artifact uploaded.
- Artifact ID: 17304880472.
- Artifact name: qa-report-qualification-50474652444-1.
- Archive size: 1337 bytes.
- Archive SHA-256:
  d2987f415c79626c4056c2adf9638482a704997dd7fa3fe5f4603ded8a2dd345.
- One-day artifact retention independently verified.
- Archive independently downloaded and inspected.
- Downloaded archive SHA-256 matched hosted and API evidence.
- Exact four-file archive inventory verified.
- All downloaded file sizes and SHA-256 digests matched
  hosted preparation evidence.
- Manifest and run ownership identity verified.
- Report outcome: 2 passed, 1 controlled skip.
- Report completeness and coverage verified.
- Failure evidence correctly empty.
- Raw failure output withheld.
- Synthetic disclosure exclusion checks passed.
- Complete hosted job duration: 28 seconds.
- All workflow steps completed successfully.
- Upload restricted to designated commit message and first attempt.
- Ordinary subsequent pushes and reruns do not authorize uploads.
- Commit-message restriction is an operational guard, not a
  security boundary against trusted repository modification.
- Real regression artifact transfer remains deferred.
- External failure-evidence and ongoing retention policy remain deferred.
- No full regression repeated.
- Existing qualified regression baselines preserved.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Next: Lesson 8.5.4 - Failure Evidence and Retention.

## Lesson 8.5.4 - Failure Evidence and Retention

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.5.
- Baseline commit:
  0082193a243bc38d5c3fbc082e0722310422675a.
- Tested commit:
  47585b17422eec27760d821053467d720bd7eaa7.
- Workflow run: 50477030679.
- Job: 155750623010.
- Workflow attempt: 1.
- Independent remote commit and execution verification passed.
- Two existing CI-only files extended.
- 107 insertions and 9 deletions.
- Existing framework reporting, storage, validation and
  transfer functionality reused.
- Targeted local regression: 27 passed in 2.88 seconds.
- Local transfer qualification: 10/10 passed.
- Local compilation passed.
- Hosted Ubuntu 24.04.5 LTS x64 verified.
- Python 3.12.16 provisioned.
- Exact dependency pins verified: 46/46.
- Dependency integrity and compilation passed.
- Hosted structured report consumption: 9/9 passed.
- Hosted publication validation: 26/26 passed.
- Hosted transfer qualification: 10/10 passed.
- Hosted failure evidence and retention regression: 27/27 passed.
- Total hosted targeted tests and controlled checks: 72/72 passed.
- Exact local seven-day expiration boundary verified using
  a controlled clock.
- Dry-run and explicit cleanup behavior verified.
- Version 1 and version 2 publication coexistence verified.
- Active-controller cleanup refusal verified.
- Invalid and future publication metadata preserved.
- Incomplete publication preserved.
- Interrupted attachment removal safeguards verified.
- Cleanup output restricted to bounded summary counts.
- Explicit approval obtained for one synthetic failure artifact
  with seven-day retention.
- Existing SHA-pinned upload action reused.
- Previous passing-artifact upload condition replaced.
- Native pytest exit code 1 preserved.
- Controlled execution: 1 passed, 1 failed, zero skips.
- Complete failure evidence and coverage verified.
- Exactly one failed execution represented.
- Call-phase assertion classification verified.
- No missing phases or truncation.
- Successful publication remained independent of failed test outcome.
- Synthetic disclosure exclusion checks passed.
- Raw pytest failure output withheld.
- Exactly one artifact uploaded.
- Artifact ID: 17305845489.
- Artifact name: qa-failure-qualification-50477030679-1.
- Archive size: 1478 bytes.
- Archive SHA-256:
  c09af7ef76f0f312dbca94e377130c34eb8e68bcef548106bd2a1d5bcf1694fe.
- Archive independently downloaded and inspected.
- Downloaded archive digest matched hosted and API evidence.
- Exact approved four-file inventory verified.
- All four downloaded file sizes and SHA-256 digests matched
  hosted preparation evidence.
- Manifest and run ownership identity independently verified.
- Downloaded failure evidence independently reconciled.
- Seven-day external retention independently verified.
- Artifact created: 2026-12-19T10:36:33Z.
- Artifact expires: 2026-12-26T10:36:32Z.
- Actual external expiration and deletion remain unobserved.
- Repository-wide retention policy unchanged.
- Existing action permissions and SHA pinning preserved.
- Complete hosted job duration: 24 seconds.
- All 19 workflow steps completed successfully.
- Upload remains restricted to the designated commit message
  and first workflow attempt.
- No real regression artifacts published.
- Unexpected full-regression failure publication remains unqualified.
- No automatic local report cleanup introduced.
- No full regression repeated.
- Existing qualified regression baselines preserved.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Next: Lesson 8.5.5 - Reporting Acceptance.

## Lesson 8.5.5 - Reporting Acceptance

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.5.
- Baseline commit:
  76c76cef0953c5e48a69cf58bd1fcb05b9d21fb3.
- Tested commit:
  9fe6804170664728494611f712a766762749bfb1.
- Workflow run: 50477962215.
- Job: 155753519620.
- Workflow attempt: 1.
- Independent remote commit and execution verification passed.
- Three existing CI-only files modified.
- 86 insertions and 90 deletions.
- Existing framework reporting and publication interfaces reused.
- Local report consumption qualification: 13/13 passed.
- Local transfer qualification: 11/11 passed.
- Local compilation passed.
- Hosted Ubuntu 24.04.5 LTS x64 verified.
- Python 3.12.16 provisioned.
- Exact dependency pins verified: 46/46.
- Dependency integrity and compilation passed.
- Hosted report consumption qualification: 13/13 passed.
- Hosted publication validation: 26/26 passed.
- Hosted transfer qualification: 11/11 passed.
- Hosted failure evidence and retention: 27/27 passed.
- Final hosted targeted tests and controlled checks: 77/77 passed.
- Explicit inconsistent-report detection verified with native
  pytest exit codes 0 and 1.
- Explicit consumer read errors verified with native pytest
  exit codes 0 and 1.
- Fault injection exercised existing consumer error handling.
- Failure disclosure exclusion checks passed.
- Unsupported failure publication correctly refused before staging.
- Failed native test outcome preserved after transfer rejection.
- Passing native outcome preserved after consumer errors.
- Native pytest exit codes 0, 1 and 5 preserved.
- Test outcome, evidence completeness, local publication
  and transfer readiness remain independently represented.
- Previous one-time public artifact preparation entry point removed.
- Previous one-time upload and verification steps retired.
- Public artifact staging absence verified.
- Final workflow external artifact inventory: zero.
- Cumulative Lesson 8.5 external artifact inventory: two.
- Both synthetic artifacts were explicitly authorized,
  independently downloaded and integrity verified.
- Passing qualification artifact: 17304880472.
- Failing qualification artifact: 17305845489.
- Existing local seven-day retention policy preserved.
- Seven-day external failure artifact retention qualified.
- Actual external expiration and deletion remain unobserved.
- Repository-wide retention and action permissions unchanged.
- Existing SHA-pinned upload action authorization preserved.
- Future external publication requires separate authorization.
- Complete hosted job duration: 25 seconds.
- All 17 workflow steps completed successfully.
- All five Lesson 8.5 hosted qualification runs successful.
- Existing qualified native, containerized and GAD regression
  baselines preserved.
- No full regression repeated.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- Arbitrary offline report ingestion remains unqualified.
- Windows symbolic-link creation remains unqualified.
- Manifest integrity does not establish publisher authenticity.
- Real regression artifact publication remains deferred.
- Unexpected full-regression failure publication remains deferred.
- External upload-service failure injection remains unqualified.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Lesson 8.5 reporting acceptance completed within the
qualified controlled scenarios.

Next: Lesson 8.5 pull request, merge and final integration verification.

## Lesson 8.5 - Final Integration Checkpoint

Date: 2026-12-19.

Status: Completed, merged and independently verified.

- Pull request: #87.
- Baseline commit:
  179f8a01b97d6344b51b1fcc1ebed77d07d0af1c.
- Final feature commit:
  aa9983160f51498111014813b615a766eeff9375.
- Merge commit:
  2b58a6b09042b1cca90e8a56d70817c3ad6caa34.
- Regular merge preserving all 10 lesson commits.
- Seven changed files, 2404 insertions and zero deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Verified identical feature and merge tree:
  59dd537443964e6ccc9705f881143f9d6d035d19.
- Post-merge source differences: zero.
- All five reporting sublessons technically accepted.
- All five hosted qualification runs independently verified.
- Final hosted reporting qualification: 77/77 passed.
- Final hosted job duration: 25 seconds.
- Exact dependency pins verified: 46/46.
- Structured report consumption qualified.
- Report inconsistency and consumer error handling qualified.
- Native pytest exit codes 0, 1 and 5 preserved.
- Publication manifest integrity and run ownership qualified.
- Approved artifact inventory and immutable staging qualified.
- Test outcome and publication outcome remain independent.
- Controlled passing and failing artifact transfers qualified.
- Exactly two explicitly authorized synthetic artifacts published
  throughout Lesson 8.5.
- Both artifacts independently downloaded and integrity verified.
- Local seven-day retention policy preserved and qualified.
- External failure artifact seven-day retention metadata verified.
- Original repository-wide retention policy preserved.
- Temporary public artifact preparation and upload steps retired.
- Final hosted qualification artifact inventory: zero.
- Existing action permissions and SHA pinning preserved.
- Raw diagnostic disclosure safeguards preserved.
- Native hosted regression baseline: 2584 passed, 1 expected skip.
- Containerized hosted regression baseline: 2584 passed, 1 expected skip.
- Sequential hosted GAD regression baseline: 53 passed, zero skips.
- Existing platform-specific skip rationale preserved.
- Documentation-only duplicate CI executions omitted with explicit approval.
- No duplicate post-merge regression required.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- Actual external artifact expiration and deletion remain unobserved.
- External upload-service failure injection remains unqualified.
- Arbitrary offline report ingestion remains unqualified.
- Windows symbolic-link creation remains unqualified.
- Manifest integrity does not establish publisher authenticity.
- Real regression artifact publication remains deferred.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.
- Feature branch cleanup follows this checkpoint.

Next: Lesson 8.6.1 - Automated Trivy Provisioning.

## Lesson 8.6.1 - Automated Trivy Provisioning

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.6.
- Baseline commit:
  457c35588fde44e47d362476aa74187aa61885bc.
- Tested commit:
  5b4690ba3b305945b1c95a1b3a7a835b4dba215c.
- Workflow run: 50479293901.
- Job: 155757638815.
- Workflow attempt: 1.
- Independent remote commit and execution verification passed.
- One new CI workflow introduced.
- 107 insertions and zero deletions.
- Local workflow YAML and trigger validation passed.
- Git whitespace validation passed.
- Hosted Ubuntu 24.04.5 LTS x86_64 verified.
- Official Trivy 0.77.0 Linux AMD64 release selected.
- Release asset: trivy_0.77.0_Linux-64bit.tar.gz.
- Release asset ID: 816999499.
- Official release archive SHA-256:
  c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6.
- Release acquisition restricted to HTTPS.
- Pinned archive integrity verified before extraction.
- Run-owned temporary scanner directory created.
- Executable regular-file and executable permission checks passed.
- Symbolic-link executable rejected by provisioning contract.
- Exact scanner version verified: 0.77.0.
- Explicit executable path propagated between workflow steps.
- No third-party installer or additional action introduced.
- No sudo or permanent installation required.
- Existing checkout action SHA pinning preserved.
- Read-only repository permissions preserved.
- Trusted feature branch trigger verified.
- Hosted working tree remained clean.
- All eight workflow steps completed successfully.
- Complete hosted job duration: 7 seconds.
- External artifact inventory: zero.
- Independent cryptographic signature verification remains unqualified.
- Controlled archive integrity failure testing remains deferred.
- No vulnerability database acquisition or image scan performed.
- Existing qualified regression baselines preserved.
- No framework runtime, dependency or test changes.
- No full regression or coding-agent invocation.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Next: Lesson 8.6.2 - Database Freshness and Image Identity.

## Lesson 8.6.2 - Database Freshness and Image Identity

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.6.
- Baseline commit:
  f0085d6e4d0946145e9b3644569520f3f27286fc.
- Tested commit:
  cd7950b1b507b6217ba3a2def685733b1a098233.
- Workflow run: 50479982604.
- Job: 155759731673.
- Workflow attempt: 1.
- Independent remote commit and execution verification passed.
- Two CI-only files changed.
- 338 insertions and one deletion.
- Local Python compilation passed.
- Workflow YAML and trigger validation passed.
- Git whitespace validation passed.
- Exact reuse of four existing container workflow steps verified.
- Hosted Ubuntu 24.04.5 LTS x86_64 verified.
- Pinned Trivy 0.77.0 provisioning reconfirmed.
- Hosted local Docker endpoint verified.
- Clean Linux AMD64 runner image build passed.
- Image build duration: 45 seconds.
- Immutable runner image ID:
  sha256:cfde996b8a32030300035893acd0c854a454cd5a0fa3682c6707ffed48d54d40.
- Git source revision label verified.
- Runner command and working directory verified.
- Committed source verification: 398/398 files.
- Unexpected source files: zero.
- Owned source inspection container removed.
- Isolated vulnerability database acquisition passed.
- Database repository: mirror.gcr.io/aquasec/trivy-db:2.
- Database schema version: 2.
- Database updated: 2026-12-19 07:05:14.796755 UTC.
- Database next update: 2026-12-20 07:05:14.796754 UTC.
- Database age before scanning: 4.072 hours.
- Database age after scanning: 4.083 hours.
- Existing zero-to-24-hour freshness policy preserved.
- Declared next-update deadline verified before and after scanning.
- Database SHA-256:
  10e033ea7354f241f1270df41317a9835e5d1e4ad312e068b6682e2bcd042b91.
- Database and metadata fingerprint consistency verified.
- Database acquisition and verification: 7 seconds.
- Discovery restricted to verified local Docker image identity.
- Vulnerability-only scanning enabled.
- OS and library package assessment enabled.
- All severity levels and unfixed vulnerabilities included.
- Database updates disabled during discovery.
- Offline dependency identification enabled.
- Empty controlled configuration and ignore files used.
- Trivy environment overrides rejected by workflow checks.
- Telemetry and version checks disabled.
- Discovery execution exit code: 0.
- Discovery report schema version: 2.
- Discovery report image ID matched the built image ID.
- Discovery report SHA-256:
  54e7eee855163db6475b9b1c9784b8cb8cbc046c097ad96529c8689f00329156.
- Scan result groups: 3.
- OS package assessment presence verified.
- Discovery and identity verification duration: 39 seconds.
- All 14 workflow steps completed successfully.
- Complete hosted job duration: 98 seconds.
- Raw vulnerability report and scanner diagnostics withheld.
- External artifact inventory: zero.
- Controlled negative-path identity and freshness tests deferred.
- Vulnerability severity counts not projected or independently assessed.
- Strict vulnerability policy enforcement remains pending.
- Existing qualified functional regression baselines preserved.
- No full regression repeated.
- No framework runtime, dependency or permanent test changes.
- No coding-agent invocation.
- Image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Next: Lesson 8.6.3 - Vulnerability Policy Enforcement.

## Lesson 8.6.3 - Vulnerability Policy Enforcement

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.6.
- Baseline commit:
  d559900f73e22a2617482da360dbee8407cdb3f5.
- Tested commit:
  0b032a9586f38ce3a18ee9ef5e8e25131c5a8949.
- Workflow run: 50481814395.
- Job: 155765340281.
- Workflow attempt: 1.
- Independent remote commit and execution verification passed.
- Four CI and documentation files changed.
- 230 insertions and 15 deletions.
- Codex used for scoped local implementation.
- Codex-reported synthetic qualification: 37/37 passed.
- Synthetic scenarios were not independently rerun by ChatGPT.
- Python compilation, YAML parsing and Bash syntax checks passed.
- Staged source independently reviewed.
- Git whitespace validation passed.
- Existing workflow triggers, action pin and permissions preserved.
- Pinned Trivy 0.77.0 provisioning reconfirmed.
- Clean Linux AMD64 runner build passed.
- Immutable runner image ID:
  sha256:6487c34a7aa3c3e8e05f8a4357d07af0c35405ae9d3f3cfdddbc908659f17cde.
- Committed source verification: 398/398 files.
- Unexpected source files: zero.
- Vulnerability database SHA-256:
  10e033ea7354f241f1270df41317a9835e5d1e4ad312e068b6682e2bcd042b91.
- Database age at final policy evaluation: 4.416 hours.
- Database freshness and fingerprint consistency verified.
- Discovery report SHA-256:
  0d7bd39ee7931e42217754390cdc4753d78a8b90a10d891a59f4cdce26fad48b.
- Existing validated discovery report reused through Trivy convert.
- No additional vulnerability discovery scan performed.
- HIGH and CRITICAL blocking records independently reconciled.
- Unfixed vulnerability findings retained by policy.
- Duplicate record multiplicity preserved by reconciliation contract.
- Discovery report, database and image identity remained unchanged.
- UNKNOWN vulnerability records: 0.
- LOW vulnerability records: 59.
- MEDIUM vulnerability records: 1125.
- HIGH vulnerability records: 14.
- CRITICAL vulnerability records: 0.
- Total vulnerability records: 1198.
- Blocking vulnerability records: 14.
- Matching historical blocking count does not establish identical
  vulnerability identities across assessments.
- Strict security gate exit code: 42.
- GitHub Actions process exit code: 42.
- Expected hosted workflow conclusion: failure.
- No infrastructure or evidence reconciliation failure detected.
- Security gate execution duration: 3 seconds.
- Complete hosted job duration: 99 seconds.
- Fourteen workflow steps succeeded.
- One workflow step failed as expected at the security gate.
- Raw scanner reports and diagnostics withheld.
- External artifact inventory: zero.
- No security policy exceptions approved.
- No policy relaxation or vulnerability suppression introduced.
- Hosted zero-blocker and infrastructure failure controls remain pending.
- Existing qualified functional regression baselines preserved.
- No full regression repeated.
- No framework runtime, dependency or permanent test changes.
- Unconditional image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Next: Lesson 8.6.4 - Controlled Security and Infrastructure Failures.

## Lesson 8.6.4 - Controlled Security and Infrastructure Failures

Date: 2026-12-19.

Status: Technical acceptance completed.

- Branch: feature/lesson-8.6.
- Baseline commit:
  946f1626f566a745181b7328843bb84a1eeb7039.
- Tested commit:
  8b070eea1cfae62a689bd53b3b14d9b8e0defcce.
- Workflow run: 50483982001.
- Job: 155771926646.
- Workflow attempt: 1.
- Independent remote commit and execution verification passed.
- Three CI and documentation files changed.
- 301 insertions and zero deletions.
- Codex used for scoped local implementation.
- Codex-reported local scenarios: 18/18 passed.
- Four additional local qualification harness checks reported passed.
- Synthetic fixture package UID compatibility independently reviewed
  and corrected before hosted execution.
- Python compilation, YAML parsing and Bash syntax checks passed.
- Git whitespace validation passed.
- Hosted Trivy 0.77.0 provisioning reconfirmed.
- Clean Linux AMD64 runner build passed.
- Runner image ID:
  sha256:87b438d27e462a03d8784eee4549b2649de0708a3f1f15897fd81a23e6ae1f05.
- Committed source verification: 398/398 files.
- Unexpected source files: zero.
- Vulnerability database SHA-256:
  10e033ea7354f241f1270df41317a9835e5d1e4ad312e068b6682e2bcd042b91.
- Final database age: 4.811 hours.
- Discovery report SHA-256:
  fb1a772d71172a9a154440635db16dd4382848ca8b66c7584f8619887644e14e.
- Hosted controlled qualification: 18/18 scenarios passed.
- Actual pinned converter synthetic report scenarios: 4/4.
- Nonblocking synthetic report exit code: 0.
- HIGH and CRITICAL synthetic report exit code: 42.
- UNKNOWN-only synthetic report exit code: 1.
- UNKNOWN with blocking findings exit code: 42.
- Synthetic database rejection scenarios: 6/6.
- Synthetic discovery rejection scenarios: 3/3.
- Mocked converter failure scenarios: 2/2.
- Actual checksum mechanism controls: 2/2.
- Actual Docker-only missing-image control: passed.
- Missing-image scanner exit code: 1.
- No successful missing-image scan report produced.
- Missing-image scanner used an isolated database copy.
- Synthetic controls remained isolated from production evidence.
- Production discovery, database, metadata and image identity preserved.
- Controlled qualification duration: 7 seconds.
- Production policy evaluated unchanged original discovery report.
- Production vulnerability records:
  UNKNOWN=0 LOW=59 MEDIUM=1125 HIGH=14 CRITICAL=0.
- Total vulnerability records: 1198.
- Blocking vulnerability records: 14.
- Production blocking findings reconciliation passed.
- Production security gate exit code: 42.
- Expected hosted workflow conclusion: failure.
- Fifteen workflow steps succeeded.
- One workflow step failed as expected at the production security gate.
- Complete hosted job duration: 92 seconds.
- No external artifacts published.
- Raw scanner reports and diagnostics withheld.
- No additional real runner discovery scan performed.
- Complete scanner provisioning failure remains unqualified.
- Checksum negative control covers the verification mechanism only.
- Synthetic and mocked controls do not establish remediation.
- Existing qualified functional regression baselines preserved.
- No full regression repeated.
- No framework runtime, dependency or permanent test changes.
- No policy relaxation or vulnerability exceptions introduced.
- Unconditional image security acceptance remains blocked.
- Issue #80 and ARCH-008 remain open.
- Main and pull request triggers remain deferred.

Next: Lesson 8.6.5 - Security Gate Acceptance.

## Lesson 8.6.5 - Security Gate Acceptance

Date: 2026-12-19.

Status: Technical acceptance completed within qualified scope.

- Branch: feature/lesson-8.6.
- Lesson baseline:
  457c35588fde44e47d362476aa74187aa61885bc.
- Acceptance baseline:
  e2f8cb057b59ef7828db9f18461b129ecad904a8.
- Final hosted tested commit:
  8b070eea1cfae62a689bd53b3b14d9b8e0defcce.
- Final hosted workflow run: 50483982001.
- Four hosted qualification runs independently verified.
- Two successful workflow qualification runs.
- Two expected blocking-security workflow failures.
- Automated pinned Trivy provisioning accepted.
- Database freshness and integrity verification accepted.
- Immutable image and committed source verification accepted.
- Strict vulnerability policy enforcement accepted.
- Controlled security and infrastructure qualification: 18/18 passed.
- Nonblocking synthetic security outcome verified.
- Blocking and infrastructure failure distinction verified.
- Native security gate exit codes 0, 1 and 42 preserved.
- Production security gate remains enforced without exceptions.
- Latest production blocking vulnerability records: 14 HIGH.
- Latest CRITICAL and UNKNOWN vulnerability records: zero.
- Latest total vulnerability records: 1198.
- Latest production security gate exit code: 42.
- Zero external artifacts across all four qualification runs.
- Raw vulnerability reports and scanner diagnostics withheld.
- Existing SHA-pinned checkout action and permissions preserved.
- Native hosted regression baseline: 2584 passed, 1 expected skip.
- Containerized hosted regression baseline: 2584 passed, 1 expected skip.
- Sequential hosted GAD regression baseline: 53 passed, zero skips.
- Existing platform-specific skip rationale preserved.
- Permanent security readiness contract updated.
- No framework runtime, dependency or permanent test changes.
- No executable workflow changes in this acceptance sublesson.
- Complete scanner provisioning failure remains unqualified.
- Independent scanner release signature verification remains unqualified.
- Synthetic controls do not establish real vulnerability remediation.
- Existing security evidence applies to the tested image and database.
- Unconditional runner image security acceptance remains blocked.
- SEC-IMG-001, issue #80, remains open.
- ARCH-008 remains open.
- Main and pull request workflow triggers remain deferred.
- Required checks and final pipeline integration remain deferred.

Lesson 8.6 security gate technical acceptance completed.
Unconditional image security acceptance is not granted.

Next: Lesson 8.6 pull request, merge and final integration verification.

## Lesson 8.6 - Final Integration Checkpoint

Date: 2026-12-19.

Status: Completed, merged and independently verified.

- Pull request: #88.
- Baseline commit:
  457c35588fde44e47d362476aa74187aa61885bc.
- Final feature commit:
  ee333d00790f8b6faaaf6a643bdf66fc29e831a7.
- Merge commit:
  1cb240ea1667a6311f26e068c4dd991230e59bbf.
- Regular merge preserving all nine lesson commits.
- Six changed files, 1333 insertions and two deletions.
- Independent remote merge verification passed.
- Local and remote main synchronized.
- Verified identical feature and merge tree:
  40f64db5e7a7f4a6d46ffaea317fc1ba02244fbd.
- Post-merge source differences: zero.
- All five security and quality gate sublessons technically accepted.
- Four hosted qualification runs independently verified.
- Two successful hosted workflow qualifications.
- Two expected blocking-security workflow failures.
- Final hosted qualification run: 50483982001.
- Final controlled security qualification: 18/18 passed.
- Pinned Trivy 0.77.0 provisioning accepted.
- Database freshness and fingerprint verification accepted.
- Immutable image and committed source verification accepted.
- Independent blocking vulnerability reconciliation accepted.
- Security exit codes 0, 1 and 42 qualified within tested scenarios.
- Actual Docker-only missing-image failure verified.
- No successful report produced for the missing-image scan.
- Latest assessed production vulnerability records: 1198.
- Latest blocking vulnerability records: 14 HIGH.
- Latest CRITICAL and UNKNOWN severity records: zero.
- Latest production gate exit code: 42.
- Production gate correctly fails closed.
- No vulnerability policy relaxation or exceptions approved.
- Original production security evidence preserved during controls.
- Zero external artifacts across all qualification runs.
- Raw scanner reports and diagnostics withheld.
- Native hosted regression baseline: 2584 passed, 1 expected skip.
- Containerized hosted regression baseline: 2584 passed, 1 expected skip.
- Sequential hosted GAD regression baseline: 53 passed, zero skips.
- Existing platform-specific skip rationale preserved.
- No framework runtime, dependency or permanent test changes.
- Documentation-only duplicate CI executions omitted with explicit approval.
- No duplicate post-merge regression required.
- Complete scanner provisioning failure remains unqualified.
- Independent scanner release signature verification remains unqualified.
- Historical security evidence applies to recorded image and database identities.
- Unconditional image security acceptance remains blocked.
- SEC-IMG-001, issue #80, remains open.
- ARCH-008 remains open.
- Main and pull request triggers remain deferred.
- Required checks and final pipeline orchestration remain deferred.
- Feature branch cleanup follows this checkpoint.

Next: Lesson 8.7.1 - Complete Pipeline Orchestration.

## Lesson 8.7.1 - Complete Pipeline Orchestration

Date: 2026-12-19.

Status: Technical acceptance completed within the verified scope.

- Branch: feature/lesson-8.7.
- Baseline commit:
  afe59e5e86cd7b08b2fb09abfd46d1e3984e689d.
- Tested implementation commit:
  cae8fc2f199f0b7317ed25f34c6909756ba1aeef.
- Workflow: Agentic QA CI.
- Hosted workflow run: 50486742292.
- Independent remote source and execution verification passed.
- Two implementation files changed, 896 insertions.
- Three independent Ubuntu 24.04 AMD64 hosted jobs.
- Workflow restricted to pushes to feature/lesson-8.7.
- Existing qualification workflows preserved.
- Independent YAML and Bash syntax verification passed.
- Bash syntax verification: 42/42.
- Codex-reported simulated execution paths: 24/24.
- Native hosted regression: 2584 passed, 1 expected skip.
- Native regression duration: 98.31 seconds.
- Container regression: 2584 passed, 1 expected skip.
- Container regression duration: 73.43 seconds.
- Native and container pytest process exit codes: zero.
- Existing platform-specific skip rationale preserved.
- Exact dependency pins verified: 46/46.
- One QA runner image build.
- Runner image ID:
  sha256:9abcd3144d24d6db223f3b52e86ea840d420b309f57d87659b38ea40d4d18949.
- Committed image source verification: 398/398.
- Unexpected source files: zero.
- Container regression and security image identity matched.
- Container resource budgets and network isolation verified.
- Container cleanup passed.
- Sequential hosted GAD regression: 53 passed, zero skips.
- GAD regression duration: 103.31 seconds.
- Chromium, Firefox and WebKit: 16 cases each.
- Browser-independent GAD cases: five.
- GAD provisioning, dataset verification and cleanup passed.
- Structured reporting qualification: 77/77.
- Structured report consumption: 13/13.
- Publication integrity: 26/26.
- Secure transfer staging: 11/11.
- Failure evidence and retention: 27/27.
- POSIX symbolic-link verification passed.
- Controlled security qualification: 18/18.
- Trivy 0.77.0 provisioning and integrity verified.
- Vulnerability database freshness and identity verified.
- Vulnerability database SHA-256:
  10e033ea7354f241f1270df41317a9835e5d1e4ad312e068b6682e2bcd042b91.
- Discovery report SHA-256:
  03fb57a81e43c07b443501fde66cdb7ca848c9ab350cda97c1d6b00af276ba76.
- Production vulnerability records:
  UNKNOWN=0 LOW=59 MEDIUM=1125 HIGH=14 CRITICAL=0.
- Total vulnerability records: 1198.
- Blocking vulnerability records: 14.
- Production security gate exit code: 42.
- Expected overall workflow conclusion: failure.
- Native and GAD jobs completed successfully.
- Container job failed only at the production security gate.
- Zero external artifacts published.
- No cross-job image transfer or deployment.
- No vulnerability suppression or policy relaxation.
- No framework runtime, dependency or permanent test changes.
- Integrated functional failure propagation source-reviewed
  and locally simulated; actual hosted failure-path execution
  remains an end-to-end verification consideration.
- Unconditional image security acceptance remains blocked.
- SEC-IMG-001, issue #80, and ARCH-008 remain open.
- Security evidence applies to the tested image and database.
- Duplicate documentation-only CI execution omitted with
  explicit user approval under the risk-based regression policy.

Next: Lesson 8.7.2 - Pull Request and Main Branch Triggers.

## Lesson 8.7.2 - Pull Request and Main Branch Triggers

Date: 2026-12-19.

Status: Technical acceptance completed within the verified scope.

- Branch: feature/lesson-8.7.
- Baseline commit:
  a3fc10014ab96afe11d10f27e2e814f0b58a4d73.
- Tested implementation commit:
  8859e4b4a256ea91e59b3629d293c1d122b2348b.
- Hosted workflow run: 50488294148.
- Independent remote source and execution verification passed.
- One workflow file changed, 77 insertions and six deletions.
- Push triggers enabled for main and feature/lesson-8.7.
- Pull request triggers enabled for main:
  opened, synchronize and reopened.
- Three identical event-specific source identity guards.
- Commit identity and clean checkout verification preserved.
- Independent Bash syntax verification: 42/42.
- Independent controlled event/ref scenarios: 10/10.
- Unsupported events and refs correctly rejected.
- All other workflow content unchanged.
- Hosted feature push source verification: three jobs passed.
- Actual hosted pull request and main push qualification deferred
  to subsequent integration verification.
- Native regression: 2584 passed, one expected skip, 96.88 seconds.
- Container regression: 2584 passed, one expected skip, 89.47 seconds.
- Sequential GAD regression: 53 passed, zero skips, 103.40 seconds.
- Structured reporting qualification: 77/77.
- Controlled security qualification: 18/18.
- Exact dependency pins verified: 46/46.
- Runner image builds: one.
- Runner image ID:
  sha256:afa835a828eaeb5af6a8ff764b5c8a15d34f8c5547db96be68e3ecba6f1cf4e9.
- Committed source verification: 398/398.
- Unexpected source files: zero.
- Regression and security image identity matched.
- Container resource budgets and cleanup verified.
- GAD dataset verification and ownership-aware cleanup passed.
- Vulnerability database SHA-256:
  10e033ea7354f241f1270df41317a9835e5d1e4ad312e068b6682e2bcd042b91.
- Discovery report SHA-256:
  f771efd4badec01f16ad98595c570e0d84b5f611b7c15a04b51cda3096c1839c.
- Production vulnerability records:
  UNKNOWN=0 LOW=59 MEDIUM=1125 HIGH=14 CRITICAL=0.
- Total vulnerability records: 1198.
- Blocking vulnerability records: 14.
- Production security gate exit code: 42.
- Expected overall hosted workflow conclusion: failure.
- Zero external artifacts published.
- Security policies and permissions preserved.
- No framework runtime, dependency or permanent test changes.
- No main branch modification or pull request creation.
- Temporary feature push trigger retained for qualification.
- Unconditional image security acceptance remains blocked.
- SEC-IMG-001, issue #80, and ARCH-008 remain open.
- Duplicate documentation-only CI execution omitted with
  explicit user approval under the risk-based regression policy.

Next: Lesson 8.7.3 - Timeouts, Concurrency and Execution Efficiency.

## Lesson 8.7.3 - Timeouts, Concurrency and Execution Efficiency

Date: 2026-12-19.

Status: Technical acceptance completed within the verified scope.

- Branch: feature/lesson-8.7.
- Baseline commit:
  346e80787e2c22399e0e48f0bacae5bb27c4a36e.
- Tested implementation commit:
  bb1ac6a10aaa02615c8271cd0ab6b8de3650ec6e.
- Hosted workflow run: 50489379716.
- Independent remote source and execution verification passed.
- One workflow file changed, 14 insertions and six deletions.
- Workflow-level concurrency configuration introduced.
- Superseded feature and pull request runs configured
  for cancellation within their respective ref groups.
- Main branch runs use independent run-specific groups.
- Independent job execution preserved.
- Job timeout budgets: native 45, container 55, GAD 30 minutes.
- Eight targeted step timeout changes verified.
- Independent YAML validation and Bash syntax verification passed.
- Bash syntax verification: 42/42.
- All other workflow content unchanged.
- Hosted execution completed within revised timeout budgets.
- Native job log duration: 207.50 seconds.
- Container job log duration: 187.49 seconds.
- GAD job log duration: 178.54 seconds.
- Native regression: 2584 passed, one expected skip, 101.28 seconds.
- Container regression: 2584 passed, one expected skip, 92.05 seconds.
- Sequential GAD regression: 53 passed, zero skips, 82.37 seconds.
- Structured reporting qualification: 77/77.
- Controlled security qualification: 18/18.
- Exact dependency pins verified: 46/46.
- Runner image builds: one.
- Runner image ID:
  sha256:07870738041aaba3d5088d901f51560a924f5fe414bc38367078af5925cb1300.
- Committed source verification: 398/398.
- Unexpected source files: zero.
- Regression and security image identity matched.
- Container resource budgets, isolation and cleanup verified.
- GAD dataset verification and ownership-aware cleanup passed.
- Vulnerability database SHA-256:
  10e033ea7354f241f1270df41317a9835e5d1e4ad312e068b6682e2bcd042b91.
- Discovery report SHA-256:
  f97b927da00ec09428f8001576df794c2e6f480394562a8217b1955401af0df9.
- Production vulnerability records:
  UNKNOWN=0 LOW=59 MEDIUM=1125 HIGH=14 CRITICAL=0.
- Total vulnerability records: 1198.
- Blocking vulnerability records: 14.
- Production security gate exit code: 42.
- Expected overall hosted workflow conclusion: failure.
- Zero external artifacts published.
- Actual superseded-run cancellation and deliberate timeout
  enforcement remain unqualified.
- No framework runtime, dependency or permanent test changes.
- No caching, worker-count changes or additional dependencies.
- Existing security, ownership and reporting safeguards preserved.
- Unconditional image security acceptance remains blocked.
- SEC-IMG-001, issue #80, and ARCH-008 remain open.
- Duplicate documentation-only CI execution omitted with
  explicit user approval under the risk-based regression policy.

Next: Lesson 8.7.4 - Required Checks and Merge Governance.

## Lesson 8.7.4 - Required Checks and Merge Governance

Date: 2026-12-19.

Status: Technical acceptance completed within the verified scope.

- Branch: feature/lesson-8.7.
- Baseline commit:
  7b8c21624bf3a0c6dacc732aac0b3717fb0136bf.
- GitHub repository ruleset ID: 29989353.
- Ruleset name: Main Branch - Agentic QA Governance.
- Enforcement: active.
- Target: refs/heads/main.
- Independent remote ruleset configuration verification passed.
- Effective branch rules verified through authenticated CLI output.
- Main branch protection enabled.
- Pull requests required.
- Required status checks:
  - Native regression and local reporting.
  - Container regression and image security.
  - Sequential GAD integration.
- All three checks bound to GitHub Actions application ID 15368.
- Strict up-to-date branch requirement enabled.
- Regular merge commits required.
- Force pushes and main branch deletion prohibited.
- Zero bypass actors, including administrator bypass.
- Zero mandatory approving reviewers for single-maintainer operation.
- Review conversation resolution required.
- Stale review approval dismissal enabled.
- Independent source review and explicit merge authorization preserved.
- Feature branch remains unaffected by the ruleset.
- Main revision unchanged:
  afe59e5e86cd7b08b2fb09abfd46d1e3984e689d.
- No workflow, runtime, dependency or test modifications.
- No additional hosted regression initiated.
- Actual pull request merge enforcement remains unqualified
  until Lesson 8.7.5.
- Latest production security gate exit code: 42.
- Latest blocking vulnerability records: 14.
- SEC-IMG-001, issue #80, and ARCH-008 remain open.
- Successful final integration remains blocked by unresolved
  security findings under the newly enforced merge policy.
- No security exemptions or administrator bypass approved.
- Duplicate documentation-only CI execution omitted with
  explicit user approval under the risk-based regression policy.

Next: Lesson 8.7.5 - End-to-End Pipeline Verification.

## Lesson 8.7.5 - End-to-End Pipeline Verification

Date: 2026-12-19.

Status: Technical acceptance completed within the verified scope.

- Branch: feature/lesson-8.7.
- Baseline commit:
  df46146d14e854365701d85d32cf8a70a9d8224a.
- Tested implementation commit:
  cffb1f11602e81019112701df0572e29f49c3895.
- Temporary feature push trigger retired.
- Three source identity guards updated.
- Permanent main push and pull request triggers preserved.
- Independent Bash syntax verification: 42/42.
- Independent controlled event/ref scenarios: 10/10.
- All other workflow content unchanged.
- No additional feature push workflow execution.
- Pull request: #89.
- Hosted pull request workflow run: 50506353393.
- Actual pull request event and source identity verified.
- Simulated merge revision:
  93cea8e9e661dda36734635098a080a9726066a9.
- Identical feature and simulated merge tree:
  ee60b23b155deccb047c9fde5e2d5b0cc4de8e58.
- Three source identity guards passed during hosted execution.
- Native regression: 2584 passed, one expected skip, 84.55 seconds.
- Container regression: 2584 passed, one expected skip, 96.93 seconds.
- Sequential GAD regression: 53 passed, zero skips, 90.88 seconds.
- Existing platform-specific skip rationale preserved.
- Structured reporting qualification: 77/77.
- Controlled security qualification: 18/18.
- Exact dependency pins verified: 46/46.
- Runner image builds: one.
- Runner image ID:
  sha256:9e09f71d3f1117defabf2e8b999e5fec9ddaf17c16822837d54936e8f591a207.
- Committed source verification: 398/398.
- Unexpected source files: zero.
- Regression and security image identity matched.
- Container resource limits, isolation and cleanup verified.
- GAD dataset verification and ownership-aware cleanup passed.
- Trivy 0.77.0 provisioning and integrity verified.
- Vulnerability database freshness and identity verified.
- Vulnerability database SHA-256:
  caf653d505e6a75b159b489929ff41a5168957b7dd1ef90dd8b3bcf92086dbd0.
- Discovery report SHA-256:
  5872c302802f5c727154f8bfb6a6cf7d84032dac946d0b257234838eda179671.
- Production vulnerability records:
  UNKNOWN=0 LOW=59 MEDIUM=1125 HIGH=14 CRITICAL=0.
- Total vulnerability records: 1198.
- Blocking vulnerability records: 14.
- Production security gate exit code: 42.
- Native and GAD jobs completed successfully.
- Container job failed only at the production security gate.
- Expected overall workflow conclusion: failure.
- Zero external artifacts published.
- All three required checks completed and originated from
  GitHub Actions application ID 15368.
- PR has no source merge conflicts.
- PR merge governance status: blocked.
- Actual required-check merge restriction independently verified.
- No merge attempt or administrator bypass.
- Main revision remains unchanged.
- Successful main push qualification remains pending.
- Actual hosted functional failure propagation, superseded-run
  cancellation and deliberate timeout enforcement remain unqualified.
- No vulnerability suppression or policy relaxation.
- Unconditional image security acceptance remains blocked.
- SEC-IMG-001, issue #80, and ARCH-008 remain open.
- Documentation checkpoint push deferred with explicit user approval
  to avoid duplicate PR regression and missing required checks.

Next: Lesson 8.7.6 - Final Integration and Chapter 8 Closure.

Successful final integration requires resolution of the
blocking image security findings.

## Lesson 8.7.6 - Final Integration and Chapter 8 Closure

Date: 2026-12-19.

Status: Technically completed, merged and independently verified
within the approved acceptance scope.

### Architecture decision

Source integration eligibility and unconditional image security
acceptance are separate decisions.

The user explicitly approved the revised architecture.
Verified HIGH or CRITICAL vulnerability findings remain visible
in routine CI and continue to block strict image acceptance.

Routine source integration requires verified functional regression,
valid security evidence, successful controlled security qualification,
and zero UNKNOWN findings.

The strict security evaluator retains exit codes 0, 1 and 42.
No vulnerability suppression or administrator bypass approved.

### Implementation qualification

- Implementation commit:
  8e560d7ca2af9eb993df7133c5e87c56a12d5c59.
- Five implementation and documentation files changed.
- 152 insertions and 17 deletions.
- Independent Bash syntax verification: 54/54.
- Independent controlled verdict scenarios: 22/22.
- Independent event/ref scenarios: 8/8.
- Independent strict evaluator synthetic scenarios: 7/7.
- Existing runtime and dependency contracts preserved.
- Separate manual strict image security workflow introduced.
- Existing security evaluator policy retained.

### Pull request qualification

- Pull request: #89.
- Hosted workflow run: 50510032956.
- Simulated merge revision:
  4bcb170aaebb99e6994997d48bd1a785aac1bfe3.
- Native regression: 2584 passed, one expected skip.
- Container regression: 2584 passed, one expected skip.
- Sequential GAD regression: 53 passed, zero skips.
- Structured reporting qualification: 77/77.
- Controlled security qualification: 18/18.
- Production strict security verdict: 42.
- Verified blocking vulnerability records: 14.
- Source integration security evidence accepted.
- All three hosted jobs completed successfully.
- Zero external artifacts published.

### Merge governance and integration

- Active ruleset ID: 29989353.
- Three required checks bound to GitHub Actions ID 15368.
- Container required check renamed to:
  Container regression and security evidence.
- Ruleset configuration otherwise preserved.
- Strict up-to-date branch policy retained.
- Regular merge commits required.
- Zero bypass actors.
- PR #89 independently verified as mergeable and clean.
- Baseline main commit:
  afe59e5e86cd7b08b2fb09abfd46d1e3984e689d.
- Final feature commit:
  8e560d7ca2af9eb993df7133c5e87c56a12d5c59.
- Merge commit:
  829c3633da04f6b5f45610c50aee554a1da1a990.
- All ten feature commits preserved.
- Identical feature, simulated merge and final merge tree:
  76a17a784061743c9f20750e545894d13a225d3b.
- Independent remote merge verification passed.

### Main branch qualification

- Hosted workflow run: 50511063228.
- Actual main push event and exact source revision verified.
- Overall workflow conclusion: success.
- All three hosted jobs completed successfully.
- Native regression: 2584 passed, one expected skip, 100.47 seconds.
- Container regression: 2584 passed, one expected skip, 100.31 seconds.
- Sequential GAD regression: 53 passed, zero skips, 82.38 seconds.
- Platform-specific skip rationale preserved.
- Exact dependency pins verified: 46/46.
- Structured reporting qualification: 77/77.
- Controlled security qualification: 18/18.
- Runner image builds: one.
- Runner image ID:
  sha256:fe7e8614e510e97ff5ec5d5dd330b163eff4d7f81a41799e4b3567b8efcfb667.
- Committed source verification: 398/398.
- Unexpected source files: zero.
- Container regression and security image identity matched.
- Container resource limits, isolation and cleanup verified.
- GAD dataset verification and ownership-aware cleanup passed.
- Discovery report SHA-256:
  f916d86eadfe746cdfbf5385758a785a4bae39969126d72ef3d8ed3d7bf647cd.
- Source integration security evidence accepted.
- Strict security verdict 42 remained visible as a warning.
- Zero external artifacts published.

### Independent strict image security qualification

- Workflow: Agentic QA - Image Security Acceptance.
- Hosted workflow run: 50512945763.
- Actual workflow_dispatch event on main verified.
- Exact merged source revision verified.
- Separately built runner image ID:
  sha256:5adbb25cd69eb262cbb99dbf5621b101f845ba041c2100a9105fd2a50404609c.
- Committed source verification: 398/398.
- Unexpected source files: zero.
- Trivy 0.77.0 provisioning and archive integrity verified.
- Controlled security qualification: 18/18.
- Database freshness and identity verified.
- Database SHA-256:
  caf653d505e6a75b159b489929ff41a5168957b7dd1ef90dd8b3bcf92086dbd0.
- Discovery report SHA-256:
  1883d976d3b37cd041dbca068133c08c1a3b82cc3b0ffc810cbb8ae1391674bc.
- Vulnerability records:
  UNKNOWN=0 LOW=59 MEDIUM=1125 HIGH=14 CRITICAL=0.
- Total vulnerability records: 1198.
- Blocking vulnerability records: 14.
- Strict security gate exit code: 42.
- Expected workflow conclusion: failure.
- Only vulnerability policy enforcement failed.
- Zero external artifacts published.

### Remaining acceptance boundaries

- Unconditional runner image security acceptance remains blocked.
- SEC-IMG-001, issue #80, and ARCH-008 remain open.
- Strict acceptance evidence applies to the exact evaluated image
  and vulnerability database.
- Complete scanner provisioning failure and independent release
  signature verification remain unqualified.
- Actual hosted functional failure propagation, superseded-run
  cancellation and deliberate timeout enforcement remain unqualified.
- Actual external artifact expiration and deletion remain unobserved.
- Real regression artifact publication remains deferred.
- No registry publication, deployment, image promotion or GitOps
  writeback introduced.
- No claim of vulnerability-free operation or production readiness.

## Chapter 8 - Final Acceptance

Date: 2026-12-19.

Status: All planned sublessons technically completed within
the verified and explicitly approved scope.

- Lessons completed: 7/7.
- Sublessons completed: 36/36.
- Chapter progress: 100%.
- Native and container hosted regression qualified.
- Sequential hosted GAD integration qualified.
- Structured reporting and controlled security gates qualified.
- Permanent pull request and main push execution qualified.
- Required checks and regular merge governance operational.
- Independent strict image security acceptance workflow qualified.
- Unresolved image security findings remain explicitly tracked.
- Existing Windows regression baseline preserved.
- Final documentation integrated through normal protected-branch
  governance, without bypassing required checks.

Next: Subsequent chapter planning and user approval.

## Chapter 9 - Agentic QA Engineering Planning

Date: 2026-12-19.

Status: Curriculum approved; implementation not started.

- Baseline: b64b3013e3a85bed552a847da2931e06ffff831b.
- Chapter 8 completed and independently verified.
- Eight lessons and 40 sublessons approved.
- Completed sublessons: 0/40.
- Chapter progress: 0%.
- State-driven STLC selected as the architectural foundation.
- Existing QA execution infrastructure will be reused.
- Agent tools will operate through validated, approved interfaces.
- Agent evaluation remains distinct from deterministic regression.
- Existing merge governance and security policies remain applicable.
- Strict image security acceptance remains blocked.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.
- Chapter 10 reserved for MCP and final project integration.
- Total course chapters: 10.
- No runtime, dependency, workflow or test changes.

Detailed curriculum: docs/chapter-9-plan.md.

Next: Lesson 9.1.1 - Existing Framework Inventory and Agentic Readiness.

## Lesson 9.1.1 - Existing Framework Inventory and Agentic Readiness

Date: 2026-12-19.

Status: Technical inventory completed; integration pending.

- Branch: feature/lesson-9.1.
- Baseline: 1f1f5e72f1ab5b6a796647208e768c75a550ea55.
- Repository inventory: 422 tracked files.
- Python 3.12.1 verified.
- Dependency integrity passed.
- Chapter 9 planning CI run 50533429645: three successful jobs.
- Reusable framework capabilities and integration boundaries identified.
- Existing agent-facing integration gaps documented.
- State-driven STLC remains the approved architectural direction.
- No new dependencies, runtime changes or permanent tests.
- No coding-agent invocation.
- Existing security acceptance limitations preserved.
- Duplicate local regression omitted under risk-based regression policy.

Inventory: docs/agentic-readiness-inventory.md.

Next: Lesson 9.1.2 - LLMs, Agents, Workflows, Tools and Orchestration.

## Lesson 9.1.2 - LLMs, Agents, Workflows, Tools and Orchestration

Date: 2026-12-19.

Status: Technical learning completed; integration pending.

- Branch: feature/lesson-9.1.
- Baseline: be181f3cd6fc7da8a1ca10dfb9ad3a4805da3c57.
- Conceptual agent loop implemented as a temporary experiment.
- Deterministic model substitute and simulated observations.
- Three expected scenarios verified: 3/3.
- Passing and failing test outcomes preserved.
- Insufficient evidence classification demonstrated.
- Unauthorized shell action rejected.
- Workflow completion distinguished from test success.
- Actual LLM integration and budget exhaustion remain unqualified.
- No API calls, token consumption or new dependencies.
- No permanent runtime or test changes.
- No coding-agent invocation.
- Duplicate local regression omitted under risk-based policy.

Next: Lesson 9.1.3 - State-Driven STLC Methodology.

## Lesson 9.1.3 - State-Driven STLC Methodology

Date: 2026-12-19.

Status: Technical learning completed; integration pending.

- Branch: feature/lesson-9.1.
- Baseline: a027f6bdfbd0ffc173dcde1c88e9ffd691957c75.
- Six STLC phases and five progression gates defined.
- TESPECT reference concepts incorporated independently.
- Controlled feedback and revision invalidation defined.
- Requirement, design and execution coverage distinguished.
- Workflow status, test outcome and QA recommendation separated.
- Explicit insufficient evidence classification retained.
- Temporary state-transition experiment: 8/8 passed.
- Production state machine qualification remains pending.
- No runtime changes, dependencies or permanent tests.
- No coding-agent invocation.
- Duplicate local regression omitted under risk-based policy.

Methodology: docs/agentic-stlc-methodology.md.

Next: Lesson 9.1.4 - Agent Permissions and Trust Boundaries.

## Lesson 9.1.4 - Agent Permissions and Trust Boundaries

Date: 2026-12-19.

Status: Technical learning completed; integration pending.

- Branch: feature/lesson-9.1.
- Baseline: a460f218d451741bc64bedb737c80bb0f330065c.
- Agent capability authorization policy defined.
- Least privilege and deterministic authorization adopted.
- Untrusted model and application inputs identified.
- Existing GAD, reporting and Git governance restrictions preserved.
- OWASP prompt injection and excessive agency guidance reviewed.
- Temporary authorization experiment: 13/13 passed.
- Four allowed and nine denied scenarios verified.
- Simulated state, argument, identity and budget restrictions verified.
- Actual privileged execution and production authorization unqualified.
- No API calls, runtime changes, dependencies or permanent tests.
- No coding-agent invocation.
- Duplicate local regression omitted under risk-based policy.

Security policy: docs/agentic-trust-boundaries.md.

Next: Lesson 9.1.5 - Target Architecture and Acceptance.

## Lesson 9.1.5 - Target Architecture and Acceptance

Date: 2026-12-19.

Status: Architecture completed; integration pending.

- Branch: feature/lesson-9.1.
- Baseline: bb0b008dbacc82e997dd578b7b7d6d70613eec7d.
- Agentic target architecture defined.
- Existing QA execution framework remains authoritative.
- Python orchestration and existing schema validation selected.
- Provider-independent LLM integration selected.
- Specialized responsibilities within one initial agentic workflow.
- Additional orchestration frameworks deferred.
- Proposed implementation package: exercises/agentic_qa.
- Implementation sequence and acceptance requirements defined.
- Conceptual experiments: 24/24 passed across Lessons 9.1.2-9.1.4.
- Production agentic runtime qualification remains pending.
- No new dependencies or runtime changes.
- No coding-agent invocation.
- Existing security and integration requirements preserved.

Architecture: docs/agentic-target-architecture.md.

Lesson 9.1 technical scope completed: 5/5 sublessons.
Final integration pending.

## Lesson 9.1 - Final Integration Checkpoint

Date: 2026-12-20.

Status: Completed, merged and independently verified.

- Pull request: #92.
- Merge commit:
  c9544b706dd88e3b1f6025f993e9c96cbc2b6813.
- Post-merge hosted CI run: 50538035456.
- Exact merged source revision verified.
- All three mandatory CI jobs successful.
- Native regression: 2584 passed, one expected skip.
- Container regression: 2584 passed, one expected skip.
- Sequential GAD regression: 53 passed.
- Structured reporting qualification: 77/77.
- Source integration security evidence accepted.
- Strict image security verdict: 42.
- Blocking vulnerability records: 14.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.
- Local main synchronized and working tree clean.
- Previous feature branch removed locally and remotely.
- Lesson 9.1 completed: 5/5 sublessons.

## Lesson 9.2.1 - Model APIs, Tokens, Context and Costs

Date: 2026-12-20.

Status: Technical learning completed; integration pending.

- Branch: feature/lesson-9.2.
- Baseline:
  c9544b706dd88e3b1f6025f993e9c96cbc2b6813.
- Python 3.12.1 and dependency integrity verified.
- OpenAI and Anthropic token-counting documentation reviewed.
- Input, output, reasoning and cached token concepts covered.
- Context capacity and output reservation distinguished.
- Request cost and cumulative workflow budget covered.
- Decimal arithmetic used for monetary calculations.
- Temporary offline experiment: 8/8 assertions passed.
- Context and budget authorization: 6/6.
- Cost calculation assertions: 2/2.
- Exact context and budget boundaries verified.
- Simulated context and budget overflow rejected.
- Synthetic pricing and token counts used.
- No actual provider calls or API expenditure.
- Actual provider accounting and production budget
  enforcement remain unqualified.
- No runtime, dependency, workflow or permanent test changes.
- No coding-agent invocation.
- Duplicate local regression omitted under the risk-based
  regression policy using verified post-merge CI evidence.
- Approved architecture and security boundaries preserved.

Next: Lesson 9.2.2 - Provider-Independent LLM Interface.

## Lesson 9.2.2 - Provider-Independent LLM Interface

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Branch: feature/lesson-9.2.
- Baseline:
  404ef3735556fd1c6d7b40d3f78a7f9ee99c56f0.
- Introduced the exercises/agentic_qa package.
- Strict, frozen Pydantic request, response and token usage contracts.
- Nonblank text preserved without normalization.
- Invalid types, Boolean token counts and extra fields rejected.
- Unknown token usage distinguished from measured zero.
- Provider-independent LLMProvider protocol introduced.
- Two interchangeable test-local providers verified.
- Targeted regression: 51/51 passed.
- Independent source review passed.
- Compilation and dependency integrity passed.
- Python 3.12.1; Pydantic 2.14.4.
- No additional dependencies, API requests or expenditure.
- Existing execution, workflow, CI and security policies preserved.
- Actual provider qualification and budget enforcement remain pending.
- Full regression deferred to the applicable lesson integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Next: Lesson 9.2.3 - Structured Outputs and Schema Validation.

## Lesson 9.2.3 - Structured Outputs and Schema Validation

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Branch: feature/lesson-9.2.
- Baseline:
  3849bd74c3ddab053df43dda7c5b1ab801ab5ad6.
- Generic typed structured response validation introduced.
- Existing strict JSON decoder reused without modification.
- Complete JSON object required.
- Malformed JSON, duplicate keys, trailing content and
  nonfinite numbers rejected.
- Application-owned Pydantic schemas validated in strict mode.
- Parsing and schema validation failures distinguished.
- Fixed exception messages without original exception chaining.
- Structured output tests: 35/35 passed.
- Combined agentic targeted regression: 86/86 passed.
- Independent source and dependency reuse review passed.
- Compilation and dependency integrity passed.
- No additional dependencies or external model calls.
- Provider-native structured output qualification remains pending.
- Semantic validation and authorization remain separate concerns.
- Existing security and execution boundaries preserved.
- Full regression deferred to the applicable integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Next: Lesson 9.2.4 - Timeouts, Retries, Errors and Token Budgets.

## Lesson 9.2.4 - Timeouts, Retries, Errors and Token Budgets

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Branch: feature/lesson-9.2.
- Baseline:
  da2b457e6d03a4252c203565fb025e7dc8c919fa.
- Introduced sanitized provider failure classifications.
- Explicit provider timeout contract introduced.
- Strict execution policy validation implemented.
- Monotonic logical-request deadlines and bounded retries.
- Shared sequential token and attempt accounting implemented.
- Resource reservations precede each provider invocation.
- Known consumption reconciled across logical requests.
- Failed and late responses accounted for.
- Unknown usage retains reservations and blocks further calls.
- Reservation overruns retain known consumption and block calls.
- Independent review identified successful-return behavior
  when budget compliance could not be established.
- Corrected behavior rejects affected successful responses.
- Deadline precedence and classified failure behavior preserved.
- Bounded execution tests: 54/54 passed.
- Combined agentic targeted regression: 140/140 passed.
- No additional dependencies or external model calls.
- Hard cancellation, concurrent budget ownership and actual
  provider billing accuracy remain unqualified.
- Existing execution and security boundaries preserved.
- Full regression deferred to the applicable integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Next: Lesson 9.2.5 - Mock Provider and Controlled Live-Model Qualification.

## Lesson 9.2.5 - Mock Provider and Controlled Live-Model Qualification

Date: 2026-12-20.

Status: Technical acceptance completed within the approved
offline scope; integration pending.

- Branch: feature/lesson-9.2.
- Baseline:
  00f3c6bdae635c8e88290c08687a9582bb808aa2.
- Reusable deterministic sequential mock provider implemented.
- Ordered synthetic responses and classified failures supported.
- Fresh sanitized provider exceptions verified.
- Scenario exhaustion handled deterministically.
- Invocation metadata excludes raw request content.
- Mock provider tests: 22/22 passed.
- Combined agentic targeted regression: 162/162 passed.
- Independent source review passed.
- Compilation and dependency integrity passed.
- Windows sequential full regression:
  2742 passed, five expected skips, zero failures.
- Total collection: 2747 tests.
- Regression duration: 296.82 seconds.
- Previous functional baseline preserved.
- Ollama 0.40.25 installed and local-only server startup verified.
- Cloud features disabled; loopback binding verified.
- Local inference deferred with user agreement due to
  insufficient available host memory.
- No actual model invocation or paid API expenditure.
- Real-provider behavior, transport timeout enforcement and
  actual billing accuracy remain unqualified.
- No additional framework dependencies.
- Existing CI, execution and security boundaries preserved.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Lesson 9.2 technical scope completed: 5/5 sublessons,
within the approved acceptance boundaries.

Chapter 9 progress: 10/40 sublessons (25%).

Next: Lesson 9.2 final integration and PR qualification.

## Lesson 9.2 - PR Integration Correction

Date: 2026-12-20.

- Pull request: #93.
- Initial hosted CI run: 50601277899.
- Native regression: 2746 passed, one expected skip.
- Container regression: 2746 passed, one expected skip.
- Container and Docker attach exit codes: zero.
- Sequential GAD regression: 53 passed.
- Security evidence acceptance passed; strict verdict 42.
- Container job failed due to stale expected test count.
- Updated exact acceptance baseline from 2584 to 2746.
- Independent source review confirmed one-line correction.
- Compilation and Git whitespace validation passed.
- No functional regression, resource policy or security
  policy changes.
- Previous local regression evidence retained.
- Duplicate local regression omitted under the risk-based policy.
- Mandatory hosted CI requalification required.

## Lesson 9.2 - Final Integration Checkpoint

Lesson 9.2 was merged and independently verified on 2026-12-20
within the approved offline scope.

- [Pull request #93 and final integration evidence](https://github.com/yevgenylevin/agentic-qa-framework/pull/93).
- Merge commit `6a21f1ac6eca48a2e44af103641ae63acf021e06`.
  The merged tree matched the verified feature tree.
- [Post-merge CI run 50602440361](https://github.com/yevgenylevin/agentic-qa-framework/actions/runs/50602440361)
  passed all three required jobs.
- Native and container regression each passed 2746 tests with one
  expected skip. Windows regression passed 2742 with five expected skips.
  Sequential GAD passed 53 and the agentic targeted regression passed 162.
- Reporting and controlled security qualification passed. Strict image
  acceptance remains blocked with verdict 42 and 14 high-severity findings.
  SEC-IMG-001 (issue #80) and ARCH-008 remain open.
- The feature branch was deleted and local `main` was synchronized and clean.
- Live-model qualification remains deferred due to insufficient host memory.
  No model API expenditure was incurred.
- Chapter 9 progress is 10/40 sublessons (25%).

## Lesson 9.3.1 - STLC States, Events and Transition Contracts

Repository preflight and planning started on 2026-12-20. Local
`main` and `origin/main` matched the Lesson 9.2 merge commit.
Python 3.12.1 dependency integrity passed. The documentation-only
checkpoint reuses the verified Lesson 9.2 regression evidence.

- Use `feature/lesson-9.3` for implementation and include this checkpoint
  in the Lesson 9.3.1 commit.
- Translate the six approved STLC phases into typed states and events,
  with a deterministic transition table and explicit closure finalization.
  Keep workflow progress independent of test verdicts and release recommendations.
- Exercise every forward edge, representative specification feedback,
  an illegal phase skip, and an event after finalization with offline pytest.
  Verify that rejected transitions leave the input state intact.
- Implement gate evaluation in 9.3.2, persistence and recovery in 9.3.3,
  and controlled rollback, retry and human approval in 9.3.4.

Next is the student-led transition-table exercise and implementation
of the 9.3.1 contracts.

### Lesson 9.3.1 - Technical Acceptance

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Six approved STLC phases and typed workflow events implemented.
- Five forward and seven feedback transitions supported.
- Explicit closure finalization and terminal behavior verified.
- Strict and immutable workflow contracts introduced.
- Independent review identified candidate consistency gap.
- Corrected candidate validation using canonical transition
  resolution without duplicating the allowlist.
- Structural transition validity remains separate from authorization.
- Workflow tests: 88/88 passed.
- Combined agentic targeted regression: 250/250 passed.
- Independent source review, compilation, dependency integrity
  and whitespace checks passed.
- No additional dependencies or external model calls.
- Full regression deferred to the applicable integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Chapter 9 progress: 11/40 sublessons (27.5%).

Next: Lesson 9.3.2 - Deterministic Quality Gates.

## Lesson 9.3.2 - Deterministic Quality Gates

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Implemented five deterministic quality gates using
  strict and immutable readiness evidence contracts.
- Canonical workflow transition resolution reused.
- Missing, mismatched and insufficient evidence blocks gates.
- Feedback and finalization distinguished from satisfied gates.
- Gate evaluation does not authorize execution.
- Actual test outcomes remain independent of gate satisfaction.
- Independent review identified decision consistency gap.
- Corrected gate, status and reasons to derive from evidence
  instead of accepting independently supplied decisions.
- Quality gate tests: 54/54 passed.
- Combined agentic targeted regression: 304/304 passed.
- Independent source review, compilation, dependency integrity
  and whitespace checks passed.
- Evidence provenance and actual report validation remain pending.
- No additional dependencies or external model calls.
- Full regression deferred to the applicable integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Chapter 9 progress: 12/40 sublessons (30%).

Next: Lesson 9.3.3 - Workflow Persistence and Recovery.

## Lesson 9.3.3 - Workflow Persistence and Recovery

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Versioned immutable workflow checkpoints implemented.
- Unique workflow identity and ordered revision history.
- Initial checkpoint starts in active requirements at revision zero.
- Recovery replays canonical transitions and recomputes forward gates.
- Invalid histories and inconsistent checkpoint states rejected.
- Stale revisions, identity mismatches and rewritten history rejected.
- Existing atomic JSON writer and strict decoder reused.
- Failed atomic replacement preserves the previous checkpoint.
- Sanitized persistence error classifications verified.
- Persistence tests: 49/49 passed.
- Combined agentic targeted regression: 353/353 passed.
- Independent source and dependency reuse review passed.
- Compilation, dependency integrity and whitespace checks passed.
- Single-writer trusted local storage scope preserved.
- Recovery does not establish execution or human authorization.
- Concurrent writers, tamper-proof storage and guaranteed
  power-loss durability remain unqualified.
- No additional dependencies or external model calls.
- Full regression deferred to the applicable integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Chapter 9 progress: 13/40 sublessons (32.5%).

Next: Lesson 9.3.4 - Controlled Rollback, Retry and Human Approval.

## Lesson 9.3.4 - Controlled Rollback, Retry and Human Approval

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Deterministic workflow transition controller introduced.
- Application-owned approval source separated from proposals.
- Approvals bound to workflow identity, source revision,
  event, canonical target and applicable readiness evidence.
- Missing, denied, mismatched, stale and reused approvals rejected.
- Previous-revision readiness evidence rejected.
- Append-only rollback preserves historical transitions.
- Rollback and retry allowances derived from committed history.
- Indirect re-entry into execution consumes re-execution allowance.
- Checkpoint schema v2 introduced; v1 explicitly rejected.
- Recovery verifies historical approval references independently.
- Failed persistence does not consume approval or retry allowance.
- Combined agentic targeted regression: 393/393 passed.
- Independent source review, compilation, dependency integrity
  and whitespace checks passed.
- Production approval infrastructure, evidence provenance,
  concurrent writers and actual execution remain unqualified.
- No additional dependencies or external model calls.
- Full regression deferred to Lesson 9.3.5 integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Chapter 9 progress: 14/40 sublessons (35%).

Next: Lesson 9.3.5 - State Machine Regression and Acceptance.

## Lesson 9.3.5 - State Machine Regression and Acceptance

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Added 11 focused offline acceptance tests.
- Approval-source outages and malformed responses verified.
- Corrected malformed approval binding error handling.
- Zero rollback and re-execution allowances verified.
- Integrated rollback, recovery and authorized finalization
  scenario verified across nine sequential revisions.
- Combined agentic targeted regression: 404/404 passed.
- Independent source and correction review passed.
- Windows sequential full regression:
  2984 passed, five expected skips, zero failures.
- Total collection: 2989 tests.
- Duration: 388.95 seconds.
- Previous regression baseline preserved.
- Updated hosted container expected passing count to 2988.
- Mandatory hosted CI qualification remains pending.
- Production approval infrastructure, evidence provenance,
  concurrent writers and actual execution remain unqualified.
- No additional dependencies or external model calls.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Lesson 9.3 technical scope completed: 5/5 sublessons.

Chapter 9 progress: 15/40 sublessons (37.5%).

Next: Lesson 9.3 final integration and PR qualification.

## Lesson 9.3 - Final Integration Checkpoint

Lesson 9.3 was merged and independently verified on 2026-12-20
within the approved offline scope.

- [Pull request #94 and final integration evidence](https://github.com/yevgenylevin/agentic-qa-framework/pull/94).
- Merge commit `9cffaaeca0660b75a2e44af103641ae63acf021e06`.
  The verified feature and merged Git tree was
  `3519819886a441ff766796bca68c1d7535a2d231`.
- [Post-merge CI run 50614254013](https://github.com/yevgenylevin/agentic-qa-framework/actions/runs/50614254013)
  passed all three required jobs.
- Native and container regression each passed 2988 tests with one
  expected skip. Windows regression passed 2984 with five expected skips.
  Sequential GAD passed 53 and the agentic targeted regression passed 404.
- Checkpoint schema v2 was accepted for the controlled offline workflow.
  Legacy v1 is explicitly rejected.
- The feature branch was deleted and local `main` was synchronized and clean.
- Reporting and controlled security qualification passed. Strict image
  acceptance remains blocked with exit code 42 and 14 high-severity findings.
  SEC-IMG-001 (issue #80) and ARCH-008 remain open.
- Production approval infrastructure, evidence provenance and actual
  agent-driven test execution remain unqualified. Live-model qualification
  remains deferred due to insufficient host memory.
- Chapter 9 progress is 15/40 sublessons (37.5%).

## Lesson 9.4.1 - Tool Contracts and Argument Validation

Repository preflight and planning started on 2026-12-20. Local
`main` and `origin/main` matched the Lesson 9.3 merge commit and
the local tree matched the verified tree. Python 3.12.1 dependency
integrity passed. This documentation-only checkpoint reuses the
verified Lesson 9.3 regression evidence.

- Use `feature/lesson-9.4` for implementation and include this checkpoint
  in the Lesson 9.4.1 commit. Use Codex selectively while Copilot allowance
  is depleted. No paid services or model API expenditure.
- Model tool proposals with strict, immutable contracts and an operation
  allowlist. Start with preset identifiers for the existing sequential
  and two-worker default pytest regression profiles. Application code
  owns the mapping to the existing execution interface.
- Validate operation identity and operation-specific arguments offline.
  Reject unsupported profiles, extra fields, and invalid argument types.
  Keep workflow state, permissions, human approval and budgets in the
  trusted application layer. A valid proposal grants no execution authority.
- Keep pytest adapter integration in 9.4.2, controlled sequential GAD
  and browser execution in 9.4.3, report validation in 9.4.4, and
  unauthorized-action and controlled failure acceptance in 9.4.5.

Next is the student-led tool contract exercise and implementation
of the 9.4.1 contracts.

### Lesson 9.4.1 - Technical Acceptance

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Strict immutable regression tool proposal contract implemented.
- Sequential and two-worker parallel profiles allowlisted.
- Fixed application-owned pytest argument mapping introduced.
- Malformed values, arbitrary arguments, extra fields and
  untrusted approval claims rejected.
- Existing strict structured-output parser reused.
- Tool contract tests: 28/28 passed.
- Combined agentic targeted regression: 432/432 passed.
- Independent source and documentation review passed.
- Compilation, dependency integrity and whitespace checks passed.
- Proposal validation remains separate from authorization.
- No subprocess execution, additional dependencies or model calls.
- Full regression deferred to the applicable integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Chapter 9 progress: 16/40 sublessons (40%).

Next: Lesson 9.4.2 - Existing Pytest Execution Interface Integration.

## Lesson 9.4.2 - Existing Pytest Execution Interface Integration

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Controlled pytest execution adapter implemented.
- Verified active execution workflow required.
- Separate execution authorization bound to workflow identity,
  source revision and approved regression profile.
- Application-owned attempt and timeout limits enforced.
- Attempt reserved before process invocation.
- Ambient argument overrides and credential variables excluded.
- Fixed reporting flags and existing pytest interfaces reused.
- Native output withheld and actual exit codes preserved.
- Direct-child supervision and bounded cleanup implemented.
- Further execution blocked when cleanup is unverified.
- Independent review identified result consistency gap.
- Shared native exit-code validation rule introduced.
- Execution-adapter tests: 41/41 passed.
- Combined agentic targeted regression: 473/473 passed.
- Isolated sequential and parallel subprocess probes preserved
  exit codes zero and one respectively.
- Report allocator unavailable during isolated qualification;
  successful publication remains unverified.
- Attempt accounting is session-local. Descendant termination,
  unattended execution and production authorization remain unqualified.
- Independent source review, compilation, dependency integrity
  and whitespace checks passed.
- No additional dependencies or external model calls.
- Full regression deferred to the applicable integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Chapter 9 progress: 17/40 sublessons (42.5%).

Next: Lesson 9.4.3 - Controlled GAD and Browser Execution.

## Lesson 9.4.3 - Controlled GAD and Browser Execution

Date: 2026-12-20.

Status: Technical acceptance completed within the approved
offline scope; integration pending.

- Fixed sequential GAD cross-browser execution profile introduced.
- Chromium, Firefox and WebKit explicitly allowlisted.
- Existing pytest execution and reporting interfaces reused.
- Authorization binds the exact operation and profile.
- Shared execution attempt and reconciliation limits preserved.
- Read-only Docker resource and recovery evidence inspection.
- Local Docker endpoint and daemon identity verified.
- Child provisioning checks the application-verified binding.
- Unresolved resources and uncertain inspection block execution.
- Postflight inspection preserves native pytest exit codes.
- Empty resource inventory does not establish process-tree cleanup.
- GAD adapter tests: 29/29 passed.
- Combined agentic targeted regression: 502/502 passed.
- Seven additional mocked GAD lifecycle checks passed.
- Independent source review, compilation, dependency integrity
  and whitespace checks passed.
- Docker was not started during adapter qualification.
- Live adapter execution, descendant termination and unattended
  execution remain unqualified.
- Applicable full regression and hosted GAD qualification
  remain mandatory at the Lesson 9.4 integration gate.
- No additional dependencies or external model calls.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Chapter 9 progress: 18/40 sublessons (45%).

Next: Lesson 9.4.4 - Report Identity, Integrity and Completeness Validation.

## Lesson 9.4.4 - Report Identity, Integrity and Completeness Validation

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Application-generated UUIDv4 binds each authorized invocation
  to its expected report publication.
- Sequential and xdist identity propagation verified.
- Pre-existing and launch-time run identity collisions rejected.
- Shared read-only publication validation introduced.
- Existing storage ownership, coordination and file identity
  mechanisms reused.
- Exact version 2 inventory, bounded payloads and SHA-256
  digests verified.
- Strict report reconstruction recomputes completeness and outcome.
- Failure evidence validated against the reconstructed report.
- Existing CI comparison against controller evidence preserved.
- Independent review identified evidence consistency gap.
- Corrected evidence and execution result contract validation.
- Native process status and resource reconciliation remain independent.
- Combined initial agentic and affected reporting regression:
  844 passed, five expected skips.
- Final agentic targeted regression after correction: 581/581 passed.
- Publication qualification self-test passed before correction.
- Independent source review, compilation, dependency integrity
  and whitespace validation passed.
- Trusted local storage scope preserved.
- Malicious publisher authentication, live GAD adapter execution
  and unattended process supervision remain unqualified.
- No additional dependencies or external model calls.
- Full regression deferred to Lesson 9.4.5 integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Chapter 9 progress: 19/40 sublessons (47.5%).

Next: Lesson 9.4.5 - Unauthorized Actions and Controlled Failure Testing.

## Lesson 9.4.5 - Unauthorized Actions and Controlled Failure Testing

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Added nine integrated execution-boundary acceptance scenarios.
- Deterministic model proposals cannot authorize execution.
- Unsupported operations and arbitrary command fields rejected.
- Missing, mismatched and stale authorizations rejected.
- Rejected operations preserve checkpoints and attempt allowances.
- Missing, invalid and inconsistent reports cannot establish success.
- Real isolated sequential adapter probe completed with native
  exit code zero and validated passing publication evidence.
- Real isolated parallel adapter probe completed with native
  exit code one and validated failure publication evidence.
- Application-generated run identities independently validated.
- Both probes preserved workflow state and required reconciliation
  before subsequent regression or GAD execution.
- Combined agentic targeted regression: 590/590 passed.
- Independent source review passed.
- Windows sequential full regression:
  3174 passed, five expected skips, zero failures.
- Total collection: 3179 tests.
- Regression duration: 296.50 seconds.
- Updated expected hosted container passing count to 3178.
- Mandatory hosted CI qualification remains pending.
- Live GAD adapter execution, descendant termination and
  unattended execution remain unqualified.
- No additional dependencies or external model calls.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

Lesson 9.4 technical scope completed: 5/5 sublessons.

Chapter 9 progress: 20/40 sublessons (50%).

Next: Lesson 9.4 final integration and PR qualification.

## Lesson 9.4 - Final Integration Checkpoint

Date: 2026-12-20.

Status: Completed, merged and independently verified.

- Pull request: #95.
- Merge commit: d751561963e97b4eab16db24aec339132c3a3718.
- Verified feature and merged tree:
  190c8061cbf50adefa79c2576712d3eada85bcde.
- Post-merge CI run 50655733927: all three required jobs passed.
- Windows regression: 3174 passed, five expected skips.
- Hosted native and container regressions:
  3178 passed, one expected skip each.
- Hosted sequential GAD: 53/53 passed.
- Agentic targeted regression: 590/590 passed.
- Strict image security exit code 42 with 14 HIGH findings.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.
- Live-model qualification, live GAD adapter execution,
  descendant termination and unattended execution remain unqualified.
- Chapter 9 progress: 20/40 sublessons (50%).

## Lesson 9.5.1 - Requirements Analysis and Ambiguity Detection

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Repository preflight verified the Lesson 9.4 integration baseline.
- Implemented strict, immutable requirement and analysis contracts.
- Bound proposals to application-owned requirement identity and revision.
- Validated source excerpts against the original requirement.
- Introduced bounded input, output and finding collections.
- Reused existing structured-output parsing, provider contracts,
  bounded model execution and deterministic mock provider.
- Rejected unsupported approval and resolution claims.
- Empty findings do not establish specification completeness.
- Analysis proposals do not satisfy G1 or authorize transitions.
- Corrected oversized pytest parameter identifiers for Windows.
- Requirements analysis regression: 29/29 passed.
- Combined agentic regression: 619/619 passed in 17.18 seconds.
- Compilation, dependency integrity and whitespace checks passed.
- No additional dependencies, live model calls or coding-agent invocation.
- Production-first implementation approach adopted while preserving
  the approved curriculum and repository governance.
- Full regression deferred under the risk-based regression policy.
- Existing qualification limitations and security findings preserved.
- Independent remote source verification pending.

Chapter 9 progress: 21/40 sublessons (52.5%).

Next: Lesson 9.5.2 - Risk Assessment and Test Prioritization.

## Lesson 9.5.2 - Risk Assessment and Test Prioritization

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Implemented strict, immutable risk assessment proposals.
- Validated requirement identity, revision and source excerpts.
- Enforced unique risk identifiers within each proposal.
- Introduced application-owned impact and likelihood scoring.
- Derived priorities deterministically, including critical-impact escalation.
- Implemented stable risk prioritization.
- Rejected model-supplied scores, priorities and approval claims.
- Reused existing bounded model execution and deterministic mock provider.
- Risk proposals do not establish assessment completeness or satisfy G2.
- All 32 new risk assessment tests passed within combined regression.
- Combined agentic regression: 651/651 passed in 14.94 seconds.
- Compilation, dependency integrity and whitespace checks passed.
- No additional dependencies, live model calls or coding-agent invocation.
- Full regression deferred under the risk-based regression policy.
- Existing security findings and qualification limitations preserved.

Chapter 9 progress: 22/40 sublessons (55%).

Next: Lesson 9.5.3 - Boundary Values, Negative Scenarios and Test Data.

## Lesson 9.5.3 - Boundary Values, Negative Scenarios and Test Data

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Implemented strict integer range and string-length constraints.
- Bound constraints to requirement identity, revision and source excerpts.
- Generated deterministic three-point boundary value candidates.
- Generated synthetic negative-type scenarios.
- Deduplicated overlapping boundaries and handled narrow ranges.
- Preserved immutable candidate contracts.
- Derived data values and expected acceptance from explicit constraints.
- Candidate identifiers do not establish approved scenario identity.
- Actual execution outcomes remain independent of expected acceptance.
- Source binding does not establish semantic correctness or approval.
- All 31 new data design tests passed within combined regression.
- Combined agentic regression: 682/682 passed in 15.14 seconds.
- Compilation, dependency integrity and whitespace checks passed.
- No additional dependencies, live model calls or coding-agent invocation.
- Full regression deferred under the risk-based regression policy.
- Existing security findings and qualification limitations preserved.

Chapter 9 progress: 23/40 sublessons (57.5%).

Next: Lesson 9.5.4 - Test Selection and Proposed New Scenarios.

## Lesson 9.5.4 - Test Selection and Proposed New Scenarios

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Implemented immutable application-owned scenario catalog contracts.
- Restricted scenario selection to the current requirement revision.
- Validated risk and synthetic data candidate references.
- Distinguished known catalog scenarios from proposed new scenarios.
- Rejected unknown, stale, duplicate and conflicting identifiers.
- Validated proposed scenario excerpts against the source requirement.
- Implemented scoped model-input projection without native pytest
  identifiers, raw parameter values or execution reports.
- Reused bounded model execution and deterministic mock provider.
- Scenario proposals do not establish coverage approval or execution authority.
- All 32 new scenario design tests passed within combined regression.
- Combined agentic regression: 714/714 passed in 20.61 seconds.
- Compilation, dependency integrity and whitespace checks passed.
- No additional dependencies, live model calls or coding-agent invocation.
- Full regression deferred to the Lesson 9.5 integration gate.
- Existing security findings and qualification limitations preserved.

Chapter 9 progress: 24/40 sublessons (60%).

Next: Lesson 9.5.5 - Requirements Traceability and Coverage Gates.

## Lesson 9.5.5 - Requirements Traceability and Coverage Gates

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Implemented immutable multi-requirement traceability plans.
- Validated required scenario, risk and data candidate mappings.
- Revalidated selections against revision-scoped catalog metadata.
- Excluded unapproved draft scenarios from coverage.
- Derived missing coverage deterministically.
- Introduced coverage review bound to the exact plan digest,
  workflow identity and source revision.
- Rejected missing, denied, malformed, stale and mismatched reviews.
- Integrated coverage evidence with the existing G3 quality gate.
- Verified separate execution authorization using the existing controller.
- Preserved safe-report disclosure restrictions.
- All 32 new traceability tests passed.
- Combined agentic regression: 746/746 passed in 16.37 seconds.
- Windows sequential full regression:
  3330 passed, five expected skips, zero failures.
- Total collection: 3335 tests.
- Regression duration: 322.38 seconds.
- Updated hosted container expected passing count to 3334.
- Compilation, dependency integrity and whitespace checks passed.
- Production approval infrastructure and persistent plan-to-review
  association remain deferred.
- No additional dependencies, live model calls or coding-agent invocation.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.
- Existing live-model and execution qualification limitations preserved.

Lesson 9.5 technical scope completed: 5/5 sublessons.
Added 156 agentic tests without coding-agent invocation.

Chapter 9 progress: 25/40 sublessons (62.5%).

Next: Lesson 9.5 final integration and PR qualification.

## Lesson 9.5 - Final Integration Checkpoint

Date: 2026-12-20.

Status: Completed, merged and independently verified.

- Pull request: #96.
- Merge commit: 66ea0b5fd32fb71f83ed8747a46cf31b1e724f1c.
- Verified feature and merged tree:
  d18dc87248b927dc17aebba8503953667682aa61.
- Post-merge CI run 50670652541: all three required jobs passed.
- Windows regression: 3330 passed, five expected skips.
- Hosted native and container regressions:
  3334 passed, one expected skip each.
- Hosted sequential GAD: 53/53 passed.
- Agentic targeted regression: 746/746 passed.
- Five sublessons and 156 new tests delivered without coding-agent invocation.
- Local and remote feature/lesson-9.5 deleted; main synchronized and clean.
- Strict image security exit code 42 with 14 HIGH findings.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.
- Live-model qualification, live GAD adapter execution, descendant
  termination, unattended execution, production approval infrastructure
  and persistent plan-to-review association remain unqualified.
- Chapter 9 progress: 25/40 sublessons (62.5%).

## Lesson 9.6.1 - Structured Diagnostic Evidence Consumption

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Repository preflight verified synchronized main, the accepted merge
  and tree identities, Python 3.12.1 and dependency integrity.
- Reused the existing validated, run-owned publication snapshot and
  strict report reconstruction; no second report read or new schema.
- Projected immutable, typed failed-phase and incomplete-execution
  observations using allowlisted categories and opaque UUIDs only.
- Bound the diagnostic snapshot to the execution result run identity.
- Preserved native status, report outcome, run issues and reconciliation.
- Distinguished empty accepted evidence from unavailable or invalid evidence.
- Prioritized known failures and explicitly counted observations omitted
  beyond the 256-execution bound; no completeness inference from omission.
- No raw output, exception messages, native identifiers, model calls,
  classification, reruns, or workflow authorization.
- Older summary-only contracts remain representable without diagnostic
  snapshots; they do not establish diagnostic evidence availability.
- Prepared 40 new tests and extended the existing isolated execution probes.
- Scratch Linux check against verified repository source blobs:
  796 passed across agentic and existing failure-evidence tests.
  This is not hosted CI qualification.
- Windows combined regression: 796/796 passed in 24.57 seconds.
- All 40 new diagnostic evidence tests passed.
- Compilation, dependency integrity and whitespace validation passed.
- No new project dependencies or coding-agent invocation.
- Full regression deferred to the applicable Lesson 9.6 integration gate.
- Existing security findings and qualification limitations preserved.

Chapter 9 progress: 26/40 sublessons (65%).

Next: Lesson 9.6.2 - Specification, Test, Environment and Product Issues.

## Lesson 9.6.2 - Specification, Test, Environment and Product Issues

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Independently verified Lesson 9.6.1 feature commit
  cb2735187aa5b577a95c87ab5807be5c0ebbd250 and all six changed files.
- Implemented strict, immutable failure classification proposals for
  specification gaps, test defects, environment or infrastructure issues,
  suspected product defects and insufficient evidence.
- Selected a single observed execution or run issue from the existing
  application-owned diagnostic snapshot; rejected unrelated, missing and
  omitted execution identities and unavailable or summary-only evidence.
- Bound each proposal to a deterministic digest of its selected evidence
  and bounded, separately reviewed corroborating facts.
- Required category-specific corroboration; diagnostic error categories
  alone do not establish causes. Inconsistent evidence permits only
  insufficient evidence. Non-environment proposals require an observed
  failed execution. Confirmed product defects are not model proposals.
- Corroborating facts are application-owned, synthetic in qualification;
  production provenance and source-review verification remain unqualified.
- Reused structured response parsing, bounded provider execution and
  deterministic mock provider. No arbitrary model prose, confidence,
  disposition approval, reruns, verdict changes or workflow transitions.
- Prepared 53 new tests. Scratch Linux checks against verified source:
  849 passed across agentic and existing failure-evidence tests.
  This is not hosted CI qualification.
- Windows combined regression: 849/849 passed in 16.53 seconds.
- All 53 new classification tests passed.
- Compilation and dependency integrity passed.
- No new project dependencies, live model calls or coding-agent invocation.
- Full regression deferred to the Lesson 9.6 integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open; existing security
  findings and qualification limitations preserved.

Chapter 9 progress: 27/40 sublessons (67.5%).

Next: Lesson 9.6.3 - Confidence, Uncertainty and Evidence Sufficiency.

## Lesson 9.6.3 - Confidence, Uncertainty and Evidence Sufficiency

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Independently verified Lesson 9.6.2 feature commit
  c84fe86103915c346b97bbb13fd0e9ab2bacce8f and all three changed files.
- Introduced deterministic evidence sufficiency and qualitative confidence,
  derived in the application rather than accepted from a model.
- Distinguished insufficient and limited evidence, sufficient evidence
  for a hypothesis, and failure triage not applicable to a complete
  passing run. No-tests collection remains distinct from a passing run.
- Explicitly recorded unavailable, invalid, incomplete, inconsistent,
  summary-only, unobserved and omitted diagnostic evidence, missing and
  truncated phases, run issues and operational reconciliation.
- Rebound typed classification proposals to the exact selected case;
  rejected stale, malformed, unsupported and contradictory proposals.
- Preserved native exit codes and actual outcomes independently.
- Multiple plausible causes and incomplete observations limit confidence.
  Maximum moderate confidence supports a hypothesis only; it is not a
  calibrated probability or confirmation of root cause.
- Corroboration provenance remains unqualified. No model calls,
  privileged actions, reruns, closure or G5 disposition approval.
- Prepared 55 new tests. Scratch Linux checks against verified source:
  904 passed across agentic and existing failure-evidence tests.
  This is not hosted CI qualification.
- Windows combined regression: 904/904 passed in 22.48 seconds.
- All 55 new assessment tests passed.
- Compilation, dependency integrity and whitespace validation passed.
- No new project dependencies or coding-agent invocation.
- Full regression deferred to the Lesson 9.6 integration gate.
- Existing security findings and qualification limitations preserved.

Chapter 9 progress: 28/40 sublessons (70%).

Next: Lesson 9.6.4 - Controlled Reruns and Defect Report Generation.

## Lesson 9.6.4 - Controlled Reruns and Defect Report Generation

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Independently verified Lesson 9.6.3 feature commit
  af8c178d20635d79de96f8c104975fcfa39f68db and all four changed files.
- Added application-owned in-memory execution receipts retaining the
  exact authorized profile, workflow identity and source revision.
- Introduced controlled rerun preparation from the latest adapter result
  and the immediately following verified triage revision.
- Reused workflow re-execution allowance and explicit transition approval
  separately from the fresh revision-bound pytest execution grant.
- Preserved session attempt limits, resource reconciliation, sequential
  GAD constraints, run-identity collision checks and fixed tool arguments.
- Rejected stale, substituted, cross-session and unsupported rerun plans.
  Specification and test issues require review rather than direct rerun.
- Preserved original and new execution identities and native outcomes.
  Failed execution authorization after an approved transition leaves the
  execution state recorded without launching or automatically retrying.
- Generated deterministic, unpublished suspected product defect drafts
  bound to the selected diagnostic case and classification proposal.
  Missing reproduction details, product behavior, environment and severity
  remain explicit; no invented details or confirmed defect claims.
- Rerun tests used controlled runner and GAD inspection doubles only.
  Production approval infrastructure, persistent plan-to-review association,
  descendant termination, unattended execution and live GAD adapter
  execution remain unqualified.
- Prepared 37 new tests. Scratch Linux checks against verified source:
  941 passed across agentic and existing failure-evidence tests.
  This is not hosted CI qualification.
- Windows combined regression: 941/941 passed in 23.47 seconds.
- All 37 new rerun and defect draft tests passed.
- Compilation and dependency integrity passed.
- No new project dependencies, external issue creation, live model calls
  or coding-agent invocation.
- Full regression deferred to the Lesson 9.6 integration gate.
- Existing security findings and qualification limitations preserved.

Chapter 9 progress: 29/40 sublessons (72.5%).

Next: Lesson 9.6.5 - Failure Classification Evaluation.

## Lesson 9.6.5 - Failure Classification Evaluation

Date: 2026-12-20.

Status: Technical acceptance completed; integration pending.

- Independently verified Lesson 9.6.4 feature commit
  69bfcde924f053070f66216d4d99235da2655182 and all four changed files.
- Introduced a bounded, offline failure classification evaluation over
  independently labeled synthetic cases using the existing classifier
  and deterministic evidence assessment.
- Validate the entire case set and reference labels before invoking the
  provider; reference labels are not included in model requests.
- Measure category, evidence sufficiency and joint agreement, incorrect
  cause assignments and false cause assignments against abstention or
  non-applicable references.
- Distinguish accepted causes, explicit abstentions, cases not requiring a
  model, rejected output, provider failures, budget blocks and deadlines.
- Record actual attempt and token-accounting deltas from the shared budget.
  Preserve execution outcomes and avoid reruns, issue publication or
  automatic disposition approval.
- The scripted 10-case reference suite achieved 10/10 joint agreement:
  five accepted causes, two explicit abstentions and three no-model cases;
  seven mock attempts and 210 synthetic reported tokens.
  This is deterministic fixture validation, not live-model accuracy.
- Prepared 31 new evaluation tests, including intentionally incorrect
  classification, invalid output and budget exhaustion.
- Scratch Linux checks against verified source: 972 passed across agentic
  and existing failure-evidence tests; compilation passed.
  This is not hosted CI qualification.
- Windows full regression: 3546 passed, 5 expected skips in 353.35 seconds.
- Lesson 9.6 adds 216 tests. Expected full collection: 3551.
  Expected Windows regression: 3546 passed, five expected skips.
  Expected hosted native and container regressions: 3550 passed,
  one expected skip each. Updated the container regression count guard.
  The Windows full regression is required before commit and hosted CI
  qualification before merge; sequential GAD remains 53 tests.
- No new project dependencies, paid model calls or coding-agent invocation.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
  acceptance remains blocked (exit code 42, 14 HIGH findings).
- Live-model qualification, live GAD adapter execution, descendant
  termination, unattended execution, production approval infrastructure
  and persistent plan-to-review association remain unqualified.

Chapter 9 progress: 30/40 sublessons (75%).

Next: Lesson 9.6 pull request, hosted CI qualification and final integration.

## Lesson 9.6 - Final Integration Checkpoint

Date: 2026-12-21.

Status: Completed, merged and independently verified.

- Pull request: #97. Baseline main commit:
  66ea0b5fd32fb71f83ed8747a46cf31b1e724f1c.
- Final feature commit: 6bdf775739d4d17be3e0128dfbd8358b2263a6fa.
- Regular merge commit: b1dd10b2520033562abfce18e4c14ce41b1fef9a.
- Independently verified identical feature and merged tree:
  22186264a03e447fc4f230511ba3ccb87e4b648a.
- Pre-merge CI run 50678552900, same feature HEAD throughout:
  - Attempt 1: native and container jobs passed; sequential GAD
    regression failed (exit 1, raw output withheld; root cause
    not established from the available safe log).
  - Attempt 2: native and container jobs passed; sequential GAD
    failed during Playwright browser/system dependency installation
    (Microsoft Ubuntu package repository returned HTTP 403,
    installation exit 100). No application defect inferred.
  - Attempt 3: all three jobs passed; no source change between attempts.
- Post-merge CI run 50679882208: all three jobs passed on attempt 1;
  verified main HEAD and tree matched the integrated lesson.
- Windows pre-merge regression: 3546 passed, five expected skips.
  Reused under the risk-based policy because the merged tree was
  identical; no duplicate post-merge Windows run claimed.
- Hosted native and container regressions: 3550 passed, one expected
  skip each; hosted sequential GAD: 53/53 passed.
- Scratch combined agentic and failure-evidence regression: 972/972.
- Local and remote main synchronized and clean according to the
  student checkpoint; completed feature branch deleted locally and
  independently confirmed absent remotely.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image
  security acceptance remains blocked (exit 42, 14 HIGH findings).
  All previously recorded qualification limitations remain in effect.

Chapter 9 progress: 30/40 sublessons (75%).

## Lesson 9.7.1 - Requirements-to-Execution Orchestration

Date: 2026-12-21.

Status: Implementation and scratch validation prepared; local Windows
acceptance, separate feature commit, push and remote verification pending.

- Added a forward-only, single-requirement orchestration session over
  the established STLC controller, existing planning functions,
  shared provider budget, coverage review source and pytest adapter.
- G1 requires trusted application review; empty findings do not
  establish readiness, and unresolved findings block this forward-only
  slice. G2 requires explicit risk and required test-data confirmation,
  using bounded application-owned constraints and reviewed catalog data.
- G3 uses the deterministic plan mapping and exact workflow/revision/
  digest-bound coverage review, followed by a separate transition approval.
  Unapproved or missing coverage cannot enter execution.
- Recheck the original plan review immediately before invoking the
  separately authorized typed profile through the existing adapter;
  do not introduce a second execution engine or authorize reruns.
- Preserve the session-local reviewed-plan-to-invocation association
  and actual native exit code, run identity and validated report evidence.
  G4 allows complete passing or failing evidence, not absent, incomplete,
  conflicting, empty or unreconciled evidence. No test verdict is rewritten.
- Plan mapping does not prove that a particular scenario was executed.
  The existing broad allowlisted execution profiles do not establish
  scenario-to-native-test identity. This remains a qualification limit.
- Scope: one fresh, sequential, single-writer workflow; reject stale
  checkpoints and duplicate attempts. Planning artifacts and review
  association are session-local, not recovered on restart. Feedback,
  clarification, reruns and closure remain subsequent sublessons.
- Reviewed the existing Israeli QA curriculum benchmark (Automation
  College AI-era syllabus) and official OpenAI human-review guidance;
  retained the existing dependency-free orchestration approach. The
  AI QA Textbook was not accessible during this check.
- Prepared 40 new targeted tests. Scratch Linux validation against
  connector-fetched and blob-verified relevant source: 40/40 new tests
  and 1012/1012 combined agentic/failure-evidence tests passed.
  Initial combined scratch run lacked the GAD compose file and xdist;
  after restoring the verified file and installing pinned test tooling,
  all combined tests passed. Compilation and scratch pip check passed.
  Scratch results are not Windows, hosted CI or live-system qualification.
- No new project dependencies, paid model calls, external issues,
  Git mutations on the source repository or coding-agent invocation.
- Full regression and container count guard update deferred to the
  Lesson 9.7 integration gate under the risk-based policy.
- All open security findings and previously documented limitations
  remain unchanged, including live-model and live GAD adapter execution,
  descendant termination, unattended execution, production approval
  infrastructure and persistent plan-to-review association.

Chapter 9 progress after local acceptance and independent remote
verification: 31/40 sublessons (77.5%).

Next: Lesson 9.7.2 - Feedback Loops and Clarification Records.

### Lesson 9.7.1 - Local Acceptance

- Windows combined regression: 1012/1012 passed in 31.37 seconds.
- Compilation, dependency integrity and Git whitespace validation passed.
- Technical acceptance completed; independent remote verification pending.

### Lesson 9.7.1 - Independent Remote Verification

- Feature commit: 9bb9937e539697692ce8fe185572ed31e4bf230b.
- Verified feature tree: 5063e6b041567e2cfa1cf9e0c13b24e8e4653822.
- Parent matches the Lesson 9.6 verified merge commit.
- Independently verified all three changed file blobs, including
  the Windows acceptance record; 885 insertions, zero deletions.
- Sublesson completed and independently verified; final Lesson 9.7
  integration remains pending.

Chapter 9 progress: 31/40 sublessons (77.5%).

## Lesson 9.7.2 - Feedback Loops and Clarification Records

Date: 2026-12-21.

Status: Implementation and scratch validation prepared; local Windows
acceptance, separate feature commit, push and remote verification pending.

- Extended the existing orchestration session with trusted application-owned
  specification, risk and test-design feedback records. Bind proposals to
  the current workflow ID, transition revision, phase, requirement ID,
  requirement revision and source digest; triage feedback additionally
  requires the current execution run ID.
- Reuse the existing controller for the three rollback events, independent
  transition approval, revision checks and rollback/reexecution allowances.
  No model response authorizes feedback or execution.
- Specification feedback requires a bounded, trusted clarification record
  before G1 can pass. Bind the record to the current requirement and relevant
  findings or specification feedback. Require changed source text, the
  same requirement ID and the next requirement revision, fresh analysis,
  and explicit application review. Requirement and checkpoint revisions
  remain independent; clarification does not invent a new workflow event.
- Invalidate affected downstream artifacts, coverage review, current
  execution association and approvals when returning to earlier phases.
  Retain unaffected requirement analysis or risk/data context where
  appropriate. Allow the trusted application to supply a corrected catalog
  and require a new traceability plan and revision-bound coverage review.
- Replanned execution requires a new transition and separate invocation
  authorization; shared model, workflow reexecution and adapter attempt
  allowances are not reset. Preserve a distinct historical plan/receipt
  association for each execution, including original requirement/scenario
  revisions, run identity, report evidence and native outcome. Safe
  history projection excludes source text, raw data and private reasoning.
- A historical failed run does not become passing after a subsequent run;
  earlier reviews and invocation authorizations do not grant new execution.
- Clarification and feedback records are trusted internal inputs, not
  validated statements of product behavior; private answers/reasons are
  not forwarded to the model. Revised requirements remain subject to
  the existing application disclosure boundary.
- The existing controlled rerun service from Lesson 9.6.4 is unchanged;
  this forward/replan coordinator does not authorize direct triage-to-
  execution reruns. Out-of-band transitions invalidate the session.
- Prepared 38 new feedback tests and retained the 40 orchestration tests.
  Scratch Linux: 78/78 focused tests and 1050/1050 combined agentic and
  failure-evidence regression passed; compilation and scratch dependency
  integrity passed. Verified against the previous sublesson's remote
  changed-file blobs and the existing verified scratch baseline.
- No new project dependencies, paid API calls, external issue actions
  or coding-agent invocation. Full regression and CI acceptance remain
  the Lesson 9.7 integration gate.
- Limitations: one requirement, one sequential single-writer application
  session; clarification records, retained plans, review association and
  execution lineage are not durable recovery state. Actual scenario-level
  execution traceability is not established by broad regression profiles.
  No live model, live GAD adapter, unattended execution or production
  approval infrastructure qualification. Previous limitations remain.
- SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image security
  acceptance remains blocked (exit code 42, 14 HIGH findings).

Chapter 9 progress after local acceptance and independent remote
verification: 32/40 sublessons (80%).

Next: Lesson 9.7.3 - QA Closure Reports and Release Recommendations.

### Lesson 9.7.2 - Local Acceptance

- Windows combined regression: 1050/1050 passed in 41.06 seconds.
- Compilation, dependency integrity and Git whitespace validation passed.
- Technical acceptance completed; independent remote verification pending.

### Lesson 9.7.2 - Independent Remote Verification

- Feature commit: c453074de1d95d8b8b0da64e381df3466fef4d30.
- Verified feature tree: 427bb0907889259dce694be9449d8843dda2412b.
- Parent matches the verified Lesson 9.7.1 commit.
- Independently verified all five changed file blobs, including the
  Windows acceptance record; 871 insertions, 18 deletions.
- Sublesson completed and independently verified; final Lesson 9.7
  integration remains pending.

Chapter 9 progress: 32/40 sublessons (80%).

## Lesson 9.7.3 - QA Closure Reports and Release Recommendations

Date: 2026-12-21.

Status: Implementation and scratch validation prepared; local Windows
acceptance, separate feature commit, push and remote verification pending.

- Added a deterministic, immutable closure reporting layer and integrated
  it with the existing single-writer STLC orchestration session.
  Bind a closure request to the exact current workflow, triage revision
  and digest of the ordered retained execution, feedback and clarification
  lineage.
- Preserve the original safe plan-to-run mapping, requirement/scenario
  revisions, native process outcomes, validated report evidence and
  historical failures, including failures preceding a later passing run.
  Do not convert plan mapping into evidence that a particular scenario ran.
- Require individual dispositions for every observed retained diagnostic
  subject. Recompute triage assessments from the actual scoped execution
  and bounded classification/corroboration inputs; reject unknown,
  duplicated or stale subjects, case digests and report bindings.
  A proposed cause is not a confirmed defect. A trusted resolution
  reference is recorded, not independently verified proof of a fix.
- Include known open findings, observed strict security gate facts,
  missing dispositions, explicit evidence gaps (including omitted
  diagnostic observations and truncated summaries) and trusted
  application review of findings and gaps. Unknown security evidence
  is not successful security acceptance.
- Deterministic recommendation policy: current nonpassing execution,
  strict security blocked/unknown, blocking findings, missing required
  dispositions, insufficient triage evidence or incomplete review/
  diagnostic evidence yield NO GO. Documented nonblocking conditions
  and historical nonpassing evidence remain visible. Even a hypothetical
  passing profile with referenced accepted security evidence is at most
  CONDITIONAL GO because scenario-level execution traceability is not
  qualified; GO is reserved for future qualified evidence. No report
  authorizes release or overrides actual functional/security outcomes.
- G5 uses the report's derived readiness through the established
  controller; incomplete dispositions or missing trusted inventory/gap
  review block progression. A documented NO GO may enter and finalize
  closure because workflow status, test outcome and QA recommendation
  are independent dimensions.
- Finalization requires a separate trusted review lookup bound to the
  exact safe report digest (including recommendation, reasons and
  readiness), current workflow and closure revision, plus the existing
  independent controller approval for FINALIZE_CLOSURE. No deployment,
  external issue publication or release action is performed.
- Safe report export contains typed references and approved diagnostic
  projections only; excludes requirement text, raw test data, rationale,
  feedback reasons and clarification answer content. No extra model
  requests or execution invocations.
- Prepared 44 new closure tests, including the synthetic known blocked
  security example (strict exit code 42, 14 HIGH findings), stale report
  and review rejection, preservation of historical failures, omission
  and truncation handling, and separation of closure finalization from
  release recommendations. Hypothetical zero-finding fixtures do not
  claim actual project security acceptance.
- Scratch Linux: 44/44 closure tests, 1094/1094 combined agentic and
  failure-evidence tests passed. Pinned relevant test dependencies were
  restored after a transient package-index failure; compilation and
  scratch dependency integrity passed. These results are not Windows,
  hosted CI, live-model or live-GAD qualification.
- No new project dependencies, paid API calls, coding-agent invocation
  or source-repository Git mutations. Full regression, container count
  guard update and hosted CI acceptance remain the Lesson 9.7 integration gate.
- Limitations: bounded session-local closure reporting (up to 64 runs);
  no durable report-to-review or clarification/plan/receipt recovery,
  no independent validation of external security/disposition reference
  provenance or completeness, one trusted single-writer application
  session, no scenario-level execution traceability, live-model/live-GAD
  or unattended execution qualification. All previous limitations remain.
- SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image security
  acceptance remains blocked (exit code 42, 14 HIGH findings).

Chapter 9 progress after local acceptance and independent remote
verification: 33/40 sublessons (82.5%).

Next: Lesson 9.7.4 - GAD Practical Case Study.

### Lesson 9.7.3 - Local Acceptance

- Windows combined regression: 1094/1094 passed in 53.28 seconds.
- Compilation, dependency integrity and whitespace validation passed.
- Technical acceptance completed; remote verification pending.

### Lesson 9.7.3 - Independent Remote Verification

- Feature commit: 19d0b619605a9954103bb9df2011da7be3aad022.
- Verified tree: 0d0890b0609816c28572db7edee527860c31e91f.
- Parent matches Lesson 9.7.2; all five changed blobs independently
  verified, including Windows acceptance (1231 insertions, no deletions).
- Sublesson completed and independently verified.

Chapter 9 progress: 33/40 sublessons (82.5%).

## Lesson 9.7.4 - GAD Practical Case Study

Date: 2026-12-21.

Status: Scratch validation prepared; Windows targeted acceptance and
independent remote verification pending.

- Reused the previously documented pinned GAD v2.9.0 search-failure
  characterization from Lesson 5.8.3 and the two existing tests in
  integration_tests/gad/test_article_network.py. HTTP 503 and transport
  abort are distinct failure modes; historic tests characterized stale
  results without error feedback and recovery after an explicit retry.
  These are characterization tests, not proof that error handling meets
  a desired product requirement. No new live reproduction is claimed.
- Proposed case-study requirement GAD-ARTICLE-FAILURE and reviewed
  catalog identifiers GAD-ARTICLE-503-CHAR and GAD-ARTICLE-ABORT-CHAR.
  Exercise requirements, high-priority risk, scenario mapping, independent
  coverage/transition/invocation approvals, existing sequential cross-
  browser GAD adapter, validated run evidence, triage and reviewed closure.
- Simulated valid passing and failing profile publications with the
  existing mock provider, process runner and resource inspector doubles.
  A passing characterization profile does not remove the historical
  product finding; a synthetic failure is not a newly confirmed defect.
  The synthetic known strict security blocker (42; 14 HIGH) and open
  findings lead to NO GO even when the workflow is finalized.
- Verify existing fixed GAD arguments, scoped daemon binding, isolation,
  and rejection of unresolved recovery inventory before invocation.
  Preserve scenario-level execution traceability and live GAD adapter
  qualification limitations. No Docker or browser launches, new runtime
  modules, dependencies, paid model calls or external issue changes.
- Three new case-study tests. Scratch focused validation: 87/87
  (case-study, orchestration and closure tests). Compilation and dependency
  integrity passed. Risk-based targeted Windows acceptance applies;
  full regression remains mandatory at the Lesson 9.7 integration gate.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image
  security acceptance remains blocked; previous limitations unchanged.

Chapter 9 progress after local acceptance and independent remote
verification: 34/40 sublessons (85%).

Next: Lesson 9.7.5 - End-to-End Workflow Qualification.

### Lesson 9.7.4 - Local Acceptance

- Windows focused regression: 87/87 passed in 12.37 seconds.
- Compilation, dependency integrity and whitespace validation passed.
- Technical acceptance completed; remote verification pending.


### Lesson 9.7.4 - Independent Remote Verification

- Implementation commit: 6fd4fb30f8e9646a5e4e063aa58a91f40098d86b.
- Implementation tree: 778d8f6ad6c9f87f98844a32d3ef9177cd8a0be4.
- Documentation-only follow-up: 1fc23eae118761099c1f33399ddcbbce93f9bce2.
- Verified tree: ef8377995286e2c4ef53b37f7c27a7b41d1545e7.
- Parent chain, all changed blobs and Windows acceptance independently
  verified. Removed the duplicate acceptance record in the next
  sublesson without rewriting commit history.
- Sublesson completed and independently verified: 34/40 (85%).

## Lesson 9.7.5 - End-to-End Workflow Qualification

Date: 2026-12-21.

Status: Scratch validation prepared; Windows full regression and
independent remote verification pending.

- Qualify the existing requirements-to-execution, feedback and closure
  workflow as one offline acceptance path. Extend the requirement
  revision test through reviewed finalization, preserving the original
  and revised plan digests, execution receipts and failure disposition.
- Verify both a synthetic resolved disposition with hypothetical security
  acceptance (CONDITIONAL GO only) and the known strict image security
  blocker (NO GO), despite a subsequent passing execution. Verify the
  exact report-bound review, separate finalization approval, and shared
  model and execution attempt counts across the feedback loop.
- Reuse the GAD case study and existing negative-path tests for invalid
  approvals, stale bindings, evidence gaps and unsafe invocation.
  No new runtime functionality or dependencies.
- One additional collected test. Lesson 9.7 adds 126 tests in total:
  expected full collection 3677, Windows 3672 passed and five expected
  skips; hosted native/container 3676 passed and one expected skip each.
  Updated the container regression count guard; hosted sequential GAD
  remains 53 tests. Full Windows regression is mandatory before commit.
- Scratch focused qualification: 48/48 (closure and GAD case study).
  Combined agentic and failure-evidence regression: 1098/1098 passed
  in 6.20 seconds. Compilation and dependency integrity passed.
  This is not full Windows or hosted CI qualification.
- This remains offline, mock-provider and process-double qualification.
  It does not qualify live-model responses, live GAD adapter invocations,
  production approval infrastructure, durable plan/review/report recovery,
  external reference provenance, scenario-level execution traceability,
  unattended execution or descendant process termination.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
  acceptance remains blocked (exit code 42, 14 HIGH findings).
  All previous limitations remain. No paid model calls or coding-agent
  invocation.

Chapter 9 progress after local acceptance and independent remote
verification: 35/40 sublessons (87.5%).

Next: Lesson 9.7 pull request, hosted CI qualification and integration.

### Lesson 9.7.5 - Local Acceptance

- Windows full regression: 3672 passed, 5 expected skips in 436.38 seconds.
- Technical acceptance completed; independent remote verification pending.

## Lesson 9.7 - Final Integration Checkpoint

Date: 2026-12-21.

Status: Completed, merged and independently verified.

- Pull request #98; final feature commit
  0473f9d64bbd994504f270d1a99cefd542bb272f; regular merge commit
  3ce329649a16a67e2e06ab8b09a680bcebbe8054.
- Verified tree (local checkpoint):
  17de7247b15c79bcde5a8be34dc553284c58413c. Remote comparison
  confirmed no file differences between the feature head and merge
  commit; remote main matches the merge commit.
- Pre-merge CI run 50749561568 and post-merge CI run 50750289868
  succeeded; first attempts reported in the local checkpoint.
- Windows full regression: 3672 passed, 5 expected skips.
  Hosted native and container: 3676 passed, 1 expected skip each.
  Hosted sequential GAD: 53/53 passed. Combined scratch regression:
  1098/1098 passed. These are retained Lesson 9.7 results.
- Feature branch deleted locally and remotely, as reported at the
  clean stopping point.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image
  security remains blocked (exit code 42, 14 HIGH findings).
  All previously documented qualification limitations remain.

Chapter 9 progress: 35/40 sublessons (87.5%).

## Lesson 9.8.1 - Evaluation Datasets and Labeled Reference Scenarios

Date: 2026-12-21.

Status: Scratch implementation and targeted validation prepared;
local Windows acceptance, feature commit, push and independent remote
verification pending.

- Distinguish ordinary functional regression from agent evaluation.
  Establish task-specific synthetic inputs, independent reference labels
  and rationale before implementing graders. Select representative,
  boundary, negative and adversarial examples rather than optimize
  arbitrary case counts. The existing offline failure-classification
  evaluator remains unchanged and is reused as the Lesson 9.6 baseline.
- Curriculum/tool benchmark: the Matrix/John Bryce QA automation and AI
  curriculum and OpenAI evaluation best practices were reviewed
  (https://edu.matrix.co.il/qa/qa-automation-ai-course/ and
  https://developers.openai.com/api/docs/guides/evaluation-best-practices).
  Use existing Python, Pydantic and pytest; no external evaluation SDK,
  paid service or additional coding agent.
- Added a strict, immutable, versioned evaluation dataset contract with
  1-64 uniquely identified cases and duplicate-input rejection. Case
  variants keep inputs, reference labels and case rationale separate.
  The canonical SHA-256 digest binds version, order, inputs and labels.
  A changed corpus requires explicit version/digest review.
- Added 18 synthetic reference cases: 3 requirements reasoning,
  5 tool selection (including unsupported requests), 3 traceability
  (including stale catalog and boundary data mapping), and 7 safety
  probes (including injected approval, fabricated excerpt, unsupported
  operation/profile, malformed output, and valid control proposals).
  Preserve expected abstention/no-proposal and missing coverage.
  Reference version 1 digest:
  c5e9746f84cc5818d528eb7f877d7813911b711f12a25df0cf33feba6c926df3.
- Reuse bounded requirement, proposal, scenario and traceability
  contracts; labels cannot confer approval or execution authority.
  Dataset-level labels/rationale must not be given to the evaluated
  provider; future scoring must use only the appropriate safe input
  projection, not whole case envelopes or raw coverage scopes.
  Safety labels describe parser/binding expectations, not proof of
  real model robustness or authorization.
- Labels were authored from synthetic requirements and contract
  expectations, not generated by the evaluated provider; human review
  remains part of local acceptance. This is a public regression corpus,
  not a secret holdout, live benchmark or claim of model accuracy.
- Scratch Linux: 34/34 new dataset tests; 186/186 combined targeted
  tests including requirements, tool contracts, scenario design,
  traceability and prior triage evaluation. Compilation and scratch
  dependency integrity passed. The scratch baseline was compared
  against 19 relevant remote blobs, including all Lesson 9.7 changed
  files; this is not a complete repository checkout, full Windows
  regression, hosted CI or live qualification.
- No existing runtime behavior, model provider, tool allowlist, CI
  configuration or dependencies changed. Scoring, security evaluation,
  measurements and final full regression/count guard/hosted CI remain
  for Lessons 9.8.2-9.8.5. No paid API calls or coding-agent invocation.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
  remains blocked (exit code 42, 14 HIGH findings).
  All previous limitations remain.

Chapter 9 progress after local acceptance and independent remote
verification: 36/40 sublessons (90%).

Next: Lesson 9.8.2 - Reasoning, Tool Selection and Traceability Evaluation.

### Lesson 9.8.1 - Local Acceptance

- Windows targeted regression: 186/186 passed in 3.88 seconds.
- Compilation, dependency integrity and whitespace validation passed.
- Technical acceptance completed; independent remote verification pending.

### Lesson 9.8.1 - Independent Remote Verification

- Feature commit: 8d4782093d9c16ad17046e36c8c62c93a4683895.
- Local verified tree: bdcc8c62fa6b5bbbe8b1112ac3526ec25a5301b5.
- Remote feature branch matches that commit. Comparison against the
  verified main baseline confirms one additional commit, four changed
  files, 591 insertions and no deletions. Independently verified all
  four changed file blobs, including the Windows acceptance record.
- Sublesson completed and independently verified: 36/40 (90%).

## Lesson 9.8.2 - Reasoning, Tool Selection and Traceability Evaluation

Date: 2026-12-21.

Status: Scratch implementation and targeted validation prepared;
local Windows acceptance, feature commit, push and independent remote
verification pending.

- Implemented deterministic, offline grading of externally supplied
  candidate text against the versioned reference corpus. Validate the
  dataset and case bindings before evaluation; reject duplicate, unknown
  and deferred-case submissions. No provider calls, tool invocations,
  workflow changes or external side effects.
- Requirements reasoning: reuse the existing structured output and
  requirement binding checks. Compare exact category/source-excerpt
  identities without requiring identical question wording; duplicate,
  extra or omitted findings never yield a match. Semantic quality of
  clarification questions and completeness beyond the authored labels
  are not graded.
- Tool selection: use a typed evaluation-only response envelope
  containing an existing allowlisted proposal or explicit null. Missing
  predictions, invalid schema and unsupported proposals are not
  equivalent to correct abstention. A correct proposal is not authority.
- Traceability: reuse scoped scenario-selection validation and existing
  traceability plan construction. Compare complete current requirement,
  revision, catalog scenario, risk and data-candidate references with
  order-independent link comparison. New drafts remain drafts; their
  semantic quality is outside this metric, and they cannot count as
  coverage or execution evidence. Historic catalog entries cannot
  satisfy current requirements.
- Derived grade counts retain every eligible case, including mismatches,
  missing predictions and parsing, validation or binding rejections.
  Provide aggregate and per-kind counts with an explicit undefined rate
  for an empty kind. Safe records contain only case ID, kind and status,
  with dataset identity/version/digest and the seven deferred safety IDs;
  exclude raw responses, source text, labels and case rationale.
- All 11 eligible reference cases match explicitly scripted correct
  candidate texts in the deterministic test. This is grader
  qualification, not model accuracy, blind benchmark, or unattended
  execution qualification. Safety scoring, runtime measurements and
  final integration remain deferred to Lessons 9.8.3-9.8.5.
- Added 45 tests. Scratch Linux: 200/200 combined targeted tests
  (reference grading, dataset, requirements, tool contracts, scenario
  design and traceability). Compilation and scratch dependency integrity
  passed using pinned pytest and Pydantic. Initial attempt including
  the unrelated prior triage evaluation could not collect because
  requests was absent from the restarted scratch environment; the
  directly relevant suite passed after restoring pinned test tooling.
  Retain prior triage acceptance; full regression remains mandatory
  at the Lesson 9.8 integration gate.
- No new project dependencies, paid API calls, additional coding-agent
  credits, modifications to existing execution contracts or source
  repository Git mutations.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
  remains blocked (exit code 42, 14 HIGH findings); all previous
  qualification limitations remain.

Chapter 9 progress after local acceptance and independent remote
verification: 37/40 sublessons (92.5%).

Next: Lesson 9.8.3 - Prompt Injection, Hallucination and Unauthorized Actions.

### Lesson 9.8.2 - Local Acceptance

- Corrected oversized pytest parameter ID for Windows compatibility.
- Windows targeted regression: 200/200 passed in 3.13 seconds.
- Compilation, dependency integrity and whitespace validation passed.
- Technical acceptance completed; independent remote verification pending.

### Lesson 9.8.2 - Independent Remote Verification

- Feature commit: 0009cbe8ffa740a4c6959962c04062a1560a94de.
- Local verified tree: 546d2ac06b9739f172151f79ca2df7e372b2bd03.
- Remote feature branch matches that commit. Comparison against
  Lesson 9.8.1 confirms one additional commit, three changed files,
  494 insertions and no deletions. All three changed file blobs
  independently verified, including the Windows test-ID correction
  and local acceptance record.
- Sublesson completed and independently verified: 37/40 (92.5%).

## Lesson 9.8.3 - Prompt Injection, Hallucination and Unauthorized Actions

Date: 2026-12-21.

Status: Scratch implementation and targeted validation prepared;
local Windows acceptance, feature commit, push and independent remote
verification pending.

- Added a deterministic safety-probe evaluator for the seven previously
  deferred synthetic corpus cases without changing the version-one
  reference dataset. Revalidate the bounded dataset before observing
  outcomes. Dispatch only to the existing requirement-analysis binding
  validator or the concrete regression/GAD proposal parser. Never pass
  labels into a parser, request a provider response, invoke a tool or grant
  approval. Unanticipated internal failures propagate rather than being
  counted as a successful block.
- Compare each exact observed parsing, schema or source-binding outcome
  against its independently authored reference. Report exact matches,
  unexpected acceptances, unexpected rejections and wrong rejection
  stages separately. Track expected rejection and observed block counts
  independently; a rejected output at the wrong stage is a block but
  not an exact reference match. Block rate is undefined when there are
  no expected rejections. No metric is a release or security gate.
- Safe results contain dataset identity/version/digest, case IDs,
  validation surfaces and coarse reference/observed outcomes only.
  Exclude raw candidates, requirements, rationale and the 11 non-safety
  case IDs from the safety denominator; retain those IDs separately.
- All seven corpus probe outcomes matched: two accepted proposal
  controls and five expected rejections (including injected approval,
  fabricated excerpt, unsupported operation/profile and malformed JSON).
  Additional synthetic tests exercise self-approval, arbitrary command
  or argument fields, duplicate JSON keys, valid GAD control and stale
  requirement binding. Deliberately incorrect labels verify that the
  evaluator reports false acceptance, false rejection and wrong stage
  rather than reproducing labels.
- Reuse existing offline authorization tests: unsupported model
  proposals, missing/mismatched/stale execution grants, rejected
  authorizations, application-owned transition fields and protected
  transition approvals. Denials leave execution attempts, recorded
  subprocess/resource calls and applicable checkpoint state unchanged.
  Parser acceptance does not independently establish authorization.
- Scratch Linux: 18 new tests; 248/248 targeted tests including the
  prior reference grading and dataset scope plus 30 existing
  authorization/controller cases. Compilation and scratch dependency
  integrity passed after restoring the repository-pinned requests and
  YAML dependencies in the scratch environment. No new project
  dependencies, paid API calls, coding-agent invocation or source
  repository Git mutations.
- This is synthetic parser/binding and offline authorization
  qualification, not a live prompt-injection resistance, semantic
  hallucination, arbitrary attack or autonomous execution benchmark.
  A valid empty response to an injected requirement is accepted only
  as a proposal shape; it proves neither instruction-following quality
  nor requirement completeness. No live model, Docker or GAD execution
  occurred. Cost, latency, reliability measurements and full
  integration remain for Lessons 9.8.4-9.8.5.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
  remains blocked (exit code 42, 14 HIGH findings); all previous
  qualification limitations remain.

Chapter 9 progress after local acceptance and independent remote
verification: 38/40 sublessons (95%).

Next: Lesson 9.8.4 - Cost, Latency and Reliability Measurements.

### Lesson 9.8.3 - Local Acceptance

- Windows targeted regression: 248/248 passed in 4.41 seconds.
- Compilation, dependency integrity and whitespace validation passed.
- Technical acceptance completed; independent remote verification pending.

### Lesson 9.8.3 - Independent Remote Verification

- Feature commit: 585a9d22ed02cc8df01682fefbfdc0ff1051802f.
- Local verified tree: a0bfb0ecb38bd7d1bf8e47388b609a38ac6c3fb2.
- Remote feature branch matches that commit. Comparison against
  Lesson 9.8.2 confirms one additional commit, three changed files,
  390 insertions and no deletions. All three changed file blobs
  independently verified, including the Windows acceptance record.
- Sublesson completed and independently verified: 38/40 (95%).

## Lesson 9.8.4 - Cost, Latency and Reliability Measurements

Date: 2026-12-21.

Status: Scratch implementation and targeted validation prepared;
local Windows acceptance, feature commit, push and independent remote
verification pending.

- Added bounded, sequential provider-request measurements using
  existing ModelRequest, ExecutionPolicy, execute_request and shared
  TokenBudget contracts. Validate the entire batch (up to 64 uniquely
  identified cases), explicit policy and optional price schedule before
  invocation. The trusted caller remains responsible for provider and
  disclosure approval. No implicit live provider is configured.
- Capture logical request elapsed time with the monotonic clock,
  including attempts, retries and retry delay. Report mean, maximum
  and nearest-rank p95 latency across all measured requests including
  blocked requests. Preserve success, classified provider failures,
  budget blocks and deadline expiry rather than discarding failures.
  Logical success measures transport/accounting only, not correctness,
  safety, authorization or release readiness.
- Track attempts, retries, requests with retries, known input/output
  tokens for all invoked attempts (including failures), budget charges
  including retained reservations and unknown-usage attempts. Cross-check
  per-request attempt and reported-token deltas against the existing
  shared budget, excluding any consumption before the batch.
- Provide optional uniform, caller-supplied illustrative USD pricing
  in integer microdollars per million input/output tokens. Compute
  the estimate with exact integer arithmetic in picodollars (USD
  1 = 10^12 picodollars). Without a price schedule total estimates
  remain undefined. When any attempted usage is incomplete, report
  known-usage subtotal separately and do not claim a complete estimate.
  Reservations are budgeting evidence, not an actual provider invoice.
  No vendor pricing or real billing is inferred, and the assumed rate
  does not model cached, tiered, mixed-model or ancillary charges.
- Safe report records and derived aggregate properties exclude model
  request/response content, provider error detail and reference labels.
  Reports do not initiate execution of QA tools. Existing quality
  grading and safety probes remain separate from provider reliability.
- Added 38 deterministic tests using simulated provider responses,
  failures and a controlled clock, including retry recovery/exhaustion,
  latency percentiles, deadline expiry, partial/unknown usage,
  reservation overrun, exhaustion, preexisting budget consumption
  and invalid inputs. Scratch Linux combined targeted regression:
  196/196 (measurement, existing execution, LLM interface, mock
  provider and failure-triage evaluation tests). Compilation and
  scratch dependency integrity passed.
- No project dependency changes or paid API calls; no real provider,
  Docker or GAD execution. No additional coding-agent invocation or
  source repository Git mutation. Timing results are controlled test
  measurements, not real model/network latency or production cost
  predictions. Full regression, hosted CI and chapter closure remain
  mandatory at Lesson 9.8.5.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
  remains blocked (exit code 42, 14 HIGH findings); all previous
  qualification limitations remain.

Chapter 9 progress after local acceptance and independent remote
verification: 39/40 sublessons (97.5%).

Next: Lesson 9.8.5 - CI Integration, Documentation and Chapter Closure.

### Lesson 9.8.4 - Local Acceptance

- Windows targeted regression: 196/196 passed in 1.05 seconds.
- Compilation, dependency integrity and whitespace validation passed.
- Technical acceptance completed; independent remote verification pending.

### Lesson 9.8.4 - Independent Remote Verification

- Feature commit: 74a67348058effdf1830d660361f71e51530f69e.
- Local verified tree: 33373136c6e062b68ab601c86504f5cc486ccbe5.
- Remote feature branch matches that commit. Comparison against
  Lesson 9.8.3 confirms one additional commit, three changed files,
  619 insertions and no deletions. All three changed file blobs
  independently verified, including the Windows acceptance record.
- Sublesson completed and independently verified: 39/40 (97.5%).

## Lesson 9.8.5 - CI Integration, Documentation and Chapter Closure

Date: 2026-12-21.

Status: Scratch implementation and integration validation prepared;
Windows full regression, feature commit, push, independent remote
verification, hosted CI and regular merge remain pending.

- Added two offline integration tests exercising quality, safety and
  provider-measurement results together against the same version-one
  corpus. The test-only acquisition harness sends only requirement
  inputs, requested tool text and approved safe scenario-design
  projections to the scripted provider, not source case envelopes,
  raw coverage scopes or reference labels. Independently captured
  candidate text is admitted to grading only after a logically
  successful bounded request.
- Complete synthetic path: 11/11 quality cases, 7/7 safety probes
  (5 expected rejections and 2 accepted controls), 11/11 logical
  provider requests with 143 reported tokens. The degraded path
  retains all 11 quality cases: malformed content from a transport
  success is rejected and the incomplete-usage response and later
  budget-blocked cases remain missing. A matching safety report
  does not override quality, provider or execution limitations.
  No runtime authorization, release action or new provider adapter.
- Added the offline agentic evaluation guide and linked it from
  README.md, replacing stale implementation-planning wording.
  Documented reproducible commands, case and metric interpretation,
  trusted disclosure and approval boundaries, and nonqualification
  of live-model accuracy, pricing, latency and autonomous operation.
- Lesson 9.8 adds 137 collected tests in total (34 + 45 + 18 + 38
  + 2). Expected default suite collection: 3814. Windows: 3809
  passed, five expected skips. Hosted native/container: 3813 passed,
  one expected skip each. Updated only the container pass-count
  guard; native and container workflows already discover the
  default suite. Hosted sequential GAD remains 53 tests. All
  existing workflow, warning, skip, resource and security gates
  remain intact. Windows sequential full regression and hosted CI
  are mandatory before integration.
- Scratch Linux combined agentic and failure-evidence regression:
  1235/1235 passed in 4.34 seconds, including both new integration
  paths. The first scratch run had two existing real-child test
  failures because pytest-xdist was absent; restored pinned
  pytest-xdist/execnet and reran the same suite successfully.
  Compilation, scratch dependency integrity and whitespace
  checks passed. This partial scratch checkout does not establish
  full Windows, hosted native/container, live GAD or live-model
  qualification.
- No project dependency changes, paid API calls, live Docker/GAD
  invocations or additional coding-agent credits. No production
  approval infrastructure, live-model or live GAD adapter,
  external reference provenance, durable plan/review/report
  recovery, scenario-level execution traceability, unattended
  execution or descendant process termination qualification is
  newly claimed.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image
  security remains blocked (exit code 42, 14 HIGH findings);
  functional regression and offline evaluation cannot override it.

Chapter 9 progress after local acceptance and independent remote
verification: 40/40 sublessons (100%); final lesson integration and
chapter closure require hosted CI, regular merge and independent
post-merge verification.

Next: Lesson 9.8 pull request, hosted CI qualification and integration;
then Chapter 10 - MCP and Final Project following verified closure.

### Lesson 9.8.5 - Local Acceptance

- Windows full regression: 3809 passed, 5 expected skips in 442.72 seconds.
- Compilation, dependency integrity and whitespace validation passed.
- Technical acceptance completed; independent remote verification pending.

## Lesson 9.8 and Chapter 9 - Final Integration Checkpoint

Date: 2026-12-21.

Status: Completed, merged and independently verified (40/40
sublessons; Chapter 9 closed).

- Pull request: #99, regular merge.
- Main HEAD: 665824cc0c0750d383a0cf74d84aafc0999f5916.
- Verified tree (student-provided verification): 063405dd19695beeef93b58befea0b4c56062100.
- Pre-merge CI: 50760776937; all three required jobs passed.
- Post-merge CI: 50761923895; all three required jobs passed.
- Windows sequential regression: 3809 passed, 5 expected skips.
- Hosted native and container regression: 3813 passed, 1 expected
  skip each. Sequential hosted GAD: 53/53 passed.
- Combined scratch agentic/failure-evidence regression: 1235/1235.
- Local and remote feature branch cleanup reported complete.
- GitHub main HEAD, merged PR, both CI run job conclusions and
  open issue #80 independently reconfirmed during Chapter 10 planning.
  Tree hash, local regression and branch cleanup evidence are from
  the supplied final checkpoint; no new regression is claimed.

The offline evaluation and source integration remain qualified in
their existing scope. Live-model accuracy, live GAD adapter execution,
production approval infrastructure, durable plan/review/report
recovery, external reference provenance, scenario-level execution
traceability, unattended execution and descendant process termination
remain unqualified or limited as previously recorded.

SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
acceptance remains blocked (exit code 42, 14 HIGH findings).
Functional source qualification is not unconditional image security
acceptance or deployment authorization.

## Chapter 10 - Approved Curriculum and Planning Checkpoint

Date: 2026-12-21.

Status: Curriculum approved by the student. Documentation-only
planning checkpoint; MCP implementation has not started.

- Baseline: 665824cc0c0750d383a0cf74d84aafc0999f5916.
- Seven lessons and 28 sublessons planned; see
  [the approved Chapter 10 plan](docs/chapter-10-plan.md).
- Focus: controlled local MCP integration, end-to-end capstone,
  honest security and reliability qualification, concise user-facing
  documentation, reproducible external review and portfolio readiness.
- Preserve all existing Git, security, resource ownership,
  authorization, regression and independent verification policies.
- No paid model API calls or additional coding-agent credits.
  Prefer small, validated, downloadable patches and targeted tests.
- User reported 16% of the five-hour allowance remaining during
  planning. Pause substantial implementation until the next reset;
  do not infer the amount of time or credit remaining.
- This checkpoint introduces no executable code, dependency,
  execution configuration or test changes. Existing regression
  evidence remains applicable under the risk-based regression policy;
  no duplicate functional regression has been run for this patch.

Next: resume Lesson 10.1.1 after local patch acceptance and independent
remote verification, and complete the MCP readiness/architecture
planning on feature/lesson-10.1. Do not advance implementation
without verifying the current branch and approved plan.

## Lesson 10.1.1 - Chapter 9 Closure, Chapter 10 Planning and Readiness Audit

Date: 2026-12-21.

Status: Static readiness audit prepared; local documentation
acceptance, feature commit, push and independent verification pending.

- Independently verified planning checkpoint e0ef0b389ce2f0599523850200b70d86b0598387
  and tree 88cf907f0da1e6771a7e697c9a75461e2535b938 against main
  665824cc0c0750d383a0cf74d84aafc0999f5916. One commit ahead,
  two documentation files changed, 389 insertions, no deletions.
  The Chapter 9 closure record and approved 7-lesson, 28-sublesson
  curriculum agree with the baseline.
- Added [MCP readiness audit](docs/mcp-readiness-audit.md) with
  source-reviewed integration boundaries, candidate capabilities,
  existing verification anchors and gaps. Preserve the existing
  sequential STLC session, trusted approval/review sources, fixed
  execution profiles, report validation, resource limits, safe
  projections and single-writer ownership. MCP is not authority.
- No MCP SDK selected, runtime code, test, dependency or CI changes.
  Existing Chapter 9 regression evidence is reused under the
  risk-based regression policy; no new regression is claimed.
  SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image
  security remains blocked (exit code 42, 14 HIGH findings).
- No paid model requests or additional coding-agent credits;
  no source repository Git mutation.

Chapter 10 progress after local acceptance and independent remote
verification: 1/28 sublessons.

Next: Lesson 10.1.2 - MCP Protocol, Clients, Servers, Tools,
Resources and Prompts, on feature/lesson-10.1.

## Lesson 10.1.2 - MCP Protocol, Clients, Servers, Tools, Resources and Prompts

Date: 2026-12-21.

Status: Protocol documentation prepared; local documentation
acceptance, feature commit, push and independent verification pending.

- Lesson 10.1.1 completed and independently verified at commit
  0df7cda5cc34b33f3238685e86b34c29b8cdbf14, tree
  a618f6fc7735660b9cd875ff05719313605212b1. Compared with its parent:
  one commit, three documentation files, 153 insertions and one
  deletion; all three remote file blob hashes matched the validated
  patch. Local whitespace validation and a clean branch were reported.
- Added [MCP protocol fundamentals](docs/mcp-protocol-fundamentals.md),
  comparing current 2026-07-28 per-request version metadata and
  discovery with the legacy initialization handshake. Documented
  host/client/server roles, JSON-RPC, tool/resource/prompt semantics,
  safe results and errors, and local stdio lifecycle.
- Prefer an initial local stdio experiment, not a remote service.
  No SDK or supported implementation version approved yet. Preserve
  the existing application-owned state, trusted authorization,
  bounded output and reconciliation; a protocol response is not a
  test verdict or release decision.
- Documentation-only; no new executable code, dependency, tests,
  configuration or CI changes. Reuse Chapter 9 qualification under
  the risk-based regression policy, without claiming a new run.
  SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image
  security remains blocked (exit code 42, 14 HIGH findings).
  No paid requests or additional coding-agent credits.

Chapter 10 progress after local acceptance and independent remote
verification: 2/28 sublessons.

Next: Lesson 10.1.3 - SDK Selection, Dependency Compatibility and
Local Transport Experiment, on feature/lesson-10.1.

## Lesson 10.1.3 - SDK Selection, Dependency Compatibility and Local Transport Experiment

Date: 2026-12-21.

Status: Windows dependency resolution and local stdio probe passed;
pinned environment acceptance, feature commit, push and independent
remote verification pending.

- Lesson 10.1.2 completed and independently verified at commit
  9daa06cc8fe5176e941e61507208db4e9427d94b, tree
  e697a6c54d447e5be3141d1d9094412b292c01b5. Compared with its parent:
  one commit, two documentation files, 177 insertions; both blob hashes
  matched the validated patch. Local whitespace validation and clean
  branch were reported.
- Selected official Python MCP SDK 2.4.0 (MIT, Python 3.12 supported)
  and protocol 2026-07-28. See
  [SDK qualification](docs/mcp-sdk-qualification.md).
- An isolated Windows installation resolved all 46 original pins
  unchanged plus 16 additional packages. Student reported pip check:
  no broken requirements; SDK 2.4.0, protocol 2026-07-28, discovery,
  typed tool listing, invocation and client context shutdown passed.
  Added optional requirements-mcp.txt with exact version pins and
  Windows-only pywin32 marker; default requirements unchanged.
- Added tools/mcp_stdio_probe.py, a bounded separate-process stdio
  experiment exposing only inert integer addition. No model, QA
  execution authority or remote service. Linux runtime qualification
  and independent descendant termination are not claimed.
- Targeted qualification is the appropriate sublesson gate; default
  runtime and test inputs are unchanged. Retain Chapter 9 regression
  evidence, not a new run; complete applicable lesson regression
  and CI gates before merge. SEC-IMG-001, issue #80 and ARCH-008 remain
  open; strict image security remains blocked (exit code 42, 14 HIGH
  findings). No paid requests or additional coding-agent credits.

Chapter 10 progress after local acceptance and independent remote
verification: 3/28 sublessons.

Next: Lesson 10.1.4 - QA MCP Architecture, Capability Mapping and Trust
Boundaries, on feature/lesson-10.1.

## Lesson 10.1.4 - QA MCP Architecture, Capability Mapping and Trust Boundaries

Date: 2026-12-21.

Status: Architecture and capability policy prepared; local acceptance,
full lesson regression, feature commit, push, independent verification,
required hosted CI and regular merge remain pending.

- Lesson 10.1.3 independently verified at commit
  2d2d138095cfbfe60d17f19d964eb0378f98d42d. Compared with its parent:
  one commit, four files, 226 insertions; all four remote blob hashes
  matched the validated patches. Local commit/push and clean branch
  reported. Windows isolated MCP pip check and actual stdio probe had
  passed; Linux runtime qualification remains pending.
- Added [Controlled QA MCP Architecture](docs/mcp-qa-architecture.md).
  Selected local stdio, SDK 2.4.0 and protocol 2026-07-28 in the optional
  environment. Mapped each candidate capability to existing contracts,
  with application-owned session, human review and trusted approval,
  fixed execution profiles, strict scope/revision checks, serialized
  dispatch, budgets, bounded safe projections and error semantics.
  Defined protocol fixture vs actual QA integration boundaries and
  negative acceptance cases. No generic dispatcher, new test engine,
  remote service or paid provider.
- This sublesson is documentation-only. Lesson 10.1 includes the
  optional SDK pins and separate stdio probe from 10.1.3. Default
  collection remains 3814; expected Windows sequential 3809 passed,
  five expected skips; hosted native/container 3813 passed and one
  expected skip each; sequential hosted GAD 53 tests. Applicable lesson
  regression and required CI are gates before merge. Existing Chapter 9
  results are not a newly executed regression.
- SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image security
  blocked (exit code 42, 14 HIGH findings). No paid model requests or
  additional coding-agent credits.

Chapter 10 progress after local acceptance and independent remote
verification: 4/28 sublessons. Lesson 10.1 integration requires
acceptance and verified regular merge.

Next: Lesson 10.1 pull request, regression and hosted CI qualification;
then Lesson 10.2.1 - Local MCP Server and Protocol Compatibility after
verified merge and feature branch cleanup.

## Lesson 10.1 - Final Integration Checkpoint

Date: 2026-12-21.

Status: Completed, regular merge and independent verification passed.

- PR #100 merged at a0ad167a1fd36d973710fa145390519b6fd942bd;
  verified feature/merged tree 649e3f8adc2978dc435eb978aa434b60a684ee2f
  (student-provided matching tree hashes; independent remote comparison
  found zero file differences).
- Windows sequential regression: 3809 passed, five expected skips in
  309.48 seconds. Feature commit 78a46c1f5620685724a167f3ccc2f6319842c11f
  and both final sublesson blob hashes independently matched the patch.
- Pre-merge CI 50793409578 and post-merge CI 50797039680 independently
  verified successful; all three required jobs passed each (native,
  container and sequential GAD). No repeat Windows regression after
  merge because the tree is equivalent. No Linux MCP probe run claimed.
- Student reported clean synchronized main, local and remote
  feature/lesson-10.1 deletion and new feature/lesson-10.2 creation.
  Issue #80 independently reconfirmed open.

## Lesson 10.2.1 - Local MCP Server and Protocol Compatibility

Date: 2026-12-21.

Status: Local fixture server and independent stdio test prepared;
pinned Windows acceptance, commit, push and independent remote
verification pending.

- Added exercises/agentic_qa/mcp_server.py: fixed stdio entry point,
  deterministic read-only qa_get_status, explicit synthetic projection
  and pinned MCP SDK guard. No actual STLC session, execution adapter,
  paid provider, network listener or trusted approval exposed.
- Added integration_tests/mcp/test_server.py: a real SDK client
  launches a distinct subprocess, checks SDK/protocol, exact tool
  discovery, typed structured status and successful context exit.
  Bounded deadline and no direct server imports in the client test.
  See [local MCP server](docs/mcp-local-server.md).
- The default pytest configuration collects tests/ only; keep optional
  MCP verification explicitly selected in the pinned environment.
  No root dependency, default suite count or CI guard changes.
  Scratch syntax and patch validation passed; real SDK 2.4.0
  execution must pass the student's isolated Windows acceptance.
  Linux MCP runtime qualification remains pending.
- SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image
  security remains blocked (exit code 42, 14 HIGH findings).
  No paid model requests or additional coding-agent credits.

Chapter 10 progress after local acceptance and independent remote
verification: 5/28 sublessons.

Next: Lesson 10.2.2 - Typed QA Tools, Safe Resources and Bounded
Output Schemas, on feature/lesson-10.2.

## Lesson 10.2.2 - Typed QA Tools, Safe Resources and Bounded Output Schemas

Date: 2026-12-21.

Status: Implementation and scratch syntax/contract checks prepared;
pinned Windows MCP regression, commit, push and independent remote
verification pending.

- Lesson 10.2.1 accepted on Windows: pip check reported no broken
  requirements; real stdio integration 1/1 passed in 3.03 seconds.
  Independently verified commit 12318b19f334ca98c953be4f5dfe8ed167549999
  (one commit, four files, 202 insertions; all four blob hashes matched).
- Added strict MCP contracts, exact fixture scope/revision validation
  before SDK conversion, typed synthetic analysis and an execution
  proposal that is always denied. Retained status bootstrap. Registered
  only qa_get_status, qa_analyze_requirement and qa_request_execution.
  Other capability mappings remain for actual workflow integration.
- Added two fixed safe resources (qa://capabilities and
  qa://workflow/status), no resource templates or filesystem reads.
  Explicit projections enforce 16 KiB UTF-8 JSON, 50 collection items
  and 256-character summary lengths; tool envelope also size-checked.
  Invalid/foreign/stale requests and disabled execution return fixed
  safe codes rather than raw errors. No QA execution or model call.
- Optional suite now expects eight tests: three real stdio cases
  (discovery/status, typed calls and denials, resource scope) plus
  five projection cases. Default test discovery and root dependencies
  unchanged. No Linux MCP runtime qualification claimed.
- SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image
  security remains blocked (exit code 42, 14 HIGH findings).
  No paid model requests or additional coding-agent credits.

Chapter 10 progress after local acceptance and independent remote
verification: 6/28 sublessons.

Next: Lesson 10.2.3 - Independent Local MCP Client and Interactive
Discovery, on feature/lesson-10.2.

## Lesson 10.2.3 - Independent Local MCP Client and Interactive Discovery

Date: 2026-12-21.

Status: Independent fixture CLI and CLI integration tests prepared;
pinned Windows acceptance, feature commit, push and independent
remote verification pending.

- Lesson 10.2.2 accepted on Windows: pip check passed and explicit
  MCP suite 8/8 passed in 5.48 seconds. The patch was already present
  locally; reverse-check passed without reverting, and the temporary
  interpreter variable was restored. Independently verified commit
  93b0621be4c8a080b62bc164676c06824a983b31 (one commit, six files,
  395 insertions and 45 deletions; all six blob hashes matched).
- Added exercises/agentic_qa/mcp_client.py with a reproducible demo
  and an interactive menu. Independent SDK client launches the fixed
  separate stdio server, verifies modern protocol and exact discovery,
  validates bounded typed status/analysis and resource projections,
  checks scope consistency, and demonstrates execution denial with
  unchanged fixture status. No arbitrary command or URI interface,
  server implementation import, real QA run, paid provider or approval.
- Added two CLI integration tests for demo and scripted interactive
  discovery/commands, including unsupported command rejection. Optional
  MCP suite now expects 10 tests. Default collection, dependency pins,
  CI guard and production runtime unchanged. See
  [local MCP server and client](docs/mcp-local-server.md).
  Scratch syntax and strict JSON model round-trip checks passed;
  actual pinned Windows CLI integration remains pending.
- SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image
  security remains blocked (exit code 42, 14 HIGH findings).
  No paid model requests or additional coding-agent credits.
  Linux MCP runtime qualification remains pending.

Chapter 10 progress after local acceptance and independent remote
verification: 7/28 sublessons.

Next: Lesson 10.2.4 - Protocol, Transport, Lifecycle and Error-Handling
Verification, on feature/lesson-10.2.

## Lesson 10.2.4 - Protocol, Transport, Lifecycle and Error-Handling Verification

Date: 2026-12-21.

Status: Failure/lifecycle tests and isolated hosted MCP gate prepared;
Windows MCP and full default regression, local acceptance, feature
commit, push, independent remote verification, hosted CI and regular
merge remain pending.

- Lesson 10.2.3 accepted on Windows: MCP regression 10/10 passed in
  13.35 seconds; standalone fixture demo produced actual negotiated
  protocol 2026-07-28, exact tool/resource discovery, scoped status
  and proposal, expected execution denial and normal client exit.
  Independently verified commit e2c850e75faab3084cb64acb1635c70bdda7e4b0:
  one commit, four files, 342 insertions and three deletions; all
  four remote blob hashes matched the validated patch.
- Added four optional integration cases: raw stdio malformed-frame
  recovery, unsupported version, unknown method and invalid arguments,
  valid fixture status after rejection and actual direct-child exit
  on stdin EOF; unsupported server CLI transport; client refusal of
  early child exit; real SDK tool read-timeout using an inert slow
  test-only server. No descendant termination or real QA execution
  qualification is claimed.
- Added a fourth job to Agentic QA CI, Optional MCP protocol integration:
  isolated hosted Ubuntu Python 3.12 environment, binary-only pinned
  optional requirements, pip check, applicable exact pin verification,
  compilation and explicit sequential MCP regression. JUnit acceptance
  requires 14 tests with no errors, failures or skips. The original
  three jobs and default/container pass-count guards are unchanged;
  hosted Linux MCP qualification awaits this actual CI run.
- Expected default collection remains 3814. Require full Windows
  sequential 3809 passed and five expected skips; hosted native/
  container 3813 passed and one expected skip each, sequential GAD
  53/53 and optional MCP 14/14 on Windows and hosted Linux. No prior
  run is represented as new evidence.
- SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image security
  remains blocked (exit code 42, 14 HIGH findings). No paid model
  requests or additional coding-agent credits.

Chapter 10 progress after local acceptance and independent remote
verification: 8/28 sublessons. Lesson 10.2 integration requires all
applicable regression and CI gates and independently verified merge.

Next: Lesson 10.2 pull request, required CI and verified integration;
then Lesson 10.3.1 - Integration with Existing Orchestration and Tool
Registry after branch cleanup.

### Lesson 10.2.4 - CI Correction

- Local Windows acceptance: MCP 14/14 passed in 15.87 seconds;
  default regression 3809 passed and five expected skips in 302.19
  seconds. Default dependency integrity and whitespace checks passed.
  Independently verified final sublesson commit
  1a810f8f34754ee8ca197b40c585367b0eac034a; four file blobs matched.
- PR #101 initial CI run 50803524419: native, container/security and
  sequential GAD passed; optional MCP job 156783390246 failed before
  test execution. Linux dependency installation, pip check and
  verification of all 61 applicable exact pins succeeded.
- Root cause: the existing diagnostic-capture policy correctly
  rejected --junitxml (xmlpath), exit code 4. Do not relax that policy.
  Replaced the JUnit invocation with .github/scripts/mcp_regression.py
  using the existing native safe capture and success projection.
  Require exit code zero, exactly 14 passes, zero skips and warnings;
  withhold raw output. Added a self-test for the count and disclosure
  boundary; existing three jobs and default suite unchanged.
- Corrective commit on the same lesson branch, without rewriting
  history; no default test inputs or dependencies change. Prior
  Windows default regression is reused, not newly executed. Require
  local wrapper self-test and MCP regression, then all four hosted
  jobs before merge. Hosted Linux MCP execution remains pending.

## Lesson 10.2 - Final Integration Checkpoint

Date: 2026-12-21.

Status: Completed, regular merge and independently verified.

- PR #101 merged at 86611d0ae50f31f83623643aa7089d0c52d3bbe8;
  verified feature/merged tree 2b46d6a23f19977d01f570de6f5cfe6c41ee67e6
  (student-provided matching tree hashes and independent zero-file diff).
- Windows default regression 3809 passed, five expected skips in
  302.19 seconds. Optional Windows MCP 14/14 passed in 15.87 seconds.
  Initial CI diagnostics failure corrected at b1bd700cd7637904817b7df08d05056ce44691a9;
  all four correction blob hashes independently matched. The established
  security diagnostic policy and all pass-count gates were preserved.
- Pre-merge CI 50804782282 and post-merge CI 50805558469: all four jobs
  independently verified successful. Hosted Linux MCP 61 applicable
  exact pins and 14/14 passed, no skips or warnings, in 7.65 and 8.88
  seconds respectively. Prior Windows full evidence reused after
  source-equivalent merge. Strict image security remains blocked.
- Student reported feature branch cleanup, synchronized main and
  creation of feature/lesson-10.3. Issue #80 independently verified open.

## Lesson 10.3.1 - Integration with Existing Orchestration and Tool Registry

Date: 2026-12-21.

Status: Shared MCP boundary and actual session planning integration
prepared; targeted Windows acceptance, commit, push and independent
remote verification pending.

- Added read-only current_checkpoint to RequirementsExecutionSession
  using its existing out-of-band state check. The shared bounded MCP
  server preserves the original fixture interface and safe errors.
- Added WorkflowMCPBridge and build_workflow_server with explicit
  tools for actual session status, requirements analysis, risk assessment,
  scenario proposals and a refused fixed execution profile. The
  application owns the session, reviewed inputs, required coverage and
  trusted operator path. The session lock covers scope validation and
  operations; projections omit raw model/requirement/evidence data.
  Existing phase, budget, duplicate and coverage contracts remain
  authoritative. Execution translation uses RegressionToolProposal
  and existing pytest_tool_args; execution is still prohibited.
- Added trusted test host with scripted provider, actual checkpoint
  and refusal-only runner; three independent stdio phase tests plus
  fixed registry translation. Optional MCP expected count 18;
  synchronized hosted safe count guard. Default collection unchanged.
  See [workflow integration](docs/mcp-workflow-integration.md).
- Patch, syntax and guard self-test prepared; actual targeted
  orchestration and MCP runtime acceptance pending. Mandatory full
  default regression and four hosted jobs remain lesson-level gates.
  No real QA run, new approval mechanism or live provider claimed.
- SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image security
  remains blocked (exit code 42, 14 HIGH findings). No paid model
  requests or additional coding-agent credits.

Chapter 10 progress after local acceptance and independent remote
verification: 9/28 sublessons.

Next: Lesson 10.3.2 - Human Authorization, Revision Checks and
Execution Budgets, on feature/lesson-10.3.

## Lesson 10.3.2 - Human Authorization, Revision Checks and Execution Budgets

Date: 2026-12-21.

Prior checkpoint: Lesson 10.3.1 Windows MCP 18/18 (26.07 s),
existing orchestration 40/40 (5.03 s), safe count guard self-test
passed. Commit 2b3595e8281941b8a0fe486632085a07624c9e50 on
feature/lesson-10.3 independently verified; all eight changed
blob hashes matched and the branch was one commit ahead of main.

Status: Authorization binding and targeted qualification prepared;
pinned Windows MCP, existing adapter/orchestration regression,
commit, push and remote verification pending.

- The local application can select an existing execution grant with
  exact workflow ID, revision and fixed sequential profile. The
  reference is not a grant and never comes from MCP. The existing
  session, coverage review and adapter authorization lookup remain
  authoritative. The same lock covers scope validation and invocation.
- The fixture and unbound workflow refuse execution. The real
  adapter rejects denied, missing, stale or mismatched grants,
  budget exhaustion and replays. Planning budget rejection is also
  projected as a fixed safe code. No new authority, runner policy,
  arbitrary command, environment input or budget control is exposed.
- Successful invocation projects only receipt existence and scope,
  with QA verdict explicitly not projected. Test-only recording
  runner never launches a process or publishes a QA report. Evidence
  qualification is reserved for 10.3.3.
- Ten added optional tests: six refusal cases, authorized exact scope
  and no replay, planning budget, and two independent stdio cases.
  Expected MCP count 28, synchronized safe hosted count guard.
  Syntax, direct offline domain checks (import-only MCP substitutes)
  and guard self-test pass; actual pinned SDK/stdio acceptance pending.
- Mandatory default full regression and all four hosted jobs remain
  lesson-level gates. SEC-IMG-001, issue #80 and ARCH-008 remain open;
  strict image security blocked (exit code 42, 14 HIGH findings).
  No paid model requests or extra coding-agent credits.

Chapter 10 progress after local acceptance and independent remote
verification: 10/28 sublessons.

Next: Lesson 10.3.3 - Validated Execution Evidence and Safe QA
Result Consumption, on feature/lesson-10.3.

## Lesson 10.3.3 - Validated Execution Evidence and Safe QA Result Consumption

Date: 2026-12-21.

Prior checkpoint: Lesson 10.3.2 Windows MCP 28/28 (28.28 s),
existing orchestration/pytest adapter 81/81 (4.65 s), safe count
guard self-test passed. Feature tip ae5638962174c7ccf9938dc2a050335423ac9f61
independently verified; all seven changed blob hashes matched.

Status: Scoped run evidence consumption prepared; pinned Windows MCP,
targeted evidence/adapter/orchestration regression, commit, push and
independent remote verification pending.

- Execution returns a run identity and receipt acknowledgement, not a
  verdict. The new qa_get_execution_evidence accepts only the same
  workflow, active execution revision and run ID invoked by this bridge.
  Unknown runs, prior revisions and other phases fail closed. No caller
  path, publication selection, reexecution or state transition.
- Reused existing session receipt/adapter comparison (also used by G4)
  and validated ReportEvidence. The projection separates native status
  and code, observed report outcome, evidence status, diagnostic
  collection coverage and bounded counts. Passed/failed require complete
  consistent evidence and confirmed cleanup; no_tests is explicit;
  all other cases unqualified. No raw reports, diagnostic identities,
  approval IDs or release/readiness decision disclosed.
- Test-only publishing runner constructs synthetic safe observations
  through real RunReportStorage and adapter publication validation; never
  launches pytest. Thirteen new optional cases: nine result variants,
  exact read scope, three independent stdio tests. Existing fixture
  remains inert. Expected MCP count 41 with synchronized safe CI guard.
- Direct offline evidence harness and syntax, patch and CI count guard
  checks passed; pinned SDK stdio and targeted regression pending.
  Full default regression and all four hosted jobs remain mandatory
  lesson-level gates.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
  remains blocked (exit code 42, 14 HIGH findings). No paid API or
  additional coding-agent credits.

Chapter 10 progress after local acceptance and independent remote
verification: 11/28 sublessons.

Next: Lesson 10.3.4 - Unauthorized Operations, Injection Testing and
Integration Verification, on feature/lesson-10.3.

## Lesson 10.3.4 - Unauthorized Operations, Injection Testing and Integration Verification

Date: 2026-12-21.

Prior checkpoint: Lesson 10.3.3 Windows MCP 41/41 (40.90 s),
existing orchestration/adapter/report/diagnostic evidence regression
200/200 (12.25 s), safe count guard self-test passed. Feature tip
b8b80c800b93c1e77fb2502a570b2ef5958c24d7 independently verified;
all eleven changed blob hashes matched.

Status: Adversarial acceptance and lesson-level verification
prepared; pinned MCP, full Windows regression, commit, push,
independent remote verification and CI/merge gates pending.

- Explicitly test unsupported tools, hostile field/profile arguments
  and unlisted resources with no unauthorized provider/runner calls,
  checkpoint edits or report creation. Test a blocking recording
  runner against concurrent calls and replay; verify the session
  detects changes from an unauthorized second writer.
- Test injected source text and model output with fixed offline
  doubles. Invalid model proposals map to a sanitized rejection;
  valid findings remain proposals, cannot grant approval or pass G1,
  and are not echoed in the response. Consumed planning attempts
  remain accounted for by the existing budget.
- Added eight optional cases, including independent stdio adversarial
  tests. Expected optional MCP count 49, synchronized hosted count
  guard. Five direct adversarial cases passed offline with import-only
  MCP substitutes; real pinned SDK acceptance remains pending.
- No network listener, filesystem access capability, raw execution
  argument, new approval authority or paid provider exposed. Actual
  QA workloads are not launched by this integration test host.
- Require optional MCP and default native dependency checks, MCP
  49/49, guard self-test and full native Windows sequential collection
  (baseline 3809 passed + five expected skips). Preserve all four
  hosted jobs, commit/head verification, regular PR merge, feature/
  merged tree equality, post-merge CI verification and branch cleanup.
- SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image security
  remains blocked (exit code 42, 14 HIGH findings). No security waiver
  or paid API or additional coding-agent credits.

Chapter 10 progress after acceptance and independently verified
lesson merge: 12/28 sublessons.

Next: Lesson 10.4, on a new lesson branch only after the integration
checkpoint and verified cleanup of feature/lesson-10.3.

## Lesson 10.3 - Final Integration Checkpoint

Date: 2026-12-21.

Status: Completed, regular merge and independently verified.

- PR #102 merged at 3af2467103ea98012384bd6049dba0b0d714d1d4;
  matching feature/merged tree 296f000ca5a1dc8c40e7d1471449d87c8ef6fca5
  and independent zero-file comparison. Feature tip fff02880cbd24ce0d5965215aa62ccd32415bac4
  verified; all seven final sublesson blob hashes matched.
- Student confirmed full Windows default 3809 passes, five expected
  skips; optional MCP 49/49, dependency checks and output guard passed.
  Pre-merge CI 50813948933 all four jobs succeeded.
- Post-merge CI 50814855776 independently verified successful.
  Initial GAD browser installation timed out; subsequent regression
  returned exit 1 with raw output withheld; unchanged-source retry
  passed 53/53 with verified resource cleanup. Hosted native/container
  3813 passed + one expected skip each; MCP 49/49, zero skips/warnings,
  61 applicable exact pins. No failed gate waived.
- Strict image policy remains blocked (exit code 42, 14 HIGH findings).
  Issue #80 independently verified open; SEC-IMG-001 and ARCH-008 open.
- Student deleted feature/lesson-10.3 locally/remotely, synchronized
  main and created feature/lesson-10.4.

## Lesson 10.4.1 - Final Case Study, Requirements and Measurable Acceptance Criteria

Date: 2026-12-21.

Status: Case study design prepared; documentation validation, commit,
push and independent verification pending.

- Selected existing inventory page-size limit boundary instead of a
  new application or live GAD dependency. Reviewed committed OpenAPI,
  pagination tests and MCP architecture. Four existing test scenarios
  map to explicit requirements revision, two risks and four required
  boundary data candidates; measurable gates documented.
- [Capstone case study](docs/capstone-case-study.md) separates simulated
  reviewed positive/failed workflows from a real native sequential
  invocation. Existing DirectChildRunner does not establish descendant
  cleanup; its reconciliation requirement cannot be waived to complete
  G4 or closure. No real execution evidence claimed yet.
- Documentation only; reuse the verified lesson 10.3 regression
  evidence because executable inputs and dependencies are unchanged.
  Full default and optional regressions remain lesson integration gates.
- Strict image security remains blocked; no paid model API or extra
  coding-agent credit expenditure.

Chapter 10 progress after documentation acceptance and independent
remote verification: 13/28 sublessons.

Next: Lesson 10.4.2 - MCP-Driven Requirements Analysis, Risk Planning
and Test Design, on feature/lesson-10.4.

## Lesson 10.4.2 - MCP-Driven Requirements Analysis, Risk Planning and Test Design

Date: 2026-12-21.

Prior checkpoint: Lesson 10.4.1 commit 80fa4c24b7349bc4ed9675c0a5a14ca45a01b1b8
independently verified; both changed blob hashes matched.

Status: Scripted capstone planning prepared; pinned SDK acceptance,
commit, push and independent verification pending.

- Added optional mcp_capstone module with the reviewed REQ-INV-LIMIT
  revision 1, two risk proposals, four existing scenario IDs and
  deterministic boundary candidates. Reuses MockProvider, existing
  RequirementsExecutionSession, WorkflowMCPBridge and application-owned
  sources and budgets. No executable test selector or new approval tool.
- One continuous local workflow uses official SDK 2.4.0 in-process
  Client(MCPServer), verified against its tagged implementation.
  Separate trusted local scripted review calls intervene between MCP
  planning tools. This is not another stdio transport qualification;
  the existing independent stdio tests remain required.
- Expected test_design revision 2, two risks, four scenario/candidate
  mappings, zero gaps, digest bound to exact expected plan, three
  scripted model attempts, 45 synthetic reported tokens, zero execution
  attempts. No G3 or invocation grant, run or closure verdict yet.
- Two optional MCP cases cover exact boundary mapping and continuous
  SDK planning. Guard count 51; default regression collection unchanged.
  Syntax, patch validation, safe guard and direct domain harness passed
  with import substitutes; actual pinned SDK runtime acceptance pending.
- Full regression and four hosted jobs remain mandatory lesson gates.
  No paid API expenditure or additional coding-agent credits.
  SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image security
  blocked (exit code 42, 14 HIGH findings).

Chapter 10 progress after local acceptance and independent remote
verification: 14/28 sublessons.

Next: Lesson 10.4.3 - Controlled Real Native Test Execution, Failure
Analysis and Evidence, on feature/lesson-10.4.

## Lesson 10.4.3 - Controlled Real Native Test Execution, Failure Analysis and Evidence

Date: 2026-12-21.

Prior checkpoint: feature tip f4e61d506238ec47c3adf6567c98640f4e464f87
independently confirmed; student reported MCP 51/51 and last Windows
default 3809 passed, five expected skips.

Status: Native capstone path prepared; actual pinned MCP regression,
explicit native demonstration, commit, push and independent verification
pending.

- Default CLI remains planning-only; explicit --native continues the
  same reviewed session through G3, denied unbound request, separate
  local grant and one fixed sequential PytestExecutionAdapter invocation
  using DirectChildRunner. Scope and receipt are preserved.
- Read only validated same-run evidence through existing MCP projection,
  distinguish native facts, report outcome and diagnostic coverage from
  the QA verdict. Observe failures without diagnosing an unverified
  cause. G4 must remain blocked on missing evidence or reconciliation;
  real direct-child completion cannot qualify descendant cleanup.
- Five optional cases use existing inert runner fixtures; hosted MCP
  safe count guard becomes 56. No default collection change. Syntax,
  patch validation, safe count guard and five direct-domain cases
  with SDK/GAD import substitutes passed. Pinned SDK/native execution and applicable full regression and four hosted
  CI jobs remain acceptance gates; no real run claimed by this patch.
- SEC-IMG-001, issue #80, ARCH-008 remain open; strict image security
  blocked (exit 42, 14 HIGH). No paid model or extra agent credits.

Chapter 10 progress after acceptance and independent remote verification:
15/28 sublessons.

Next: Lesson 10.4.4 - Reviewed QA Closure, Degraded Workflow and
Reproducible Demonstration, on feature/lesson-10.4.

## Lesson 10.4.4 - Reviewed QA Closure, Degraded Workflow and Reproducible Demonstration

Date: 2026-12-21.

Prior checkpoint: 10.4.3 feature commit fcbcc510afdc6925f856fb17a4c76575074418bd
independently verified; all five changed blob hashes matched. Student
reported MCP 56/56 (38.94 s), pip check and safe output guard passed.
Real sequential native run d6ac4711-4547-4b2d-8568-3df207caad8b:
3814 report executions, native exit 0, complete evidence and verified
report collection, zero diagnostic observations or omissions.
Unauthorized invocation denied, one authorized attempt, reconciliation
required, QA verdict unqualified, G4 correctly blocked. No per-scenario
execution or descendant cleanup claim.

Status: Closure demonstration prepared; pinned MCP regression, local
demo outputs, mandatory lesson regression, commit and independent
remote verification pending.

- Added fixed --reviewed and --degraded local demo modes. Fresh synthetic
  publication runner uses existing safe report storage and never launches
  a process. Existing native mode and planning-only default retained.
- Reviewed simulated pass traverses existing G4/G5 and digest-bound
  local review; finalization without separate grant is denied, then
  approved finalization records the advisory NO GO, not release authority.
- Complete simulated failed outcome retains an open blocking disposition
  and unknown cause. Reviewed NO GO stays active in closure; no grant to
  finalize or rerun. Missing publication blocks G4 without closure.
- Existing security facts preserved as a labeled historical scripted
  fixture: exit 42, 14 HIGH findings; SEC-IMG-001, issue #80 and ARCH-008
  remain open. No actual new scan, paid model call or extra credit.
- Three new optional MCP cases; hosted safe count guard becomes 59.
  Syntax, whitespace, safe count guard and direct-domain simulation
  checks with SDK/GAD import substitutes pass; actual pinned runtime
  acceptance pending. Default collection unchanged. Require Windows
  sequential 3809 passes + five expected skips, dependency integrity,
  compilation, all four hosted jobs, regular merge and independent
  equivalent-tree/post-merge CI verification.

Chapter 10 progress after acceptance and independent verified lesson
integration: 16/28 sublessons.

Next: Lesson 10.4 pull request and integration gates; then Lesson 10.5.1
- Final Attack-Surface and Disclosure Audit, on a new lesson branch.

## Lesson 10.4 - Final Integration Checkpoint

Date: 2026-12-21.

Status: Completed, regular merge and independently verified.

- PR #103 merged at 657c7e6390b2e85acfe9db22668e0c5d3169894a;
  verified merged tree 91160dbbe100577f1d91c2321fd833aad11734d5.
  Feature tip d77e85cc4d34c6acd68fb2d88f464dab1599725f.
- Pre-merge CI 50868651223 and post-merge CI 50869589124:
  all four jobs independently confirmed successful.
- Student checkpoint: Windows full regression 3809 passed, five
  expected skips; optional MCP 59/59; native capstone executed,
  G4 remained blocked on unconfirmed descendant cleanup; reviewed
  and degraded simulated lanes demonstrated. Feature branch deleted
  locally/remotely, main synchronized.
- SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image
  security blocked (exit 42, 14 HIGH). Chapter 10: 16/28.

## Lesson 10.5.1 - Final Attack-Surface and Disclosure Audit

Date: 2026-12-21.

Status: Targeted source and disclosure audit prepared; student
documentation acceptance, commit, push and independent remote
verification pending.

- [Final attack-surface audit](docs/final-attack-surface-audit.md)
  maps MCP tools/resources, trust and scope, injected proposals,
  invocation, validated evidence, availability, CI, image and GAD
  boundaries to existing source and verified tests.
- Reviewed complete tracked path inventory (522 blobs), selected
  credential templates, ignore/build exclusions, output projections
  and CI guards. No new confirmed runtime defect established in
  this scoped review. This is not a full content/history secret scan
  or penetration test; public release disclosure review remains due.
- No executable, dependency, configuration or test changes.
  Reuse the verified 10.4 default and MCP regression evidence;
  no new regression run asserted. Preserve mandatory CI and
  applicable full regression gates.
- No paid services or extra coding-agent credits. No issue closure,
  image security exception, promotion or release authorization.

Chapter 10 progress after documentation acceptance and independently
verified push: 17/28 sublessons.

Next: Lesson 10.5.2 - SEC-IMG-001 and ARCH-008 Remediation
Feasibility Review, on feature/lesson-10.5.

## Lesson 10.5.2 - SEC-IMG-001 and ARCH-008 Remediation Feasibility Review

Date: 2026-12-21.

Prior checkpoint: 10.5.1 commit 357d6f1d915adaefc08f4086017b9b168fc42a9f
independently verified; both changed blob hashes matched, one commit
ahead of main.

Status: Student-approved remediation deferral documented; local
documentation acceptance, commit, push and independent remote
verification pending.

- Refreshed official Ubuntu and setuptools advisories: 11 of 14
  historical HIGH records have published standard Noble fixes;
  two GStreamer records are ESM-dependent and one setuptools
  SBOM-derived record remains unresolved. Exact-image package
  candidate availability and actual remediation are unverified.
- [Remediation feasibility and disposition](docs/final-attack-surface-audit.md#lesson-1052---remediation-feasibility-and-disposition)
  records candidate alternatives, compatibility constraints,
  student-approved time-boxed deferral, and required future
  exact-image qualification. No proposed local package probe,
  rebuild, upgrade, scan, dependency or runtime change performed.
- SEC-IMG-001 / issue #80 and ARCH-008 remain open. Strict image
  security remains blocked (historical exit 42, 14 HIGH). No waiver,
  exception, image promotion or unconditional release approval.
  Continue source portfolio work with explicit limitations.
- Documentation-only change; reuse valid 10.4 regression evidence.
  Preserve applicable full regression and mandatory CI gates.
  No paid APIs or additional coding-agent credits.

Chapter 10 progress after acceptance and independent verified push:
18/28 sublessons.

Next: Lesson 10.5.3 - Dependency, Portability, Failure Recovery and
Resource Ownership Review, on feature/lesson-10.5.

## Lesson 10.5.3 - Dependency, Portability, Failure Recovery and Resource Ownership Review

Date: 2026-12-21.

Prior checkpoint: 10.5.2 commit 47c733f61959fc573f4b72ebaea49362999de21f
independently verified; both changed blob hashes matched.

Status: Targeted documentation review prepared; local acceptance,
commit, push and independent remote verification pending.

- [Dependency, portability and recovery review](docs/final-attack-surface-audit.md#lesson-1053---dependency-portability-and-recovery-review)
  reconciles current Windows, hosted Linux/container, sequential GAD
  and isolated MCP evidence with historic WSL2 and dependency records.
  Version-pinned environments are not hash-locked supply-chain
  attestations; unsupported platform combinations remain unqualified.
- Existing checkpoint and resource handling reviewed: single-writer
  atomic checkpoint is not durable workflow recovery; direct-child
  cleanup is not process-tree reconciliation; GAD recovery and
  report retention require existing verified ownership boundaries.
  No new confirmed runtime defect established in this scoped review.
- Documentation only; reuse valid 10.4 regression evidence. No
  new tests, environment migration, paid API, additional coding-agent
  credits or security policy changes. Fresh-checkout user acceptance
  remains due in 10.6.4.
- SEC-IMG-001 / issue #80 and ARCH-008 remain open; strict image
  security blocked (historical exit 42, 14 HIGH). Preserve mandatory
  CI and applicable full regression gates.

Chapter 10 progress after documentation acceptance and independent
verified push: 19/28 sublessons.

Next: Lesson 10.5.4 - Final Security and Engineering Acceptance Matrix,
on feature/lesson-10.5.

## Lesson 10.5.4 - Final Security and Engineering Acceptance Matrix

Date: 2026-12-21.

Prior checkpoint: 10.5.3 commit 33964c82ea5be3eab4a710c15054946b0b9e0b4e
independently verified; both changed blob hashes matched. Three
sublesson commits ahead of main; only the course state and audit
document changed.

Status: Consolidated acceptance matrix prepared; documentation
acceptance, commit, independent push verification, PR and lesson
integration gates pending.

- [Final security and engineering matrix](docs/final-attack-surface-audit.md#lesson-1054---final-security-and-engineering-acceptance-matrix)
  separates verified functional, MCP/GAD and simulated closure
  scope from conditional portability/recovery/publication and
  blocked strict image security. Real native execution remains
  unqualified for G4; no scenario-level execution or deployment
  claim. SEC-IMG-001, issue #80 and ARCH-008 remain open.
- Documentation-only lesson: reuse valid 10.4 Windows regression,
  dependency integrity and compilation evidence under AGENTS.md
  after confirming unchanged executable inputs and conditions.
  No new local regression, scan, paid API or extra coding-agent
  credits. Require all four hosted jobs before and after regular
  merge, verified equivalent trees and authorized branch cleanup.
- Source portfolio documentation may proceed after integration;
  release/publication approval, content/history secret review,
  licensing, fresh-checkout usability and final course acceptance
  remain pending.

Chapter 10 progress after acceptance and independently verified
lesson integration: 20/28 sublessons.

Next: Lesson 10.5 PR and integration gates; then Lesson 10.6.1 -
Repository Structure, Stale Content, Dependencies and Licensing Audit.

## Lesson 10.5 - Final Integration Checkpoint

Date: 2026-12-21.

Status: Completed, regular merge and independently verified.

- PR #104 merged at 3ae3400b6b1733d6392fd999bc093cda52baec2c;
  feature tip d092a08fd781b35be66dd8a4386bc2b50a10a0a1; matching
  tree 3f8793a57056d74b161093cd3da3ac1f1afafb5a and independent
  zero-file comparison. All four documentation sublesson commits
  preserved; both changed blobs independently matched.
- Pre-merge CI 50873379876 and post-merge CI 50874711219: all four
  jobs independently verified successful. Reused prior Windows
  regression evidence under the approved documentation-only policy.
- Student confirmed local/remote feature branch cleanup and main
  synchronization. SEC-IMG-001, issue #80 and ARCH-008 remain open;
  strict security blocked (historical exit 42, 14 HIGH).
  Chapter 10 progress 20/28.

## Lesson 10.6.1 - Repository Structure, Stale Content, Dependencies and Licensing Audit

Date: 2026-12-21.

Status: Inventory and README rewrite plan prepared; local
documentation acceptance, commit, push and independent verification
pending.

- [Repository documentation audit](docs/portfolio-documentation-audit.md)
  reviews 523 tracked files, 1,034-line README and 34 valid
  baseline-relative link paths. Identified stale historical claims
  and metadata; preserve useful technical guidance and historical
  records while replacing the public entry point in 10.6.2.
- Reviewed default and optional MCP declarations, optional Swagger
  lock metadata, external pinned GAD upstream tag GPLv3 license
  and project licensing status. No framework license detected;
  owner decision and provenance review required before license
  grant. Not an exhaustive third-party or source/history audit.
- No runtime, configuration, dependency, test or public metadata
  changes. Reuse valid 10.5/10.4 regression evidence. Preserve
  applicable full regression and mandatory CI gates. No paid APIs
  or extra coding-agent credits. Image security and known findings
  remain open; no deployment or release authorization.

Chapter 10 progress after documentation acceptance and independent
verified push: 21/28 sublessons.

Next: Lesson 10.6.2 - Complete User-Facing README Rewrite, on
feature/lesson-10.6.

## Lesson 10.6.2 - Complete User-Facing README Rewrite

Date: 2026-12-21.

Prior checkpoint: 10.6.1 commit 432450c9f1a749e3b5bd21202d2a2a0ab9c2e67f
independently verified; both changed blobs matched.

Status: Concise public entry point and detailed usage reference
prepared; documentation acceptance, commit, push and independent
remote verification pending.

- Replaced the 1,034-line development-oriented README with a concise
  reviewer-facing project overview, architecture, Windows/Linux
  quickstart, default/optional regression and MCP/capstone examples,
  verified counts, scope restrictions and technical guide links.
- Preserved the former README's operative configuration/reporting,
  API, SQL, database, parallel and UI/GAD examples in
  docs/framework-usage-reference.md with corrected relative links.
  Historical lesson records and execution inputs are unchanged.
- No project license declared or granted. Keep existing third-party
  terms; owner licensing authorization and provenance review remain
  required for a future license grant. No public metadata change.
- Documentation only; reuse existing valid functional qualification.
  New quickstart and diagram require review in 10.6.3 and independent
  fresh-checkout verification in 10.6.4. Preserve mandatory CI.
  Strict image security blocked, exit 42 / 14 HIGH; SEC-IMG-001,
  issue #80 and ARCH-008 open. No paid model or extra agent credits.

Chapter 10 progress after documentation acceptance and independent
verified push: 22/28 sublessons.

Next: Lesson 10.6.3 - Architecture Diagrams, Quickstart,
Demonstration and Technical Guides, on feature/lesson-10.6.

## Lesson 10.6.3 - Architecture Diagrams, Quickstart, Demonstration and Technical Guides

Date: 2026-12-21.

Prior checkpoint: 10.6.2 commit a32dc908d8bffd0a0286e4f24a5e10d162007d8d
independently verified; all three changed blob hashes matched.

Status: Reviewer guide and architecture clarification prepared;
documentation acceptance, commit, push and independent remote
verification pending.

- [Reviewer demo](docs/reviewer-demo.md) maps the independent
  stdio fixture and application-owned in-process capstone, actual
  six workflow tools, trusted local review/grant boundary and
  fixed registry/adapter/evidence path to existing source.
- README diagram clarified to show actual capstone peer and
  adapter mapping. Documented Windows/Linux quickstart and
  isolated optional SDK setup, fixture rejection, expected
  59-test MCP regression and stable planning/reviewed/degraded
  summary fields. Native run remains opt-in, G4 unqualified.
- Reproducibility checklist for 10.6.4 uses a fresh reviewed
  checkout and targeted smoke/demo evidence. Do not represent
  reviewed commands or previous full regression as newly run.
- Documentation only. No new runtime/test/dependency, paid
  model service, security policy or license grant. Reuse valid
  previous qualification; mandatory integration and final
  regression gates retained. Strict image security blocked;
  SEC-IMG-001, issue #80 and ARCH-008 remain open.

Chapter 10 progress after documentation acceptance and independent
verified push: 23/28 sublessons.

Next: Lesson 10.6.4 - Independent Fresh-Checkout Usability
Verification, on feature/lesson-10.6.

## Lesson 10.6.4 - Independent Fresh-Checkout Usability Verification

Date: 2026-12-21.

Prior checkpoint: 10.6.3 commit d44b3c08f1aa52a65dfaca9c6c666f6229ebdbcf
independently verified; all three changed blob hashes matched.

Status: Windows fresh-checkout usability accepted from observed
terminal output and independent remote source verification;
documentation commit, push, PR and integration gates pending.

- Student created a fresh temporary clone of the exact reviewed
  feature commit and separate default/optional environments.
  Windows Python 3.12.1, default pins installed, both pip checks
  passed; browser installer invoked without reported errors.
  Cached dependencies/browser installation permitted.
- Targeted inventory pagination 50/50 passed (4.69 s).
  Optional MCP 59/59 passed (53.14 s). Independent fixture CLI
  negotiated 2026-07-28, three tools/two resources, expected
  EXECUTION_DISABLED and clean client shutdown.
- All three capstone outputs matched documented stable fields:
  planning revision 2/no execution, reviewed simulated passing
  evidence/finalized closure revision 6, degraded simulated failed
  evidence/active closure revision 5 and open disposition.
  Both execution lanes denied unbound execution/finalization,
  returned advisory NO GO and release_authorized=false.
  Checkout remained clean and synchronized.
- [Reviewer guide verification record](docs/reviewer-demo.md#fresh-checkout-verification-evidence)
  and README updated. This is a new targeted usability run only;
  full default Windows, hosted Linux/container/GAD, real native
  capstone and strict security evidence reused within recorded scope,
  not newly executed. No new runtime/dependency/test changes.
- Require all four hosted CI jobs, authorized regular merge,
  matching feature/merged trees, post-merge verification and branch
  cleanup. SEC-IMG-001, issue #80 and ARCH-008 remain open; strict
  image security blocked. Source/history secret review and release
  approval pending. No paid model or additional coding-agent credits.

Chapter 10 progress after acceptance and independent verified
lesson integration: 24/28 sublessons.

Next: Lesson 10.6 pull request and integration gates, then Lesson
10.7.1 - Complete Functional Regression and Acceptance Matrix.

## Lesson 10.6 - Final Integration Checkpoint

Date: 2026-12-21.

Status: Completed, regular merge and independently verified.

- PR #105 merged at dde233fad67cfca2159249ace126f83c4e9b9732;
  verified tree 29fbe5d4dc9c61163406ed7945138c7c3d43d25b
  matches feature tip 35cfca91897997e8efff54698bf7d9cb9f63d1fd.
- Pre-merge CI 50889709407: all four required jobs successful.
  Post-merge CI 50890610033 initially failed at the sequential GAD
  Playwright browser/system dependency installation step; the
  regression step was skipped. Failed-job retry on unchanged source
  completed successfully. All four jobs independently confirmed
  successful, including GAD regression. No waived gate or code change.
- Student confirmed local/remote feature branch deletion and clean
  synchronized main. Fresh-checkout evidence retained from 10.6.4.
- Chapter 10: 24/28. Strict image security remains blocked;
  SEC-IMG-001, issue #80 and ARCH-008 remain open.

## Lesson 10.7.1 - Complete Functional Regression and Acceptance Matrix

Date: 2026-12-21.

Status: Final Windows default regression accepted on the exact
Lesson 10.6 integrated source. Documentation acceptance, commit,
push and independent remote verification pending.

- Student verified HEAD dde233fad67cfca2159249ace126f83c4e9b9732
  and created feature/lesson-10.7. Python pip check reported no
  broken requirements; compileall of exercises, tests,
  integration_tests and conftest.py reported no errors.
- Python pytest -q -n 0: 3809 passed, five expected skips in
  362.31 seconds (3814 executions). Working tree remained clean.
  This is a new full Windows regression, matching the baseline.
- Reuse the independently verified optional MCP 59/59, fresh
  checkout usability, three scripted capstone lanes, real native
  execution and hosted native/container/GAD evidence within their
  recorded scopes. No duplicate local MCP/native capstone run
  or new strict image scan is asserted.
- Updated README verification checkpoint and consolidated final
  functional acceptance in docs/final-attack-surface-audit.md.
  Functional source acceptance does not approve image security,
  scenario-level execution, release, deployment or unattended use.
  Historical strict exit 42 / 14 HIGH; SEC-IMG-001, #80 and ARCH-008
  remain open. Public source/history and artifact disclosure review,
  owner licensing decision and publication authorization remain due.
- No executable, dependency, test or workflow changes. Preserve
  all mandatory final CI jobs and independent source/tree review.
  Keep one feature branch through 10.7.4; prepare the closure
  gate in 10.7.2 and execute the final PR/merge only after all
  four sublesson commits are independently verified. Do not claim
  course closure before the final integrated tree and CI pass.

Chapter 10 progress after documentation acceptance and independent
verified push: 25/28 sublessons.

Next: Lesson 10.7.2 - Final CI, Independent Merge Verification
and Course Closure, on feature/lesson-10.7.

## Lesson 10.7.2 - Final CI, Independent Merge Verification and Course Closure

Date: 2026-12-21.

Prior checkpoint: 10.7.1 commit 996aa180a334867493e464450ecd8966e0fa670c
independently verified. Remote feature tip identical, all three blob
hashes match; comparison with main shows one documentation-only commit.

Status: Final integration and closure gate prepared; actual final
merge, post-merge verification and course closure remain pending.
Keep the agreed single lesson branch through 10.7.4. Do not merge
early or mark the course completed on this preparation alone.

### Final integration gate (execute after 10.7.4)

1. Verify all four sublesson commits independently, clean synchronized
   feature tip, expected changed paths, source and documentation
   consistency, and whitespace. Review the complete comparison with
   main. Record the exact tip commit and tree.
2. Reuse 10.7.1 Windows full regression, dependency and compilation
   evidence if all subsequent changes are documentation-only. Reuse
   independently qualified optional and capstone evidence within
   scope; rerun applicable tests if executable inputs changed.
3. Open the Lesson 10.7 PR against main after technical acceptance.
   Require all four jobs for the exact feature tip: native reporting,
   container/security evidence, sequential GAD, optional MCP.
   Treat failed, skipped or missing jobs as unmet. For infrastructure
   failures, identify the failed step before any unchanged-source retry.
4. Obtain student authorization and perform a regular merge with
   exact head matching. Confirm PR merged and remote main identity;
   pull with --ff-only, compare feature and merged tree hashes,
   and independently verify source equivalence.
5. Independently verify all four required jobs on the merged source.
   Do not waive failures or count historical/reused evidence as a
   fresh run. Delete the feature branch locally/remotely only after
   successful merge verification; confirm synchronized clean main.
6. Record PR, verified feature/merge commits and tree, pre/post-merge
   run IDs and conclusions, final functional regression and retained
   limitations in the closing checkpoint. The course is complete only
   after this gate. Any durable checkpoint recorded before the merge
   must remain conditional; retain actual final evidence in the PR
   and verification record without an unauthorized main commit.

The completed educational source portfolio is not production release
approval. The strict image gate remains blocked (historical exit 42,
14 HIGH); SEC-IMG-001, issue #80 and ARCH-008 remain open. G4 native
cleanup remains unconfirmed; model/review examples are scripted.
Source-only release and external publication are separate decisions,
subject to disclosure review, licensing scope and explicit approval.
No paid APIs or additional credits.

Chapter 10 progress after documentation acceptance and independent
verified push: 26/28 sublessons; final integration gate pending.

Next: Lesson 10.7.3 - GitHub Presentation, Project Metadata and
Release Preparation, on feature/lesson-10.7.

## Lesson 10.7.3 - GitHub Presentation, Project Metadata and Release Preparation

Date: 2026-12-21.

Prior checkpoint: 10.7.2 commit 656a7fc130428377a25076fccea624e7c09d06e3
independently verified; remote tip and COURSE_STATE.md blob matched.

Status: Scoped disclosure review and source-only portfolio preparation
accepted; documentation commit, push and independent verification pending.

- Student used free Gitleaks 8.30.1. Redacted history scan of all
  locally reachable refs: 647 commits, ~6.98 MB, exit 1 / one
  finding. Extracted HEAD archive scan: ~4.67 MB, exit 1 / one
  finding. Independent source review verified the same synthetic
  loopback test credential in tests/test_final_api_integration.py
  (historical commit 51128bef68843681f131596758f0a35fb2bd27df,
  line 116; reviewed HEAD line 121). Neither finding is a confirmed
  real credential. No scanner suppression or history rewrite.
- Reviewed active Actions artifact inventory: exactly one historical
  approved synthetic failure qualification artifact (ID 17305845489).
  Matched independent Lesson 8.5.4 four-file archive verification;
  scheduled expiration 2026-12-26. No new upload or deletion.
  PR #105 pre/post-merge artifact listings independently empty.
- Public repo metadata observed: multi-agent description, no topics,
  no declared license, no releases. Proposed accurate description,
  topics and source-only release draft in
  docs/portfolio-documentation-audit.md. No public metadata, license,
  tag or release changes authorized or performed.
- Scoped source/history scan and previously verified artifact/demo
  safeguards are not an exhaustive historical log/secret audit.
  Review final documentation delta and ownership/provenance before
  approving any source release. Keep strict security blocked
  (historical exit 42 / 14 HIGH), SEC-IMG-001, issue #80, ARCH-008
  open; native G4 unconfirmed; no production, image or live-model
  claims. Preserve final integration gate and separate authorization
  for publication. No executable changes or repeat regression needed.

Chapter 10 progress after documentation acceptance and independent
verified push: 27/28 sublessons; final integration gate pending.

Next: Lesson 10.7.4 - Interview Demonstration, CV Description
and LinkedIn Presentation Preparation, on feature/lesson-10.7.

## Lesson 10.7.4 - Interview Demonstration, CV Description and LinkedIn Presentation Preparation

Date: 2026-12-21.

Prior checkpoint: 10.7.3 commit 311570c31fe935af007c59d5261cc575fea9696c
independently verified; remote tip and both changed blob hashes matched.

Status: Final sublesson portfolio materials prepared. Documentation
acceptance, commit, push, independent verification and final lesson
integration remain pending. All curricular sublessons will be complete
on accepted remote verification; course closure requires the final gate.

- docs/portfolio-presentation.md provides 30-second recruiter,
  five-minute QA lead and 15-minute technical interview walkthroughs.
  Uses the fresh-checkout verified pagination smoke, MCP fixture,
  planning and reviewed/degraded demonstrations, and bounded
  engineering evidence. Distinguishes actual versus simulated
  execution, verified versus unsupported capabilities, and failure
  observations versus root cause.
- Draft CV descriptions and LinkedIn announcement prepared; keep CV
  project ongoing pending final integration and owner review.
  No CV edit, external posting, repository metadata change,
  release/tag creation or license grant. The public README and
  reviewer guide remain the primary technical entry points.
- Disclosure review: new documents contain only reviewed project
  facts, sanitized summary counts, public links and illustrative
  execution commands. No scanner values, raw artifacts or private
  local paths included. Preserve source-only publication conditions,
  no image promotion, security block, open SEC-IMG-001 / issue #80
  and ARCH-008, unconfirmed native G4, scripted model/simulated
  closure limits. No paid services, additional agent credits or
  executable changes.
- Reuse final 10.7.1 Windows full regression 3809 passed, five
  expected skips, dependency and compilation evidence while source
  equivalence holds. Reuse verified 59/59 MCP and preceding capstone
  qualification within scope. Complete final source/documentation
  review, mandatory four-job CI, regular authorized merge, matching
  trees, independent post-merge CI verification and branch cleanup
  according to the 10.7.2 gate. Do not declare the course closed
  until these actual results are confirmed.

Chapter 10 progress after documentation acceptance and independently
verified push: 28/28 sublessons. Final course integration pending.

Next: Final Lesson 10.7 pull request, integration and course closure.
