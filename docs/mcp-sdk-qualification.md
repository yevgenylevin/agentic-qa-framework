# MCP SDK and Local Transport Qualification

Lesson 10.1.3 | 2026-12-21

## Decision

Use the official [Python MCP SDK v2.4.0](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.4.0)
for the initial local stdio implementation. The tagged
[package metadata](https://github.com/modelcontextprotocol/python-sdk/blob/v2.4.0/pyproject.toml)
declares Python 3.11 or newer, including 3.12, and the SDK has an
[MIT license](https://github.com/modelcontextprotocol/python-sdk/blob/v2.4.0/LICENSE).
The selected protocol revision is 2026-07-28. Verify the actual negotiated
revision; do not silently accept a legacy fallback.

The isolated experiment resolved all 46 existing repository dependency
pins unchanged, plus 16 additional pins on Windows. The optional
`requirements-mcp.txt` extends the original requirements, including the
SDK's platform-specific Windows dependency with a platform marker.
This is a version-pinned environment, not a hash-locked supply-chain
attestation or an audit of every transitive license or vulnerability.

The root requirements, default Python environment, Dockerfile, workflow
configuration and production execution interfaces remain unchanged.

## Reproduce on Windows (PowerShell)

From the repository root, using Python 3.12:

```powershell
$probeEnv = Join-Path $env:TEMP ("qa-mcp-" + [guid]::NewGuid().ToString("N"))
python -m venv $probeEnv
$mcpPy = Join-Path $probeEnv "Scripts\python.exe"

& $mcpPy -m pip install --only-binary=:all: -r requirements-mcp.txt
& $mcpPy -m pip check
& $mcpPy tools/mcp_stdio_probe.py
```

Each command must exit successfully; stop on any failure. On Linux,
the corresponding interpreter path is `<venv>/bin/python`. Linux
installation and transport behavior have not yet been independently
qualified; the platform marker is not evidence of a passing Linux run.

Expected result:

```text
No broken requirements found.
SDK: 2.4.0; protocol: 2026-07-28
Discovery, typed tool listing and tool invocation: PASS
Stdio client context shutdown: PASS
```

## Evidence and scope

The student reported the expected results above on Windows in a
disposable Python virtual environment installed with all original
requirements and MCP 2.4.0 using binary distributions. The package
inventory preserved every original pinned version. The new optional
requirements file records that resolved inventory.

The probe launches a separate SDK server process using the same Python
interpreter in isolated mode. It exercises modern discovery, an exact
one-tool inventory, typed input schema, a real invocation and structured
result, and successful client context exit. It checks the SDK and
protocol versions and has bounded call and probe deadlines.

The tool performs integer addition only; no QA workload, model provider,
credential, network listener, arbitrary command, file access or external
service is exposed. SDK-managed process teardown returned successfully;
this does not qualify independent descendant-process termination.

The probe is a transport and dependency experiment, not a full
application integration test. The assistant independently checked the
patch, tagged SDK interface and Python syntax; the actual execution
evidence is the student's local terminal output. Default regression
inputs are unchanged: retain Chapter 9 qualification for the unaffected
runtime and require the applicable full lesson gate before merge.

SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
remains blocked (exit code 42, 14 HIGH findings). No paid model requests
or additional coding-agent credits were used.
