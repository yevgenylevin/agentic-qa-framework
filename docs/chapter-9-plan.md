# Chapter 9 - Agentic QA Engineering

Planning date: 2026-12-19.
Status: Approved; implementation not started.
Baseline: b64b3013e3a85bed552a847da2931e06ffff831b.

## Objectives

- Extend the existing framework with agentic QA capabilities.
- Implement a state-driven software testing life cycle.
- Integrate LLMs through validated, provider-independent interfaces.
- Introduce controlled agent tool execution.
- Enable requirements analysis, risk planning and test design.
- Implement evidence-based failure triage.
- Establish requirements-to-closure traceability.
- Evaluate agent accuracy, reliability, security and cost.

## Accepted baseline

- Chapter 8 completed: 36/36 sublessons.
- Default regression collection: 2585 tests.
- Windows regression: 2580 passed, 5 expected skips.
- Hosted Linux native regression: 2584 passed, 1 expected skip.
- Hosted Linux container regression: 2584 passed, 1 expected skip.
- Sequential GAD integration: 53 passed.
- Structured reporting qualification: 77/77.
- Controlled security qualification: 18/18.
- Protected main branch and mandatory CI checks operational.
- Strict image security verdict: 42.
- Fourteen blocking vulnerability records in the verified scan.
- SEC-IMG-001, issue #80 and ARCH-008 remain open.

## State-driven STLC architecture

The approved architecture incorporates independently implemented
concepts from the user-supplied TESPECT state-driven STLC
reference diagram reviewed on 2026-12-19.

Workflow phases:

1. Requirements analysis.
2. Risk planning.
3. Test design.
4. Controlled test execution.
5. Evidence-based failure triage.
6. QA closure reporting.

Each applicable phase has explicit entry and exit conditions.

Specification gaps may return the workflow to requirements
analysis. Test or environment issues may require investigation,
test design correction or controlled reruns.

Failure classification must distinguish:

- Specification gap.
- Test defect.
- Environment or infrastructure issue.
- Suspected or confirmed product defect.
- Insufficient evidence.

Release recommendations:

- GO.
- CONDITIONAL GO.
- NO GO.

Recommendations do not authorize deployment or override
existing functional or security outcomes.

## Engineering constraints

- Reuse existing framework entry points and execution contracts.
- Do not introduce a second test execution engine.
- Preserve deterministic test outcomes independently of LLM output.
- Establish explicit agent permissions and tool allowlists.
- Validate tool arguments, model responses and state transitions.
- Enforce time, execution, retry and token budgets.
- Require human authorization for Git mutations and additional
  privileged actions.
- Do not expose unrestricted shell, Docker or credential access.
- Treat specifications, application content, reports and tool
  responses as potentially untrusted input.
- Do not send sensitive or unapproved data to external providers.
- Preserve report integrity, run identity and evidence completeness.
- Do not infer root causes from diagnostic categories alone.
- Do not invent evidence or alter actual test verdicts.
- Preserve GAD isolation, resource ownership and sequential execution.
- Preserve existing security gates and outstanding findings.
- Keep ordinary CI independent of paid LLM service availability.
- Use synthetic evaluation data and deterministic provider doubles.
- Apply risk-based regression and coding-agent allowance policies.

## Lesson 9.1 - Agentic AI Fundamentals and Architecture

### 9.1.1 - Existing framework inventory and agentic readiness

### 9.1.2 - LLMs, agents, workflows, tools and orchestration

### 9.1.3 - State-driven STLC methodology

### 9.1.4 - Agent permissions and trust boundaries

### 9.1.5 - Target architecture and acceptance

Acceptance:
The agentic architecture, component boundaries, supported
operations and implementation sequence are approved.

## Lesson 9.2 - LLM Integration

### 9.2.1 - Model APIs, tokens, context and costs

### 9.2.2 - Provider-independent LLM interface

### 9.2.3 - Structured outputs and schema validation

### 9.2.4 - Timeouts, retries, errors and token budgets

### 9.2.5 - Mock provider and controlled live-model qualification

Acceptance:
A reusable model interface supports validated structured
responses and bounded execution independently of a specific
provider.

## Lesson 9.3 - State Machine and Workflow Management

### 9.3.1 - STLC states, events and transition contracts

### 9.3.2 - Deterministic quality gates

### 9.3.3 - Workflow persistence and recovery

### 9.3.4 - Controlled rollback, retry and human approval

### 9.3.5 - State machine regression and acceptance

Acceptance:
Workflow transitions, gate enforcement, recovery and
termination are independently verified.

## Lesson 9.4 - Agent Tools and Safe Test Execution

### 9.4.1 - Tool contracts and argument validation

### 9.4.2 - Existing pytest execution interface integration

### 9.4.3 - Controlled GAD and browser execution

### 9.4.4 - Report identity, integrity and completeness validation

### 9.4.5 - Unauthorized actions and controlled failure testing

Acceptance:
Approved test operations execute through existing framework
interfaces with validated input and evidence.

## Lesson 9.5 - Intelligent QA Planning and Test Design

### 9.5.1 - Requirements analysis and ambiguity detection

### 9.5.2 - Risk assessment and test prioritization

### 9.5.3 - Boundary values, negative scenarios and test data

### 9.5.4 - Test selection and proposed new scenarios

### 9.5.5 - Requirements traceability and coverage gates

Acceptance:
A requirement can be transformed into a structured,
risk-based and traceable test plan.

Traceability must use approved scenario identifiers without
weakening existing safe-report disclosure restrictions.

## Lesson 9.6 - Intelligent Failure Analysis

### 9.6.1 - Structured diagnostic evidence consumption

### 9.6.2 - Specification, test, environment and product issues

### 9.6.3 - Confidence, uncertainty and evidence sufficiency

### 9.6.4 - Controlled reruns and defect report generation

### 9.6.5 - Failure classification evaluation

Acceptance:
Failure classifications and recommendations are supported
by available evidence. Insufficient evidence is explicitly
represented.

## Lesson 9.7 - End-to-End Agentic STLC Workflow

### 9.7.1 - Requirements-to-execution orchestration

### 9.7.2 - Feedback loops and clarification records

### 9.7.3 - QA closure reports and release recommendations

### 9.7.4 - GAD practical case study

### 9.7.5 - End-to-end workflow qualification

Acceptance:
An approved user story progresses through a controlled
STLC workflow to a traceable QA closure report.

The previously documented GAD search failure is a candidate
for the practical case study, subject to reproducibility and
evidence availability.

## Lesson 9.8 - Agent Evaluation and Final Integration

### 9.8.1 - Evaluation datasets and labeled reference scenarios

### 9.8.2 - Reasoning, tool selection and traceability evaluation

### 9.8.3 - Prompt injection, hallucination and unauthorized actions

### 9.8.4 - Cost, latency and reliability measurements

### 9.8.5 - CI integration, documentation and chapter closure

Acceptance:
Agentic functionality, limitations, safety controls and
evaluation results are independently verified.

## Technology selection

Core:

- Python.
- LLM APIs.
- Structured outputs and schema validation.
- Agent tool calling.
- State machines and workflow orchestration.
- Agent evaluation.

Reuse:

- Pytest.
- Playwright.
- Existing REST API and database components.
- Docker and GAD.
- GitHub Actions.
- Existing reporting and diagnostic infrastructure.

Evaluate before adoption:

- OpenAI Agents SDK.
- LangGraph.
- Additional agent orchestration dependencies.
- Multiple specialized agents.

Do not introduce RAG, vector databases or additional
infrastructure without a justified requirement.

## Verification strategy

- Deterministic unit and integration tests.
- Mock model provider with controlled responses.
- Explicit qualification of real model integrations.
- Labeled evaluation scenarios and independent evidence.
- Invalid transitions and malformed response testing.
- Timeout, retry and budget exhaustion testing.
- Prompt injection and unauthorized operation testing.
- Separate functional regression and agent evaluation outcomes.
- Preserve mandatory CI checks and independent remote verification.
- No unnecessary duplicate regression executions.

## Subsequent chapter

Chapter 10 - MCP and Final Project.

Expose qualified QA capabilities through controlled MCP
interfaces, integrate external AI consumers and complete
final portfolio qualification.

The overall course remains limited to ten chapters.

## Planning checkpoint

Planned lessons: 8.
Planned sublessons: 40.
Completed sublessons: 0.

Next: Lesson 9.1.1 - Existing Framework Inventory and Agentic Readiness.
