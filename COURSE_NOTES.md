# Course Notes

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