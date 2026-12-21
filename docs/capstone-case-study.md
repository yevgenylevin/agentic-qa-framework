# Capstone: Inventory Pagination Acceptance

Lesson 10.4.1 | Requirement revision 1 | 2026-12-21

## Case selection

Verify the existing inventory API's page-size boundary through the
controlled STLC and local MCP workflow. The inventory API uses local
deterministic fixtures and already has functional tests and an OpenAPI
contract. This is smaller and more reproducible than introducing a
live GAD execution dependency. No new application, API, test engine,
paid model provider or dependency is required.

Reviewed source at main
`3af2467103ea98012384bd6049dba0b0d714d1d4`:
[OpenAPI specification](../exercises/api_testing/openapi.yaml),
[existing pagination tests](../tests/test_item_pagination.py),
[dataset tests](../tests/test_api_dataset_integration.py) and
[controlled MCP integration](mcp-workflow-integration.md).

## Requirement and scenario catalog

Requirement ID: `REQ-INV-LIMIT`, revision 1.

> The inventory GET /items/paginated limit parameter is an ASCII-decimal
> integer with inclusive bounds 1 to 100. In-range limits return HTTP
> 200 with the requested limit and consistent page metadata. Out-of-range
> limits return HTTP 400 with error code invalid_query.

This is a paraphrase of the committed contract, scoped to explicit
numeric page-size boundaries. It does not cover the full pagination
feature or claim a new tested property.

| Risk ID | Risk | Impact / likelihood (scripted estimate) |
| --- | --- | --- |
| R-ACCEPT | Valid edge values are incorrectly rejected or metadata is wrong. | 4 / 3 |
| R-REJECT | Out-of-range values are accepted or return an incorrect error. | 4 / 3 |

Reviewed constraint ID: `LIMIT`, minimum 1, maximum 100. Required
data candidate IDs are `LIMIT:minimum`, `LIMIT:maximum`,
`LIMIT:below_min` and `LIMIT:above_max`. These refer to numeric
semantics, not HTTP serialization: query values are transmitted as
text, so the generic integer wrong-type string candidate must not
be used to declare a decimal query string invalid.

All four scenarios already exist in
`tests/test_item_pagination.py`. Their identifiers are trusted catalog
metadata, not selectable MCP commands or executable pytest arguments.

| Scenario ID | Risk | Required value | Existing test and measurable expected result |
| --- | --- | ---: | --- |
| SCN-LIMIT-MIN | R-ACCEPT | 1 | `test_minimum_limit_preserves_exact_multiple_page_count`: seeded two records; page 2 contains the second record, total/pages both 2, correct navigation flags. |
| SCN-LIMIT-MAX | R-ACCEPT | 100 | `test_empty_collection_has_no_pages_at_default_and_max_bounds`: empty collection at page 1000000 returns 200, limit 100, total/pages 0, no next page and previous true. |
| SCN-LIMIT-BELOW | R-REJECT | 0 | `test_invalid_pagination_parameters_return_structured_error[limit-below-minimum]`: HTTP 400 with structured invalid_query error. |
| SCN-LIMIT-ABOVE | R-REJECT | 101 | `test_invalid_pagination_parameters_return_structured_error[limit-above-maximum]`: HTTP 400 with structured invalid_query error. |

Positive boundary tests use the local loopback API and OpenAPI response
validator. Negative boundary tests use the existing Flask test client
and check the real application response and error shape. The upper
boundary test uses an empty collection, not a populated 100-item page;
load/performance and concurrent inventory traversal remain out of scope.
This design does not claim that an aggregate run proves execution of
each linked scenario.

## Acceptance and demonstration plan

| Gate | Measurable acceptance |
| --- | --- |
| G1 requirements | Scripted analysis bound to REQ-INV-LIMIT revision 1; no unresolved required ambiguity; trusted operator review before G2. |
| G2 risk/data | Both risks assessed, four named boundary candidates derived from the reviewed constraint, trusted readiness before G3. |
| G3 test design | Four existing scenario IDs, both risks and all four required candidates mapped; zero required gaps; digest-bound coverage review and transition approval. |
| G4 execution evidence | Fixed sequential regression profile only, separate revision-bound authorization and one attempt per session; unauthorized attempt rejected without runner invocation. Compare native status with validated same-run publication and preserve any evidence or cleanup limitation. |
| G5 triage/closure | Review the actual or explicitly simulated outcome and unresolved risks. A complete simulated pass can advance through reviewed closure; failure or missing evidence must not yield a false pass or release recommendation. Finalization uses existing review and approval contracts. |

Three reproducible demonstration lanes are planned:

1. **Reviewed positive workflow:** scripted model proposals and an
   inert publishing runner generate clearly labeled simulated complete
   passing evidence. The existing session, authorization, gates and
   closure review are real; the QA outcome and human-review fixtures
   are synthetic.
2. **Real native execution:** explicitly authorized local
   PytestExecutionAdapter with the existing DirectChildRunner and
   sequential default regression profile. No remote commands, arbitrary
   arguments or second test engine. Preserve native exit code, validated
   report status, run identity and reconciliation flag. The current
   direct-child runner cannot establish descendant cleanup, so even
   native exit zero and a complete report cannot independently pass G4
   or finalize this workflow. Do not fabricate cleanup or a closure
   verdict. Keep its raw evidence private and expose bounded facts only.
3. **Degraded workflow:** a separate fresh session with denied execution
   before authorization and/or simulated failed complete or missing
   evidence. Preserve observed failure and unresolved risks, demonstrate
   an appropriate NO GO or blocked gate, and distinguish a reviewed
   recommendation from a finalized workflow. No ad hoc recovery or replay.

The actual native operation is an optional, explicitly invoked local
demonstration; ordinary MCP tests use inert doubles. The operator owns
the interpreter, checkout, temporary checkpoint, execution timeout,
budgets and trusted decisions. No live LLM calls, external data,
automatic release, production execution, live GAD adapter qualification
or unrestricted process-tree supervision is included.

## Reproduction and integration scope

Review the four existing scenario references using normal collection;
no additional default tests are required for this case design. The
qualified sequential full default suite remains the actual execution
profile. Retain the verified baseline: Windows 3809 passed / five
expected skips; hosted 3813 passed / one expected skip; separate GAD
53/53; optional MCP 49/49 before capstone implementation.

Lessons 10.4.2–10.4.4 implement the demonstration incrementally. All
applicable regressions, dependency checks, safe output guards, mandatory
hosted jobs and Git integration gates remain required. Documentation
alone does not establish capstone completion.

SEC-IMG-001, issue #80 and ARCH-008 remain open. Strict image security
remains blocked: exit code 42, 14 HIGH findings. No result or closure
recommendation overrides this security boundary.

## Scripted planning demo (10.4.2)

In the existing pinned MCP environment:

```powershell
& $mcpPy -m exercises.agentic_qa.mcp_capstone
```

The SDK 2.4.0 [Client implementation](https://github.com/modelcontextprotocol/python-sdk/blob/v2.4.0/src/mcp/client/client.py)
supports passing an MCPServer directly for local in-process testing.
The capstone uses this direct SDK peer path so that one trusted
application owns the session and reviews, while its MCP client issues
only the existing scoped tools. There is no second operator channel,
network listener or new approval tool. This is not another stdio wire
qualification; the independent stdio integration suite still covers
that transport.

Expected: one workflow at test_design revision 2, two proposed risks,
four catalog links, four required boundary candidates, zero gaps,
three scripted model attempts and 45 synthetic reported tokens;
zero execution attempts. The local reviewer checks the actual projected
plan digest against the independently reconstructed reviewed catalog
before accepting this checkpoint. No execution approval is issued yet.

The example uses actual session and SDK operations but synthetic
model outputs and scripted local review decisions. This checkpoint
establishes planning and coverage mapping, not execution or release
readiness. The output identifies its source and contains only bounded
metadata. Optional MCP count becomes 51; default collection remains
unchanged.

## Controlled native execution (10.4.3)

The original no-argument command still performs planning only.
From the reviewed checkout, the local operator explicitly opts into a
single real sequential regression by running:

```powershell
& $mcpPy -m exercises.agentic_qa.mcp_capstone --native
```

Use the existing pinned MCP environment with the default QA runtime
dependencies and browser installation. The operator must supervise the
run and reconcile any remaining child resources. The CLI owns the
repository path and uses the current interpreter, fixed sequential
profile and 600-second direct-child timeout. The MCP client has an
additional timeout margin. No caller-supplied arguments or environment
are passed to pytest. The native adapter publishes under the existing
private report root; do not publish the report directory or raw output.

The same session completes scripted G3 review, demonstrates an unbound
execution denial with zero attempts, issues a separate local grant for
the exact execution revision and invokes the existing MCP tool once.
The explicit --native invocation is the local operator's authorization;
model proposals and planning reviews remain scripted. Read back the
same run's validated evidence, preserving process status, native exit,
report outcome, diagnostic completeness and reconciliation independently.

Expected on a successful native regression: process completed, exit 0,
complete passing report (if publication succeeds), reconciliation
required, QA verdict unqualified, G4 blocked and workflow still active
in execution revision 3. Do not infer a pass from exit zero. Failure
observations distinguish noncompletion, reported failure, nonzero
exit, missing/inconsistent evidence and zero tests without asserting
a root cause. A failed or incomplete execution is not retried and
cannot establish a release verdict. The existing G4 controller blocks
the handoff where evidence or cleanup is insufficient. No closure
decision is finalized here.

Five optional MCP tests use existing inert publishing/recording runners
to check the authorization boundary, actual receipt and same-run
projection, blocked G4 and failure observations. They do not execute
pytest through the native runner. Complete synthetic outcomes remain
in execution for the separate reviewed closure demonstration in 10.4.4.
Expected optional MCP regression: 56/56; default collection unchanged.

## Reviewed closure and degraded workflow (10.4.4)

Run the two additional opt-in demonstrations from the pinned MCP environment:

```powershell
& $mcpPy -m exercises.agentic_qa.mcp_capstone --reviewed
& $mcpPy -m exercises.agentic_qa.mcp_capstone --degraded
```

Both commands create fresh, isolated sessions. They reuse the actual SDK,
workflow, fixed-profile adapter, report storage and authorization checks
but publish deliberately **simulated** one-execution observations. They
do not start pytest or inspect an image. No model calls are live.
The passing lane enters triage and closure through G4/G5, binds a
scripted review to the exact report digest, demonstrates denial without
a separately issued finalization grant, then finalizes the workflow.
Finalizing a QA report is not permission to release. Its recommendation
is NO GO because strict image security remains blocked, findings are
open and scenario-level execution is not qualified.

The degraded lane publishes a complete simulated failed execution.
The observed assertion failure receives an open blocking disposition
with no invented root cause or resolution. G4 can pass because failed
outcomes remain valid evidence; G5 can pass because the disposition and
gaps are documented. A scripted local review is recorded, finalization
without a grant is rejected, and no finalization grant is issued.
The resulting NO GO is advisory and the workflow remains active in
closure. An additional missing-publication fixture is covered in MCP
regression: native-code simulation zero does not establish a QA pass,
G4 remains blocked, and no closure report or recommendation is created.

| Lane | Evidence source | QA verdict | G4 | Workflow | Recommendation |
| --- | --- | --- | --- | --- | --- |
| Reviewed | Simulated | Passed | Passed | Closure, finalized (revision 6) | NO GO |
| Degraded | Simulated | Failed | Passed | Closure, active (revision 5) | NO GO |
| Missing-publication test | Simulated | Unqualified | Blocked | Execution, active (revision 3) | Not reached |
| Native (--native) | Real local regression | Unqualified when cleanup unconfirmed | Blocked | Execution, active (revision 3) | Not reached |

The previously verified native run on 2026-12-21 reported 3814
executions, exit 0, complete evidence and zero diagnostic observations
or omissions; reconciliation remained required and G4 blocked.
This aggregate report does not prove individual catalog scenario
execution, nor does it establish an image security pass. The closure
examples label the historical security facts (exit 42, 14 HIGH) as a
scripted fixture reference, not a new scan or genuine security approval.
No lane authorizes release, deployment, issue closure, or rerun.

Expected optional MCP suite: 59/59. All original mandatory hosted
checks and full default Windows regression remain integration gates.
