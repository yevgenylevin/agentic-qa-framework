# MCP Protocol Fundamentals

Lesson 10.1.2 | 2026-12-21

Scope: protocol concepts and QA integration implications only.
The reference is the current MCP specification, revision 2026-07-28.
SDK release selection and wire interoperability verification follow in
Lesson 10.1.3.

## Architecture

MCP standardizes the exchange of tools and context between applications.
It does not define an agent's reasoning, test orchestration or approval
policy.

- **Host:** application coordinating clients, model interaction and
  user-facing decisions. An offline QA demonstration can use a local
  application without a live model provider.
- **Client:** protocol component communicating with a particular server,
  requesting capabilities and invoking supported operations.
- **Server:** process exposing explicitly registered capabilities and
  validated results. A QA server delegates to existing application
  contracts, not directly to a shell or arbitrary filesystem operations.

Proposed integration direction:

    Local host / independent test client
      -> MCP protocol and transport
      -> restricted QA server adapter
      -> existing application authorization and STLC session
      -> qualified execution / validated evidence
      -> safe result projection

The arrows do not establish an implementation or new execution authority.

## Protocol layers and lifecycle

The data layer uses JSON-RPC 2.0: a method and parameters identify the
request, its ID correlates the response, and notifications have no
request ID or corresponding response. The transport carries those
messages; it is not the business-logic policy.

| Revision | Connection setup and compatibility |
| --- | --- |
| 2026-07-28 (modern) | Version and client capabilities travel in request metadata, and client identity is recommended. Servers implement `server/discover`; clients may call it to determine supported versions and capabilities before feature calls. There is no mandatory initialization handshake or protocol session. |
| 2025-11-25 and earlier (legacy) | Client and server exchange `initialize`, then the client sends `notifications/initialized`; use the negotiated version and capabilities. |

Do not mix the two eras. A modern request declares its version through
`params._meta["io.modelcontextprotocol/protocolVersion"]`. Unsupported
versions produce a version error; SDK-specific compatibility behavior
and supported versions must be verified before adopting them.
The modern spec does not eliminate our application workflow state:
workflow identity, revision, approval, receipt and budget remain
application-owned, independent of request correlation or transport.

## Server primitives

| Primitive | Protocol operations | Candidate QA use |
| --- | --- | --- |
| Tools | `tools/list`, `tools/call` | Invoke a narrowly scoped, validated QA operation. |
| Resources | `resources/list`, `resources/read` | Read an allowlisted, bounded QA evidence projection identified by URI. |
| Prompts | `prompts/list`, `prompts/get` | Retrieve a template for an optional review or analysis interaction. |

Typically hosts control resource inclusion, users select prompts and
models may propose tool calls. These interaction patterns do not
provide authorization. A resource URI is an identifier, not permission
to open a path; prompt content is untrusted instruction data, not a
trusted approval, readiness fact or security decision. Advertise only
capabilities actually implemented; resource/prompt implementation
scope is decided in the later architecture lessons.

A tool descriptor provides an input schema and may provide an output
schema. Validate incoming data at the adapter and domain boundaries,
including unexpected fields, types and limits. Return bounded safe
results, using structured content where supported and validating it
against the declared output schema. Metadata, descriptions and tool
annotations do not make an operation safe or idempotent.

## Result and error semantics

- Invalid protocol envelopes or unknown tools produce JSON-RPC errors.
  A tool that cannot fulfill an otherwise valid call may report a
  tool-level execution error (`isError: true`). Sanitize both.
- A successful tool call means its protocol operation completed,
  not that regression tests passed. A validated execution summary can
  accurately report failed tests, native nonzero exit status or missing
  evidence; preserve the original outcome and closure recommendation.
- A timeout, cancellation, lost response or server restart is not proof
  an execution never happened. Never automatically replay a mutating
  request merely because it has a new JSON-RPC ID. Apply the existing
  workflow/revision authorization and reconciliation requirements.
- Modern multi-round-trip input requests are protocol interactions, not
  trusted application approval. They are outside the initial local
  transport experiment; never treat a client input response as approval.
- Discovery and listing must not mutate workflow state. The modern spec
  disallows capability listings changing because of other requests on
  the connection; document a stable registered surface, and inspect
  current action eligibility on every operation. Do not cache mutable
  workflow summaries as current evidence.

## Local transport choice

Prefer stdio for initial experiments: the client starts a known server
process and exchanges newline-delimited UTF-8 JSON-RPC messages on its
standard streams. Reserve stdout for protocol frames; direct sanitized
diagnostics to stderr. No listener, remote credentials or paid model
service is needed. Keep the interpreter, environment and repository
configuration application-owned and do not expose arbitrary arguments.

Streamable HTTP provides an HTTP endpoint with JSON or request-scoped
SSE responses; remote exposure adds authentication, request-origin,
network and deployment boundaries. It is not required for initial
qualification. Do not infer remote host compatibility from stdio.

Close the local input stream and bound shutdown waiting. Cancellation
and child termination must not be presented as rollback, reconciliation
or guaranteed descendant cleanup. Test controlled interruption and
preserve the unresolved execution state where applicable.

## Next verification gate

Lesson 10.1.3 must review an official Python SDK version, package
license, supported Python and protocol revisions, pinned dependency
resolution, and an actual no-paid-provider stdio exchange. Verify that
initial discovery, one inert typed capability invocation and clean
shutdown work with the selected client/server, not merely that imports
succeed. No SDK is selected or installed by this document.

References (reviewed 2026-12-21):

- [Architecture overview](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture)
- [Versioning and compatibility](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning)
- [Transports and stdio](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio)
- [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http)
- [Tools and errors](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)
- [Resources](https://modelcontextprotocol.io/specification/2026-07-28/server/resources)
- [Prompts](https://modelcontextprotocol.io/specification/2026-07-28/server/prompts)
- [QA readiness audit](mcp-readiness-audit.md)

SEC-IMG-001, issue #80 and ARCH-008 remain open. No executable changes,
new runtime qualification, security scan or paid API use is claimed.
