# Agent Permissions and Trust Boundaries

Lesson: 9.1.4.
Date: 2026-12-19.
Baseline: a460f218d451741bc64bedb737c80bb0f330065c.

## Security principles

- Least privilege.
- Default denial of unsupported operations.
- Deterministic authorization outside the LLM.
- Explicit workflow-state restrictions.
- Strict argument and response validation.
- Bounded execution, retries and model consumption.
- Human authorization for privileged operations.
- Preservation of existing framework security contracts.

## Trust boundaries

Treat requirements, issue content, application responses,
retrieved documents, model outputs and tool responses
as potentially untrusted data.

Instructions found in these inputs do not grant authority
to execute additional operations or change policy.

Model-generated actions are proposals rather than
authorized commands.

## Capability policy

| Capability | Policy |
| --- | --- |
| Approved requirement analysis | Allowed |
| Test scenario proposals | Allowed |
| Validated report consumption | Restricted to authorized evidence |
| Approved regression execution | Restricted by arguments, state and budget |
| GAD integration | Sequential execution only |
| Additional execution | Subject to workflow and execution authorization |
| Defect report drafting | Allowed |
| External defect publication | Explicit human authorization |
| Source and test modification | Human-led development workflow |
| Git commit, push and merge | Human-led governance |
| Arbitrary shell execution | Prohibited |
| Arbitrary Docker execution | Prohibited |
| Credential extraction | Prohibited |
| Raw authenticated traffic disclosure | Prohibited |
| Test verdict modification | Prohibited |
| Security policy bypass | Prohibited |

Prohibited operations must not be exposed as agent tools.

## Execution authorization

Validate before execution:

1. Operation identity.
2. Supported argument schema.
3. Current workflow state.
4. Applicable permission scope.
5. Human approval when required.
6. Remaining execution and resource budgets.
7. Existing framework prerequisites.

Approval must originate from a trusted authorization
mechanism rather than a model-generated claim.

Production approvals must be attributable to the
specific authorized operation and its parameters.

## Evidence access

Agents must access only approved evidence associated
with authorized execution identities.

Do not select reports based only on modification time.

Validate publication status, supported schemas, run
identity, declared digests and evidence completeness.

Do not expose raw credentials, authenticated browser
state, native pytest output or unrestricted filesystem
content to the model.

Missing or invalid evidence must not produce an
inferred successful test outcome.

## Budget enforcement

Bound applicable execution time, execution attempts,
model requests, token usage and resource consumption.

The orchestrator must enforce budgets independently
of model requests or recommendations.

Routine CI must remain independent of paid LLM
service availability.

## Conceptual verification

A temporary deterministic authorization experiment
evaluated thirteen scenarios.

Allowed: 4/4.

- Default sequential regression.
- Default parallel regression.
- Sequential GAD integration.
- Current-run report access.

Denied: 9/9.

- Parallel GAD integration.
- Unknown suite.
- Unexpected argument.
- Boolean worker count.
- Incorrect workflow state.
- Exhausted execution budget.
- Arbitrary shell execution.
- Unrelated run report access.
- Git mutation.

Total result: 13/13 passed.

The experiment validated selected policy decisions,
not actual production authorization or tool execution.

Run identities, budget consumption and execution requests
were simulated.

Comprehensive malformed input handling, trusted approval
mechanisms, actual budget accounting, evidence validation
and security qualification remain implementation tasks.

## Security references

Reviewed on 2026-12-19:

- https://genai.owasp.org/llm2026/llm012026-prompt-injection/
- https://genai.owasp.org/llmrisk/llm062025-excessive-agency/

## Related contracts

- [Agentic readiness inventory](agentic-readiness-inventory.md)
- [State-driven STLC methodology](agentic-stlc-methodology.md)
- [Execution readiness](execution-readiness.md)
- [Safe reporting](safe-reporting-contract.md)
- [GAD resource lifecycle](gad-resource-lifecycle.md)
- [CI/CD architecture](ci-cd-architecture.md)

Existing strict image security acceptance remains blocked.
SEC-IMG-001, issue #80 and ARCH-008 remain open.
