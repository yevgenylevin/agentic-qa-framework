# Agentic QA Target Architecture

Lesson: 9.1.5.
Date: 2026-12-19.
Baseline: bb0b008dbacc82e997dd578b7b7d6d70613eec7d.

## Architecture decision

Extend the existing QA framework with a controlled
state-driven STLC orchestration layer.

Do not introduce a second test execution engine.

The initial architecture uses one agentic workflow
with specialized QA responsibilities and deterministic
control of permissions, transitions and execution.

## Component responsibilities

| Component | Responsibility |
| --- | --- |
| Model provider | Request and receive bounded model responses |
| Typed contracts | Validate model, workflow and tool data |
| STLC orchestrator | Manage workflow phases, transitions and gates |
| Workflow storage | Persist state, revisions and historical decisions |
| Authorization policy | Enforce permissions, state and budget restrictions |
| Tool registry | Expose only approved typed operations |
| Execution adapters | Invoke existing qualified QA entry points |
| Evidence consumer | Validate execution identity, provenance and report data |
| QA planning | Requirements, risk analysis and test scenario proposals |
| Failure triage | Evidence-based classification and recommendations |
| Closure reporting | Produce traceable QA closure recommendations |
| Evaluation | Measure agent behavior, safety, cost and reliability |

## Dependency direction

Human or future MCP consumers invoke the agentic
orchestration interface.

The orchestrator coordinates the model provider,
workflow storage, deterministic authorization and
approved tool registry.

The model provider proposes structured responses.
It does not directly execute tools or mutate workflow
state.

Authorization is enforced outside the model provider.

Execution adapters invoke existing framework entry
points under their established restrictions.

The existing QA framework does not depend on the
agentic layer.

## Logical architecture

- Human or MCP consumer -> STLC orchestrator.
- STLC orchestrator -> LLM provider.
- LLM provider -> structured proposal -> orchestrator.
- STLC orchestrator -> workflow state and history.
- STLC orchestrator -> authorization and budgets.
- Authorization -> approved tool registry.
- Tool registry -> execution adapters.
- Execution adapters -> existing QA framework.
- Existing QA framework -> existing reporting.
- Existing reporting -> validated evidence consumer.
- Validated evidence consumer -> orchestrator.
- Orchestrator -> QA closure report.
- Orchestrator -> agent evaluation.

## Workflow methodology

Preserve the six STLC phases and five progression
gates defined in the approved methodology.

Track workflow status independently from test outcome
and QA recommendation.

Feedback transitions require applicable authorization,
bounded retries and revision-aware invalidation of
affected downstream approvals.

Historical execution evidence remains attributable
to the requirements, scenarios and execution identity
under which it was produced.

## Execution and evidence boundaries

Preserve existing pytest, Playwright, REST API,
SQL, Docker and GAD execution contracts.

Use typed allowlisted execution operations with
bounded arguments, time and resource consumption.

Do not expose arbitrary shell or Docker commands,
credentials or unrestricted filesystem access.

GAD execution must remain sequential and preserve
existing lifecycle ownership requirements.

Distinguish agent workflow identity from individual
QA execution identities.

Consume only approved, authorized execution evidence.

Verify publication status, supported schemas,
run identity, integrity and evidence completeness.

Preserve original process exit status and actual
test outcomes.

Do not infer a successful test outcome from missing,
invalid or incomplete evidence.

Do not expose raw authenticated traffic, browser
state or unrestricted diagnostic content to models.

## Technology selection

Selected initial approach:

- Python orchestration.
- Existing Pydantic and JSON Schema capabilities.
- Provider-independent LLM contracts.
- Deterministic test doubles.
- Existing pytest and framework execution interfaces.

Provider selection and required SDK dependencies
will be evaluated during Lesson 9.2.

Deferred pending justified requirements:

- OpenAI Agents SDK orchestration.
- LangGraph orchestration.
- Multiple autonomous agents.
- RAG and vector database infrastructure.

Official orchestration framework documentation
reviewed on 2026-12-19:

- https://openai.github.io/openai-agents-python/
- https://docs.langchain.com/oss/python/langgraph/persistence

No additional orchestration dependency is approved
at this checkpoint.

## Repository organization

Proposed implementation package: exercises/agentic_qa.

Introduce implementation modules incrementally according
to their responsibilities.

Preserve existing package locations and entry points.

Deterministic agentic unit and integration tests must
participate in existing default regression discovery.

Real provider qualification must be explicitly enabled
and must not require paid model services during
ordinary regression or routine CI execution.

## Implementation sequence

| Lesson | Scope |
| --- | --- |
| 9.2 | LLM integration |
| 9.3 | State machine and workflow management |
| 9.4 | Agent tools and safe test execution |
| 9.5 | Intelligent QA planning and test design |
| 9.6 | Intelligent failure analysis |
| 9.7 | End-to-end agentic STLC workflow |
| 9.8 | Evaluation and final integration |

Chapter 10 will expose qualified capabilities through
controlled MCP interfaces and complete portfolio
integration.

## Acceptance requirements

- Model provider contracts independently testable.
- Structured responses validated before consumption.
- Explicit workflow transitions and gate enforcement.
- Revision-aware workflow persistence and recovery.
- Deterministic permissions and budget enforcement.
- Existing execution contracts preserved.
- Validated and traceable evidence consumption.
- Evidence-based failure classifications.
- Explicit insufficient evidence handling.
- Reproducible end-to-end QA workflow.
- Security and unauthorized operation testing.
- Measurable agent evaluation.
- Existing functional regression and CI contracts preserved.

Strict image security acceptance remains blocked.
SEC-IMG-001, issue #80 and ARCH-008 remain open.

## Related architecture documents

- [Chapter 9 plan](chapter-9-plan.md)
- [Agentic readiness inventory](agentic-readiness-inventory.md)
- [STLC methodology](agentic-stlc-methodology.md)
- [Agent permissions and trust boundaries](agentic-trust-boundaries.md)
- [Existing framework target architecture](target-architecture.md)
- [Execution readiness](execution-readiness.md)

## Lesson 9.1 acceptance scope

Architecture and conceptual design completed.

Temporary experiments:

- Agent loop: 3/3.
- State transitions: 8/8.
- Authorization decisions: 13/13.
- Total conceptual scenarios: 24/24.

These experiments used simulated responses and
policy inputs. They do not establish production
agent, model, security or execution qualification.

No permanent runtime implementation or new
dependencies introduced in Lesson 9.1.
