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