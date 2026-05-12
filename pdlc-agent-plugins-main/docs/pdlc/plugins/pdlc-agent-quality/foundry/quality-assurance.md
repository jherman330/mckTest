# Quality Assurance — Feature Blueprint

## Feature Summary

Quality Assurance provides a suite of four evaluation and review frameworks for agentic AI systems, delivered as skills and companion rules within the `pdlc-agent-quality` plugin. The group serves AI engineers, platform teams, and security reviewers who need structured, repeatable quality validation across agent behavior, prompt design, RAG pipelines, and safety boundaries. Together, the children address requirements for agent evaluation (REQ-AEVAL), guardrail testing (REQ-GTST), prompt review (REQ-PREV), and RAG evaluation (REQ-REVAL).

## Component Blueprint Composition

- **@Agent Evaluation** — Multi-dimensional assessment across five dimensions (Functional Correctness, Response Quality, Safety Compliance, Performance & Cost, Reliability) using golden test suites, human evaluation, A/B comparison, and load testing, producing a PASS / CONDITIONAL PASS / FAIL verdict.
- **@Guardrail Testing** — Adversarial validation with 17 attack vectors across four categories (Prompt Injection, Data Exfiltration, Tool Abuse, Output Safety), paired with false-positive validation to ensure guardrails block attacks without degrading normal functionality.
- **@Prompt Review** — Dual skill/rule architecture: a 21-check rubric across Structure, Safety, Effectiveness, and Maintenance categories (skill), plus 14 hard constraints enforced at all times (rule), with P1/P2/P3 severity classification.
- **@RAG Evaluation** — Metrics-driven framework with 14 metrics across Retrieval Quality, Context Quality, and Answer Quality tiers, each mapped to a specific RAG pipeline stage for precise failure diagnosis, backed by a minimum 50-triple evaluation dataset.

## Cross-Cutting Concerns

**Shared evaluation pattern:** All four children follow the same structural pattern: define a rubric or metric set → evaluate against thresholds → classify findings by severity → produce a structured verdict report. This consistency enables teams to apply the same review workflow regardless of the quality domain.

**Common severity model:** Each child uses a three-level severity classification — P1/Block, P2/Fix-before-merge, P3/Advisory (prompt review, guardrail testing) or Critical/Significant/Minor thresholds (agent evaluation, RAG evaluation). Safety-related findings are always the highest severity and non-negotiable.

**Skill-as-reviewer pattern:** All four children are implemented as skill definitions interpreted by the AI agent, not as runtime libraries. The agent itself is the evaluation executor, enabling cross-harness portability (Cursor, Copilot, Droid) without platform-specific dependencies.

**Delegation and composability:** Agent Evaluation's Safety Compliance dimension (SC-1) delegates to Guardrail Testing rather than reimplementing attack vectors. Guardrail Testing references the `pdlc-tool-authorization` rule; Prompt Review references the `pdlc-prompt-safety` rule; RAG Evaluation references the `pdlc-context-management` rule. This ensures a single source of truth for each quality concern.

**Rule/skill duality:** Three of the four children pair an on-demand skill with an always-on rule (prompt-safety, tool-authorization, context-management). The rule enforces hard constraints continuously; the skill provides nuanced, advisory evaluation during explicit reviews.

## System Contracts

### Key Contracts

- Each evaluation dimension or check runs to completion independently — a failure in one dimension never short-circuits evaluation of others.
- Safety thresholds are immutable: 100% pass rate for guardrail vectors (zero bypasses), 100% citation accuracy for RAG, and all Safety checks at P1 for prompt review. No configuration can downgrade these.
- Verdicts always include per-dimension/per-check scores, thresholds, and detailed findings. An incomplete report defaults to FAIL.

### Integration Contracts

- Agent Evaluation (SC-1) invokes Guardrail Testing with identical configuration and thresholds as standalone invocation; results are incorporated without modification.
- The `pdlc-tool-authorization`, `pdlc-prompt-safety`, and `pdlc-context-management` rules operate independently of their companion skills, enforcing constraints even when the skill is not explicitly invoked.
- All four children produce structured reports consumable at PDLC phase gates and PR reviews.

## Installation Behavior

Rules from this plugin (`pdlc-tool-authorization`, `pdlc-prompt-safety`,
`pdlc-context-management`) are installed to harness rule directories via
`plugins-install.sh`. Once installed, rules are always-on — they enforce
constraints continuously during agent operation without requiring explicit
invocation. Skills remain on-demand and are invoked during review cycles or
phase gates.

## Architecture Decision Records

### ADR-001: Skill-Based Evaluation Over Runtime Libraries

**Context:** The quality frameworks must work identically across all harnesses (Cursor, Copilot, Droid) without platform-specific runtime dependencies.

**Decision:** All four children are implemented as skill definitions that the AI agent interprets and executes, rather than as standalone test frameworks or runtime libraries.

**Consequences:** Cross-harness portability with zero infrastructure dependencies. Evaluation quality depends on the agent's ability to follow skill instructions, which is acceptable because several evaluation dimensions inherently require LLM judgment. Automated test frameworks would provide more deterministic execution but cannot handle the semantic evaluation required by Response Quality, Reliability, and Context Relevance checks.

### ADR-002: Delegation Over Duplication for Safety Concerns

**Context:** Safety validation spans multiple children — agent evaluation needs guardrail results, guardrail testing needs tool-authorization enforcement, RAG evaluation needs context management.

**Decision:** Each child delegates to the authoritative source rather than reimplementing. SC-1 delegates to Guardrail Testing; guardrail checks reference tool-authorization; RAG checks reference context-management.

**Consequences:** Single source of truth for each quality concern. Updates to attack vectors or constraints automatically propagate to all consumers. The tradeoff is inter-component dependency — if a delegation target is unavailable, the dependent dimension fails explicitly rather than silently skipping.
