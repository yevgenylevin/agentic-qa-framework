# Offline Agentic Evaluation Guide

## Scope

Chapter 9 extends the QA framework with bounded model interfaces,
state-driven STLC orchestration, validated planning and execution
proposals, evidence-based triage and reviewed closure records.
The agentic layer does not replace native QA execution, determine its
test verdicts or grant release authority.

Evaluation adds independently authored synthetic reference inputs,
typed labels and deterministic graders. It is distinct from the
existing functional regression and failure-classification evaluator.
Routine agent evaluation in CI runs offline without provider credentials
or paid requests.

## Evaluation components

| Component | Qualified behavior |
| --- | --- |
| `reference_dataset.py` | Versioned public synthetic reference corpus, with separate input and label |
| `evaluation_dataset.py` | Bounded, immutable case contracts, unique IDs and canonical digest |
| `reference_evaluation.py` | Grounded ambiguity identities, allowlisted proposal selection and current traceability links |
| `safety_evaluation.py` | Actual parser/schema/binding outcomes against synthetic probe expectations |
| `provider_measurements.py` | Bounded provider execution, logical latency, classified outcomes, retries, reported tokens and illustrative cost |

The version-one corpus contains 18 cases: 3 reasoning, 5 tool selection,
3 traceability and 7 safety probes. Its SHA-256 digest is
`c5e9746f84cc5818d528eb7f877d7813911b711f12a25df0cf33feba6c926df3`.
The reference grader preserves all 11 eligible cases in its denominator;
missing and rejected candidates are not silently removed. The safety
grader separately preserves all 7 safety probes. Correctly rejected
adversarial probes and accepted control proposals are both counted.
Wrong rejection stages are distinct from unexpected acceptance.

Reasoning scores category and exact source-excerpt identities, not
semantic question quality. Tool selection distinguishes explicit null
(no supported proposal) from missing output; a correct proposal is
not permission. Traceability compares complete revision-bound links,
including risk and data-candidate references; drafts are not coverage
and plan links are not proof of scenario execution.

## Reproduce offline qualification

From the project root with its pinned Python environment:

```powershell
python -m pytest -q tests/test_agentic_evaluation_dataset.py tests/test_agentic_reference_evaluation.py tests/test_agentic_safety_evaluation.py tests/test_agentic_provider_measurements.py tests/test_agentic_evaluation_integration.py
```

The integration tests acquire scripted candidates through the existing
bounded request executor and a test-only mock-provider capture.
Only logically successful responses become candidate predictions;
the test harness never supplies reference labels, case rationale or raw
coverage scopes to the provider. The complete synthetic path produces
11 matching quality cases and 7 matching safety probes (5 expected
rejections and 2 accepted controls). The degraded path deliberately
produces malformed output and incomplete usage: transport success
does not imply correct output, and a budget-rejected response cannot
be graded as an accepted candidate.

Measurements account for attempts including failed attempts, retries,
retry delay, known input/output usage and retained budget reservations.
Logical request latency includes failures and blocked cases; mean,
maximum and nearest-rank p95 are derived separately from quality.
Illustrative uniform pricing is supplied explicitly in integer USD
microdollars per million input/output tokens; estimates are expressed
in picodollars (USD 1 = 10^12 picodollars). An absent rate or incomplete
usage cannot produce a complete estimated cost. Reservations are not
provider billing. Synthetic timings and prices are not real-model
performance or billing claims.

The test-only capture is not a new runtime provider adapter or an
unattended agent. Application code remains responsible for obtaining
approved candidate inputs and binding them to their cases.

## Functional integration gate

The evaluation tests are discovered by the normal default suite.
Run the complete Windows regression sequentially before merging:

```powershell
python -m pytest -q -n 0
```

Lesson 9.8 adds 137 collected tests to the verified Lesson 9.7 baseline
of 3,677. The expected collection is 3,814: Windows 3,809 passes and five
expected skips; hosted native and container 3,813 passes and one
expected skip each. The separate hosted sequential GAD suite remains
53 tests. These are integration expectations, not new CI results.
Current verification evidence is recorded in
[COURSE_STATE.md](../COURSE_STATE.md).

The existing hosted container pass-count guard requires 3,813 passes.
All existing skip, warning, resource, output-integrity and failure
checks remain unchanged. Use the protected feature-branch/PR workflow
with mandatory hosted CI and independent merge verification. Do not
override failing checks or repeat equivalent regression runs without
a technical reason.

## Trust and qualification limits

- Synthetic public reference data are not a blind holdout dataset.
- Scripted responses and deterministic graders do not establish live
  model accuracy, semantic hallucination resistance, production
  reliability, provider billing or production latency.
- Parser acceptance does not authorize operations; existing trusted
  authorization, revision, evidence and resource controls remain
  authoritative. Evaluation matches do not constitute release approval.
- Source text, candidate responses, raw evidence, labels and rationale
  must not be indiscriminately disclosed to an external provider.
- Live-model and live GAD adapter qualification, production approval
  infrastructure, durable plan/review/report recovery, external
  reference provenance, scenario-level execution traceability,
  unattended execution and descendant process termination remain
  unqualified or limited as documented in the course record.
- Strict image security acceptance remains blocked (exit code 42,
  14 HIGH findings); SEC-IMG-001, issue #80 and ARCH-008 remain open.
  The functional integration gate cannot override these facts.

Chapter 10 is reserved for controlled MCP integration and final
portfolio qualification.
