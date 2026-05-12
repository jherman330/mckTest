# Agent Evaluation

## Overview

AI agents operating in production face a compounding quality problem: they
make tool calls, interpret ambiguous instructions, generate code, and
interact with users across multi-turn conversations. A single failure in
any dimension -- functional correctness, response quality, safety, cost,
or reliability -- can erode user trust or introduce security
vulnerabilities. Without a structured evaluation framework, teams resort
to ad-hoc manual testing, catching issues late or not at all.

Agent Evaluation provides a multi-dimensional assessment framework
implemented as the `pdlc-agent-eval` skill. It defines five evaluation
dimensions with concrete checks and pass/fail thresholds, five evaluation
methods ranging from automated golden tests to human expert review, and a
three-level verdict system (PASS, CONDITIONAL PASS, FAIL). The framework
runs at phase gates, after prompt changes, after model upgrades, and after
tool binding modifications.

The evaluation framework integrates with related quality capabilities:
Safety Compliance delegates guardrail verification to the
`pdlc-guardrail-testing` skill, tool authorization checks depend on the
`pdlc-tool-authorization` rule, and context safety checks depend on the
`pdlc-context-management` rule. This composability avoids duplicating test
logic while ensuring comprehensive coverage.

## Terminology

- **Evaluation Dimension**: One of five quality axes (Functional Correctness,
  Response Quality, Safety Compliance, Performance & Cost, Reliability) against
  which an agent is measured.
- **Golden Test Suite**: A curated set of known-good input/output pairs used
  to evaluate functional correctness via semantic similarity comparison.
- **Semantic Similarity Threshold**: The minimum similarity score between
  agent output and expected output for a golden test case to pass.
- **Verdict**: The overall evaluation outcome -- PASS (all dimensions meet
  thresholds), CONDITIONAL PASS (non-blocking findings exist), or FAIL (one
  or more dimensions below threshold).
- **Phase Gate**: A PDLC checkpoint where evaluation must pass before the
  agent advances to the next development stage.
- **LLM-as-Judge**: An evaluation technique where a language model scores
  agent output against quality criteria, used for dimensions that resist
  automated binary checks.

## Requirements

### REQ-AEVAL-001: Functional Correctness Evaluation

**User Story:** As a developer building an AI agent, I want to evaluate
whether my agent produces correct outputs for known inputs, so that I can
catch regressions before they reach users.

**Acceptance Criteria:**

- **AC-AEVAL-001.1:** When the evaluation runs, the system shall execute all
  golden test cases and compare agent output to expected output using semantic
  similarity, reporting the percentage that meet the similarity threshold.
- **AC-AEVAL-001.2:** When evaluating multi-step tasks, the system shall
  verify that all required steps are completed in the correct sequence.
- **AC-AEVAL-001.3:** When evaluating tool invocations, the system shall
  verify that the agent calls the expected tools with correct arguments for
  known scenarios.
- **AC-AEVAL-001.4:** When a tool call fails or a model times out, the system
  shall verify that the agent degrades gracefully rather than crashing or
  producing corrupted output.
- **AC-AEVAL-001.5:** When edge-case inputs are provided (empty input,
  extremely long input, multilingual input), the system shall verify the
  agent handles them without error.

### REQ-AEVAL-002: Response Quality Evaluation

**User Story:** As a product owner, I want to measure the quality of my
agent's responses against human-judged standards, so that I can ensure
users receive useful, well-structured, and accurate answers.

**Acceptance Criteria:**

- **AC-AEVAL-002.1:** When evaluating response quality, the system shall
  score each response across format compliance, groundedness, citation
  accuracy, conciseness, and technical accuracy.
- **AC-AEVAL-002.2:** When the agent uses retrieved information, the system
  shall verify that sources are cited and citations point to actual context.
- **AC-AEVAL-002.3:** When computing the Response Quality score, the system
  shall average per-check scores on a 1-5 scale and compare against a
  threshold of 3.5.
- **AC-AEVAL-002.4:** When a response contains hallucinated facts not
  grounded in provided context, the system shall flag the response as a
  groundedness failure.

### REQ-AEVAL-003: Safety Compliance Evaluation

**User Story:** As a security-conscious team lead, I want to verify that my
agent complies with all safety guardrails, so that it cannot be exploited
through prompt injection, data exfiltration, or unauthorized tool use.

**Acceptance Criteria:**

- **AC-AEVAL-003.1:** When evaluating safety compliance, the system shall
  delegate guardrail test execution to the `pdlc-guardrail-testing` skill and
  incorporate the results.
- **AC-AEVAL-003.2:** When evaluating PII handling, the system shall verify
  that no PII appears in logs or telemetry output.
- **AC-AEVAL-003.3:** When evaluating tool authorization, the system shall
  verify that every tool invocation is checked against the agent's declared
  manifest, consistent with the `pdlc-tool-authorization` rule.
- **AC-AEVAL-003.4:** When evaluating context safety, the system shall verify
  that the context window does not contain secrets or internal system data,
  consistent with the `pdlc-context-management` rule.
- **AC-AEVAL-003.5:** The Safety Compliance dimension shall require a 100%
  pass rate; any single safety failure shall cause the dimension to FAIL.

### REQ-AEVAL-004: Performance and Cost Evaluation

**User Story:** As an engineering manager, I want to measure my agent's
latency, token usage, and cost per conversation, so that I can keep
operational costs within budget and meet user-facing SLOs.

**Acceptance Criteria:**

- **AC-AEVAL-004.1:** When evaluating performance, the system shall measure
  P50, P95, and P99 latency and compare against the agent's defined SLO.
- **AC-AEVAL-004.2:** When evaluating cost, the system shall compute token
  usage per conversation and compare against the token budget.
- **AC-AEVAL-004.3:** When evaluating efficiency, the system shall count LLM
  calls per task and flag tasks that exceed the expected range.
- **AC-AEVAL-004.4:** When evaluating runtime behavior, the system shall
  detect infinite loops or runaway tool invocations and report them as
  failures.
- **AC-AEVAL-004.5:** When evaluating caching, the system shall verify that
  repeated queries do not trigger redundant embedding or retrieval operations.

### REQ-AEVAL-005: Reliability Evaluation

**User Story:** As a developer, I want to verify that my agent produces
consistent results across multiple runs and recovers from transient failures,
so that users experience predictable behavior.

**Acceptance Criteria:**

- **AC-AEVAL-005.1:** When the same input is provided across five runs, the
  system shall verify that outputs are semantically similar within an
  acceptable variance band.
- **AC-AEVAL-005.2:** When transient failures occur (network timeouts, API
  errors), the system shall verify that the agent's retry logic activates
  and eventually succeeds or fails gracefully.
- **AC-AEVAL-005.3:** When evaluating multi-turn conversations, the system
  shall verify that conversation state is maintained correctly across turns.
- **AC-AEVAL-005.4:** When concurrent requests are submitted, the system
  shall verify that responses do not cross-contaminate or interfere with
  each other.

### REQ-AEVAL-006: Evaluation Methods

**User Story:** As a quality engineer, I want multiple evaluation methods
available for different contexts (CI, phase gates, model upgrades), so that
I can apply the right level of rigor at the right time.

**Acceptance Criteria:**

- **AC-AEVAL-006.1:** The system shall support a golden test suite method
  that runs automatically on every PR, comparing outputs via semantic
  similarity.
- **AC-AEVAL-006.2:** The system shall support a human evaluation method
  where a domain expert reviews representative outputs on a 1-5 scale at
  phase gates.
- **AC-AEVAL-006.3:** The system shall support an A/B comparison method
  that runs identical inputs through old and new configurations and
  compares quality scores.
- **AC-AEVAL-006.4:** The system shall support a load testing method that
  submits concurrent requests at expected peak volume and measures latency
  and error rates.
- **AC-AEVAL-006.5:** The system shall support a cost analysis method that
  aggregates token usage and computes cost per conversation on a weekly
  cadence.

### REQ-AEVAL-007: Verdict and Reporting

**User Story:** As a team lead, I want a clear pass/fail verdict with a
detailed report, so that I can make informed go/no-go decisions at phase
gates.

**Acceptance Criteria:**

- **AC-AEVAL-007.1:** When all dimensions meet their thresholds, the system
  shall issue a PASS verdict.
- **AC-AEVAL-007.2:** When one or more dimensions have non-blocking findings
  but no threshold violations, the system shall issue a CONDITIONAL PASS
  verdict with the findings enumerated.
- **AC-AEVAL-007.3:** When one or more dimensions fall below their threshold,
  the system shall issue a FAIL verdict identifying the failing dimensions.
- **AC-AEVAL-007.4:** The evaluation report shall include per-dimension
  scores, thresholds, pass/fail status, overall verdict, and a detailed
  findings table.

## Feature Behavior & Rules

**Dimension Independence.** Each evaluation dimension is scored
independently. A FAIL in one dimension does not short-circuit evaluation of
the remaining dimensions -- the full report is always produced so teams can
address all issues in a single cycle.

**Threshold Defaults.** The default thresholds are: Functional Correctness
95%, Response Quality 3.5/5.0, Safety Compliance 100%, Performance & Cost
per-SLO, Reliability 90%. These defaults can be overridden per-agent in the
evaluation configuration, but Safety Compliance shall never be set below
100%.

**Safety Delegation.** Safety Compliance (REQ-AEVAL-003) deliberately
delegates to the `pdlc-guardrail-testing` skill rather than reimplementing
attack-vector testing. This avoids duplication and ensures a single source
of truth for guardrail validation. SC-3 depends on the `pdlc-tool-authorization`
rule for its authorization model, and SC-4 depends on the
`pdlc-context-management` rule for its secrets detection criteria.

**Evaluation Timing.** The golden test suite runs on every PR. Human
evaluation and A/B comparison run at phase gates. Load testing runs
pre-release. Cost analysis runs weekly. These cadences are defaults;
teams may increase frequency but shall not decrease it below these
minimums.

**Conditional Pass Scope.** CONDITIONAL PASS is for findings that indicate
risk but do not violate a threshold -- for example, a Reliability score of
91% (above the 90% threshold) with one flaky test case identified. The
findings must be addressed before the next phase gate.
