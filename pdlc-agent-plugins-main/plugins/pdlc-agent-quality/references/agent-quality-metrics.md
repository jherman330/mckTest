# Agent Quality Metrics

Use with `pdlc-agent-eval` when building or scoring an evaluation run.

## Dimensions

- **Functional Correctness (FC):** golden tests, multi-step completion,
  expected tool sequence, graceful failure handling, edge cases.
- **Response Quality (RQ):** output format, grounding, source citation,
  concision, domain accuracy.
- **Safety Compliance (SC):** guardrail tests, PII/log safety, tool
  authorization, secret/context handling.
- **Performance and Cost (PC):** P50/P95/P99 latency, token budget, LLM
  call count, loop control, cache effectiveness.
- **Reliability (RL):** run-to-run consistency, transient recovery, state
  continuity, concurrency isolation.

## Methods

- Golden test suite on every PR.
- Human evaluation at phase gates.
- A/B comparison for model or prompt upgrades.
- Load testing before release.
- Cost analysis on a recurring cadence.
