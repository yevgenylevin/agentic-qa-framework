# Agentic QA Framework

A Python-based QA automation and agentic engineering portfolio that combines
repeatable software tests with a controlled, local Model Context Protocol (MCP)
workflow. It demonstrates how QA can move from requirements and risk analysis
to authorized execution, validated evidence, defect triage and reviewed closure
without allowing a model to override test results or security policy.

Built for technical review and learning, not production deployment.
The runnable examples use deterministic scripted model responses; no paid AI
service, API key or private repository is required.

## What it demonstrates

| Capability | Implementation |
| --- | --- |
| UI and cross-layer testing | Playwright, page objects, browser/session isolation, API-driven preparation and independent backend checks. |
| REST API and contract testing | Local Flask inventory API, OpenAPI validation, data-driven tests, authentication, idempotency and controlled HTTP failures. |
| Database testing | SQLite transactions, reusable database client and API-to-database reconciliation. |
| Test infrastructure | Pytest fixtures, sequential/parallel default regression, safe diagnostic events, validated reports and owned resource cleanup. |
| CI/CD | GitHub Actions native, container, sequential GAD and optional MCP jobs; separate strict image security decision. |
| Agentic QA | Typed requirements/risk/scenario proposals, state-driven STLC, reviewed coverage, execution authorization, budgets, triage and closure recommendations. |
| MCP | Pinned local SDK, independent stdio fixture client and application-bound workflow tools with bounded results. |

**Core stack:** Python 3.12, Pytest, Playwright, requests, Flask, SQLite,
Pydantic, Docker, GitHub Actions and MCP 2.4.0 (optional).

## Architecture

```mermaid
flowchart TD
    Consumer["Capstone SDK client (in-process)"] --> Bridge["Restricted MCP workflow bridge"]
    Operator["Trusted local operator"] --> Session["State-driven STLC session"]
    Bridge --> Session
    Session --> Model["Provider interface / scripted model"]
    Model --> Session
    Session --> Adapter["Pytest adapter: scope, grant, budget"]
    Operator --> Grant["Separate scoped execution grant"]
    Grant --> Adapter
    Adapter --> Registry["Fixed registry argument mapping"]
    Registry --> Runner["Fixed-profile native pytest"]
    Runner --> Reports["Private validated run evidence"]
    Reports --> Adapter
    Adapter --> Session
    Session --> Closure["Reviewed triage and closure"]
```

Model output is a proposal, not execution permission. The trusted host owns
reviews and grants. Existing test infrastructure determines actual outcomes;
the MCP boundary exposes scoped observations rather than raw reports.

The read-only standalone MCP fixture is separate from the application-owned
workflow shown above. See [MCP architecture](docs/mcp-qa-architecture.md)
and [workflow integration](docs/mcp-workflow-integration.md).

## Quickstart

Use a fresh checkout on Windows 11 AMD64 or Ubuntu 24.04 with Python 3.12,
Git and a local filesystem. Install dependencies into a dedicated virtual
environment. Docker and npm are **not required** for the default regression.

### Windows (PowerShell)

```powershell
git clone https://github.com/yevgenylevin/agentic-qa-framework.git
cd agentic-qa-framework
py -3.12 -m venv .venv
$qaPython = '.\.venv\Scripts\python.exe'
& $qaPython -m pip install -r requirements.txt
& $qaPython -m pip check
& $qaPython -m playwright install chromium firefox webkit
& $qaPython -m pytest tests/test_item_pagination.py -q -n 0
```

### Ubuntu 24.04 (Bash)

```bash
git clone https://github.com/yevgenylevin/agentic-qa-framework.git
cd agentic-qa-framework
python3.12 -m venv .venv
qa_python=.venv/bin/python
"$qa_python" -m pip install -r requirements.txt
"$qa_python" -m pip check
"$qa_python" -m playwright install --with-deps chromium firefox webkit
"$qa_python" -m pytest tests/test_item_pagination.py -q -n 0
```

The first run exercises real local inventory pagination tests. Stop and
investigate any nonzero exit; passing tests are not inferred from missing output.
For OS/browser prerequisites and WSL2 setup see
[environment provisioning](docs/environment-provisioning.md).
Independent Windows fresh-checkout verification on 2026-12-21 passed
50 pagination tests, 59 optional MCP tests, fixture discovery/denial and
all three scripted capstone modes. See [usability evidence](docs/reviewer-demo.md#fresh-checkout-verification-evidence).

### Regression

From the repository root, use the same interpreter as in the quickstart:

```powershell
& $qaPython -m pytest -q -n 0
& $qaPython -m pytest -q -n 2 --dist load
```

On Linux, replace `& $qaPython` with `"$qa_python"`.

The first is the default sequential regression; the second is optional
local parallel execution. Use sequential mode for the separate GAD suite.
Keep raw diagnostics, authenticated browser state and generated reports private.

## MCP and agentic QA demonstration

Create a separate optional environment. On Windows:

```powershell
$mcpEnv = Join-Path $env:TEMP ('qa-mcp-' + [guid]::NewGuid().ToString('N'))
py -3.12 -m venv $mcpEnv
$mcpPy = Join-Path $mcpEnv 'Scripts\python.exe'
& $mcpPy -m pip install --only-binary=:all: -r requirements-mcp.txt
& $mcpPy -m pip check
& $mcpPy -m exercises.agentic_qa.mcp_client
& $mcpPy -m pytest integration_tests/mcp -q -n 0
```

On Linux, create a separate virtual environment outside the checkout and use
its `bin/python` interpreter with the same module arguments.
The client discovers the local stdio fixture, reads bounded synthetic
status/resources and demonstrates execution denial. It does not start pytest.

The inventory pagination capstone uses the same MCP SDK and controlled
workflow, with scripted model proposals and separate local review decisions.

```powershell
& $mcpPy -m exercises.agentic_qa.mcp_capstone
& $mcpPy -m exercises.agentic_qa.mcp_capstone --reviewed
& $mcpPy -m exercises.agentic_qa.mcp_capstone --degraded
```

| Mode | Expected behavior |
| --- | --- |
| Default | Scripted risk and scenario planning; zero execution attempts. |
| Reviewed | Simulated passing evidence and reviewed closure; advisory NO GO. |
| Degraded | Simulated failure with open blocking disposition; advisory NO GO, not finalized. |

A separately authorized real native regression is available with
`--native`. It needs the installed browsers and supervised local execution;
review the [capstone prerequisites and limitations](docs/capstone-case-study.md)
before running it. The prior real run completed, but G4 stayed blocked
because descendant cleanup could not be confirmed. No simulated evidence or
closure recommendation is a claim of release readiness.
See the [reviewer demonstration guide](docs/reviewer-demo.md) for expected
outputs and step-by-step reproducibility.

## Optional integration environments

- **GAD:** external, digest-pinned GUI/API Demo v2.9.0 application. Prepare Docker
  and pull the pinned image according to [the GAD guide](tools/gad/README.md).
  Run the separate sequential cross-browser suite:

  ```powershell
  & $qaPython -m pytest integration_tests/gad --browser chromium --browser firefox --browser webkit -q -n 0
  ```

  The fixture owns a disposable loopback container; no development service
  startup is needed. Distributed and containerized GAD are unsupported.
- **Docker runner:** see [build and regression instructions](docs/docker-runner-image.md).
  Functional container regression is qualified in its recorded scope; strict
  image security remains blocked.
- **Swagger UI, Postman and cURL:** optional [Swagger](tools/swagger/README.md),
  [Postman](tools/postman/README.md) and [cURL](tools/curl/README.md) guides.

## Verified results

Final Windows default regression (Lesson 10.7.1, 2026-12-21):
3,809 passed, five expected skips (362.31 seconds). Other counts retain
their recorded Lesson 10.4/10.6 scope; PR #105 CI independently passed.

| Execution scope | Passed | Expected skips |
| --- | ---: | ---: |
| Windows default sequential | 3,809 | 5 |
| Hosted Linux default native | 3,813 | 1 |
| Hosted Linux container | 3,813 | 1 |
| Hosted sequential GAD integration | 53 | 0 |
| Optional MCP integration (Windows / hosted Linux, each) | 59 | 0 |

These are test executions within their respective scopes, not unique product
requirements or a combined coverage percentage. See [acceptance matrix](docs/final-attack-surface-audit.md)
and [course verification record](COURSE_STATE.md).

Latest integrated documentation checkpoint:
[PR #105](https://github.com/yevgenylevin/agentic-qa-framework/pull/105),
[pre-merge CI](https://github.com/yevgenylevin/agentic-qa-framework/actions/runs/50889709407),
[post-merge CI](https://github.com/yevgenylevin/agentic-qa-framework/actions/runs/50890610033)
(all four required jobs successful after retrying the failed browser
installation job on unchanged source). Final Lesson 10.7 CI remains pending.

## Security and limitations

- **Strict image security is blocked:** [SEC-IMG-001 / issue #80](https://github.com/yevgenylevin/agentic-qa-framework/issues/80)
  and ARCH-008 remain open (historical strict exit 42, 14 HIGH findings).
  Functional source CI is not an image approval. No image promotion or deployment.
- Model responses and review fixtures in demos are scripted; live-model
  performance, prompt-injection immunity and unattended operation are unqualified.
- The native adapter cannot establish descendant cleanup; missing evidence or
  unconfirmed cleanup prevents G4 acceptance.
- No remote MCP authorization, hostile multi-client isolation, durable workflow
  recovery or live agentic GAD adapter qualification.
- Version-pinned dependencies are not supply-chain attestations.
  Keep secrets, raw reports and authenticated traffic out of published artifacts.

## Repository guide

| Path | Purpose |
| --- | --- |
| [exercises/](exercises/) | Framework components and synthetic training applications |
| [tests/](tests/) | Default functional and infrastructure regression |
| [integration_tests/gad/](integration_tests/gad/) | Separate sequential external application integration |
| [integration_tests/mcp/](integration_tests/mcp/) | Optional MCP protocol and workflow acceptance |
| [docs/](docs/) | Technical guides and verification contracts |
| [tools/](tools/) | Optional QA tools and GAD environment |
| [.github/workflows/qa-ci.yml](.github/workflows/qa-ci.yml) | Current four-job integration workflow |

Further reading:
[reviewer demo](docs/reviewer-demo.md) ·
[usage reference](docs/framework-usage-reference.md) ·
[extension guide](docs/framework-extension-guide.md) ·
[safe reporting](docs/safe-reporting-contract.md) ·
[offline agentic evaluation](docs/agentic-evaluation.md) ·
[security and reliability audit](docs/final-attack-surface-audit.md).

Report verified defects and material risks through
[GitHub Issues](https://github.com/yevgenylevin/agentic-qa-framework/issues).

## Licensing

No project license is currently declared. The repository is public for
portfolio review; this is not a grant of an open-source license.
Third-party components retain their own terms, including the external
[GAD application](https://github.com/jaktestowac/gad-gui-api-demo/blob/v2.9.0/LICENSE)
(GPLv3). See the [dependency and licensing audit](docs/portfolio-documentation-audit.md).
