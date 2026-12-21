# Reviewer demonstration and quickstart

This guide is for technical evaluation of the Agentic QA Framework.
Use synthetic local data, an isolated checkout, the documented Python
3.12 environments and a reviewed commit. No paid model API, live
provider, private repository or secret is needed.

The [README](../README.md) is the short entry point; this guide
explains what to run and how to interpret the results. The commands
are reviewed against the implementation; independent fresh-checkout
verification of this guide is still a separate acceptance gate.

## 1. Understand the actual interfaces

```mermaid
flowchart LR
    subgraph Fixture["Independent local stdio fixture"]
        FC["mcp_client CLI"] -->|stdio| FS["mcp_server fixture"]
        FS --> FD["Synthetic status / denial"]
    end
    subgraph Workflow["Application-owned capstone"]
        CC["SDK in-process client"] --> WS["Workflow MCP server"]
        WS --> B["Scoped bridge"]
        B --> S["RequirementsExecutionSession"]
        H["Trusted local CapstoneHost"] -->|Reviews and grants| S
        S --> P["MockProvider proposals"]
        P --> S
        S --> A["PytestExecutionAdapter"]
        H -->|Exact authorization lookup| A
        A --> R["Fixed sequential runner"]
        R --> E["Safe run evidence"]
        E --> A
        A --> S
        S --> C["Reviewed closure"]
    end
```

The fixture CLI is intentionally inert. Independent stdio integration
tests also exercise the workflow bridge with a test-only host; the
capstone uses the SDK's direct in-process client path, not a second
stdio transport qualification.

The workflow advertises exactly six implemented tools:

| Tool | Effect and boundary |
| --- | --- |
| qa_get_status | Read safe current workflow identity, phase and revision. |
| qa_analyze_requirement | Analyze host-owned requirement; proposal only. |
| qa_assess_risks | Propose risks in the approved planning phase. |
| qa_propose_scenarios | Propose coverage against host-selected catalog and scope. |
| qa_request_execution | Fixed sequential profile, separate exact authorization, existing budgets and execution rules. |
| qa_get_execution_evidence | Bounded observations for only the bridge-invoked active-revision run. |

Both surfaces have the fixed qa://capabilities and qa://workflow/status
resources. The independent fixture advertises three tools: status,
analysis and refused execution. The original
[MCP architecture plan](mcp-qa-architecture.md) contains candidate
capabilities; draft/closure operations are not registered MCP tools.
Trusted local host calls perform reviews, triage and finalization.
There is no arbitrary command, file, approval or external issue tool.

Source anchors: [server](../exercises/agentic_qa/mcp_server.py),
[client](../exercises/agentic_qa/mcp_client.py),
[workflow bridge](../exercises/agentic_qa/mcp_workflow.py),
[capstone host](../exercises/agentic_qa/mcp_capstone.py),
[adapter](../exercises/agentic_qa/pytest_adapter.py),
[runner](../exercises/agentic_qa/process_runner.py).
See [workflow integration](mcp-workflow-integration.md) for the
authorization and evidence contracts.

## 2. Reproduce the first successful test

Start in an empty, owned directory. See
[environment provisioning](environment-provisioning.md) for platform
requirements (including browsers and Linux system libraries).

Windows PowerShell, from the parent directory:

```powershell
git clone https://github.com/yevgenylevin/agentic-qa-framework.git
cd agentic-qa-framework
git rev-parse HEAD
py -3.12 -m venv .venv
$qaPython = '.\.venv\Scripts\python.exe'
& $qaPython --version
& $qaPython -m pip install -r requirements.txt
& $qaPython -m pip check
& $qaPython -m playwright install chromium firefox webkit
& $qaPython -m pytest tests/test_item_pagination.py -q -n 0
```

When qualifying an exact branch or commit, check out that reviewed
revision in the fresh clone before creating the venv. Stop at any
failed command. Expected: Python 3.12, dependency check with no broken
requirements, installed browser binaries and a nonempty passing
inventory pagination suite. The targeted suite checks real application
behavior (valid and invalid page-size parameters, plus other
pagination cases). It is not a full default regression.

Linux: use `python3.12 -m venv .venv`, `.venv/bin/python` as
the interpreter and `playwright install --with-deps chromium firefox webkit`.
Use Ubuntu 24.04 on the native filesystem; install prerequisites
as described in the provisioning guide. No Docker or Node.js
installation is necessary for this demonstration.

## 3. Qualify the optional MCP environment

From the same reviewed checkout, create a dedicated venv outside it.
Windows:

```powershell
$mcpEnv = Join-Path $env:TEMP ('qa-mcp-' + [guid]::NewGuid().ToString('N'))
py -3.12 -m venv $mcpEnv
$mcpPy = Join-Path $mcpEnv 'Scripts\python.exe'
& $mcpPy -m pip install --only-binary=:all: -r requirements-mcp.txt
& $mcpPy -m pip check
& $mcpPy -m exercises.agentic_qa.mcp_client
& $mcpPy -m pytest integration_tests/mcp -q -n 0
```

Linux equivalent:

```bash
mcp_env=$(mktemp -d)
python3.12 -m venv "$mcp_env"
mcp_python="$mcp_env/bin/python"
"$mcp_python" -m pip install --only-binary=:all: -r requirements-mcp.txt
"$mcp_python" -m pip check
"$mcp_python" -m exercises.agentic_qa.mcp_client
"$mcp_python" -m pytest integration_tests/mcp -q -n 0
```

Expected fixture client output includes the negotiated protocol
2026-07-28, three tools, two resources, synthetic status, the exact
execution rejection `EXECUTION_DISABLED` and closed client context.
Expected optional regression: 59 passed, zero skips and warnings.
A nonzero exit or missing expected evidence is a failed verification.
No actual QA process is started by these MCP regression test doubles.

## 4. Run the capstone demonstration

Use the optional interpreter. Each invocation creates a fresh session.

```powershell
& $mcpPy -m exercises.agentic_qa.mcp_capstone
& $mcpPy -m exercises.agentic_qa.mcp_capstone --reviewed
& $mcpPy -m exercises.agentic_qa.mcp_capstone --degraded
```

For Bash, replace `& $mcpPy` with `"$mcp_python"`.
Each successful command emits a bounded JSON summary. Compare these
stable fields; workflow IDs and digests are generated/bound per session
and must not be treated as hard-coded expected identities.

| Field | Planning | Reviewed simulation | Degraded simulation |
| --- | --- | --- | --- |
| model | scripted | scripted | scripted |
| transport | sdk_in_process | sdk_in_process | sdk_in_process |
| risk_count / scenario_count | 2 / 4 | 2 / 4 | 2 / 4 |
| required_boundary_count / gap_count | 4 / 0 | 4 / 0 | 4 / 0 |
| execution_attempts | 0 | 1 | 1 |
| execution_source | not present | simulated | simulated |
| unauthorized_attempt_denied | not present | true | true |
| execution_evidence.qa_verdict | not present | passed | failed |
| phase / revision | test_design / 2 | closure / 6 | closure / 5 |
| g4 | not present | passed | passed |
| workflow_status | not present | finalized | active |
| unauthorized_finalization_denied | not present | true | true |
| recommendation | not present | NO GO | NO GO |
| release_authorized | not present | false | false |

The planning summary reports three scripted model attempts and 45
synthetic reported tokens, not paid usage. A complete failed simulation
may pass the evidence gate because failure is a valid observation.
It remains an open blocking disposition without a confirmed cause.
The reviewed passing simulation finalizes the report, not a release.
The missing-publication test independently blocks G4 even when the
synthetic process reports exit zero. See
[capstone case study](capstone-case-study.md).

### Optional real execution, separately authorized

Only when an actual full native regression is intended, install
browsers using the selected MCP interpreter and supervise this run:

```powershell
& $mcpPy -m playwright install chromium firefox webkit
& $mcpPy -m exercises.agentic_qa.mcp_capstone --native
```

On Linux the browser install needs the documented system dependencies.
The native lane is not needed for the quick demonstration; it can take
several minutes. The operator owns the local process and any remaining
resources. The actual prior run reported native exit 0 and complete
aggregate report evidence, but `reconciliation_required=true`,
`qa_verdict=unqualified`, and `g4=blocked`. Do not expect or assert
a successful closure, per-scenario execution trace or release verdict.
Keep native report storage private. Investigate noncompletion or
unconfirmed cleanup; do not automatically rerun.

## 5. What to show a reviewer

| Review depth | Demonstration |
| --- | --- |
| 30 seconds | README purpose, architecture, technology stack, scoped CI/test evidence and explicit limitations. |
| 5 minutes | First passing test, independent MCP client discovery/denial, scripted planning summary and reviewed simulation. |
| 15 minutes | Add degraded workflow, exact grant/scope code, evidence projection and CI security decision; discuss blocked G4 and why closure can recommend NO GO. Preinstall dependencies; actual native run is optional and separately supervised. |

Show reviewed summaries only. Do not share raw authenticated
traffic, test reports, browser storage, credentials or scan JSON.
CI source integration success is not strict image acceptance.
SEC-IMG-001 / issue #80 and ARCH-008 remain open (historical
exit 42, 14 HIGH). This demo does not authorize image promotion,
production deployment or live-model performance claims.

## 6. Usability acceptance checklist

For independent fresh-checkout acceptance record the exact commit,
platform/Python version and clean Git state; install the documented
default and separate MCP environments; run the targeted pagination
suite, fixture client, optional MCP suite and three scripted demo modes.
Verify the documented stable output fields and report any failed or
missing criterion. Check relative paths and documentation commands.
Keep the new checkout and temporary environment separate from the
primary development checkout. Only remove owned temporary resources
after execution has ended.

This targeted usability gate need not repeat previously qualified
full regression, native capstone, Docker security scans or GAD
experiments solely to verify documentation. Record those as reused
evidence, not new runs. Full applicable integration and final course
regression gates remain required. Source/history secret review and
public artifact review remain publication prerequisites.
