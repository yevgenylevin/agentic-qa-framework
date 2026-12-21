# Local MCP Server

Lesson 10.2.1 | 2026-12-21

The initial server is a deterministic protocol fixture, not an
operational QA session. It exposes only `qa_get_status`, returning
explicitly labeled synthetic workflow status. It neither runs tests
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

The explicitly selected integration test launches
`python -m exercises.agentic_qa.mcp_server` as a separate local stdio
process. It verifies the pinned SDK, modern discovery, exact
registered tool inventory, structured fixture result and successful
client context exit. The default pytest discovery is unchanged.
Do not run the optional MCP suite without its pinned dependencies.

The server accepts no command-line options and starts no HTTP listener.
Any compatible external client must start the module with the pinned
interpreter and the repository root as the working directory. The test
asserts the 2026-07-28 protocol revision; compatibility with other
clients or protocol revisions is not claimed. SDK shutdown is not
independent process-tree termination qualification.

Additional typed tools, safe resources, client interface, error
handling and live workflow integration follow in the approved lessons.
SEC-IMG-001, issue #80 and ARCH-008 remain open; strict image security
remains blocked.
