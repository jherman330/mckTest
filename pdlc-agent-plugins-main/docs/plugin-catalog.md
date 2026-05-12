# Plugin Catalog

This catalog explains what each plugin adds, what problem it solves, and
when it activates so teams can adopt only the capabilities they need.

Every plugin installs independently. Start with one, see if it earns its
keep, add more when you're ready.

---

## At a Glance

| Plugin | What It Does | Lifecycle Phase | Worth It If ... |
|--------|--------------|-----------------|-----------------|
| [pdlc-artifacts](#pdlc-artifacts) | Brownfield slicing and reverse-engineering | Discovery -> Documentation | You have an existing codebase that needs PDLC documentation |
| [pdlc-quality-gates](#pdlc-quality-gates) | Testing, review, and execution discipline | Implementation -> Verification | You've had an agent skip tests, ignore the spec, or submit code you had to QA yourself |
| [pdlc-agent-guardrails](#pdlc-agent-guardrails) | Behavioral boundaries and safety rails | Always on | You've had an agent force-push, install a surprise dependency, or touch files you didn't ask about |
| [pdlc-focus-model](#pdlc-focus-model) | Think/do methodology and context recovery | Always on | You want agents to right-size analysis and maintain coherence across sessions |
| [pdlc-skill-authoring](#pdlc-skill-authoring) | Reusable skill authoring protocol | Authoring | You create or maintain `SKILL.md` definitions |
| [pdlc-agent-quality](#pdlc-agent-quality) | Quality patterns for LLM-powered apps | Verification | You're building apps that use LLMs, RAG, or agent orchestration |
| [pdlc-data-quality](#pdlc-data-quality) | Quality patterns for data pipelines | Verification | You work with data contracts, schemas, PII, or lakehouse pipelines |

---

## Where Plugins Fit

| Phase | Plugins Active | What They Do There |
|-------|----------------|--------------------|
| **Discovery** | pdlc-artifacts | Brownfield slicing, reverse-engineering, traceability extraction from existing code |
| **Planning** | pdlc-focus-model | Right-size discovery, planning, decomposition, and context checkpoints |
| **Implementation** | pdlc-quality-gates | Think-then-do separation, structured work order execution, unit/integration/acceptance testing, BDD scenarios |
| | pdlc-agent-guardrails | Blast-radius gates, git commit governance, scope discipline |
| **Verification** | pdlc-quality-gates | Test review, principal engineer review, sync-check against specs, mutation testing |
| | pdlc-agent-quality | Prompt review, RAG evaluation, agent evaluation, guardrail testing |
| | pdlc-data-quality | Data quality review, contract validation, schema evolution assessment |
| | pdlc-agent-guardrails | Output self-check catches secrets and PII before completion |

---

## Plugin Profiles

### pdlc-artifacts

Local-file brownfield slicing and reverse-engineering: extract requirements,
blueprints, and traceability from existing codebases without network access
or remote services. Works entirely against local source roots.

### pdlc-quality-gates

Execution-phase enforcement: skills, droids, rules, and hooks that keep
implementation tied to tests and review evidence. It includes think-then-do,
work order execution, testing skills, principal/test review, and safety hooks.

### pdlc-agent-guardrails

Behavioral boundaries for AI coding agents: blast-radius gates, git commit
governance, scope discipline, output self-checks, and context-aware reference
loading.

### pdlc-focus-model

Shared methodology for separating thinking from doing, maintaining coherent
session state, and choosing the right amount of process for the task.

### pdlc-skill-authoring

A protocol for creating high-quality reusable skills with clear triggers,
inputs, workflows, and verification requirements.

### pdlc-agent-quality

Quality patterns for LLM applications: prompt review, RAG quality, agent
evaluation, and guardrail testing.

### pdlc-data-quality

Quality patterns for data platforms: data quality review, contract validation,
PII classification, retention, and schema evolution.

---

## Suggested Adoption Path

Start with `pdlc-agent-guardrails`, `pdlc-focus-model`, and
`pdlc-quality-gates`. Add `pdlc-artifacts` when documenting an existing
codebase. Add `pdlc-agent-quality` or `pdlc-data-quality` when those domains
are part of your system. Add `pdlc-skill-authoring` when you start publishing
skills for others.
