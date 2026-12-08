# Course State

## Course

Modern QA Automation and Agentic Engineering

Start date: 2026-12-04

Current stage: Week 1, Lesson 2.8.6 — Completed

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

## Last verified test result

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

## Next lesson

Week 1 — Lessons 2.8.7 and 2.8.8: targeted coverage-gap review (pending).

- 2.8.7 — Configuration validation and defaults: review existing YAML, environment-variable and unified-loader coverage; implement only meaningful missing behavior or regression coverage.
- 2.8.8 — Configuration precedence and environment selection: review the existing five-layer precedence, explicit environment selection and isolation contracts; address only meaningful gaps.
- 2.8.9 — Practical data-driven automation framework: proceed with the full practical implementation after the gap review.

Review the documented differences between environment-adapter and YAML/runtime numeric constraints, default handling and environment selection before deciding whether any implementation changes are needed. Record the review outcome and any deliberately deferred limitations; do not mark a lesson complete before verification.

Curriculum decision agreed on 2026-12-08: avoid repeating verified material or significantly expanding foundational lessons. Prioritize reusable portfolio components and progress toward real REST API and UI automation, professional framework architecture, SQL, Docker/CI/CD, and controlled agentic execution with MCP. Introduce advanced Python topics when needed for practical work. Maintain regression, documentation and Git verification discipline.

No work on Lessons 2.8.7–2.8.9 has been started.

## Repository

https://github.com/yevgenylevin/agentic-qa-framework

## Course scope

Python, Pytest, Playwright, REST API, SQL, agentic AI, MCP, Docker, CI/CD and GitHub.
