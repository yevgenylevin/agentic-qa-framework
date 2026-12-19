# Course Notes

## Repository development workflow

Adopted on December 11, 2026, effective from Lesson 3.3.2 onward. Use lightweight GitHub Flow with one `feature/lesson-X.X` branch per lesson, preserving a separate commit for each `X.X.X` sublesson. Push and independently verify completed sublessons on the active feature branch; keep `main` stable and do not commit implementation changes directly to it.

Sublesson completion on a feature branch is not final integration into `main`. Once an `X.X` lesson is complete, create a pull request targeting `main`. Require full regression, dependency integrity, compilation, source review, documentation consistency and Git whitespace validation before merging, and require CI checks once CI is introduced. Use regular merge commits to preserve sublesson history and delete a feature branch only after successful merge verification.

Never merge, force-push, delete branches, commit or push without explicit user authorization. Do not rewrite historical commits or retrospectively reorganize completed lessons.

Historical checkpoint at workflow adoption on December 11, 2026: Lesson 3.3.1 was completed and integrated into `main`; Lesson 3.3.2 was next and had not yet been implemented.

## Week 1 — Lesson 1

### Python environment

A virtual environment isolates project dependencies from the global Python installation.

Use `python -m pip` to ensure packages are installed for the active Python interpreter.

### Pytest

- Discovers test functions using the test_ prefix.
- Supports fixtures for managing test resources.
- Provides execution results and failure reports.

### Playwright

- page.goto(): navigates to a URL.
- page.set_content(): loads controlled HTML directly.
- get_by_role(): locates elements using accessibility roles.
- expect(): provides auto-retrying assertions.
- to_have_title(): validates the page title.
- to_have_text(): validates element text.
- to_be_visible(): validates element visibility.

### Execution modes

- Headed: browser is visible.
- Headless: browser operates without a visible window.

### Failure investigation

The initial test against example.com failed because the expected heading was absent. This demonstrated the risk of relying on uncontrolled external websites.

A controlled HTML page eliminated that dependency.

An intentionally incorrect title assertion demonstrated Playwright's default five-second assertion timeout.

### Diagnostic artifacts

- Screenshots capture visual evidence.
- Traces capture execution history and browser state.
- Trace Viewer supports investigation of actions, errors, logs, DOM snapshots and network activity.

### Agentic QA principle

An agent must investigate and classify failures before proposing changes.

Potential classifications:

- Product defect
- Test defect
- Environment failure
- Dependency issue
- Insufficient evidence

An agent must never modify assertions solely to make a test pass.

## Technical debt resolutions — 2026-12-04

### TD-001: Docker Desktop

Docker Desktop was unavailable after the earlier environment setup. After restarting Windows, the Docker Desktop engine was restored.

The environment was confirmed with both `docker pull hello-world` and execution of the hello-world container. The specific root cause of the original engine failure was not conclusively identified.

Lesson: verify Docker recovery by successfully pulling and running an image, not merely by observing the desktop application.

### TD-002: Copilot capabilities

GitHub Copilot Chat, repository context awareness, instruction compliance and inline Python code completion were all successfully verified.

Lesson: Copilot assistance consists of distinct capabilities and should be validated separately before relying on it for repository-aware and code-generation work.

### TD-003: pytest-playwright warning

The PytestRemovedIn10Warning was traced to the base_url fixture in pytest-playwright 0.10.0.

Pytest was downgraded from 9.2.0 to 9.1.0 as a compatibility workaround. The resulting dependency set had no conflicts.

Lesson: investigate warnings to their originating fixture and dependency versions, and verify that compatibility workarounds introduce no dependency conflicts.

### TD-004: requirements.txt encoding

requirements.txt was regenerated using UTF-8 without a byte-order mark.

The regenerated file was checked programmatically to confirm that it did not begin with a BOM.

Lesson: dependency files should use the intended encoding explicitly, and encoding-sensitive fixes should be verified programmatically.

## Week 1 — Lesson 2

### 2.1 — Variables and data types

- Python uses dynamic and strong typing.
- Basic data types: str, int, float, bool and NoneType.
- The type() function identifies the type of a variable.
- Comparison operators produce Boolean results.
- Logical operators: and, or, not.
- Explicit comparison of Boolean variables to True is redundant.
- F-strings provide readable formatted output.

### Practical exercise

Created exercises/python_basics.py to simulate API status and response time validation.

Combined independent validation conditions into an overall test result.

Successfully executed all four combinations of status and performance validation.

### QA principles

- Code correctness and verified test coverage are separate concepts.
- Independent Boolean conditions should be tested in combination.
- Expected and actual results must be compared.
- Repetitive manual execution is a candidate for automation.

### Agentic QA principle

An AI agent should not consider an implementation verified solely because the code appears correct. Execution evidence is required.

### 2.2 — Lists and Dictionaries

**Lists**

- Ordered and mutable collections.
- Positive and negative indexing.
- List manipulation using append() and remove().
- Collection size using len().
- Membership validation using in and not in.
- Case sensitivity in string comparisons.

**Dictionaries**

- Key-value data structures.
- Direct key access and optional retrieval using get().
- Adding and modifying dictionary entries.
- Dictionary inspection using keys(), values() and items().
- Missing keys and KeyError.
- Basic exception handling using try/except.

**Nested collections**

- Dictionaries containing dictionaries and lists.
- Accessing and modifying nested data.
- Validating simulated API response fields.
- Permission list validation and manipulation.
- Difference between equality and object identity using == and is.

**Lists of dictionaries**

- Representing multiple test scenarios using structured data.
- Accessing individual test scenarios.
- Separating expected results from actual results.
- Calculating and storing validation outcomes.
- Foundation for data-driven testing.

### Practical exercises

- exercises/python_collections.py
- exercises/python_nested_collections.py
- exercises/python_test_data.py

All exercise requirements and submitted execution results were successfully validated.

### QA principles

- Explicit requirements should be followed, including configuration values and output formats.
- Missing mandatory API fields must not be silently ignored.
- Exception handling must not conceal test failures.
- A negative application outcome can represent a successful test.
- Structured test data reduces repetitive manual modifications.

### Agentic QA principle

AI agents should distinguish between application outcomes and test verdicts. Exception handling and data retrieval strategies must preserve the integrity of validation rather than conceal failures.

## Week 1 — Lesson 2.3: Functions and Return Values

Date: 2026-12-05

### Key concepts

- Functions encapsulate reusable logic and reduce code duplication.
- Parameters define function inputs, while arguments provide actual values.
- Return values allow functions to communicate results to callers.
- Function composition enables complex validation using smaller functions.
- Dictionaries can provide structured diagnostic information.
- Default parameters simplify function calls.
- Keyword arguments improve readability and reduce argument ordering mistakes.
- Local variables are isolated from global variables.
- Variable shadowing can cause unexpected behavior.
- Accessing an undefined variable raises a NameError.
- Type hints define expected types but do not enforce them at runtime.
- Assertions validate actual results against expected results.
- Assertion messages improve failure diagnostics.
- A negative validation result does not necessarily mean that the test itself failed.
- Boundary values must be explicitly tested.

### Practical exercises

- exercises/python_functions.py
- exercises/python_scope.py
- exercises/python_type_hints.py
- exercises/python_validation.py

### Practical outcome

Implemented a reusable API validation component that accepts structured test data and returns individual and combined validation results.

Verified five data-driven scenarios:

- Positive validation
- Status failure
- Performance failure
- Combined failure
- Boundary value

All five scenarios passed their assertions.

### Regression verification

- Pytest: 1 passed
- Failures: 0
- Warnings: 0
- Execution time: 0.97 seconds

### Next lesson

Lesson 2.4 — Conditions, Loops and Iteration.

## Week 1 — Lesson 2.4: Python Conditions and Loops

### Topics covered

- Conditional statements: if, elif, else
- Nested conditional statements
- For loops
- While loops
- Boolean operators: and, not
- Execution counters
- Increment operators
- DRY principle
- Code refactoring
- Regression testing
- Service availability polling
- Maximum retry attempts
- Test execution summaries
- Pass rate calculation
- Conditional expressions
- Division by zero protection

### Practical exercises

- exercises/python_conditions.py
- exercises/python_loops.py
- exercises/python_while.py
- exercises/python_test_runner.py

### Outcome

Implemented a standalone Python test runner that
validates HTTP status codes and response times,
executes multiple test cases, aggregates results,
and generates an execution summary.

## Week 1 — Lesson 2.5: Exception Handling

Date: 2026-12-06

### Topics covered

- Python exceptions and traceback investigation
- Try and except blocks
- Handling multiple exception types
- KeyError, TypeError and ValueError
- Else and finally blocks
- Resource cleanup
- Raising exceptions explicitly
- Custom exception classes
- Exception inheritance
- Input type and range validation
- Boolean rejection in numeric validation
- Data-driven exception testing
- Distinguishing FAILED from ERROR
- Resilient test execution

### Practical exercises

- exercises/python_exceptions.py
- exercises/python_multiple_exceptions.py
- exercises/python_exception_flow.py
- exercises/python_raise.py
- exercises/python_custom_exceptions.py
- exercises/python_resilient_runner.py

### Practical outcome

Implemented a resilient Python test runner that
validates input data, handles specific exceptions,
continues execution after individual test errors,
and distinguishes PASSED, FAILED and ERROR outcomes.

### Execution results

- Total tests: 7
- Passed: 2
- Failed: 2
- Errors: 3
- Pass rate: 28.6%

All seven expected verdicts were verified.

### QA principles

- Application errors and automation errors are distinct.
- Exceptions must not conceal legitimate test failures.
- Invalid input must be detected before comparison.
- Individual execution errors should not unnecessarily
  terminate an entire test suite.
- Diagnostic messages should identify failure causes.

### Agentic QA principle

AI agents must distinguish between product defects,
test failures, invalid test data and execution errors
before recommending corrective actions.

### Next lesson

Lesson 2.6 — Modules and Imports.

## Week 1 — Lesson 2.6: Modules and Imports

### Key concepts

- Modules allow functionality to be separated into reusable Python files.
- Packages organize related modules under a common namespace.
- Standard library modules do not require additional dependency installation.
- Explicit imports improve readability and reduce naming conflicts.
- Top-level module statements execute during initial import.
- The main guard prevents unintended execution of application logic.
- Relative imports require a valid package context.
- Python module search paths and the current working directory are separate concepts.
- Executing a module with `python -m` preserves its package context.

### Practical implementation

Created a modular test runner with independent validation, test data and execution components.

Implemented and verified absolute and relative imports, package initialization, explicit function execution and import behavior.

### Troubleshooting

Encountered a circular import caused by the validators module attempting to import itself. Identified the root cause through traceback analysis and restored the independent validation functions.

Investigated the expected relative import failure during direct script execution.

Compared `sys.path`, `__name__`, `__package__`, `os.getcwd()` and `sys.executable` during direct and package execution.

### Verification

- Standalone runner: three test cases with all expected verdicts.
- Import without unintended test execution: successful.
- Package execution: successful.
- Playwright regression: one passed, zero failed, zero warnings.
- Regression execution duration: 3.79 seconds.

## Week 1 — Lesson 2.7: Object-Oriented Programming

Date: 2026-12-06

### Concepts covered

- Classes, objects, constructors and instance methods
- Class attributes and shared mutable state
- Encapsulation, properties and input validation
- Inheritance, overriding and MRO
- Multiple inheritance and cooperative super()
- Polymorphism, ABC and duck typing
- Structural typing with Protocol
- Composition and dependency injection
- Mocking and interaction verification
- Enums and immutable dataclasses
- SOLID principles: SRP and OCP
- Structured execution results
- JSON serialization and persistence
- Process exit codes and CI/CD integration

### Practical project

Implemented a modular QA mini-framework containing:

- models.py
- clients.py
- validators.py
- test_cases.py
- runner.py
- reporter.py
- main.py
- regression.py

### Defects investigated

- Shared mutable class attributes
- Invalid object state
- Missing parent initialization
- Non-cooperative multiple inheritance
- Interface contract violations
- Invalid execution result types
- Incorrect result identities
- Dependency failures
- Malformed API responses
- Pytest test discovery conflicts

### Architectural lessons

- Prefer composition over unnecessary inheritance.
- Inject dependencies to improve testability.
- Isolate mutable state between test executions.
- Validate component contracts explicitly.
- Distinguish application failures from execution errors.
- Preserve immutable execution results.
- Separate execution, validation and reporting responsibilities.
- Avoid import-time execution side effects.
- Keep generated artifacts outside version control.
- Configure automated test discovery boundaries explicitly.

### Verification results

- Mini-framework regression: 5/5 passed.
- Existing Playwright regression: 1/1 passed.
- Pytest warnings: 0.
- Dependency integrity: verified.
- Python syntax compilation: verified.
- Module imports: successful with no console output.

### Technical debt

TD-005 resolved by explicitly configuring Pytest discovery
through pytest.ini.

### Lesson 2.8.1 — File Reading and Writing

Completed: 2026-12-07

#### Concepts covered

- File modes: r, w, a, x, r+, b.
- Context managers and automatic resource cleanup.
- UTF-8 encoding.
- Relative paths and current working directory.
- read(), readline(), readlines(), and line iteration.
- File cursor positioning using seek().
- String processing and normalization.
- Sets and duplicate detection.
- Regular expression validation using re.fullmatch().
- Defensive file processing and exception handling.
- Memory considerations when processing large files.
- Application exit codes and CI/CD integration.
- Data-driven black-box testing using PowerShell.

#### Practical implementation

Created:
- exercises/file_handling/file_basics.py
- exercises/file_handling/report_parser.py
- exercises/file_handling/robust_report_parser.py
- exercises/file_handling/validate_report_parser.ps1

Implemented a report parser supporting:
- PASSED, FAILED, and SKIPPED statuses.
- Case-insensitive status normalization.
- Strict test ID validation.
- Duplicate detection.
- Malformed record detection.
- File access and encoding error handling.
- Execution statistics and parsing diagnostics.

#### Exit code contract

- 0: All executed tests passed.
- 1: One or more tests failed.
- 2: Report parsing errors.
- 3: File access or reading errors.
- 4: No executed tests found.

#### Validation

All 14 automated black-box test scenarios passed.

#### Key findings

- Successful script execution does not necessarily mean
  successful test execution.
- Silently ignoring malformed records can produce false
  positive CI/CD results.
- Streaming file content reduces memory usage, but
  accumulated collections may still consume significant
  memory.
- Generated execution artifacts should be excluded from
  version control.

### Lesson 2.8.2 — Path Management with pathlib

Completed: 2026-12-07

#### Practical exercises

- exercises/file_handling/path_basics.py
- exercises/file_handling/path_resolution.py
- exercises/file_handling/path_operations.py
- exercises/file_handling/path_discovery.py
- exercises/file_handling/repository_discovery.py
- exercises/file_handling/repository_discovery_regression.py
- exercises/file_handling/artifact_manager.py
- exercises/file_handling/artifact_manager_defects.py
- exercises/file_handling/artifact_manager_regression.py

#### Practical outcome

Implemented a reusable QA Artifact Manager supporting
isolated execution directories, predefined artifact
categories, validated filenames, deterministic artifact
discovery and initialization lifecycle management.

Implemented dynamic repository discovery with configurable
project markers, strict path validation, optional diagnostics
and bounded parent directory traversal.

#### Defects reproduced and corrected

- DEF-001: Category directory escape
- DEF-002: Absolute filename escape
- DEF-003: Run ID path traversal
- DEF-004: Absolute run ID
- DEF-005: Duplicate run ID
- DEF-006: Empty run ID

All six corrections were verified through regression testing.

The artifact_manager_defects.py script is retained as a
historical defect reproduction exercise. It intentionally
fails against the hardened implementation and is not part
of the passing regression suite.

#### Regression engine validation

Verified independent scenario execution, failure and error
classification, continued execution after failures, result
aggregation and process exit codes.

Demonstrated false-positive test verdicts caused by Python
optimization removing assert statements.

Implemented an explicit __debug__ guard and verified
command-line and environment-based optimization rejection.

Resolved a missing sys import discovered during negative
execution testing.

#### Regression exit code contract

- 0: All scenarios passed
- 1: Assertion failures
- 2: Execution errors
- 3: Invalid execution configuration

#### Known limitations

- LIM-001: Partial initialization does not roll back.
- LIM-002: Existing artifact files can be overwritten.
- LIM-003: Symbolic link and junction regression coverage
  remains incomplete.
- LIM-004: TOCTOU race conditions are not fully prevented.
- LIM-005: Optimization protection is local to the
  Artifact Manager regression runner.
- LIM-006: Repository discovery validates marker existence,
  not Git repository integrity.

These limitations are documented and deferred.

#### Final verification

- Repository discovery: 14/14 passed
- Artifact Manager: 18/18 passed
- Report parser: 14/14 passed
- Playwright: 1/1 passed
- Total verified regression scenarios: 47/47
- Pytest warnings: 0
- Pytest duration: 1.90 seconds
- Dependency integrity: PASSED
- Syntax compilation: PASSED

#### QA engineering principles

- Avoid working-directory-dependent automation.
- Validate filesystem inputs using explicit contracts.
- Separate path containment from execution isolation.
- Reproduce defects before implementing corrections.
- Verify exception reasons, not only exception types.
- Isolate test scenarios and continue after individual failures.
- Test the reliability of test infrastructure itself.
- Reject invalid execution configurations.
- Document known limitations without overstating security.

#### Agentic QA principles

AI agents interacting with the filesystem must respect
explicit path boundaries and validate generated paths.

Agents must distinguish verified functionality from
untested assumptions and must not treat successful
execution as sufficient evidence of correctness.

Automated quality gates must reject invalid execution
configurations and preserve truthful test results.

### Lesson 2.8.3 — JSON Structured Data Handling

JSON section completed: 2026-12-07

#### Concepts covered

- JSON serialization and deserialization.
- Differences between dump, dumps, load and loads.
- JSON data type conversion and preservation.
- Unsupported Python data types.
- Custom serialization callbacks.
- ISO 8601 timezone-aware timestamps.
- Cross-platform path serialization.
- Dataclass serialization.
- Deterministic output formatting.
- Safe JSON persistence using atomic file replacement.
- Temporary file cleanup.
- Defensive JSON deserialization.
- Separation of syntax, structural and business validation.
- Boolean inheritance and numeric validation.
- Duplicate JSON key detection.
- Non-standard JSON constant rejection.
- Floating-point overflow detection.
- Exception chaining.
- Pytest parametrization and exception verification.
- Isolated filesystem testing using tmp_path.

#### Practical exercises

- exercises/structured_data/json_basics.py
- exercises/structured_data/json_types.py
- exercises/structured_data/json_unsupported_types.py
- exercises/structured_data/json_custom_serializer.py
- exercises/structured_data/json_file_operations.py
- exercises/structured_data/json_atomic_write.py
- exercises/structured_data/json_defensive_parsing.py
- exercises/structured_data/json_strict_parsing.py
- tests/test_json_regression.py (originally created under exercises/structured_data/; relocated during Lesson 2.8.4 for automatic discovery)

#### Practical outcome

Implemented reusable components for strict JSON parsing,
application payload validation and safe JSON persistence.

The atomic writer preserves existing report contents
when serialization fails and removes temporary files
during normal exception handling.

The strict parser rejects duplicate keys, non-standard
numeric constants and floating-point overflow, including
invalid values within nested objects.

#### Defect investigated and resolved

The strict parser initially failed to import
validate_payload because the required refactoring
had not been applied to the defensive parser.

The missing function was identified through traceback
analysis and inspection of module declarations.

Parsing and payload validation were separated without
changing existing validation behavior.

Both parsers subsequently passed all 13 expected scenarios.

#### Automated regression verification

- Valid response scenarios: 3/3
- Strict parser rejection scenarios: 8/8
- Payload validation scenarios: 7/7
- Atomic persistence scenarios: 4/4
- Total: 22/22 passed
- Failures: 0
- Errors: 0
- Warnings: 0
- Duration: 0.25 seconds
- Exit code: 0

#### Known limitations

- Atomic replacement does not guarantee durability
  during sudden power loss.
- Concurrent writers are not coordinated.
- Temporary file cleanup cannot be guaranteed after
  forced process termination or filesystem failures.
- Custom set serialization assumes mutually sortable
  elements.
- JSON deserialization does not automatically reconstruct
  custom Python object types.
- Strict parsing is not a complete security-hardened
  solution for arbitrary untrusted input.

#### QA engineering principles

- Successful parsing does not guarantee valid application data.
- A valid API response does not necessarily indicate success.
- Preserve existing artifacts when updates fail.
- Reject ambiguous structured data explicitly.
- Separate parsing from application-specific validation.
- Verify public component interfaces after refactoring.
- Test exception types and diagnostic messages.
- Distinguish successful test collection from execution.
- Keep automated regression scenarios independently executable.

#### Agentic QA principles

AI-generated structured data must be parsed and validated
before being consumed by automation components.

Agents should preserve existing artifacts during failed
updates and distinguish malformed input from legitimate
application failures.

#### Course scope decision

Controlled JSON mutation testing was intentionally skipped
because equivalent defect injection and regression
verification techniques were covered in earlier lessons.

The decision avoids unnecessary repetition while preserving
the verified automated regression suite.

Mutation detection was not independently verified
for these JSON components.

#### Next lesson

Week 1 — Lesson 2.8.4: CSV Reading and Writing.

Subsequently completed on 2026-12-07; see Lesson 2.8.4 below.

## Week 1 — Lesson 2.8.4: CSV Structured Data Handling

Date: 2026-12-07

Status: Completed

### Objectives

- Process CSV-based test datasets.
- Implement defensive CSV validation.
- Execute data-driven tests.
- Generate structured CSV execution reports.
- Establish automated component and integration regression coverage.

### Concepts covered

- csv.reader and csv.DictReader
- csv.writer and csv.DictWriter
- Header consumption and iterator exhaustion
- Quoting, delimiters and multiline fields
- Missing and unexpected CSV columns
- Empty strings versus None values
- StringIO and in-memory serialization
- restval and extrasaction
- Explicit type conversion
- Keyword-only parameters
- Structural and business validation
- Dataset-level validation
- UTF-8 BOM compatibility
- Strict CSV parsing
- Fail-fast execution
- Pytest fixtures and parametrization
- Custom test identifiers
- Filesystem isolation
- Regression coverage verification

### Implementation

Implemented reusable CSV dataset validation and execution components.

Core modules:

- exercises/file_handling/csv_validator.py
- exercises/file_handling/csv_test_runner.py

Test datasets:

- exercises/file_handling/csv_test_data.csv
- exercises/file_handling/csv_malformed_data.csv

Automated regression suites:

- tests/test_csv_validation.py
- tests/test_csv_execution.py

### Execution architecture

CSV dataset loading -> structural validation -> type conversion -> business validation -> test execution -> structured results -> CSV report generation.

The demonstration runner uses simulated API results rather than actual HTTP requests.

### Execution contract

- Exit code 0: All tests passed.
- Exit code 1: One or more tests failed.
- Exit code 2: Dataset or report generation error.

### Demonstration results

- Total tests: 5
- Passed: 3
- Failed: 2
- Pass rate: 60.00%
- Expected exit code: 1
- CSV report content verified successfully.

### Debugging and defect investigation

#### CSV validator import failure

The required dataset validation functions were absent from the saved source file.

Root cause confirmed using source inspection and Python AST inspection.

The missing implementation was appended and successfully verified.

#### Platform-dependent newline conversion

The multiline CSV regression initially failed because Windows converted LF line endings to CRLF during fixture generation.

The CSV reader preserved the original line endings correctly.

The defect was in the test fixture rather than the CSV validator.

Resolution:

- Explicit newline handling during fixture creation.
- Permanent regression coverage for LF and CRLF.

#### Regression runner counter defect

An indentation issue introduced during debugging caused incomplete scenario counting.

The execution block was corrected.

A counter consistency check was added to detect incomplete regression execution.

#### Incomplete Pytest discovery

The initial combined Pytest execution collected only 57 tests instead of the expected 79.

The JSON regression suite resided outside the tests directory configured in pytest.ini.

Resolution:

- Relocated test_json_regression.py into tests/.
- Preserved the existing Pytest discovery configuration.
- Confirmed a 100% identical Git rename.
- Verified automatic discovery of all 79 tests.

### Regression results

- Numeric conversion demonstration: 21/21 verified.
- Dataset edge-case regression: 12/12 passed.
- CSV validation Pytest suite: 44/44 passed.
- CSV execution Pytest suite: 12/12 passed.
- Combined CSV regression: 56/56 passed.

Full Pytest regression:

- Playwright: 1 passed.
- JSON: 22 passed.
- CSV validation: 44 passed.
- CSV execution: 12 passed.
- Total: 79 passed.
- Failed: 0.
- Errors: 0.
- Warnings: 0.
- Duration: 1.37 seconds.
- Exit code: 0.

### Additional verification

- Python compilation: PASSED.
- Dependency integrity: PASSED.
- Generated report exclusion: PASSED.
- Generated report cleanup: PASSED.

### Implementation boundaries

- CSV report generation includes schema validation.
- Full report value validation and atomic CSV persistence were intentionally not implemented.
- Equivalent defensive persistence techniques were previously covered during the JSON lesson.

### Next lesson

Week 1 — Lesson 2.8.5: YAML Configuration Files.

## Week 1 — Lesson 2.8.5: YAML Configuration Files

Date: 2026-12-08

Status: Completed

### Concepts covered

- PyYAML installation and dependency version pinning.
- YAML syntax: mappings, sequences and scalar values.
- Implicit type conversion for booleans, octal integers, dates and null values.
- Quoting values explicitly to preserve strings.
- Safe serialization and deserialization.
- Working-directory-independent configuration loading.
- YAML file generation and round-trip verification.
- Shallow and deep copying, configuration isolation and original-file preservation.
- Defensive parsing with a custom SafeLoader subclass and overridden methods.
- Duplicate mapping key detection at root and nested levels.
- String-only mapping keys; rejection of unsupported tags and merge keys.
- Configuration schema and business-level validation.
- Mandatory and unexpected fields, exact types and Boolean rejection in integer fields.
- Boundary values, allowed values and basic URL validation.
- Validator non-mutation contract.
- Dotted-path access to nested dictionaries.
- Stacked Pytest parametrization and Cartesian product coverage.
- Environment-specific YAML and recursive dictionary merging.
- List replacement, falsy override preservation, configuration precedence and source isolation.
- Negative component integration testing and a unified configuration loader.
- Environment allowlisting, path traversal prevention and runtime overrides.
- Fail-fast validation across configuration layers.
- Filesystem exception handling and exception chaining.
- Temporary configuration isolation with shutil.copytree and simulated permission failures with monkeypatch.
- Console output regression with capsys.
- Configuration-driven Playwright browser initialization, getattr and yield-managed fixtures.
- Shared Playwright session management through fixture dependency injection.
- Test execution order dependency investigation and resolution.

### Implementation architecture

The lesson builds from safe YAML file operations and strict parsing to field-level and business-level validation. Environment-specific files are loaded independently, recursively merged with list replacement and falsy override preservation, then combined according to explicit precedence. The unified loader validates configuration layers and restricts environment selection and configuration paths. Tests verify isolation and non-mutation, expected failure behavior, and integration with Playwright.

The Playwright integration obtains the shared plugin-managed playwright fixture through dependency injection while retaining independent browser lifecycle management. The configuration selects browser initialization dynamically using getattr. The fixture uses yield to manage its lifecycle.

### Practical exercises

- Install and pin PyYAML; inspect YAML scalar conversion and preserve values that must remain strings.
- Safely load, serialize, generate and reload YAML while verifying round-trip values and preserving source files.
- Implement strict defensive parsing, including duplicate-key and key-type checks and rejection of unsupported tags and merge keys.
- Validate configuration structure, exact types, required and unexpected fields, business constraints, boundaries and allowed values without mutating input.
- Read nested settings by dotted paths and exercise combinations with stacked parametrization.
- Load environment-specific files, recursively merge mappings, replace lists, preserve falsy overrides and verify precedence and source isolation.
- Exercise the unified loader's allowlist, path traversal defenses, runtime overrides and fail-fast validation.
- Simulate filesystem permission failures and verify chained exceptions and console output.
- Initialize a Playwright browser from configuration and test shared fixture lifecycle behavior and execution-order independence.

### Defects investigated and resolutions

- Requirements regeneration unexpectedly altered the dependency file. The committed baseline was restored, PyYAML==6.0.4 was explicitly added, and installed versions were checked. The exact cause of the regeneration output was not established (TD-009).
- Incorrect indentation and duplicated implementation caused repeated reporting and serialization headings. The implementation was corrected and permanent capsys regression coverage was added (TD-010).
- Mixed standalone and package-based imports risked module-resolution errors and distinct exception class identities. Reusable YAML components were standardized on package-based imports (TD-011).
- The integration passed alone but encountered an asyncio event loop conflict in full regression because its custom fixture initialized another synchronous Playwright session while pytest-playwright was active. Injecting the plugin-managed playwright fixture resolved the conflict while preserving independent browser lifecycle management. Standalone execution, both execution orders and the full suite were verified (TD-012).
- Execution-order dependence was investigated explicitly. The original Playwright test followed by YAML integration and the reverse order both passed.

### Regression coverage and verified results

Final Pytest regression baseline:

- Original Playwright test: 1/1 passed.
- JSON regression: 22/22 passed.
- CSV regression: 56/56 passed.
- YAML configuration validation: 86/86 passed.
- YAML configuration merging and negative integration: 28/28 passed.
- YAML configuration loader: 25/25 passed.
- Strict YAML parser: 18/18 passed.
- YAML file operations: 2/2 passed.
- YAML–Playwright integration: 1/1 passed.
- Total collected: 239; passed: 239; failed: 0; errors: 0; warnings: 0.
- Duration: 2.58 seconds; exit code: 0.
- New YAML-related Pytest tests: 160.

Additional verification, not included in the 239-test total:

- Standalone YAML parser limitation scenarios: 12/12.
- Standalone strict YAML parser regression: 16/16.
- Configuration isolation checks: 5/5.
- Environment configuration demonstrations: 3/3.
- Standalone YAML–Playwright integration: 1/1 passed.
- Original Playwright test followed by YAML integration: 2/2 passed.
- Reverse execution order: 2/2 passed.

### Verified functionality and implementation limitations

The results above verify the documented parser, file-operation, validation, merging, loader and Chromium integration scenarios. Configuration isolation checks verified that source configuration remained isolated in those tested cases.

The configuration component assumes ordinary acyclic configuration data. Native YAML merge keys are deliberately unsupported. Cross-browser compatibility has not yet been verified. URL validation checks basic URL structure and does not establish network reachability. Configuration-driven Playwright integration was verified using Chromium without external network requests.

### QA engineering lessons learned

- Pin dependencies and compare regenerated dependency files with the committed baseline; verify installed versions independently. Record unresolved causes rather than presenting them as known.
- Regression tests should capture console output when duplicate headings can obscure execution behavior.
- Consistent package-based imports avoid module resolution ambiguity and inconsistent exception class identities.
- Reuse plugin-managed fixtures when they own shared runtime resources; do not initialize a competing synchronous Playwright session.
- Run integration tests in isolation, in both relevant execution orders, and in the full suite to detect event-loop and fixture-lifecycle coupling.
- Keep independent verification counts distinct from the collected Pytest total.
- Distinguish verified scope from limitations: successful URL syntax checks do not prove reachability, and Chromium coverage does not establish cross-browser behavior.

### Next lesson

Week 1 — Lesson 2.8.6: Environment Variables and Secrets.

Subsequently completed on 2026-12-08; see Lesson 2.8.6 below.

## Week 1 — Lesson 2.8.6: Environment Variables and Secrets

Date: 2026-12-08

Status: Completed

### Concepts and implementation

- Process environment variables are strings scoped to a process. A child process may inherit the parent's environment when launched; changes made in the child do not update the parent process.
- Mandatory and optional variable retrieval distinguish missing values from present values. Missing, empty and whitespace-only mandatory values are rejected with a custom `EnvironmentVariableError`.
- Optional values use defaults only when the variable is absent; blank provided values are rejected. Valid original string values, including leading and trailing spaces, are preserved.
- Integer, float and Boolean conversions use explicit parsing. A non-empty string such as `"false"` is truthy in Python, so Boolean settings must not be interpreted by generic string truthiness.
- Non-finite floats (`nan`, `inf` and overflow to infinity), invalid numeric values, out-of-range values and unsupported choices are rejected with deterministic messages.
- Configuration loading is fail-fast: invalid values stop loading instead of silently falling back or being coerced.
- python-dotenv is installed and pinned at version 1.2.4.
- Local `.env` files provide developer-specific settings; the tracked `.env.example` file is the template. Git ignore rules exclude `.env` and `.env.*` while exempting `.env.example`.
- `load_dotenv(..., override=False)` leaves existing process variables in precedence over values from the file. `dotenv_values` reads values into a mapping without mutating `os.environ`; interpolation is disabled in the isolation and unified-loader paths.
- Environment snapshots and copied input mappings support source isolation. `None` for the injected process environment means use `os.environ`; an explicitly empty mapping `{}` means use no process overrides.
- The environment adapter accepts a `Mapping`, uses nested tuple unpacking and `setdefault`, and maps only allowlisted variables into the existing YAML configuration schema. Unknown variables, including credentials, are ignored.
- `QA_TIMEOUT` is read in seconds, validated, and converted explicitly to browser milliseconds. Parsed `False` and zero values are retained rather than lost through truthiness-based defaults.
- Temporary directories isolate dotenv exercises. Tests verify file contents and cleanup, handle a missing dotenv file, and wrap filesystem/encoding failures with chained configuration exceptions.
- Credential retrieval and validation are separate from the general configuration dictionary. `SecretValue` redacts both `str()` and `repr()` and exposes its original value only through explicit `reveal()`.
- `SecretValue` uses `__slots__` to omit the normal instance dictionary, but slots are not encryption or comprehensive access control: direct `_value` access and `reveal()` remain possible.
- The credential loader checks the process mapping first, then reads `.env` only if the credential key is absent. If a higher-priority process credential is present but empty or otherwise invalid, it is rejected and does not fall back to the file value.
- Pytest uses `monkeypatch` for process-environment isolation, exact type assertions for conversions, `capsys` for console redaction, and `caplog` for logging redaction.

### Configuration precedence and loader behavior

General configuration precedence, lowest to highest:

1. Base YAML.
2. Environment-specific YAML.
3. Local `.env` configuration.
4. Process environment variables.
5. Explicit runtime overrides.

The unified configuration loader validates each layer before applying the next layer. An invalid lower-priority layer is not masked by a valid higher-priority value. It also snapshots the injected/process mapping, preserves its inputs, excludes credentials from the returned configuration, and validates runtime overrides.

Credential loading has a distinct policy: process-first lookup with fallback to `.env` only when the credential is absent. A present but invalid process credential fails validation.

### Practical exercises

- Read required and optional environment variables; test absent, empty, whitespace-only and valid values while preserving original strings.
- Convert numeric and Boolean values, reject non-finite floats and validate boundaries and allowed values.
- Compare `load_dotenv` mutation and override behavior with non-mutating `dotenv_values` reads and disabled interpolation.
- Map allowlisted variables into the existing YAML shape and verify timeout units, `False`, zero and ignored unknown keys.
- Compose and validate all five configuration layers using injected mappings, including the distinction between `None` and `{}`.
- Isolate dotenv files in temporary directories, verify file lifecycle and exercise missing-file and filesystem-error handling.
- Retrieve fictional credentials with process-first precedence and verify redaction in representations, console output and logs.

### Regression and verification results

Automated Pytest regression:

- Previous regression baseline: 239 tests.
- Unified configuration integration: 14/14 passed in 0.58 seconds.
- Environment component regression: 36/36 passed in 0.22 seconds.
- Credential regression: 23/23 passed in 0.45 seconds.
- New permanent automated tests: 73.
- Full regression: 312/312 passed in 3.79 seconds.
- Failed: 0; errors: 0; warnings: 0.
- Exit code: 0.

Standalone demonstrations, not added to the Pytest total:

- Typed environment conversion: 20/20 expected outcomes.
- Business configuration validation: 6/6 scenarios.
- Dotenv precedence: 3/3 scenarios.
- Environment adapter: 5/5 explicit verification checks and 8/8 negative scenarios.
- Unified configuration demonstration: all five layers verified and seven final checks passed.
- Credential demonstration: 6/6 redaction checks and 3/3 negative scenarios.

### Known limitations and security boundaries

- `.env` files are plaintext; Git exclusion is not encryption.
- `SecretValue` redacts ordinary string and representation output only. It does not encrypt the value or provide comprehensive access protection. Explicit `reveal()`, direct attribute access and unrestricted process access can expose credentials.
- python-dotenv is not a strict syntax validator; malformed lines may be skipped.
- The environment adapter deliberately ignores unknown variables.
- Credentials are deliberately excluded from the general configuration dictionary.
- Environment selection remains explicit.
- `QA_LOG_LEVEL` and `QA_RESPONSE_LIMIT` are validated in the business-level environment exercise but are not integrated into the existing YAML schema/adapter.
- Numeric constraints applied by the environment adapter are not necessarily identical to constraints on direct YAML or runtime overrides.
- No external secret manager or CI/CD credential integration has been implemented.
- All credential exercises use fictional training values. No real API authentication was performed.
- Repository inspection found no committed subprocess-specific exercise or automated test; parent/child inheritance is documented as process behavior rather than claimed as a dedicated regression case.

### Git and QA engineering lessons

- `.env.example` is exempted from the `.env.*` ignore rule; the real `.env` remains ignored. A verbose `git check-ignore -v .env.example` can return exit code 0 because it reports the matching explicit negation pattern. Non-verbose `git check-ignore .env.example` returning exit code 1 confirmed that the template was not ignored.
- Environment-variable inputs are untrusted configuration: distinguish absence from blank input, validate explicitly, preserve valid values, and fail fast on invalid higher-priority inputs.
- Test external process state through injected mappings or `monkeypatch`; snapshot caller-owned mappings and verify they remain unchanged.
- Keep secret retrieval out of general settings, redact logs and console output, and be explicit about the narrow guarantees provided by representation redaction.
- Environment allowlists prevent unrelated process variables from unexpectedly changing application configuration.

### Next lesson

Week 1 — Lesson 2.8.7: Configuration Validation and Defaults.

Subsequently completed on 2026-12-09; see Lesson 2.8.7 below.

## Week 1 — Lesson 2.8.7: Configuration Validation and Defaults

Date: 2026-12-09

Status: Completed

### Concepts and implementation

- Existing configuration validation, default handling and regression coverage were reviewed across the YAML validator, environment adapter and unified-loader paths.
- The environment adapter used an execution retry upper boundary that disagreed with YAML/runtime configuration validation.
- Six retries were reproduced as a defect: the environment adapter rejected the value but runtime overrides accepted it.
- Red-Green-Refactor was applied.
- `require_integer()` was extended with an optional keyword-only `maximum` parameter while preserving exact integer type validation, minimum boundaries, exception types and diagnostic messages.
- Shared configuration constraints were introduced in `exercises/file_handling/configuration_constraints.py` to establish one source of truth.
- Internal browser timeout boundaries are 1–300000 milliseconds. Environment variable browser timeouts are 1–300 whole seconds before conversion to milliseconds.
- Execution retries are bounded from 0 through 5.
- Existing API timeout and maximum worker constraints were preserved.
- Upper-boundary enforcement is consistent across base YAML, environment-specific YAML, dotenv, process environment variables and runtime overrides.
- Base YAML remains the source of default values; no redundant Python defaults were introduced.

### Files created

- `exercises/file_handling/configuration_constraints.py`
- `exercises/file_handling/configuration_consistency_demo.py`
- `tests/test_configuration_consistency.py`

### Implementation and regression files modified

- `exercises/file_handling/yaml_configuration_validator.py`
- `exercises/file_handling/environment_configuration_adapter.py`
- `tests/test_yaml_configuration_validator.py`

### Defect investigation and resolution

- The inconsistent numeric constraints were recorded as a resolved technical defect.
- The RED phase produced 2 expected failures and 2 passes with 86 tests deselected. Both failures correctly showed that `ConfigurationError` was not raised.
- An accidental duplicate `require_integer()` definition and incorrect function indentation were identified during implementation and corrected before successful regression execution.
- The GREEN phase passed all 4 new boundary tests and preserved the existing regression baseline.
- The REFACTOR phase centralized shared constraints without changing verified behavior.
- The original reproduction script confirmed that both environment variables and runtime overrides rejected six retries after correction.

### Regression and verification results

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

### QA engineering lessons

- Reproduce defects before correcting implementation.
- Verify expected failures during the RED phase.
- Preserve existing behavior during refactoring.
- Maintain a single source of truth for shared business constraints.
- Distinguish source-specific input conversion from internal configuration constraints.
- Test equivalent logical values across configuration sources.
- Keep expected boundary values independent from implementation constants in regression tests.
- Isolate integration tests using temporary configuration files.
- Avoid redundant implementations when existing functionality already satisfies requirements.

### Known limitations and intentional decisions

- Environment variables accept whole seconds, while internal browser timeout values support millisecond precision.
- No new upper boundaries were introduced for API timeout or maximum workers.
- No additional dependencies were introduced.
- Existing default-handling behavior was retained.
- Base YAML remains the source of default values.
- No external API requests or real browser navigation were introduced.
- Git commit 0e3264a was created and pushed successfully.
- The local and remote branches were verified as synchronized.

## Week 1 — Lesson 2.8.8: Configuration Precedence and Environment Selection

Date: 2026-12-09

Status: Completed

### Targeted coverage-gap review

- Reviewed the existing configuration architecture rather than repeating previously verified foundational coverage.
- Existing precedence, environment allowlisting, environment mismatch rejection, source isolation and cross-source validation were retained and reviewed.
- The review identified no implementation defect requiring a production change.
- No new dependencies or Python implementation changes were introduced.

### Permanent regression coverage

Three permanent tests were appended to `tests/test_unified_configuration.py`:

- `test_repeated_environment_switching`
- `test_configuration_override_leakage`
- `test_recovery_after_failed_configuration_load`

Concepts covered include:

- Ordered environment switching within one process.
- Prevention of configuration and override state leakage.
- Mutable object isolation and object identity assertions.
- Isolation of a failed configuration load.
- Recovery after a validation exception.
- Exception type and diagnostic contracts.

The repeated-switching test verifies that sequential environment loads retain only the selected environment's expected state. The override-leakage test verifies that runtime overrides and nested mutable values do not affect later loads. The recovery test verifies that a failed load leaves no residual state and that a subsequent valid load restores the baseline configuration with distinct mutable objects.

### Regression and verification results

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
- Lesson 2.8.8 commit 0e9aeba was pushed and the local and remote branches were verified as synchronized.

## Week 1 — Lesson 2.8.9: Practical Data-Driven Automation Framework Implementation

Date: 2026-12-09

Status: Completed

### Architecture and concepts covered

- Existing component inventory and interface analysis.
- Adapter design pattern.
- Reuse of existing CSV execution logic through the OOP `TestRunner`.
- Dictionary-to-object adaptation and enum conversion.
- Separation of concerns and execution orchestration.
- Fail-fast configuration and dataset validation.
- Dictionary comprehension and indexed metadata lookup.
- Execution result enrichment without repeated test execution.
- Configuration-driven JSON and CSV reporting.
- Atomic JSON persistence.
- Cross-format semantic consistency.
- Artifact isolation and duplicate execution ID protection.
- `argparse` command-line interface.
- Testable CLI entry point.
- Standard output and standard error separation.
- Actual operating-system process exit codes.
- Subprocess-based end-to-end testing.
- Python interpreter and process environment isolation.
- Factory fixtures and subprocess timeout protection.
- Execution error precedence over ordinary test failures.

### Files created

- `exercises/data_driven_framework/__init__.py`
- `exercises/data_driven_framework/adapters.py`
- `exercises/data_driven_framework/orchestrator.py`
- `exercises/data_driven_framework/reporting.py`
- `exercises/data_driven_framework/cli.py`
- `tests/test_data_driven_adapters.py`
- `tests/test_data_driven_reporting.py`
- `tests/test_data_driven_cli.py`
- `tests/test_data_driven_orchestrator.py`

### Verified results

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

Manual integrated execution verified five simulated test records:

- 3 PASSED.
- 2 FAILED.
- 0 ERROR.
- 60% pass rate.
- Exit code 1.

Manual CLI verification confirmed:

- Help exit code 0.
- Mixed execution exit code 1.
- Duplicate run ID exit code 2.

Automated subprocess testing additionally confirmed:

- Successful execution exit code 0.
- Configuration and dataset error handling.
- Argument validation.
- Preservation of existing reports.

### Known limitations and intentional decisions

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

### Next lesson

Week 1 — Lesson 3.1: HTTP Fundamentals and Real API Requests.

Subsequently completed on 2026-12-09; see Lesson 3.1 below.

## Week 1 — Lesson 3.1: HTTP Fundamentals and Real API Requests

Date: 2026-12-09

Status: Completed

### Learning objectives and technical concepts

- HTTP request and response fundamentals.
- Local Flask REST API service implementation and lifecycle.
- Positive and negative HTTP requests using cURL and Requests.
- HTTP status codes, headers, media types and response body inspection.
- HTTP response timing and timeout semantics.
- JSON parsing, malformed JSON handling and defensive response processing.
- Separation of HTTP success, JSON validity and test success.
- Custom response-processing exceptions and exception chaining.
- Reusable status, content-type and empty-body assertions.
- Data-driven assertions and operating-system exit-code contracts.
- Constructed `requests.Response` objects for component tests.
- Pytest factory fixtures and parametrized test cases.
- Real HTTP integration tests with dynamic port allocation.
- Background Flask server threads and module-scoped lifecycle fixtures.
- Dependency manifest regeneration and interpreter-resolution investigation.

### Files created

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

The dependency manifest `requirements.txt` was reviewed and corrected for the active virtual environment.

### Architecture and component responsibilities

- `http_basics.py` inspects basic status, headers, body and elapsed-time data.
- `json_responses.py` demonstrates JSON parsing across valid, malformed and empty endpoints.
- `response_processing.py` normalizes media types, recognizes JSON-compatible media types and raises chained processing exceptions.
- `response_assertions.py` provides reusable status, content-type and empty-body assertions.
- `service.py` provides the predefined local Flask API.
- The demonstration modules execute standalone data-driven HTTP and assertion scenarios.
- The three HTTP Pytest files use constructed responses and a dynamically allocated real Flask service.
- The integration fixture starts a daemonized Werkzeug-backed HTTP server thread, yields a dynamic base URL and shuts down and closes server resources after the module.

### HTTP endpoints

| Endpoint | Status | Response contract |
|---|---:|---|
| `/health` | 200 | Valid JSON |
| `/users/1` | 200 | Structured user JSON |
| `/invalid-json` | 200 | Intentionally malformed JSON |
| `/plain-text` | 200 | Plain text |
| `/empty` | 204 | Empty body |
| `/nonexistent` | 404 | Default HTML error |
| `/mislabelled-json` | 200 | JSON declared as plain text |
| `/problem` | 400 | Structured JSON error |

### Technologies introduced

- Requests 2.34.2.
- Flask 3.1.3.
- jsonschema 4.26.0, installed for later use.
- SQLite 3.43.1, availability verified.
- cURL 8.23.0.
- Werkzeug HTTP server.
- Python threading.

### Technical decisions and known limitations

- HTTP communication is limited to GET requests.
- Authentication, CRUD operations and database validation remain pending.
- The service uses predefined, stateless response data.
- JSON Schema is installed but validation has not yet been implemented.
- Strict duplicate-key and non-finite number rejection are not enforced for HTTP JSON responses.
- Session management and configurable retries are not implemented.
- Standalone demonstrations use port 5000, while integration tests use dynamically allocated ports.
- Flask development server is used exclusively for local testing.
- JSON-compatible media types include `application/json` and `application/*+json`.
- HTTP status success does not by itself establish JSON validity or test success.

### TD-014 investigation and resolution

TD-014 was resolved on 2026-12-09.

- Defect: regenerating requirements.txt using an unqualified Python executable in `subprocess.check_output` selected the system Python installation instead of the active virtual environment.
- Direct PowerShell execution selected the project virtual environment and returned 31 packages.
- Implicit subprocess execution selected the system Python installation and returned eight packages.
- Explicit subprocess execution using `sys.executable` selected the project virtual environment and returned 31 packages.
- The original requirements.txt was restored.
- requirements.txt was regenerated using `sys.executable`.
- Exact manifest consistency was verified.
- The manifest contains 31 pinned packages, including all 13 previously pinned packages and 18 new packages.
- UTF-8 encoding without BOM was verified.
- Dependency integrity passed with `pip check`.
- The full 368-test regression passed after correction.
- Preventive action: Python subprocesses that must inherit the parent interpreter environment should launch through `sys.executable`.
- TD-009 is potentially related as a historical dependency-manifest incident, but its root cause was not conclusively established.

### Standalone demonstration results

- Initial HTTP requests: 2/2 expected responses.
- JSON processing: 6/6 expected outcomes.
- Defensive response processing: 8/8 expected classifications.
- HTTP assertion demonstration: 7/7 expected verdicts.
- Assertion demonstration: 4 PASSED, 3 intentionally FAILED, 0 ERROR.
- Expected assertion demonstration exit code: 1.
- `http_status_demo.py` was successfully executed against a running local service and verified five expected endpoint outcomes.

These standalone counts are separate from permanent Pytest regression totals.

### Verified regression results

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
- Failures: 0.
- Errors: 0.
- Warnings: 0.
- Final exit code: 0.

Final verification using the project virtual environment:
- Historical subsequent full regression: 426/426 passed in 7.36 seconds.
- Python compilation: PASSED.
- `pip check`: PASSED.
- Exact requirements.txt consistency with `pip freeze`: PASSED.
- UTF-8 without BOM: PASSED.
- 31 packages in the virtual environment and manifest.
- Git whitespace validation: PASSED.
- Git status reviewed; existing implementation/dependency changes remained unmodified and no documentation-only commit was created.

## Week 1 — Lesson 3.2.1: HTTP Client Architecture

Date: 2026-12-09

Status: Completed

### Implementation and architecture

- Created a reusable `HttpClient` class.
- Centralized base URL and default timeout management.
- Implemented basic URL boundary slash normalization.
- Preserved original `requests.Response` objects.
- Preserved HTTP error responses for negative testing without automatically invoking `raise_for_status()`.
- Reused existing response processing and assertion components.
- Verified real HTTP communication with the local Flask service.
- Implemented isolated unit tests using `unittest.mock`.
- Verified dependency interactions and response object identity.

### Files created

- `exercises/api_testing/http_client.py`
- `exercises/api_testing/http_client_demo.py`
- `tests/test_http_client.py`

### Verified results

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

### Troubleshooting and learning outcomes

- The initial standalone demonstration failed with `requests.exceptions.ConnectionError` and `WinError 10061`.
- The root cause was that running `python -m exercises.api_testing.service` executed the module but did not start the Flask server because the module has no `app.run()` entry point.
- The issue was resolved with `python -m flask --app exercises.api_testing.service run --host 127.0.0.1 --port 5000`.
- No application or HTTP client implementation correction was required.
- Successful Python module execution proves module loading and execution, not service availability.
- Transport failures represent communication failures distinct from valid HTTP error responses.
- HTTP error responses are valid `requests.Response` objects and are preserved for negative testing without automatic `raise_for_status()` calls.

### Known limitations

- The client uses `requests.get()` rather than a persistent `Session`.
- Only GET requests are implemented.
- URL validation is limited to boundary slash normalization.
- Transport exceptions propagate directly from Requests.

## Week 1 — Lesson 3.2.2: Requests Session and Connection Reuse

Date: 2026-12-09

Status: Completed

### Implementation and architecture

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

### New files created

- `exercises/api_testing/session_demo.py`
- `exercises/api_testing/client_lifecycle_demo.py`

### Existing files extended

- `exercises/api_testing/http_client.py`
- `exercises/api_testing/http_client_demo.py`
- `tests/test_http_client.py`

### Verified results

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

### Troubleshooting and learning outcomes

1. Mock migration after implementation refactoring:
   - Deliberately executing the original unit tests after introducing `requests.Session` observed eight failures and three unfinished tests. Execution was interrupted with `KeyboardInterrupt` after 36.89 seconds.
   - Existing `requests.get` mocks no longer intercepted the `Session`-based implementation, so tests attempted unintended real connections and observed `ConnectionError` exceptions.
   - Resolution used `autospec=True` mocks for the `Session` constructor while preserving the original test scenarios and coverage.

2. Incomplete test implementation:
   - An intermediate regression passed all 438 discovered tests, but five intended lifecycle tests had not been added to the test file.
   - The discrepancy was identified by comparing expected and actual test counts and inspecting the test source.
   - Resolution added the five missing tests and explicitly verified discovery with `pytest --collect-only` before the final regression.
   - A completely passing regression does not guarantee complete intended test coverage.

### Session verification boundaries

- Shared `Session` headers and cookies were verified through prepared requests without sending network traffic.
- Reuse of one `Session` instance across multiple HTTP requests was verified.
- Actual HTTP communication was verified through the context-managed client.
- Resource cleanup was verified through mock interaction assertions.
- Actual TCP connection reuse was not demonstrated.
- The local Flask development server returned `Connection: close` in earlier verification.
- `Session` object reuse and physical TCP connection reuse are distinct verification objectives.

### Next lesson

Week 1 — Lesson 3.2.4: Configuration-driven Initialization.

Lesson 3.2.3 was subsequently completed on 2026-12-09; see the following lesson record.

Planned remaining topics:

- 3.2.4 — Configuration-driven Initialization.
- 3.2.5 — Default and Per-request Headers.
- 3.2.6 — Connection and Read Timeouts.
- 3.2.7 — Transport Exception Handling.
- 3.2.8 — Dependency Injection and Testability.
- 3.2.9 — Integration, Regression and Final Verification.
- Reuse of existing response processing and assertion components remains a cross-cutting architectural requirement.

The agreed curriculum decision remains to avoid redundant foundational exercises, prioritize reusable portfolio components and meaningful regression coverage, and progress toward real REST API automation, UI automation, SQL, Docker, CI/CD, agentic AI and MCP.

## Week 1 — Lesson 3.2.3: Base URL and Endpoint Management

Date: 2026-12-09

Status: Completed, committed, pushed and remotely verified.

### Implementation and architecture

- Created `exercises/api_testing/url_management_demo.py`.
- Extended `exercises/api_testing/http_client.py` and `tests/test_http_client.py`.
- Compared manual URL concatenation with `urllib.parse.urljoin()`.
- Introduced URL structure inspection using `urlsplit()`.
- Implemented `_normalize_base_url()`, `_validate_endpoint()` and `_build_url()`.
- Validated base URLs before `Session` allocation.
- Validated endpoints before HTTP request execution.
- Restricted base URLs to HTTP and HTTPS.
- Rejected missing hostnames, embedded credentials, invalid ports, whitespace, query strings and fragments in base URLs.
- Rejected empty endpoint paths, absolute URLs, alternative network locations, fragments and plain or simply percent-encoded directory traversal.
- Preserved API path prefixes, legitimate query parameters and existing boundary slash normalization.
- Preserved existing `Session` lifecycle and HTTP response behavior.

### Verified results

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

### New test coverage

- API prefix preservation: 3.
- Invalid base URLs: 7.
- Invalid endpoints: 8.
- Additional base URL edge cases: 7.
- Additional invalid endpoint edge cases: 9.
- Valid endpoint edge cases: 5.

### Learning outcomes

- `urljoin()` can replace API path prefixes or destination hosts.
- URL parsing is not equivalent to URL validation.
- Validation must precede resource allocation and request execution.
- Path traversal and query parameter contents require different treatment.
- Test discovery must be independently verified.
- The initial RED phase omitted seven base URL tests. The missing tests were added and the expected RED phase was reproduced before implementation.

### Verification boundaries

- API prefix preservation was verified through mocked `Session` calls.
- Actual HTTP communication and root-level URL normalization were verified against the local Flask service.
- URL validation is not a comprehensive security or SSRF prevention mechanism.

### Git finalization

- Commit: `1feaea4` — “Complete lesson 3.2.3 - Base URL and endpoint management”.
- Full SHA: `1feaea495e9f7ebbbdfedb2e7b1662f4facf27af`.
- Branch: `main`.
- Files changed: 5; insertions: 494; deletions: 10.
- Push succeeded.
- Local and remote commit hashes are identical.
- Working tree was clean after the push.
- Independent GitHub commit and documentation verification succeeded.

### Next lesson

Week 1 — Lesson 3.2.4: Configuration-driven Initialization.

Lesson 3.2.4 was subsequently completed on 2026-12-10; see the following lesson record.

Lessons 2.8.7, 2.8.8 and 2.8.9 are completed.

Lesson 3.1 is completed.

Lesson 3.2.1 is completed.

Lesson 3.2.2 is completed.

Lesson 3.2.3 is completed, committed, pushed and remotely verified.

Lesson 3.2 — Reusable Python HTTP Client remains in progress.

Lesson 2.8 — File Handling and Configuration is completed.

Lesson 3 — REST API Testing is in progress.

Lesson 3.1 commit e97c0f6 was successfully pushed and independently verified on the remote main branch.

Lessons 3.2.1 and 3.2.2 were committed together as commit 7e00d4c — “Complete lessons 3.2.1 and 3.2.2 - Reusable HTTP client and Session lifecycle” — and successfully pushed to branch main. Full SHA: 7e00d4cf06a26c66a83d183ae7518c2e4220c4f4. The local and remote commit hashes are identical, independent GitHub verification succeeded, and the working tree was clean after the push.

The commit contains 7 files with 769 insertions and 25 deletions. Independent remote verification of COURSE_STATE.md succeeded, staged whitespace validation passed, dependency integrity passed and Python compilation passed.

## Week 1 — Lesson 3.2.4: Configuration-driven Initialization

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

### Initial baseline

- HTTP client regression: 56/56 passed in 1.85 seconds.
- Full regression: 482/482 passed in 10.97 seconds.
- Starting commit: `23ad5dd6db349077b5627bfb784346b15f35be6b`.
- Working tree initially clean.
- Local and remote commit hashes were identical.

### Implementation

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

### RED phase

- 85 tests collected in 0.63 seconds.
- 57 passed and 28 intentional failures in 3.45 seconds.
- 26 failures were caused by the missing `from_configuration()` class method.
- Two failures were caused by the missing `verify_ssl` constructor argument.
- Exit code: 1, as expected.

### GREEN phase

- HTTP client regression: 85/85 passed in 2.29 seconds.
- Full regression: 511/511 passed in 12.56 seconds.
- Both exit codes: 0.
- Git whitespace validation: Passed.
- Production implementation reviewed and accepted.

### Coverage-gap review

- Added 22 permanent parameterized regression cases.
- 107 tests collected in 0.27 seconds.
- HTTP client regression: 107/107 passed in 2.79 seconds.
- Full regression: 533/533 passed in 9.37 seconds.
- No production implementation defects were identified during the review.

### Practical demonstration

- Initial execution with the local Flask service stopped: 0 passed, 3 failed; exit code 1.
- Successful execution with the Flask service running: 3/3 checks passed; exit code 0.
- Effective API base URL: `http://127.0.0.1:5000/`.
- Effective timeout: 10 seconds.
- SSL verification: `True`.
- `GET /health`: HTTP 200; healthy status verified.
- `GET /users/1`: HTTP 200; user ID 1 verified.
- `GET /nonexistent`: HTTP 404.

### Final verification

- Full regression: 533/533 passed in 9.04 seconds.
- Python compilation: Passed.
- Dependency integrity: Passed.
- Tracked-file Git whitespace validation: Passed.
- Successful final verification exit codes: 0.
- Warnings: None reported.

### Learning outcomes

- Alternative constructors and separation of responsibilities.
- Keyword-only constructor parameters.
- Boolean values as a subclass of integers in Python.
- Rejection of non-finite timeout values.
- Validation before resource allocation.
- Reusing configuration validation infrastructure.
- Distinguishing configured integer timeout values from direct-constructor fractional timeout values.
- Positive and negative execution-path verification.

### Verification boundaries

- Actual local HTTP communication was verified.
- SSL configuration propagation was verified through regression tests.
- Actual TLS certificate verification was not demonstrated.
- Standalone demonstration checks are not included in the Pytest total.

### Git finalization

- Commit: `e39a3bd` — “Complete lesson 3.2.4 - Configuration-driven initialization”.
- Full SHA: `e39a3bd11cf3bd7e846fa7fbe2a8b5c460fa48ef`.
- Branch: `main`.
- Files changed: 5; insertions: 943; deletions: 8.
- Staged whitespace validation passed.
- Push succeeded.
- Local and remote commit hashes are identical.
- Working tree was clean after the push.
- Independent GitHub commit and documentation verification succeeded.

## Week 1 — Lesson 3.2.5: Default and Per-request Headers

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

Starting commit: `2a44c1a0987a68bbac2629df4cd863e4cb7657b6`.

### Teaching methodology

- The student raised concerns about excessive delegation during Lesson 3.2.4.
- Adopted a balanced methodology: learn, experiment manually, design, delegate selectively, review and verify.
- The student manually implemented the core header-management functionality and six regression tests.
- Copilot assisted with 53 additional collected regression cases and the practical demonstration.
- Curriculum and project objectives remain unchanged.

### Implementation

- Extended `HttpClient` with optional keyword-only `default_headers`.
- Extended `get()` with optional keyword-only per-request `headers`.
- Reused native Requests Session header merging and `CaseInsensitiveDict` behavior.
- Preserved native Requests default headers and backward compatibility.
- Implemented reusable `_validate_headers()` validation.
- Enforced dictionary and string type requirements.
- Enforced HTTP token syntax for header names.
- Rejected case-insensitive duplicate names within individual dictionaries.
- Rejected prohibited control characters and unsupported Latin-1 encoding.
- Allowed empty values and permitted internal horizontal tabs.
- Converted native `InvalidHeader` exceptions into sanitized `ValueError` exceptions.
- Suppressed underlying exception display using `from None`.
- Validated default headers before Session allocation.
- Validated per-request headers before request execution.
- Added `GET /headers` to the local Flask service with a response allowlist for `Accept`, `User-Agent`, `X-Environment` and `X-Request-ID`. Authorization, cookies and other headers are not returned.
- Created `exercises/api_testing/header_experiment.py`, `exercises/api_testing/header_validation_experiment.py` and `exercises/api_testing/header_management_demo.py`.
- Added 59 permanent collected regression cases: six manually implemented and 53 Copilot-assisted.

### Verification

#### Initial baseline

- HTTP client regression: 107/107.
- Full regression: 533/533.

#### Manual header implementation

- Initial RED phase: 107 passed and one intentional failure in 3.51 seconds.
- An intermediate implementation exposed an initialization-order `AttributeError` because Session headers were accessed before Session creation.
- Corrected GREEN phase: HTTP client 108/108 passed in 3.44 seconds.
- Full regression: 534/534 passed in 8.21 seconds.

#### Header validation

- Initial RED phase: 108 passed and three failed in 3.33 seconds.
- Autospecced Session mocks lacked dynamically initialized headers.
- After correcting the mock setup, the intended RED result was reproduced: 108 passed and three failed in 3.59 seconds.
- GREEN phase: HTTP client 111/111 passed in 3.25 seconds.
- Full regression: 537/537 passed in 8.99 seconds.

#### Exception handling review

- Identified native exception propagation and sensitive exception chaining issues.
- Added two regression tests and corrected the implementation.
- A separate RED execution for these two tests was not captured.
- HTTP client regression: 113/113 passed in 3.21 seconds.
- Full regression: 539/539 passed in 9.30 seconds.

#### Extended coverage

- Added 53 collected regression cases through Copilot-assisted coverage expansion.
- 166 tests collected in 0.41 seconds.
- HTTP client regression: 166/166 passed in 3.90 seconds.
- Full regression: 592/592 passed in 9.85 seconds.
- No production defects were reported during coverage expansion.

#### Practical demonstration

- Flask test client verified the response allowlist and preservation of existing endpoint statuses.
- Initial demonstration with Flask stopped: one passed, five failed; exit code 1.
- Final demonstration with Flask running: six passed, zero failed; exit code 0.
- Five live HTTP scenarios and one local invalid-header rejection scenario were verified.
- Both manual educational experiments executed successfully without network communication.

#### Final technical verification

- Full regression: 592/592 passed in 9.89 seconds.
- Python compilation: Passed.
- Dependency integrity: Passed.
- Tracked-file Git whitespace validation: Passed.
- A line-ending conversion warning was observed in `test_http_client.py`; no whitespace error was reported.
- Final successful verification exit codes: 0.

### Learning outcomes

- Native Session header management.
- `CaseInsensitiveDict` and header precedence.
- Mutable default argument pitfalls.
- Explicit `None` checks versus truthiness.
- Mocking `Session.send()` instead of `Session.get()` to preserve real request preparation.
- Autospec limitations for dynamically initialized attributes.
- Validation before resource allocation.
- Regular expression `fullmatch`.
- Case-insensitive duplicate detection using sets.
- Control-character and encoding validation.
- Sanitized exception conversion and exception context suppression.
- Prepared-request verification versus actual HTTP transmission.
- Human-led engineering with selective AI delegation.

### Verification boundaries

- Prepared-request behavior was verified with network transmission mocked.
- Actual HTTP header transmission was verified against the local Flask service.
- Invalid-header rejection was verified locally and through automated interaction assertions.
- Standalone experiments and demonstration checks are not included in the 592-test Pytest total.
- Exception context suppression prevents normal traceback display but does not erase underlying exception data.

### Git finalization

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

## Week 1 — Lesson 3.2.6: Connection and Read Timeouts

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

Starting commit: `57a64be237232ba2e51ac0dd41ee15121ba35c80`.

### Teaching methodology

- Preserved the human-led, selectively delegated approach: learn, experiment manually, design, delegate selectively, review and verify.
- The student manually implemented the experiment, six regression tests and timeout support.
- Copilot assisted with 43 additional collected regression cases and the practical demonstration.

### Manual educational experiment

- Created `exercises/api_testing/timeout_experiment.py`.
- Used an isolated local HTTP server bound to `127.0.0.1`, an automatically allocated port and a two-second delayed response.
- Verified four native Requests scalar and tuple timeout scenarios.
- Results: HTTP 200 in 2.01 seconds; `ReadTimeout` in 1.04 seconds; HTTP 200 in 2.02 seconds; `ReadTimeout` in 0.53 seconds.
- All four scenarios passed.

### RED phase

- Added six manually implemented permanent regression tests.
- 172 HTTP client tests collected in 0.53 seconds.
- 166 passed and six intentional failures in 6.39 seconds.
- All failures occurred for the expected reasons.

### GREEN phase

- Manually extended `HttpClient` with scalar and tuple timeout support.
- Introduced the Python 3.12 `TimeoutValue` type alias.
- Extracted reusable scalar timeout validation and implemented tuple length and independent component validation.
- Preserved existing scalar validation exception types and messages.
- Implemented keyword-only per-request timeout overrides using explicit `None` checks.
- Preserved constructor defaults and existing header behavior.
- Preserved the scalar-only unified configuration contract.
- Full regression: 598/598 passed in 12.10 seconds.

### Extended regression coverage

- Added 43 Copilot-assisted collected regression cases.
- Total new permanent automated tests for the lesson: 49.
- HTTP client discovery: 215 tests in 0.57 seconds.
- Independent HTTP client regression: 215/215 passed in 5.42 seconds.
- Independent full regression: 641/641 passed in 11.93 seconds.
- No production implementation defects were identified during coverage expansion; existing regression tests remained passing.

### Practical integration demonstration

- Created `exercises/api_testing/timeout_management_demo.py`.
- Reused `DelayedResponseHandler` from `timeout_experiment.py`.
- Used one context-managed `HttpClient` and real local HTTP communication.
- Eight scenarios passed, zero failed; exit code 0.
- Verified scalar and tuple read timeouts, successful HTTP communication, explicit `None` handling, invalid override rejection and client recovery.
- Preserved omitted versus explicitly supplied timeout arguments through dictionary unpacking.

### Final verification

- Full regression: 641/641 passed in 13.78 seconds.
- Python compilation: Passed, exit code 0.
- Dependency integrity: Passed, exit code 0.
- Git whitespace validation: Passed, exit code 0.
- Git displayed an LF-to-CRLF conversion notification for `test_http_client.py`.
- No new dependencies, unexpected failures or errors were reported.

### Verification boundaries

- Actual connection-timeout expiration was not demonstrated.
- Mock-based regression verifies timeout forwarding and validation, not actual TCP connection-timeout expiration.
- Successful requests after overrides establish client recovery but do not independently prove exact restoration of the original tuple timeout.
- Direct list timeout rejection, successful override preservation of tuple defaults and exact tuple forwarding for explicit `None` remain minor regression coverage gaps. These gaps were intentionally not expanded further.
- Standalone demonstration scenarios are not included in the 641-test Pytest total.

### Files created

- `exercises/api_testing/timeout_experiment.py`.
- `exercises/api_testing/timeout_management_demo.py`.

### Files modified

- `exercises/api_testing/http_client.py`.
- `tests/test_http_client.py`.

### Git finalization

- Commit: `38f2ae90cc9c1ac93d59fc3bd0002634751ecb2b` — “Complete lesson 3.2.6 - Connection and read timeouts”.
- Branch: `main`.
- Files changed: 6; insertions: 929; deletions: 18.
- Staged whitespace validation passed.
- Push succeeded.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Independent GitHub verification confirmed the commit, all six file paths and both documentation files.
- Final regression: 641/641 passed in 13.78 seconds.

### Next lesson

Week 1 — Lesson 3.2.7: Transport Exception Handling.

At the Lesson 3.2.6 checkpoint, the latest verified regression was 641/641 passed in 13.78 seconds. Lessons 3.2.1 through 3.2.6 were completed, committed, pushed and remotely verified. Lesson 3.2.6 commit `38f2ae90cc9c1ac93d59fc3bd0002634751ecb2b` on `main` contains 6 files changed, 929 insertions and 18 deletions. The push succeeded, local and remote hashes matched, the working tree was clean, and independent GitHub verification confirmed the commit, all six paths and both documentation files. Lesson 3.2 and Lesson 3 remained in progress. The next lesson at that checkpoint was 3.2.7 — Transport Exception Handling.

## Week 1 — Lesson 3.2.7: Transport Exception Handling

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

### Starting checkpoint

- Previous documentation commit: `88b4567`.
- HTTP client regression baseline: 215/215 passed in 6.03 seconds.
- Full regression baseline: 641/641 passed in 14.48 seconds.

### Teaching methodology

- Preserved the established human-led, selectively delegated methodology and curriculum.
- Copilot assisted with 22 additional collected regression cases.
- Production implementation authorship was not established; no exclusive attribution to manual work or Copilot is made.

### Manual educational experiments

- Created `exercises/api_testing/transport_exception_experiment.py`.
- Investigated the installed Requests exception hierarchy, Method Resolution Order and multiple inheritance. All 10 inheritance scenarios passed; exit code 0.
- Created `exercises/api_testing/exception_ordering_experiment.py`.
- Demonstrated general-first versus specific-first exception handlers. All 12 classification checks passed; exit code 0.

### Framework exception design and implementation

- Created `exercises/api_testing/http_exceptions.py` with six framework exception classes independent of Requests and a single-inheritance classification hierarchy. Compilation passed.
- Implemented five supported Requests-to-framework exception mappings with explicit exception chaining and fixed translated messages.
- Preserved input validation, HTTP response behavior, request options and Session lifecycle.
- Did not introduce retries or broad exception catching.

### RED and GREEN phases

- Added seven collected regression cases. Discovery collected 222 tests in 0.63 seconds: 217 passed and five intentional translation failures occurred in 7.59 seconds. Exit code 1 was expected; unsupported exception propagation passed.
- GREEN HTTP client regression: 222/222 passed in 6.37 seconds.
- GREEN full regression: 648/648 passed in 12.61 seconds.

### Extended regression coverage

- Added 22 Copilot-assisted collected cases; total new permanent regression cases for the lesson: 29.
- HTTP client discovery: 244 tests in 0.57 seconds.
- HTTP client regression: 244/244 passed in 6.07 seconds.
- Full regression: 670/670 passed in 13.06 seconds.
- Verified exception inheritance and classification, cause identity, top-level translated-message sanitization, request options, recovery, interaction counts, Session cleanup, unsupported exceptions and validation boundaries.
- No production implementation defects were identified.

### Practical integration

- Updated `exercises/api_testing/timeout_management_demo.py` to expect framework-specific timeout exceptions. All eight scenarios passed; exit code 0.
- Created `exercises/api_testing/transport_exception_demo.py` using real local HTTP and TCP communication.
- Initial execution passed seven of eight scenarios. On Windows, the reserved non-listening port produced `ConnectTimeout` instead of the expected `ConnectionError`.
- Redesigned TE-04 with a controlled local TCP server that accepts and reads the HTTP request, then closes the connection without sending a response. The corrected demonstration passed all eight scenarios; exit code 0.
- Verified read-timeout translation, premature peer closure, TLS protocol failure against a plain local HTTP server, client recovery, HTTP 404 and 500 responses, and invalid timeout rejection.

### Final demonstration source review

- Completed and accepted review of `exercises/api_testing/transport_exception_demo.py`, `exercises/api_testing/timeout_management_demo.py` and `exercises/api_testing/exception_ordering_experiment.py`.
- No blocking implementation defects were identified.

### Final verification

- Full regression: 670/670 passed in 12.72 seconds; exit code 0.
- Python compilation, dependency integrity and Git whitespace validation passed.
- No new dependencies.

### Verification boundaries

- Controlled connection-timeout expiration was not independently demonstrated.
- TE-04 verifies premature peer closure, not connection refusal.
- Sanitization applies to translated exception messages, not the complete chained traceback.
- Context cleanup when a translated exception escapes was directly tested with `ReadTimeout`.
- Standalone experiments and integration scenarios are not included in the 670-test Pytest total.

### Files created

- `exercises/api_testing/transport_exception_experiment.py`.
- `exercises/api_testing/exception_ordering_experiment.py`.
- `exercises/api_testing/http_exceptions.py`.
- `exercises/api_testing/transport_exception_demo.py`.

### Files modified

- `exercises/api_testing/http_client.py`.
- `exercises/api_testing/timeout_management_demo.py`.
- `tests/test_http_client.py`.

### Git finalization

- Commit: `3014a24eb115aa07eb445eb9a6f94b543134fda8` — “Complete lesson 3.2.7 - Transport exception handling.”
- Branch: `main`.
- Files changed: 9; insertions: 1,075; deletions: 16.
- Staged whitespace validation passed; exit code 0.
- Push succeeded.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Independent GitHub verification confirmed the commit, all nine file paths and both documentation files.
- Final regression: 670/670 passed in 12.72 seconds.

### Next lesson

Week 1 — Lesson 3.2.8: Dependency Injection and Testability.

Lesson 3.2 and Lesson 3 remain in progress.

## Week 1 — Lesson 3.2.8: Dependency Injection and Testability

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

### Starting checkpoint

- Commit: `16f959f68b3ad3da5c962cd1a72edb0f49a807d4`.
- Working tree was clean; local and remote HEAD matched.
- HTTP client regression baseline: 244/244 passed in 6.07 seconds.
- Full regression baseline: 670/670 passed in 13.08 seconds.

### Concepts and implementation

- Added constructor-based session factory dependency injection with `Callable` type annotations.
- Compared injecting a session instance with injecting a factory that creates a session.
- Resolved the default `requests.Session` dependency dynamically at construction time rather than capturing it in a default argument; reviewed Python default argument evaluation.
- Used explicit `None` checks and verified support for falsey callable factories.
- Rejected non-callable factories before invocation while preserving existing client configuration validation before allocation.
- Preserved session ownership, request and context-manager lifecycle behavior, and identity of exceptions raised by factories.
- Extended `from_configuration()` to support dependency injection.
- Added mock-based tests that inject sessions without patching internal Requests dependencies.
- Verified independent real-session header and cookie isolation without sending network requests.
- Preserved compatibility with existing callers and regression tests.

### RED-GREEN verification

- Agent-reported RED phase: 14 failures.
- Added 16 permanent regression tests; existing tests were preserved.

### Final independent verification

- HTTP client regression: 260/260 passed in 6.69 seconds.
- Full regression: 686/686 passed in 12.52 seconds.
- Standalone dependency injection demonstration passed.
- Failures: 0; errors: 0; warnings reported: 0.
- Python compilation, dependency integrity and Git whitespace validation passed.
- All independent verification exit codes: 0.
- Independent source review passed.

### Interpreter verification

- Copilot used `py -3.12`, which selected the system Python installation.
- The activated project's `python` command selected `.venv/Scripts/python.exe`.
- All required runtime checks were independently reproduced successfully using the project virtual environment.
- Future agent-assisted verification should explicitly select the project virtual environment interpreter.
- No dependency or environment modifications were necessary.

### Files created

- `exercises/api_testing/dependency_injection_demo.py`.

### Files modified

- `exercises/api_testing/http_client.py`.
- `tests/test_http_client.py`.

### Git finalization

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

### Next lesson

Week 1 — Lesson 3.2.9: Integration, Regression and Final Verification.

Lesson 3.2 and Lesson 3 remain in progress.

## Week 1 — Lesson 3.2.9: Integration, Regression and Final Verification

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

### Starting checkpoint

- Commit: `d97d62c765531abb9c87dc59616de1910c40ca3a`.
- Working tree was clean.
- Full regression: 686/686 passed in 13.10 seconds.
- Dependency integrity and Git whitespace validation passed.

### Architectural audit and reproduced defects

- Reviewed existing HTTP client consumers, local service infrastructure, response processing, response assertions and integration tests.
- Identified outdated exception handlers in `configuration_driven_client_demo.py` and `header_management_demo.py`; the handlers caught native Requests exceptions but not translated framework transport exceptions.
- Reproduced the configuration-driven demonstration defect using an injected mock session raising `requests.exceptions.ReadTimeout`.
- Confirmed `HttpClient` preserved the original exception chain and the context manager closed the session exactly once despite the unhandled translated exception.
- Identified and corrected the additional invalid-header fallback handler in `header_management_demo.py`.

### Corrective implementation and integration coverage

- Updated affected consumers to handle both `HttpTransportError` and native Requests exceptions while preserving reporting behavior and return contracts.
- Preserved existing direct Requests integration tests as an independent response-processing baseline.
- Added tests for unified configuration using the dynamically allocated local server URL, real session-factory injection, successful client requests, ordinary HTTP error responses, malformed JSON, unexpected content types, actual session-level header transmission, case-insensitive per-request overrides, request-header non-persistence and independent client isolation.
- Reused the existing Flask service and delayed-response infrastructure.
- Added local read-timeout translation, exception chaining and subsequent-request recovery coverage with dynamically allocated ports and bounded request timeouts.
- Used no external network dependencies, added no dependencies, and made no changes to the core `HttpClient`.

### Agent-reported RED-GREEN execution results

- Initial consumer RED phase: two failures and two passes.
- Additional invalid-header fallback RED phase: one failure and one pass.
- Total agent-reported RED failures: three; these execution counts are distinct from independent defect reproduction and final regression verification.
- All consumer regression cases passed after correction.
- Added six consumer regression cases and seven integration cases, 13 new permanent automated test cases total.

### Independent defect reproduction

- Manually reproduced the configuration-driven demonstration failure using an injected mock session raising `requests.exceptions.ReadTimeout`.
- Confirmed the translated exception retained its cause and the client context closed the session exactly once.
- The invalid-header fallback was separately identified and covered by its own regression test.

### Independently verified final results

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

### Git finalization

- Commit: `c68dfd1ba145071e1ae65bd3ee981191933a473e` — “Complete lesson 3.2.9 and finalize reusable HTTP client.”
- Branch: `main`.
- Files changed: 6; insertions: 591; deletions: 17.
- Post-commit whitespace validation passed; exit code 0.
- Push succeeded.
- Local and remote commit hashes matched.
- Working tree was clean after the push.
- Independent GitHub verification confirmed the commit, all six file paths and both documentation files.
- Final full regression: 699/699 passed in 14.68 seconds.

### Limitations

- Real connection-timeout expiration remains unverified; simulated exception coverage exists.
- SSL configuration propagation is verified, but the configuration integration test does not perform an HTTPS certificate-validation exchange.
- The controlled local read-timeout test remains inherently timing-dependent.
- No claim is made that complete chained exception tracebacks are sanitized.

### Files created

- `tests/test_http_demo_consumers.py`.

### Files modified

- `exercises/api_testing/configuration_driven_client_demo.py`.
- `exercises/api_testing/header_management_demo.py`.
- `tests/test_http_integration.py`.

### Lesson 3.2 technical completion

All nine sublessons are technically complete:

1. HTTP Client Architecture.
2. Requests Session and Connection Reuse.
3. Base URL and Endpoint Management.
4. Configuration-driven Initialization.
5. Default and Per-request Headers.
6. Connection and Read Timeouts.
7. Transport Exception Handling.
8. Dependency Injection and Testability.
9. Integration, Regression and Final Verification.

Lesson 3.2 — Reusable Python HTTP Client is completed, committed, pushed and remotely verified. Lesson 3 — REST API Testing remains in progress.

### Overall Lesson 3.2 regression growth

- Full regression at the Lesson 3.1 checkpoint: 426 passing tests.
- Full regression at the Lesson 3.2 checkpoint: 699 passing tests.
- Net increase: 273 permanent automated regression cases, a 64.1% increase from the Lesson 3.1 checkpoint.

### Next lesson

At the time this Lesson 3.2 checkpoint was recorded, the next lesson had not yet been determined.

## Week 1 — Lesson 3.3.1: HTTP Method Semantics and Idempotency

Date: 2026-12-10

Status: Completed, committed, pushed and remotely verified.

### Starting checkpoint

- Commit: `ac8746dd77cd9ccf67897874203710bf7d575aa2`.
- Working tree was clean.
- Initial full regression: 699/699 passed in 15.94 seconds.

### Experiment

Created `exercises/api_testing/http_method_semantics_experiment.py` as a standalone experiment using isolated Flask applications, in-memory resource stores and Flask `test_client`.

The six scenarios demonstrated:

- Repeated identical GET requests without modifying resource state.
- Repeated POST requests creating separate resources.
- Repeated identical PUT requests producing the same final state.
- Idempotent PATCH assigning a specific field value.
- Non-idempotent PATCH incrementing a numeric field.
- Repeated DELETE requests returning different status codes while leaving the resource absent.

HTTP status codes, response values and resource states are checked with explicit assertions. The experiment prints scenario descriptions, intermediate states and final PASS/FAIL results, returns a nonzero exit code for failed scenarios, and does not execute scenarios during module import.

### Verified results

- Standalone experiment: 6/6 scenarios passed.
- Import safety: passed.
- Pylance diagnostics: none.
- Independent ChatGPT source review: approved.
- Final full regression: 699/699 passed in 20.77 seconds.
- No new permanent Pytest tests or dependencies were added.

### Considerations for Lesson 3.3.2

These are considerations for the experimental implementation and the upcoming local CRUD service lesson, not unresolved defects in the existing HTTP client:

- Potential ID allocation collision when PUT creates a resource.
- Resource ID immutability.
- Request payload validation.
- Explicit rejection of Boolean values where integer values are required.

### Git finalization

- Commit: `9f03389b628a37b43cf376be4cbabac5e1f6ff61` — “Complete lesson 3.3.1 - HTTP method semantics and idempotency”.
- Branch: `main`.
- Files changed: 3; insertions: 352; deletions: 3.
- Push succeeded; local and remote commit hashes are identical.
- Working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, remote branch HEAD and all three changed file paths.
- Staged whitespace validation passed.

Lesson 3.3.1 is completed, committed, pushed and remotely verified. Lesson 3.3 remains in progress.

### Next lesson

Week 1 — Lesson 3.3.2 — Local Flask CRUD Service.

## Week 1 — Lesson 3.3.2: Local Flask CRUD Service

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

### Starting checkpoint and workflow

- Starting feature branch: `feature/lesson-3.3`.
- Starting commit: `f8dc2139983b0c8bcfd97ba033b06dfd4f3a3841`.
- Main branch baseline: `41933812444e915259818679e866fca1680371a3`.
- Initial full regression: 699/699 passed in 16.95 seconds.
- Repository governance transition was completed and independently verified.

### Implementation

- Refactored the Flask service to expose `create_app()` while retaining the backward-compatible module-level `app` export.
- Kept a private in-memory item dictionary, monotonically increasing server-generated IDs and a thread lock per application instance. Separate application instances do not share resource state.
- Implemented `GET /items`, `GET /items/{id}`, `POST /items`, `PUT /items/{id}`, `PATCH /items/{id}` and `DELETE /items/{id}`.
- POST responses include the created resource and a relative `Location` header. PUT replaces all mutable fields while preserving the ID; PATCH assigns only supplied fields.
- JSON object validation requires all mutable fields for POST and PUT and a non-empty subset for PATCH. Unknown fields and client-supplied IDs are rejected.
- Names and statuses must be non-blank strings and valid supplied strings are preserved. Quantity is a non-negative integer; Boolean values are rejected.
- CRUD errors use a consistent JSON envelope. CRUD-related 404 and 405 routing errors are handled only under `/items`; the 405 `Allow` header is preserved, and unrelated legacy errors retain their existing behavior.
- Resource reads and mutations are protected by the per-app lock; returned resource data is snapshotted under that lock.
- PUT and PATCH validate payloads before checking whether the addressed resource exists.
- Storage is in-memory only and does not persist across application restarts.
- Existing legacy endpoints, the HTTP client and the HTTP method semantics experiment were preserved.

### RED/GREEN checkpoints and final verification

- Initial RED: 66 collected; 1 passed, 1 failed and 64 fixture setup errors in 1.64 seconds; expected exit code 1. The missing application factory was the common cause.
- Intermediate factory checkpoint: HTTP integration 15/15 passed in 3.06 seconds; CRUD 1 passed, 65 failed and zero setup errors in 1.66 seconds; expected exit code 1. Existing endpoints and module-level app compatibility were preserved.
- GREEN: CRUD 66/66 passed in 1.40 seconds; HTTP integration 15/15 passed in 2.73 seconds; method semantics experiment 6/6 passed. Independent implementation source review approved.
- Final CRUD: 76/76 passed in 1.35 seconds; HTTP integration: 15/15 passed in 3.15 seconds; full regression: 775/775 passed in 17.39 seconds.
- Final failures: 0; errors: 0. Python compilation, dependency integrity and tracked-file Git whitespace validation passed. No dependencies were added.
- Independent test source review approved; current Pylance diagnostics are absent in the service and CRUD test module.

### Test-quality improvements

The final coverage pass added 10 cases, bringing the new permanent automated regression total to 76. A successful-prerequisite helper now verifies HTTP 201 and a valid resource representation before tests use its fields; raw response access remains available for negative requests. Coverage also verifies quantity zero, PATCH persistence via subsequent GET, atomic rejection of mixed valid/invalid updates, HTTP 415 for POST/PUT/PATCH without state changes, explicit raw JSON `null`, CRUD-versus-legacy routing error isolation, PUT/PATCH validation precedence, and equality between concurrent POST response resources and the persisted collection. `service.py` was not modified during this final coverage-gap pass.

### Git finalization

- Commit: `5b0e71b3502f75b7c596d7e2f43bb717a32688a4` on `feature/lesson-3.3`.
- Files changed: 4; insertions: 966; deletions: 75.
- The push succeeded; local and remote commit hashes matched.
- The working tree was clean after the push.
- Independent remote verification succeeded.
- `main` remained at `41933812444e915259818679e866fca1680371a3`; Lesson 3.3.2 is not integrated into `main`.

### Lesson 3.3 roadmap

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

## Week 1 — Lesson 3.3.3: Generic HTTP Request Architecture

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `5b0e71b3502f75b7c596d7e2f43bb717a32688a4`.
- Working tree was clean.
- Initial full regression: 775/775 passed in 16.43 seconds.

### Architecture

- Introduced the generic `HttpClient.request(method, endpoint, *, headers=None, timeout=None)` method for GET, POST, PUT, PATCH and DELETE.
- Method validation rejects non-string inputs with `TypeError`; rejects empty, whitespace-padded, non-ASCII and unsupported methods with `ValueError`; and validates ASCII before uppercase normalization.
- Supported method names are case-insensitive and normalized to uppercase. The closed-client check remains the first request lifecycle check.
- Reused existing URL, header and timeout validation and centralized transport exception handling.
- Dispatch uses `Session.request`. Omitted headers remain distinct from an explicitly empty dictionary.
- The original `requests.Response` is returned unchanged. Existing transport exception types, messages, ordering and exception chaining are preserved.
- The existing public `get` interface delegates to the generic request path.
- Migrated affected transport mocks and assertions without weakening existing regression coverage.

### RED checkpoint

- Generic request regression: 32 expected failures in 0.64 seconds: 31 `AttributeError` failures caused by the missing `request` method and one GET-delegation `AssertionError`; zero collection errors.
- Existing regression excluding the new module: 775/775 passed in 17.07 seconds.

### GREEN checkpoint

- Generic request regression: 32/32 passed in 0.40 seconds.
- Existing HTTP client, integration and demo-consumer regression: 281/281 passed in 9.24 seconds.
- Combined targeted regression: 313/313 passed.
- Independent implementation and regression source review approved.
- Unicode source integrity was verified using Python UTF-8 decoding and ASCII representations. No corrections were necessary for the Unicode test inputs.

### Final verification

- Full regression: 807/807 passed in 15.38 seconds.
- Added 32 permanent automated regression cases.
- Dependency injection demonstration passed.
- Python compilation passed with exit code 0; dependency integrity and tracked-file Git whitespace validation passed.
- No dependencies were added.
- Copilot reported no Pylance errors; unused-symbol warnings were reported and unrelated cleanup was deferred.

### Git finalization

- Commit: `24d2533c0917078984694e7ff40184d5f1b44c0c` — “Complete lesson 3.3.3 - Generic HTTP request architecture.”
- Branch: `feature/lesson-3.3`.
- Files changed: 7; insertions: 552; deletions: 71.
- Staged whitespace validation passed.
- Push succeeded; local and remote commit hashes matched.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all seven changed file paths and the remote feature branch HEAD.
- `main` remains unchanged at `41933812444e915259818679e866fca1680371a3`; Lesson 3.3.3 is not integrated into `main`.

### Files created

- `tests/test_http_request.py`.

### Files modified

- `exercises/api_testing/http_client.py`.
- `exercises/api_testing/dependency_injection_demo.py`.
- `tests/test_http_client.py`.
- `tests/test_http_demo_consumers.py`.

### Compatibility and limitations

- Injected session implementations must support `Session.request`, consistent with the declared `requests.Session` interface; GET-only custom session doubles are no longer sufficient.
- JSON request bodies and CRUD convenience methods are deferred to subsequent lessons.
- Real HTTP CRUD lifecycle verification remains deferred.
- An initial run used an incorrect Python interpreter and encountered a collection `SyntaxError`. Explicit use of the project virtual-environment interpreter resolved the issue; the system interpreter version was not conclusively identified.
- Manual runtime verification was adopted to avoid repeated agent terminal execution problems.

Lesson 3.3.3 is completed, committed, pushed and independently remotely verified on its feature branch. Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

Next lesson: Week 1 — Lesson 3.3.4 — POST and JSON Request Bodies.

## Week 1 — Lesson 3.3.4: POST and JSON Request Bodies

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `1e9f0603527629aef68f488302580d3ebdc4a281`.
- Working tree was clean; local and remote HEAD were identical.
- Python 3.12.1.
- Initial full regression: 807/807 passed in 16.37 seconds.
- Dependency integrity passed.

### RED phase

- Initial collection: 18 tests.
- Initial RED: 16 failed and 2 passed in 0.70 seconds.
- Independent review identified a false-positive invalid-headers case: it matched a `TypeError` raised for an unrelated reason. The validation tests were corrected to assert exception messages.
- Corrected RED: 17 failed and 1 legitimate pass in 0.83 seconds; zero collection errors.
- Existing regression: 807/807 passed in 15.17 seconds.

### Implementation

- Added a keyword-only `json` argument to `HttpClient.request()` and the public `HttpClient.post()` convenience method.
- POST delegates to the generic request execution path.
- Omitted JSON and explicit `None` represent an absent body. Non-`None` payloads are forwarded unchanged, including empty dictionaries, empty lists, `False`, zero and empty strings.
- Requests owns JSON serialization and automatic `Content-Type` handling. Explicit caller headers remain supported.
- Existing validation, timeout handling, transport exceptions, response identity and session lifecycle behavior were preserved.
- No dependencies were added.

### GREEN checkpoint

- Initial JSON regression: 18/18 passed in 0.48 seconds.
- Existing HTTP client and generic request regression: 292/292 passed in 10.45 seconds.
- Intermediate full regression: 825/825 passed in 15.28 seconds.
- Independent implementation source review approved.

### Final coverage

- Added 12 real Requests preparation tests using `Session.send` mocks to prevent network transmission.
- Verified JSON serialization, decoded scalar types, `Content-Type`, `Content-Length`, omitted payloads, custom headers, explicit `Content-Type` and native serialization exceptions.
- Independent test source review approved.
- Final JSON regression: 30/30 passed in 0.47 seconds.

### Final verification

- Full regression: 837/837 passed in 15.40 seconds.
- Failures: 0; errors: 0.
- Added 30 permanent automated regression cases.
- Python compilation passed with exit code 0; dependency integrity and tracked-file Git whitespace validation passed.
- Staged whitespace validation passed.

### Git finalization

- Commit: `a1bbcd882dab5761fd14e1800f1056dd6341f5ea` — “Complete lesson 3.3.4 - POST and JSON request bodies.”
- Branch: `feature/lesson-3.3`.
- Files changed: 4; insertions: 595; deletions: 3.
- Staged whitespace validation passed.
- Push succeeded. Local HEAD, remote-tracking HEAD and `git ls-remote` returned identical commit hashes.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all four changed file paths and the remote feature branch HEAD.
- `main` remains unchanged at `41933812444e915259818679e866fca1680371a3`; this sublesson is not integrated into `main`.

### Files created

- `tests/test_http_json_requests.py`.

### Files modified

- `exercises/api_testing/http_client.py`.

### Lesson learned and limitations

- Exception-type-only assertions can produce false-positive tests when unrelated failures raise the same exception type. Verify specific exception messages when necessary.
- Mocked transport calls verify argument forwarding; real `PreparedRequest` tests verify serialization behavior.
- Explicit `None` does not represent literal JSON `null`.
- Real HTTP CRUD lifecycle verification remains deferred to Lesson 3.3.7.
- PUT, PATCH and DELETE convenience methods remain deferred.

Lesson 3.3.4 is completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

Next lesson: Week 1 — Lesson 3.3.5 — PUT and PATCH Operations.

## Week 1 — Lesson 3.3.5: PUT and PATCH Operations

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `46e7e57cc90b00bffcf616df5615c7a2a53cd9ce`; independently remotely verified.
- Working tree was clean.
- Previous verified full regression: 837/837 passed.
- The previous runtime baseline was reused because the intervening commit modified documentation only.

### RED phase

- Eight tests collected in 0.28 seconds.
- Eight expected `AttributeError` failures in 0.38 seconds, caused by the missing `put()` and `patch()` methods.
- Zero collection errors; production code remained unchanged.

### Implementation

- Added public `HttpClient.put()` and `HttpClient.patch()` methods following the existing `post()` signature.
- Both delegate directly to the generic `request()` method, forwarding endpoint, JSON payload, headers and timeout unchanged.
- Response identity is preserved. Generic request execution remains unchanged.
- No new abstractions or dependencies were added.

### Regression coverage

- Verified correct PUT and PATCH delegation, explicit argument forwarding, optional argument defaults, mocked session dispatch, response identity, payload and header immutability, and closed-client rejection without transport execution.

### Final verification

- Targeted regression: 8/8 passed in 0.43 seconds.
- Full regression: 845/845 passed in 19.47 seconds.
- Failures: 0; errors: 0.
- Added 8 permanent regression cases.
- Independent implementation and test source reviews approved.
- Python compilation passed with exit code 0; dependency integrity and tracked-file whitespace validation passed.
- Staged whitespace validation passed.

### Git finalization

- Commit: `3109450878085967e329c14c4932f03a471586f1` — “Complete lesson 3.3.5 - PUT and PATCH operations.”
- Branch: `feature/lesson-3.3`.
- Files changed: 4; insertions: 307; deletions: 2.
- Staged whitespace validation passed.
- Push succeeded. Local HEAD, remote-tracking HEAD and `git ls-remote` returned identical commit hashes.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all four changed file paths and the remote feature branch HEAD.
- `main` was independently confirmed unchanged at `41933812444e915259818679e866fca1680371a3`; this sublesson is not integrated into `main`.

### Files created

- `tests/test_http_update_requests.py`.

### Files modified

- `exercises/api_testing/http_client.py`.

### Architectural lesson and limitations

- A centralized request execution path lets HTTP convenience methods remain thin wrappers without duplicating transport, serialization, validation or exception handling.
- The DELETE convenience method remains deferred.
- Real HTTP CRUD lifecycle verification remains deferred to Lesson 3.3.7.

Lesson 3.3.5 is completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

Next lesson: Week 1 — Lesson 3.3.6 — DELETE Operations.

## Week 1 — Lesson 3.3.6: DELETE Operations

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `965178dd3dabc0ebc8e2df9d169e053c09c7602c`; independently remotely verified.
- Working tree was clean.
- Previous verified full regression: 845/845 passed.
- The previous runtime baseline was reused because the intervening commit modified documentation only.

### RED phase

- Four tests collected in 0.38 seconds.
- Four expected `AttributeError` failures in 0.38 seconds, all caused by the missing `delete()` method.
- Zero collection errors; production code remained unchanged.

### Implementation

- Added public `HttpClient.delete()` following the existing `get()` signature and delegation pattern.
- Delegates directly to `request()` using `DELETE`, forwarding endpoint, headers and timeout unchanged.
- Returns the original response object.
- Does not introduce a JSON body argument; generic `request()` remains available for APIs that explicitly require DELETE request bodies.
- Existing transport architecture remains unchanged; no new abstractions or dependencies were added.

### Regression coverage

- Verified correct DELETE delegation, optional argument defaults, mocked session dispatch to the correct URL, header and timeout forwarding, absence of a JSON body, header immutability, response identity, and closed-client rejection without transport execution.

### Final verification

- Targeted regression: 4/4 passed in 0.38 seconds.
- Full regression: 849/849 passed in 15.67 seconds.
- Failures: 0; errors: 0.
- Added 4 permanent regression cases.
- Independent implementation and test source reviews approved.
- Python compilation passed with exit code 0; dependency integrity and tracked-file whitespace validation passed.
- Staged whitespace validation passed.

### Files created

- `tests/test_http_delete_requests.py`.

### Files modified

- `exercises/api_testing/http_client.py`.

### Architectural milestone and limitations

- All five public HTTP convenience methods are implemented and locally verified: GET, POST, PUT, PATCH and DELETE.
- Real HTTP CRUD lifecycle verification remains deferred to Lesson 3.3.7.

### Git finalization

- Commit: `a3d7adfc23d89ed1b61dd9201dd0c5a8fb4d2e2c` — “Complete lesson 3.3.6 - DELETE operations.”
- Branch: `feature/lesson-3.3`.
- Files changed: 4; insertions: 244; deletions: 2.
- Staged whitespace validation passed.
- Push succeeded. Local HEAD, remote-tracking HEAD and `git ls-remote` returned identical commit hashes.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all four changed file paths and the remote feature branch HEAD.
- `main` was independently confirmed unchanged at `41933812444e915259818679e866fca1680371a3`; this sublesson is not integrated into `main`.

Lesson 3.3.6 is completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

Next lesson: Week 1 — Lesson 3.3.7 — Complete CRUD Lifecycle Automation.

## Week 1 — Lesson 3.3.7: Complete CRUD Lifecycle Automation

Date: 2026-12-11

Status: Completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `c4e98b98179b81ef3acd1383c89c6cf759e8826a`; independently remotely verified.
- Working tree was clean.
- Previous verified full regression: 849/849 passed.
- Existing HTTP and Flask CRUD infrastructure was independently inspected.

### Implementation

- Created `tests/test_http_crud_integration.py`.
- Reused the existing `HttpClient`, Flask `create_app()`, response processing and assertion utilities.
- Added real HTTP integration over localhost with a function-scoped fresh Flask application and Werkzeug server, dynamic port allocation, disabled environment proxy handling, and bounded connection and read timeouts.
- Used real Requests sessions without mocked transport; no external network access, production code changes or new dependencies.
- No artificial RED phase was required because the production functionality already existed.

### Integration coverage

- Complete CRUD lifecycle, POST non-idempotency, PUT replacement idempotency, PATCH assignment idempotency, repeated DELETE, invalid creation, rejected update state preservation, missing-resource handling for GET/PUT/PATCH/DELETE, unsupported request media type, resource isolation, structured error responses and persisted state verification.
- Added 14 permanent integration test cases.

### Fixture source review and correction

- Independent review identified a potential resource leak if fixture initialization failed before entering the cleanup block.
- Corrected the fixture to protect partial initialization and guarantee server socket cleanup, close a session if `HttpClient` initialization fails, and leave session ownership with `HttpClient` after successful initialization.
- Server shutdown is conditional on successful thread startup. Cleanup uses a bounded thread join and verifies termination.
- All 14 functional scenarios were preserved. The corrected fixture was independently reviewed and approved; partial initialization failure paths were reviewed in source but not exercised through fault injection.

### Final verification

- Initial integration regression: 14/14 passed in 3.05 seconds.
- Final CRUD integration regression: 14/14 passed in 2.98 seconds.
- Existing HTTP integration followed by CRUD integration: 29/29 passed in 4.41 seconds.
- Reverse execution order: 29/29 passed in 3.91 seconds.
- Full regression: 863/863 passed in 17.18 seconds.
- Failures: 0; errors: 0.
- Python compilation and dependency integrity passed.
- Tracked-file and staged whitespace validation passed.

### Files created

- `tests/test_http_crud_integration.py`.

### Production files modified

- None.

### Architectural milestone

- The reusable HTTP client, JSON request handling, Flask CRUD service, response processing and assertion utilities operate together through real HTTP communication.
- Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

### Git finalization

- Commit: `d1a4322a9f530f2a8e7a67b17ddf029b16a018b6` — “Complete lesson 3.3.7 - CRUD lifecycle automation.”
- Branch: `feature/lesson-3.3`.
- Files changed: 3; insertions: 562; deletions: 2.
- Staged whitespace validation passed.
- Push succeeded. Local HEAD, remote-tracking HEAD and `git ls-remote` returned identical commit hashes.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all three changed file paths and the remote feature branch HEAD.
- `main` was independently confirmed unchanged at `41933812444e915259818679e866fca1680371a3`; this sublesson is not integrated into `main`.

Lesson 3.3.7 is completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`. Lesson 3.3 remains in progress; this sublesson is not integrated into `main`.

Next lesson: Week 1 — Lesson 3.3.8 — Regression and Integration Verification.

## Week 1 — Lesson 3.3.8: Regression and Integration Verification

Date: 2026-12-11

Historical pre-merge status (before PR #2): Technical implementation and pre-merge release-readiness verification were completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`; pull request creation, merge and post-merge verification were pending at that checkpoint. Integration was subsequently completed; see the consolidated record below.

### Starting checkpoint

- Branch: `feature/lesson-3.3`.
- Starting commit: `b1e934569c4879e971a1e03d6dd97647f1fe4c08`.
- Main baseline: `41933812444e915259818679e866fca1680371a3`.
- Working tree was clean; the remote feature branch was independently verified.
- Feature branch was 12 commits ahead and 0 behind `main`.
- 14 changed files; 3,363 insertions and 141 deletions.
- Previous verified regression: 863/863 passed.

### Cumulative release-readiness review

- Confirmed that the objectives of Lessons 3.3.1 through 3.3.7 are satisfied.
- Reviewed the centralized HTTP request architecture, all five convenience methods, session ownership and lifecycle, JSON serialization, and transport exception contracts.
- Reviewed Flask CRUD semantics, validation, structured errors, state preservation, resource isolation and idempotency.
- Confirmed reuse of response processing and assertion utilities, no duplicated production transport logic and no unrelated scope expansion.
- No blocking defects were identified.
- Pylance reported zero errors and six unused-variable diagnostics.
- Cumulative branch whitespace validation passed.

### Initial final quality gates

- Full regression: 863/863 passed in 17.88 seconds.
- Python compilation passed with exit code 0.
- Dependency integrity passed.

### Targeted coverage improvement

- Extended the existing generic JSON-forwarding parameterization in `tests/test_http_json_requests.py` to cover DELETE as well as PUT and PATCH.
- Renamed the test function to reflect all three methods; existing assertions were preserved.
- Added exactly one permanent regression case; no production code or dependencies changed.
- Independent diff review approved.

### Final verification

- JSON request regression: 31/31 passed in 0.60 seconds.
- Full regression: 864/864 passed in 16.68 seconds.
- Failures: 0; errors: 0.
- Python compilation and dependency integrity passed.
- Tracked-file whitespace validation passed.
- Staged whitespace validation and cumulative whitespace validation against `main` passed.

### Accepted non-blocking limitations

- The existing HTTP integration fixture uses default environment proxy behavior.
- CRUD fixture partial-initialization failure paths were reviewed but not fault-injected.
- Six unused-variable Pylance diagnostics were left unchanged.
- CI gates will be introduced at the planned CI/CD stage.

### Historical pre-merge milestone

- All eight sublessons are technically completed and independently verified on the feature branch. The branch is ready for pull request preparation.
- At this checkpoint, Lesson 3.3 remained in progress and was not integrated into `main`; the pull request and merge had not yet been completed.
- The next curriculum lesson was held until Lesson 3.3 integration and post-merge verification.

### Git finalization

- Commit: `1ee68bdb12e7bbeec2ef3173b11e2bbf1bf48a6f` — “Complete lesson 3.3.8 - Regression and integration verification.”
- Branch: `feature/lesson-3.3`.
- Files changed: 3; insertions: 131; deletions: 8.
- Staged whitespace validation and cumulative whitespace validation against `main` passed.
- Push succeeded. Local HEAD, remote-tracking HEAD and `git ls-remote` returned identical commit hashes.
- The working tree was clean after the push.
- Independent ChatGPT GitHub verification confirmed the commit, all three changed file paths and the remote feature branch HEAD.
- `main` was independently confirmed unchanged at `41933812444e915259818679e866fca1680371a3`.
- The feature branch is 13 commits ahead and 0 behind `main`, with 14 cumulative changed files.

Historical pre-merge closeout: Lesson 3.3.8 was completed, committed, pushed and independently remotely verified on `feature/lesson-3.3`; Lesson 3.3 integration and feature branch cleanup were pending at that checkpoint. See the integration record below.

Historical pre-merge next action (completed): Lesson 3.3 — Pull request and integration into main.

Historical checkpoint note: The preceding Lesson 3.3 sublesson records describe their status at the time, before Lesson 3.3 was integrated into `main`. Any pending-integration language in those records is historical; the consolidated integration status below is current.

## Lesson 3.3 — Integration Record

Date: 2026-12-11

Status: Lesson 3.3 is fully completed, committed, pushed, merged into `main` and independently verified. All eight sublessons are completed.

Current branch: `main`.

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


## Curriculum benchmarking and professional tooling — 2026-12-11

Decision: supplement the Agentic QA Framework with relevant industry-standard tooling and use current Israeli QA automation curricula as coverage benchmarks. The portfolio remains the primary deliverable; the student has existing QA experience, so entry-level content is revisited only for meaningful gaps.

### Published Israeli curriculum references

Reviewed on 2026-12-11. These public course descriptions establish advertised coverage, not independently verified learning outcomes, course quality, or employer demand.

| Provider and source | Relevant coverage signals |
| --- | --- |
| [HackerU — QA and automation with AI](https://www.hackeru.co.il/course/qa) | Python, browser automation, API exploration, SQL, Jira/Xray, Git, and agent tools. |
| [The Automation College — AI-era QA syllabus](https://automation.co.il/qa-ai-syllabus/) | Requirements analysis, server diagnostics, API exploration, AI product testing, browser and issue-tracker MCP integrations. |
| [John Bryce — Testing Automation](https://www.johnbryce.co.il/catalog/professionals-courses/testing-automation/) | A progressively integrated project rather than isolated demonstrations. |
| [John Bryce — AI-based testing and automation](https://www.johnbryce.co.il/catalog/professionals-courses/%D7%91%D7%93%D7%99%D7%A7%D7%95%D7%AA-%D7%95%D7%90%D7%95%D7%98%D7%95%D7%9E%D7%A6%D7%99%D7%94-%D7%9E%D7%91%D7%95%D7%A1%D7%A1%D7%95%D7%AA-ai/) | Agentic browser testing, AI-assisted maintenance and analysis, synthetic data, CI and performance tools. |
| [IPC — QA automation](https://ipc.co.il/%D7%A7%D7%95%D7%A8%D7%A1-%D7%90%D7%95%D7%98%D7%95%D7%9E%D7%A6%D7%99%D7%94-%D7%91%D7%93%D7%99%D7%A7%D7%95%D7%AA-%D7%AA%D7%95%D7%9B%D7%A0%D7%94/) | Reusable web test architecture, Pytest, API collections, SQL verification and CI integration. |
| [Ness / Elevation — Automation Testing Bootcamp](https://www.ness-tech.co.il/automation-testing) | Networking, DOM, database testing including MongoDB, TDD, cloud browsers, mobile and CI. |
| [SVCollege — QA automation](https://svcollege.co.il/courses/qa-automation/) | Practical testing with Python, Selenium, SQL and Postman. |

### Coverage checkpoints for future lesson planning

| Domain | Knowledge and tool candidates |
| --- | --- |
| API | HTTP, authentication, contract/schema validation, Postman, cURL, OpenAPI/Swagger, representative collection execution. |
| UI | HTML/CSS/DOM, browser DevTools, network diagnostics, locators and waits, Page Object Model, cross-browser tests, traces. |
| Data | SQL joins, transactions, integrity checks, database clients; NoSQL awareness if relevant. |
| Test engineering | Risk-based and exploratory testing, boundary values, requirements traceability, fixture design, reporting, coverage and quality checks. |
| Operations | Logs, environment isolation, containers, CI/CD, failure artifacts, and performance metrics using a selected tool. |
| Test management | Test plans, defect reporting, execution evidence, Jira/Xray or equivalent; avoid requiring paid services. |
| AI and agents | Synthetic data, AI-assisted test design and triage, evaluation of AI outputs and nondeterminism, permission boundaries, human review, deterministic verification and MCP. |
| Optional breadth | Mobile, alternative UI frameworks, cloud browser services, network packet analysis and authorized security testing. |

### Integration rules

Use the core stack deeply; learn complementary tools through a small useful exercise; keep alternatives at familiarity level unless warranted. Prefer free/open-source tools, official documentation and bounded experiments on owned or authorized systems. Avoid duplicated regressions, unapproved dependencies, exhaustive syllabus copying and unnecessary expansion. Before each major lesson, check relevant benchmarks and the AI QA Textbook (https://ai-qa-textbook.lovable.app/en), plus relevant official OpenAI and Anthropic learning materials, selectively. Incorporate only material that advances the portfolio or fills an important professional gap.

Near-term candidate: use the existing Flask service for Postman exploration and a representative collection with safe environment templates and assertions. Keep the reusable Python client and Pytest regression as the primary implementation. This is a planning candidate, not a completed or scheduled lesson.

Documentation-only decision; no lesson, source code, dependency, test count or verified checkpoint is changed.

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

Current branch: `main`.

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

- Selected GAD v2.9.0 as the external application under test.
- Prioritize Practice Pages, Articles and Book Shop.
- Reserve configurable defects for controlled testing and
  future agentic AI evaluation.
- Container running state does not guarantee application readiness.
- HTTP success alone does not establish business-level health.
- Distinguish manifest, configuration and filesystem layer digests.
- Pin external application images by published digest.
- Bind intentionally defective applications to localhost.
- Investigate health endpoint behavior after legitimate
  database mutations before establishing permanent healthchecks.
- Avoid unnecessary port exposure and infrastructure changes.
- Preserve independence of the existing regression suite.
- Prefer adapting existing applications over developing
  unrelated application functionality from scratch.

## Lesson 5.2.2 - Local Deployment and Version Pinning

Date: 2026-12-14

- Declarative, digest-pinned Docker Compose deployment.
- Automated HTTP readiness using native healthchecks.
- Container identity and port ownership must be verified
  alongside endpoint responses.
- Distinguished Docker command exit codes from application
  process exit codes.
- Investigated port allocation failure and recovered
  without unnecessary configuration changes.
- Verified stop/start, restart and complete recreation.
- Container lifecycle is distinct from application data lifecycle.
- Avoid fixed startup sleeps and unnecessary restart policies.
- Document destructive container recreation explicitly.
- Preserve application availability independence for
  existing framework regression tests.

## Lesson 5.2.3 - Application Architecture and Functional Exploration

Date: 2026-12-14

- Established a gray-box architectural and functional model
  of the external application.
- Distinguished declared dependencies from verified behavior.
- Distinguished application version from API specification version.
- Identified preliminary business entity relationships.
- Documented potential anomalies without prematurely
  classifying them as confirmed defects.
- HTTP method alone does not establish operation safety.
- Future agentic execution requires explicit operation permissions.
- Delegated repetitive exploratory browser execution to Codex.
- Retained human review of findings and testing decisions.
- Distinguished application defects from test-induced failures.
- Identified existing Practice Pages for subsequent
  Playwright learning and automation.
- Identified Book Shop Business Requirements as a source
  for requirements-based test design.
- Preserve explicit documentation of unverified scenarios.

## Lesson 5.2.4 - Browser DevTools

Date: 2026-12-14

- Prefer explicit stable automation identifiers where appropriate.
- Locator uniqueness does not guarantee locator stability.
- HTML attributes and live DOM properties may differ.
- Use input_value or to_have_value for current input contents.
- Inspect network requests to understand frontend-backend
  integration and synchronization requirements.
- Verify UI actions against underlying API parameters.
- Distinguish cookies, Local Storage and Session Storage.
- JavaScript cannot inspect HttpOnly cookies.
- Playwright storage_state does not capture Session Storage.
- Distinguish browser JavaScript from Python API execution.
- Collect console messages, page errors, request failures
  and HTTP errors independently.
- HTTP error responses are not transport failures.
- Diagnostic observation windows determine evidence coverage.
- Distinguish experimental errors from application defects.

## Lesson 5.2.5 - Requirements, Risk Analysis and Test Design

Date: 2026-12-14

- Static requirements review is a testing activity.
- Requirement priority and business risk are distinct.
- Apply equivalence partitions and boundary values to input validation.
- Use decision tables for interacting business conditions.
- Test valid, invalid and same-state transition scenarios.
- Numeric role identifiers do not establish bitmask semantics.
- UI restrictions do not establish server-side authorization.
- Prioritize cross-account access and transactional integrity.
- Verify rejected operations do not introduce unintended side effects.
- Distinguish observed implementation from normative requirements.
- Do not silently convert implementation defects into test expectations.
- Maintain requirements traceability independently of test execution.
- Prefer API coverage for detailed business rules and representative
  UI coverage for user journeys and browser-specific behavior.
- Permanent initial test design: tools/gad/TEST_DESIGN.md.

## Lesson 5.2.6 - Test Data Management and Environment Isolation

Date: 2026-12-14

- Browser context isolation does not isolate server-side state.
- Use dedicated disposable environments for destructive tests.
- Verify environment ownership before mutation.
- Restoration response may precede database persistence.
- Use bounded state verification rather than fixed sleeps.
- Distinguish byte equality, logical equality and business state.
- Health endpoints do not establish complete data integrity.
- Select datasets according to scenario preconditions.
- Provision synthetic accounts after restoration.
- Do not reuse authentication state across database resets.
- Main database restoration does not reset all module databases.
- Never expose credentials in diagnostic output.
- Remove only infrastructure owned by the test run.
- Permanent isolation policy: tools/gad/TEST_DATA.md.

## Lesson 5.2.7 - Framework Integration and Initial Smoke Tests

Date: 2026-12-14

- Separate application-specific adapters from generic framework code.
- Reuse HTTP clients and authentication strategies.
- Verify Docker daemon locality and container ownership.
- Bind lifecycle commands to the verified Docker endpoint.
- Fail closed when environment ownership cannot be established.
- Disable automatic retries for destructive GET operations.
- Sanitize native transport exceptions containing sensitive data.
- Separate default regression from external integration tests.
- Use bounded polling for asynchronously provisioned accounts.
- Synchronize browser actions with precise API response predicates.
- Combine backend assertions with web-first UI assertions.
- Verify stale results disappear after negative searches.
- Preserve independent source review and targeted correction gates.

## Lesson 5.2.8 - Integration and Regression Verification

Date: 2026-12-14

- GAD v2.9.0 successfully integrated as an external AUT.
- Default regression remains independent of GAD availability.
- Disposable environments support reproducible integration testing.
- Cross-browser verification covers Chromium, Firefox and WebKit.
- Requirements, risk analysis and test data policies documented.
- Full regression: 2064 passing tests.
- Separate GAD integration inventory: seven tests.
- Preserve planned business-rule coverage and unresolved findings
  for subsequent lessons.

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

- Prefer semantic locators for user-facing behavior and test IDs for
  explicit automation contracts. Use short CSS or relative XPath when
  the scenario depends on DOM structure.
- Role matching uses accessible names. A visually present element can
  be excluded from the accessibility tree, and `include_hidden` does
  not make a hidden match visible. Exact text still normalizes whitespace.
- Scope actions with chaining and `has`, `has_not`, `has_text`, and
  `has_not_text`. Single-element actions are strict, while `count()`
  supports multiple matches. Reordering can change the target of a
  positional locator while a locator keyed to product identity stays stable.
- A locator resolves again after node replacement. An `ElementHandle`
  retains the original node. Restore `data-testid` after changing the
  shared Playwright selector configuration.
- Accelerate Playwright implementation with compact, risk-based
  exercises, existing fixtures, web-first assertions, and targeted
  verification. Keep human review and the established regression gates.
  Prioritize portfolio completion and agentic QA capabilities.
- Reviewed the published John Bryce syllabus and official Playwright
  locator and handle guidance.
  [John Bryce Playwright Fundamentals](https://www.johnbryce.co.il/wp-content/uploads/2024/09/5485-Playwright-Fundamentals-1.pdf)
  [Playwright locators](https://playwright.dev/python/docs/locators)
  [Playwright handles](https://playwright.dev/python/docs/handles)
- All eight locator scenarios passed on each browser engine. The
  Firefox rerun outside the sandbox resolved page-creation crashes
  seen in the initial targeted run. No locator changes were needed.

## Lesson 5.3.2 - Practical GAD Locator Strategies

Date: 2026-12-14

- Home and Book Shop dashboard links include icon text and, on the
  home page, descriptions. Scope each link by its exact child heading
  to avoid matching icon-only sidebar links or descriptive link names.
- Filtered article responses provide the record ID. Use that identity
  to scope the exact title link to its `article-{id}` card and verify
  the destination ID. Use test IDs for the search and sort controls.
- Scope Book Shop interactions to `#books-container .book-card` and
  filter by exact title heading. Wait for the search and sort requests
  and verify the visible order before clicking the selected card. Use
  `#book-details-placeholder` for the resulting heading and cover.
- Follow the Orders sign-in link and verify its return destination.
  Scope the login form by its heading. The credential fields have
  placeholders but no associated labels or test IDs. The checkbox
  and submit control support role and name matching.
- Confirmed accessibility limitation on the pinned GAD build. The
  clickable catalog title is exposed as a heading and cannot receive
  focus directly. Alternative keyboard paths were outside the check.
  Existing business-rule hypotheses remain unverified.
- Kept the accelerated approach through one new catalog scenario and
  extensions of the existing guest smoke tests. The suite reuses the
  disposable environment and keeps default regression independent of GAD.
- All four browser scenarios passed on Chromium, Firefox, and WebKit.
  The full targeted GAD matrix passed 16/16, including four cases run once.

## Lesson 5.3.3 - Integration and Regression Verification

Date: 2026-12-14

- Completed accelerated locator strategy implementation.
- Prefer semantic and identity-based element identification.
- Treat ambiguous element matches as explicit failures.
- Use scoped selectors and precise response synchronization.
- Preserve separation between UI/API consistency and
  independent business-rule validation.
- Full regression: 2072 passing tests.
- Separate GAD integration inventory: eight tests.
- Combined unique inventory: 2080 tests.
- No outstanding blocking implementation findings.
- Portfolio completion and agentic QA remain the priorities.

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

- Use `fill()` and `clear()` for text changes. Use `press()` for a
  shortcut and `press_sequentially()` when the application observes
  individual key events. Verify the resulting value or preview.
- Scope checkbox, radio, select, hover, and pointer actions to the
  intended controls. Verify status changes as well as control state.
- Actionability is specific to the action. Click checks visibility,
  stability, enabled state, and whether the target receives pointer
  events. Fill waits for an editable field. A trial click checks
  readiness without clicking. A forced click can land on an overlay.
- A one-time text read captures a snapshot. Web-first assertions retry
  for the desired result. Use explicit locator wait states to separate
  attachment from visibility and hiding from removal. Failed actions
  or waits raise Playwright `TimeoutError`; a timed-out `expect()`
  raises `AssertionError`.
- Verify business outcomes independently of completed actions. The
  offline reservation click was recorded, and the application still
  rejected the reservation without creating a confirmation.
- Continue accelerated development with offline fixtures, risk-based
  checks, and targeted verification. Portfolio completion and future
  agentic QA remain the priorities. Preserve existing regression gates.
- Reviewed the published John Bryce syllabus and official Playwright
  guidance on actionability and input.
  [John Bryce Playwright Fundamentals](https://www.johnbryce.co.il/catalog/professionals-courses/playwright-fundamentals/)
  [Playwright actionability](https://playwright.dev/python/docs/actionability)
  [Playwright actions](https://playwright.dev/python/docs/input)

## Lesson 5.4.2 - Practical GAD Interactions and Synchronization

Date: 2026-12-14

- In the disposable v2.9.0 instance, wait for the registration form's
  dynamically loaded avatar selection before submitting. Match the
  same-origin registration POST by its synthetic email and surname.
  Check HTTP status and the resulting message and submit-button state.
- A completed duplicate-registration click returns HTTP 409 and leaves
  the form available for correction. Verify the same user ID via an
  independent API read and compare the full database fingerprint before
  and after the rejected submission to detect unintended writes.
- Match article pagination requests by page, page size, and sort.
  Verify the rendered page indicator and ordered titles separately from
  the response. Check that adjacent pages have distinct record IDs and
  that returning restores the first page's titles.
- These checks cover synchronization and the observed workflows. API
  results used to compare rendered titles do not provide an independent
  oracle for every backend ordering rule.
- Reuse existing disposable fixtures, keep account creation synthetic,
  and restore the verified default dataset when the test ends. Keep
  default regression independent of GAD and defer auth architecture.

### Confirmed GAD defect

- The successful registration response echoes the submitted password.
  Verified equality against a generated synthetic password in a
  disposable instance. No password or complete response was logged.
  The regression checks only the returned record ID.

### Verification observations

- The initial registration check assumed a missing filtered user returned
  HTTP 200 with an empty list. GAD returned HTTP 404, so the test now
  records the pre-registration database hash and reads the record after creation.
- An initial WebKit run timed out waiting for the existing filtered
  article response. The search test now waits for an unfiltered result
  before submitting the query. The timeout's exact cause remains unconfirmed.
- The final GAD matrix passed 22/22 in 83.44 seconds across Chromium,
  Firefox, and WebKit. Disposable cleanup and the development baseline
  comparison passed.

## Lesson 5.4.3 - Integration and Regression Verification

Date: 2026-12-14

- Completed accelerated browser actions and synchronization.
- Distinguish actionability, execution and business outcomes.
- Avoid automatic forced actions and arbitrary recovery.
- Prefer web-first assertions and precise response matching.
- Verify rejected operations using independent state checks.
- Preserve the confirmed GAD password exposure finding for
  future agentic defect reporting.
- Full regression: 2079 passing tests.
- Separate GAD integration inventory: ten tests.
- Combined unique inventory: 2089 tests.
- No outstanding blocking framework findings.
- Portfolio completion and agentic QA remain the priorities.

## Navigation Timeout Recovery - Corrective Checkpoint

Date: 2026-12-14

- A navigation timeout does not guarantee cancellation
  of the pending browser navigation.
- Reusing the affected page can introduce a navigation race.
- Recover using a replacement page in the existing context
  when page-level recovery cannot be guaranteed.
- Preserve failure evidence rather than hiding instability
  through retries or increased timeouts.
- Recovery verification: 9/9.
- Navigation matrix: 30/30.
- Full regression: 2079/2079.
- Relevant to future agentic browser execution and recovery.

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

- Register dialog handlers before triggering browser actions.
- Resolve dialogs using accept or dismiss.
- Verify dialog metadata and resulting application state.
- Use frame_locator to scope actions to the correct document.
- Verify unrelated documents remain unchanged.
- Reuse existing popup lifecycle coverage.
- Nested and cross-origin frames remain outside current scope.
- Cross-browser verification: 9/9.
- Manual implementation without Codex.

## Lesson 5.5.2 - Uploads, Downloads and Drag-and-Drop

Date: 2026-12-14

- Use set_input_files for direct file input interactions.
- Register file chooser and download expectations before
  triggering their corresponding browser actions.
- Validate file content rather than filename alone.
- Use synthetic payloads and isolated temporary paths.
- Verify downloaded bytes against expected content.
- Verify drag-and-drop through resulting business state.
- Cross-browser verification: 12/12.
- Manual implementation without Codex.

## Lesson 5.5.3 - Practical GAD Advanced Interactions

Date: 2026-12-14

- Profile self-deletion checks the native confirmation, preserves the
  account and database fingerprint on dismissal, and verifies account
  removal and return to login on acceptance.
- Article import rejects a non-JSON file selected through the chooser
  without creating an article or changing the database fingerprint.
  Dropping synthetic JSON creates an article with the expected author
  and content. The JSON export matches the independently read article.
- The Tools page opens local Swagger UI in a new tab. Its iframe
  executes a same-origin article lookup and renders the expected
  response while leaving the original tab on Tools.
- With the local HTTP guard active, WebKit could not submit the login
  form or load the Welcome page scripts. Test setup uses GAD's login
  handler through the browser context's request client. The profile
  page provides the self-deletion control.
- The separate Files upload workflow is disabled by default. Book Shop
  cover submission and BugHatch board transitions were outside the
  exercised roles and workflows. External links and practice pages
  were excluded.
- The known registration password exposure remains. No additional
  application defect was confirmed in the exercised workflows.
- An initial failure snapshot exposed disposable synthetic
  passwords. Login setup was changed to use the browser
  context's request client rather than the login form.
- Complete credential redaction across failure diagnostics
  has not been established.
- Future reporting, tracing and agentic execution must
  prevent credential exposure in diagnostic artifacts.
- The WebKit login limitation remains unresolved.
  API-assisted authentication does not verify the login UI.

## Lesson 5.5.4 - Integration and Regression Verification

Date: 2026-12-14

- Completed advanced browser interactions.
- Covered dialogs, iframes, file selection, downloads,
  drag-and-drop and practical GAD workflows.
- Verified business outcomes and rejected operation state.
- Reused existing popup and disposable environment fixtures.
- Preserved known security and compatibility limitations.
- Full regression: 2086/2086.
- Combined inventory: 2099 unique tests.
- Two implementation sublessons completed manually.
- One Codex implementation task completed.
- No outstanding blocking framework findings.

Next major lesson: Page Object Model and test architecture.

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

- Before the refactor, both article search tests owned navigation,
  locators, and response waits. `ArticlesPage` now composes a caller-owned
  Playwright `Page` and centralizes those interactions. Fixtures still
  own disposable GAD and browser context lifecycles.
- `goto()` opens the list directly. `open_from_home()` uses the real
  home-page link and checks the list URL. `search(query)` returns the
  matched Playwright `Response`. `article_card()` and `article_link()`
  return locators for assertions and actions in the tests.
- The shared GET matcher still requires HTTP 200, the request method,
  scheme, host and port, exact path, and one matching value per requested
  query key. Additional query keys are allowed.
- The tests retain the initial visibility checks and explicit assertions
  about the search payload, rendered results, and destination article.
  A matched response synchronizes the network request. Rendering is
  checked separately with Playwright assertions.
- The page object covers the article list and search. Pagination, Book
  Shop, and article detail interactions remain in their existing tests.
  The exercise introduces one concrete page class using composition.
- The official guide and Israeli curricula describe POM alongside locator
  reuse and test structure. This exercise applies it to the existing GAD
  flows with the current Playwright and Pytest setup.
  [Playwright Python page object models](https://playwright.dev/python/docs/pom)
  [John Bryce QA and automation program](https://edu.matrix.co.il/qa/qa-automation-ai-course/)
  [Automation College QA and automation syllabus](https://automation.co.il/courses/qa-ai-course-lp/)

## Lesson 5.6.2 - Reusable Components and Workflows

Date: 2026-12-14

- Articles and Books share `search-input`, `search-button`, and the
  same GET response contract with a `q` parameter. Both page objects
  compose `SearchControls` and supply their own API path.
- `BooksPage` owns catalog navigation and selectors. It waits for the
  matching query and ascending title sort or the selected book's exact
  details endpoint. Tests check the independently sorted titles, selected
  card identity, and rendered detail heading and image.
- Pagination stays in `ArticlesPage` because it has one consumer.
  Page-size selection matches page 1. Next and Previous match the
  expected page and size supplied by the test, with the article list's
  date-descending order. Initial counts, distinct article IDs, and
  restored titles remain explicit test assertions.
- Page objects accept a fixture-owned `Page` and return native Playwright
  responses and locators. The response matcher and the existing
  `ArticlesPage` interface retain their behavior.

## Lesson 5.6.3 - Practical Workflow Refactoring

Date: 2026-12-14

- `RegistrationPage` serves both registration coverage and authenticated
  setup through the existing `register_user` callable. It waits for the
  avatar before filling the password and matches the exact POST URL,
  email, and surname for both registration outcomes.
- `ArticleImportPage` contains chooser and drop interactions and import
  controls. `ArticleDetailPage` gives both article workflows the same
  content locators and detail URL pattern, and handles JSON download
  synchronization. Tests own payloads, destination files, and assertions.
- Account deletion and Swagger stay inline. Each has a single caller,
  and the dialog decisions, popup, iframe, and response observations
  are central to what those scenarios verify.
- Fixtures retain lifecycle and the WebKit login workaround. Tests and
  fixtures retain independent API reads, database fingerprints, and
  dataset restoration. GAD can echo the password in its registration
  response. Complete credential redaction remains unverified.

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

- Pinned GAD served the login form over HTTP with a valid, enabled POST
  to `/process_login`. Its login response includes CSP
  `upgrade-insecure-requests`. Chromium sent the POST over HTTP and
  received 302, then `/welcome` returned 200. WebKit requested HTTPS
  for the POST and login scripts. The HTTP-only guard blocked those
  requests, leaving WebKit on the login page without a POST response.
- The authenticated fixture uses GAD's login POST through the browser
  context request client on all engines. The probe received 302 and a
  working welcome page in WebKit. This setup covers authenticated
  behavior while the native WebKit form remains inaccessible under the
  local HTTP policy.
- Guest, authenticated, anonymous control, and restored contexts share
  the local-only guard. Service workers and WebSockets stay blocked.
  The authenticated fixture closes its context before restoring the seed.
- The in-memory snapshot restored the synthetic identity. An independent
  anonymous context redirected to login. Logout cleared all seven auth
  cookies in the restored context, and that context became anonymous.
- The same pre-logout bearer still received HTTP 200 from an independent
  `/api/login` request, and the saved state still restored browser access.
  This confirms a logout revocation gap in pinned GAD. The test records
  current behavior and does not establish token lifetime.
- The registration password echo remains a known GAD defect. No auth
  snapshots are written to disk. Authentication assertions avoid dumping
  cookies, response headers, or tokens. Complete credential redaction
  remains unverified.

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

## Lesson 5.8.3 - Practical GAD Network Testing and Debugging

Date: 2026-12-14

- The pinned article search requests `/api/articles` with `q`, page,
  limit and date sort parameters. Its success contract is an article
  array with `X-Total-Count` for pagination. The controlled response
  exercised the real title and body preview rendering.
- GAD parses a 503 error object as article data without checking
  `response.ok`. Rendering throws a `TypeError`. An aborted fetch also
  rejects without a catch in the search flow. Both leave the previous
  results on screen with no error alert or empty-results indicator.
- The 503 request completed and produced an HTTP response. The abort
  emitted `requestfailed` and produced no HTTP response. The two fault
  tests characterize the pinned behavior, including its missing feedback.
- WebKit reports a generic unhandled rejection through Playwright's
  `pageerror`. The browser's `unhandledrejection` event exposes the
  underlying `TypeError`, which the tests observe on all three engines.
- Removing interception and submitting the same search again restored
  genuine results on the same page for both faults. The mock did not
  add a persisted article or change the disposable database fingerprint.
- Interception is scoped to the exact disposable HTTP origin, endpoint,
  method and query parameters. Other traffic follows the existing guard.

## Lesson 6.2.1 - Execution Settings Contract and Typed Model

`ProfileExecutionSettings.from_configuration(configuration)` reads the
dictionary returned by the existing loader and copies the selected environment,
browser preferences, and requested parallelism into a frozen settings object.
`BrowserSettings` stores an ordered tuple of browser names, a headless flag,
and an integer timeout in milliseconds. The current YAML schema supplies one
browser. `QA_TIMEOUT` is converted from seconds by the environment adapter
before the model is built.

Inspect the staging profile to see the ownership boundary in practice.
`requested_parallel` is true and `requested_max_workers` is four.
`DefaultSuiteExecution()` represents sequential execution with zero xdist
workers. Only an explicitly selected positive worker count represents xdist
execution, including a single worker. Constructing either object starts no
workers or browsers.

The model copies only execution settings. Credentials still use the credential
loader, and GAD resource and execution guards remain fixture-owned. Existing
HTTP, database, CSV, and pytest consumers still use their current entry points.
CLI, browser and fixture integration, and safe diagnostic projection belong to
later sublessons.

## Lesson 6.2.2 - Configuration Precedence and CLI Integration

The root pytest entry point registers `--qa-profile` and `--qa-env-file` for
both the default and explicit GAD suites. Profile selection is opt-in. A custom
dotenv path requires a selected profile and an existing file. Help displays
the options without resolving a profile. Collection-only runs validate a
selected profile before collecting tests.

`resolve_profile_settings(..., runtime_overrides=...)` forwards explicit
programmatic overrides to the existing loader. The layers remain base YAML,
environment YAML, dotenv, process environment, then runtime overrides.
For example, a process value of `QA_TIMEOUT=22` resolves to 22000 ms.
An explicit runtime value of `browser.timeout=333` resolves to 333 ms.
Omitting an override preserves the lower-layer value.

`get_profile_settings(config)` returns the frozen profile stored on that
pytest process or `None` without opt-in. Each xdist process resolves once
from its available inputs. A profile expresses requested settings. It neither
starts workers nor changes browser selection, headed mode, fixture behavior,
or GAD ownership rules. The existing CSV CLI, HTTP and database consumers,
and credential resolution retain their existing paths. Browser-option
mapping and application follow in Lesson 6.2.3.

## Lesson 6.2.3 - Browser Configuration Integration

`get_profile_settings(config)` returns the requested settings.
`get_effective_browser_settings(config)` returns the frozen
`BrowserSettings` after applying runtime browser and headed options. A
profile supplies one browser. Explicit `--browser` values from pytest's
normal argument sources replace that selection before collection. The
pinned plugin uses an empty list when omitted and preserves ordered
duplicates as separate parametrized cases. The profile's headless setting
controls launches unless `--headed` or an explicit per-launch override
applies.

The plugin context factory retains its lifecycle and applies the resolved
timeout to pages created inside each managed context. Playwright Python
shares the context timeout with its API request client, so setting it per
page keeps API requests and context-wide waits on their existing budgets.
Page operations and navigation use the profile value in milliseconds.
Explicit per-operation timeouts and later page-specific settings still
take precedence. Assertions retain their own timeouts. GAD applies the
same page policy and retains loopback routing, blocked service workers and
WebSockets, in-memory state, and normal teardown. The explicit browser
lifecycle and standalone YAML configuration exercises remain independent.

An explicitly distributed run now resolves the profile in the controller
and transports only typed requested and effective settings. Workers
validate and use that snapshot before collecting, even when local
configuration inputs differ. Profile parallelism still does not select
xdist workers. Fixture safety integration and safe diagnostic projection
remain separate sublessons.

## Lesson 6.2.4 - Fixture Safety and Configuration Isolation

`get_default_suite_execution(config)` exposes local execution after
collection or the initial worker pool supplied by xdist. It does not
interpret `-n`, `--tx`, or profile worker hints. In xdist 3.9,
`-n auto` and `-n logical` resolve through xdist's own worker-count logic,
including applicable caps. A positive `-n` can select distribution despite
`--dist no`. With `-n 0` or collection-only, no workers execute tests.

The xdist controller checks the final collected node IDs before scheduling.
Any selected GAD item makes the distributed invocation a usage error.
Directory, individual-item, and mixed-suite selections follow the same rule.
Items deselected before scheduling do not block the remaining default suite.
The GAD fixture retains its own worker rejection, and serial browser matrices
remain valid.

Tests exercise the local API and SQLite fixtures with a production profile,
conflicting dotenv and environment values, proxy settings, and synthetic
credentials. Fixture-owned HTTP clients stay on generated loopback addresses
without inheriting proxies or netrc. Private SQLite fixtures keep their own
paths. GAD retains its Compose-pinned image and platform and its existing
Docker, port, browser context, and dataset ownership controls. The browser
snapshot still carries only typed profile and browser settings.

The lesson introduces no diagnostic capture. GAD's directly created contexts
still bypass the Playwright plugin's context artifact hooks. Existing plugin
capture flags and GAD's password-bearing registration response remain
separate diagnostic concerns for ARCH-001 and ARCH-002 in Lessons 6.7 and 6.8.
Partial provisioning and combined cleanup failure handling remain in Lesson
6.3.

## Lesson 6.2.5 - Safe Effective Settings Projection

`get_safe_effective_settings(pytestconfig)` builds a fresh dictionary from
the existing typed settings. Its complete schema is `profile`,
`browser_defaults` with `browsers`, `headless`, and `page_timeout_ms`, and
`execution` with `mode` and `initial_worker_count`. The
[README](README.md#safe-settings-projection) includes a JSON example.

Profile-aware defaults become available when the profile is resolved.
Ordered browser selections can include duplicates. A no-profile run has
`null` for the profile and its browser defaults. Execution is `null`
before establishment, then records sequential mode after local collection
or the initial xdist worker pool. Compare a staging profile's requested
parallelism with a sequential projection to see the boundary. The
projection describes established settings and neither measures live worker
concurrency nor observes actual browser launches.

Only validated typed values enter this projection. Synthetic sentinels in
credential references, environment inputs, URLs, and paths stay outside the
projected values, JSON, and errors. The same established settings produce the
same projection on the xdist controller and workers. The getter does not
publish metadata or make other diagnostics safe. Lessons 6.7 and 6.8 own
diagnostic and artifact handling.

## Chapter 7 - Curriculum and Architecture Planning

Date: 2026-12-16.

### Curriculum decisions

- Avoid repeating previously verified Docker fundamentals.
- Focus on QA runner reproducibility, portability and isolation.
- Preserve existing native execution interfaces.
- Prefer a version-compatible Playwright environment.
- Retain pinned dependencies unless changes are justified.
- Qualify containerized default regression independently.
- Keep containerized GAD conditional on safe architecture.
- Preserve sequential GAD and resource ownership contracts.
- Evaluate non-root execution and browser sandbox compatibility.
- Preserve approved reporting and artifact security.
- Evaluate image vulnerability scanning before CI integration.
- Distinguish reproducibility from byte-identical image builds.
- Qualify platform-specific behavior rather than hiding it.
- Defer actual GitHub Actions implementation to Chapter 8.

### Professional tooling

Core:
Docker Engine, Docker Compose, BuildKit and Playwright.

Complementary:
Trivy, subject to selection and verification.

Familiarity:
Container registries, Testcontainers and alternative
container orchestration approaches.

Not required:
Kubernetes, Helm, Argo CD and GitOps writeback.

### External reference review

The Automation College curriculum supports continued
Python, Playwright, AI and automated CI integration.

Official Docker guidance supports build optimization,
dependency-layer caching and secure secret handling.

Official Playwright guidance requires compatibility
between installed packages and browser image versions.

Trivy documentation supports image vulnerability
and dependency inspection.

References:

- https://automation.co.il/qa-ai-syllabus/
- https://docs.docker.com/build/building/best-practices/
- https://docs.docker.com/build/cache/optimize/
- https://docs.docker.com/build/building/secrets/
- https://playwright.dev/python/docs/docker
- https://trivy.dev/docs/latest/

External curricula remain coverage benchmarks,
not evidence of completed learning.

### Cross-repository reuse

The existing DevOps Dockerfile provides a reference
for dependency-layer ordering.

Its Alpine base image is not automatically suitable
for the QA runner's browser requirements.

The DevOps repository remains a read-only reference.

### Learning and implementation methodology

Retain interactive exploration, controlled failures,
selected student-written exercises and architecture
explanations for core QA and Docker technologies.

Use existing framework components before introducing
new abstractions.

Preserve mandatory integration and security gates.
Avoid unnecessary test duplication and administrative
overhead.

Formal knowledge assessments remain deferred.

Detailed curriculum: docs/chapter-7-plan.md.

Chapter 7 implementation has not started.

## Lesson 7.1.2 - Containers, Images, Layers and Isolation

Date: 2026-12-17.

The pinned GAD image contains 12 filesystem layers.

A dedicated experimental container executed Node.js
instead of the GAD application. It used network mode
none, no mounts and no privileged mode.

The initial execution created a file in /tmp and
completed with exit code 0. Docker diff identified
the writable-layer changes.

Restarting the same container preserved the file.
Exclusive file creation failed with EEXIST and
container exit code 1.

A fresh container from the same image did not contain
the file and completed with exit code 0.

The fresh container observed PID 1 and only the
loopback network interface.

The experiment demonstrates the distinction between
image identity, container lifecycle, writable-layer
persistence and fresh execution environments.

An accidental concatenation of Docker CLI commands
produced exit code 125. This was an invocation
failure, not a container process failure.

Container isolation does not automatically establish
CPU or memory limits. Resource-budget qualification
remains planned for Lesson 7.5.2.

Both experimental containers were removed.
Image identity and layer count remained unchanged.
The development GAD container was not modified.

## Lesson 7.1.3 - Host-based versus Containerized QA Execution

Date: 2026-12-17.

Native execution remains supported for local development,
debugging and existing regression interfaces.

Containerized execution will provide a controlled Linux
runtime with compatible Python, pinned dependencies,
browser binaries and system libraries.

The initial runner scope is the Docker-independent
default regression. Containerized GAD remains conditional
on separate networking and ownership qualification.

Host and container loopback addresses belong to different
network namespaces. Existing GAD endpoint restrictions
must not be weakened to enable containerized execution.

The runner must preserve existing configuration,
resource management, process exit status and secure
reporting contracts.

### Windows comparison baseline

- Windows AMD64 with active Python virtual environment.
- Python 3.12.1.
- Playwright 1.65.3.
- Pytest 9.1.0.
- Chromium, Firefox and WebKit executable paths verified
  to reference existing files.
- Browser launch was not repeated during this inventory.

Targeted report storage and retention regression:
67 passed, 5 skipped in 7.30 seconds.

Documented skips:

- Directory symlinks unavailable: 2.
- POSIX file and directory modes: 1.
- POSIX descriptor-relative publication: 1.
- File symlinks unavailable: 1.

Linux qualification must reconcile platform-specific
results rather than require identical pass and skip counts.

Native Linux and containerized runner execution remain
unqualified. Windows junction handling and POSIX security
behavior require their applicable platform evidence.

No runner image has been selected or built.

## Chapter 8 - Curriculum and Architecture Planning

Date: 2026-12-18.

- Seven lessons and 36 sublessons approved.
- GitHub Actions is the selected CI/CD platform.
- Qualified CI will automate applicable mandatory
  regression gates.
- Preserve native development and targeted local testing.
- Independently qualify hosted, container and GAD execution.
- Preserve safe reporting, security and resource ownership.
- Reuse applicable DevOps pipeline patterns read-only.
- Apply the risk-based regression policy.
- Formal knowledge assessments remain deferred.

Detailed curriculum: docs/chapter-8-plan.md.

## Chapter 9 - Curriculum and Architecture Planning

Date: 2026-12-19.

The approved curriculum introduces an agentic orchestration
layer above the existing qualified QA framework.

The user-supplied TESPECT reference diagram informed
the following architectural concepts:

- State-driven STLC.
- Requirement clarification gates.
- Risk-based planning and negative scenario design.
- Requirement-to-test traceability.
- Controlled test execution.
- Evidence-based failure classification.
- Feedback loops and closure reporting.

The implementation will additionally represent insufficient
evidence as an explicit classification.

LLMs will propose and interpret actions. Deterministic
framework components will enforce permissions, workflow
gates and actual execution outcomes.

Provider selection and orchestration dependencies remain
subject to architectural evaluation.

The existing GAD search failure is a candidate practical
evaluation scenario, subject to independent reproduction.

MCP and final portfolio integration remain assigned to
Chapter 10.

Eight lessons and 40 sublessons approved.

Formal knowledge assessment remains deferred.
No coding-agent invocation required for planning.

Detailed curriculum: docs/chapter-9-plan.md.

## Lesson 9.1.2 - LLMs, Agents, Workflows, Tools and Orchestration

Date: 2026-12-19.

An LLM produces proposed actions and interpretations.
An agent uses observations and tools to pursue an objective.
A workflow defines permitted stages and transitions.
An orchestrator enforces permissions, budgets and termination.

The existing QA framework remains responsible for actual
test execution and authoritative test results.

### Conceptual agent loop

1. Receive a QA objective.
2. Propose an action.
3. Validate the action against deterministic policy.
4. Execute an approved tool.
5. Observe the result.
6. Continue, pause or terminate within the execution budget.

### Controlled experiment

A temporary Python experiment used a deterministic model
substitute and simulated tool responses.

Three scenarios were verified:

- Passing test: execute, observe and finish.
- Failed test: execute, investigate and finish with
  insufficient evidence classification.
- Unauthorized shell action: rejected before execution.

Workflow completion does not establish test success.
Investigation does not automatically establish root cause.

The experiment demonstrated the conceptual agent loop.
It did not qualify actual LLM integration, real tool
execution, production authorization or budget exhaustion.

No external API calls or tokens consumed.
No permanent experiment files or runtime changes.
