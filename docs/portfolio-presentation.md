# Portfolio presentation

Prepared on 2026-12-21 for the final course integration checkpoint.
The material below is a draft for review, not an announcement or
a claim that final CI and merge have already passed.

Repository: [Agentic QA Framework](https://github.com/yevgenylevin/agentic-qa-framework).

## Recruiter overview (30 seconds)

Agentic QA Framework is a hands-on Python QA automation portfolio
combining Playwright UI testing, REST API and contract verification,
SQLite reconciliation, Pytest infrastructure, Docker execution
and GitHub Actions. It also demonstrates controlled requirements,
risk analysis, test design, evidence-driven triage and reviewed
closure through local MCP tools. The final Windows regression
reported 3809 passed and five expected skips. Local agentic examples
use deterministic scripted responses and human-controlled
execution authorization, not paid APIs or autonomous production agents.

## QA lead walkthrough (5 minutes)

1. **0:00-0:45:** Show the [README](../README.md) and architecture.
   Explain that UI, API, database and workflow evidence are different
   interfaces with distinct acceptance boundaries.
2. **0:45-2:00:** Show the [verified results](../README.md#verified-results)
   and run the 50-test inventory pagination smoke test using the
   prepared environment. Discuss stable data setup, boundary tests
   and the difference between test executions and requirements.
3. **2:00-3:30:** Run the local MCP fixture and planning capstone.
   Show execution denial and zero planning execution attempts.
   Explain why model output and human authorization are separate.
4. **3:30-4:30:** Show the reviewed/degraded summaries. Both return
   advisory NO GO; distinguish report finalization from release approval.
5. **4:30-5:00:** Explain the four CI jobs, strict image-security block,
   unconfirmed native descendant cleanup, and the boundaries of the
   evidence. Link to the [acceptance matrix](final-attack-surface-audit.md).

## Technical interview demonstration (15 minutes)

Prepare the separate default and optional MCP environments, browser
installation and clean reviewed checkout using the
[reviewer demo](reviewer-demo.md). Verify interpreter identity before
the interview; do not spend the interview installing dependencies.

| Time | Demonstration | Engineering discussion |
| --- | --- | --- |
| 0-2 min | README architecture and exact checkout identity | Supported platforms, local application, layered interfaces. |
| 2-5 min | Actual pagination test and relevant test source | Independent expected data, boundary/negative cases, repeatability. |
| 5-7 min | CI history and reporting contract | Sequential versus parallel scope, pass-count guards, source/image acceptance distinction. |
| 7-10 min | Local MCP fixture and planning | Protocol discovery, bounded outputs, expected execution denial, typed proposals and human review. |
| 10-13 min | Reviewed and degraded scripted capstone modes | Separate grants, same-run evidence, failure classification without invented root cause, G4 versus release decision. |
| 13-15 min | Acceptance matrix and limitations | Tradeoffs, security findings, missing process-tree cleanup, no remote or unattended qualification. |

PowerShell commands for the prequalified environments
(`$qaPython` and `$mcpPy` are the interpreter paths documented
in the reviewer demo):

```powershell
git rev-parse HEAD
& $qaPython -m pytest tests/test_item_pagination.py -q -n 0
& $mcpPy -m exercises.agentic_qa.mcp_client
& $mcpPy -m exercises.agentic_qa.mcp_capstone
& $mcpPy -m exercises.agentic_qa.mcp_capstone --reviewed
& $mcpPy -m exercises.agentic_qa.mcp_capstone --degraded
```

If a command fails, keep its actual outcome and explain the observed
failure; do not present prior output as a live pass. Show only
reviewed bounded observations. Do not rerun the long native
regression, strict image scan or real native capstone within the
timed demonstration. The live pagination smoke is actual execution;
the two closure paths use simulated evidence. Never reveal raw
authenticated traffic, local paths, scanner findings or reports.

### Interview discussion points

- Why Pytest fixtures, API-driven state setup, and backend assertions
  improve test isolation and fault localization.
- Why passing HTTP status alone does not establish API/schema or
  database correctness.
- Why a model proposal must not directly construct shell commands,
  create authorization grants or decide actual test results.
- Why an observed failed test is evidence but not necessarily proof
  of a specific root cause.
- Why the native process exit code is insufficient when process-tree
  cleanup cannot be confirmed, and why a finalized QA report is not
  release approval.
- Why functional container CI can pass while strict image security is
  blocked (historical exit 42, 14 HIGH; SEC-IMG-001 / issue #80 and
  ARCH-008 remain open). No production release claim.

## CV description draft

Keep the project marked ongoing until the final integration gate
and the owner's CV review. Do not claim professional employment,
production impact or live-model evaluation from this learning project.

**Agentic QA Framework | Independent QA automation portfolio**

- Built a Python/Pytest framework for UI, REST API, contract and
  database testing with Playwright, SQLite, Docker and GitHub Actions.
- Implemented controlled agentic QA flows for requirement/risk
  analysis, test design, authorized execution, evidence validation
  and triage using local MCP integration and scripted model responses.
- Verified 3809 passing Windows regression executions, separate
  59-test MCP integration, and native/container CI qualification;
  documented security and reliability limits.

Short CV alternative:

Developed a Python QA automation portfolio combining Playwright,
Pytest, API/database testing, Docker CI/CD and controlled agentic
QA workflows through MCP. Verified 3809 Windows regression passes
and 59 optional MCP tests.

## LinkedIn announcement draft

Hold until the final verified merge, source-disclosure delta
review and explicit authorization to post.

> I have completed my Modern QA Automation and Agentic Engineering
> portfolio project, Agentic QA Framework.
>
> The project combines traditional QA automation with controlled
> agentic engineering: Python, Pytest, Playwright, REST API and
> database testing, Docker, GitHub Actions and MCP.
>
> My focus was not simply generating tests with AI, but connecting
> requirements and risk analysis to test design, authorized
> execution, reliable evidence and human-reviewed QA decisions.
>
> Final Windows regression: 3809 passed, five expected skips.
> Optional MCP integration: 59 passed.
>
> All model responses in the runnable demos are scripted; the
> reviewed and degraded closure demonstrations use simulated
> execution evidence. Known security and reliability limitations
> are openly documented. This is an engineering portfolio, not
> a production-ready autonomous testing service.
>
> Repository: https://github.com/yevgenylevin/agentic-qa-framework
>
> #QA #TestAutomation #Python #Playwright #AgenticAI #MCP

## Handoff

No CV file edit, LinkedIn post, release/tag or metadata change has
been performed here. Use the final PR and verification record as
the factual checkpoint for publication. If the owner chooses
source-only release, apply the separate decision and disclosure
criteria in [portfolio preparation](portfolio-documentation-audit.md#lesson-1073---source-portfolio-and-release-preparation).
