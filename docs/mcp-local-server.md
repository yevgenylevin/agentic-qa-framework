# Local MCP Server

Lessons 10.2.1–10.2.4 | 2026-12-21

The initial server is a deterministic protocol fixture, not an
operational QA session. It exposes only the fixture capabilities below.
All successful responses are explicitly labeled synthetic. It neither runs tests
nor changes a workflow, reads reports, creates approvals or calls
a model. The SDK is not imported by the default QA runtime.

## Verification

Use Python 3.12 in the isolated environment from
[SDK qualification](mcp-sdk-qualification.md), installed with
`requirements-mcp.txt`.

From the repository root, run with the MCP environment's interpreter
(the commands below use PowerShell):

```powershell
& $mcpPy -m pip check
& $mcpPy -m pytest integration_tests/mcp -q -n 0
```

The explicitly selected integration tests launch
`python -m exercises.agentic_qa.mcp_server` as a separate local stdio
process. It verifies the pinned SDK, modern discovery, exact
registered tool inventory, structured fixture results, strict request
and scope rejection, exact resources, projection limits and successful
client context exit. The default pytest discovery is unchanged.
Do not run the optional MCP suite without its pinned dependencies.

The server accepts no command-line options and starts no HTTP listener.
Any compatible external client must start the module with the pinned
interpreter and the repository root as the working directory. The test
asserts the 2026-07-28 protocol revision; compatibility with other
clients or protocol revisions is not claimed. SDK shutdown is not
independent process-tree termination qualification.

## Fixture interface

| Tool | Scope and result |
| --- | --- |
| `qa_get_status` | No arguments; read-only synthetic workflow ID, revision, phase and status. |
| `qa_analyze_requirement` | Nested `request` with exact workflow ID and expected revision; synthetic analysis proposal only. |
| `qa_request_execution` | Same scope plus profile `sequential`; always rejected with `EXECUTION_DISABLED`. |

The only resources are `qa://capabilities` and
`qa://workflow/status`. No templates, filesystem resources or raw
diagnostics. Unknown URIs are rejected. Request models forbid extra
fields and coercion; the adapter checks outer keys before conversion.
Foreign/stale scopes and disabled execution return fixed errors.
The safe projection ceiling is 16 KiB UTF-8 JSON, with at most 50
items per collection and 256 characters per summary. The tool result
envelope is also size-checked. Oversized data is rejected, not trimmed.

This fixture exposes no real workflow or approval and does not claim
live execution, risk planning, triage or closure integration. The
remaining capabilities and actual workflow integration follow in
the approved lessons.

## Independent client

Run the reproducible demo from the repository root:

```powershell
& $mcpPy -m exercises.agentic_qa.mcp_client
```

For interactive discovery and fixture exploration:

```powershell
& $mcpPy -m exercises.agentic_qa.mcp_client --interactive
```

Commands: `discover`, `status`, `analyze`, `resources`,
`execution-denial`, `help`, `quit`.

The independent consumer starts the server as a separate process,
verifies the actual negotiated protocol and exact advertised inventory,
validates and bounds structured projections and checks scope consistency.
It uses fixed commands, not arbitrary tool names or filesystem URIs.
The execution-denial demonstration must return EXECUTION_DISABLED
and unchanged fixture status; it is not a test run. The CLI and server
share wire data contracts but the client never imports the server or
invokes its implementation methods directly. No live model or QA
workload is executed.

## Protocol and lifecycle acceptance

The explicit MCP suite expects 14 passing tests, with no skips.
It includes a raw newline-delimited JSON-RPC subprocess exchange
to verify malformed-frame recovery, unsupported version and unknown
method rejection, invalid parameters, valid status after rejection,
and directly observed child exit on stdin EOF. Additional tests check
unsupported transport arguments, early child exit and a real SDK
read timeout on an inert test-only slow tool.

The dedicated hosted Linux MCP job installs the optional requirements
in a clean virtual environment, verifies every applicable exact pin,
runs the full optional suite and verifies its count via the existing
safe console-summary projection (14 passes, no skips or warnings).
The raw pytest console output and forbidden JUnit diagnostic capture
are not published. The original
native, container/security and sequential GAD jobs are unchanged.
Windows and hosted Linux MCP acceptance require actual passing runs.
No general descendant-process termination, arbitrary transport,
production workflow or live-model qualification is claimed.

SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image security
remains blocked.
