# Feature: PDLC Validator — Post-Deploy Feedback Loop

> Source: 8090 Software Factory Training PDF, slide 80
> ("After Deploy: Validator and the Operational Feedback Loop").
> Coverage gap **L1** in
> `.agents/work/20260506_1211-pdf-governance-gap-analysis.md`.

## Summary

A post-deployment feedback ingestion path that links operational
signals (user reports, SLO breaches, security events) back to the
specific feature, blueprint, PRD, and discovery artifact that
authorized the work. Closes the audit chain so every defect becomes
diagnostic evidence about an upstream gap (intent, spec, or process).

## Problem

The PDF asserts a complete loop: *"Feedback maps to features →
features map to PRD → PRD maps to discovery. Every piece of feedback
is traceable to an original intent decision."* Today nothing in this
repo ingests post-deploy feedback or maps it to upstream artifacts.
Without this stage:

- Bug reports become tickets with no linkage to the PRD or blueprint
  that allowed the gap.
- Operational SLO breaches and security events are not classified
  as intent / spec / process gaps.
- The "quality ceiling feedback loop" stays aspirational.

## Personas

- **Product Manager** receiving production feedback who needs to
  decide: PRD update? Blueprint update? Process update?
- **Tech Lead / Architect** investigating a production incident who
  needs to trace it to the blueprint section that should have
  prevented it.
- **Agent Operator** running a Validator session to ingest, classify,
  and route feedback.

## Functional Requirements

### FR-1: Feedback record schema

Validator shall accept feedback records with the following fields:

```yaml
id: VAL-2026-0001
source: user_report | slo_breach | security_event | uat | manual
captured_at: 2026-05-15T14:22:00Z
feature_id: FEAT-help-desk-ticketing  # links to PRD
blueprint_id: BP-help-desk-ticketing-api
work_order_ids: [WO-1234]              # optional, last-known
severity: critical | high | medium | low
description: |
  Free-text description from the source.
acceptance_criterion_violated: AC-12   # optional
slo_violated:                          # optional
  name: ticket_create_p99_latency
  target: 500ms
  observed: 1700ms
threat_model_violated: TM-7            # optional
```

Records shall live as markdown-with-frontmatter under
`docs/pdlc/validator/<YYYY>/<MM>/<id>.md`.

### FR-2: Three-way gap classification

Each Validator record shall be classified into exactly one of:

- **Intent gap** — PRD did not specify this requirement / acceptance
  criterion / persona need. Routes to Refinery (PRD update).
- **Spec gap** — PRD was correct but Blueprint did not specify
  failure mode, schema, or contract. Routes to Foundry (Blueprint
  update).
- **Process gap** — PRD and Blueprint were correct but Work Order
  agent instructions or Definition of Done allowed the slip. Routes
  to Planner (WO instruction update).

The Validator skill shall guide the human operator through this
classification using the upstream artifacts as reference.

### FR-3: Upstream-link verification

When a Validator record references a `feature_id`, `blueprint_id`,
or `work_order_ids`, the skill shall verify the targets exist (file
or work-tracker linkage) and warn on dangling references.

### FR-4: Routing actions

After classification, the Validator skill shall produce a routing
report listing:

- Which artifact to update (PRD section, blueprint section, WO
  template).
- Suggested edit summary.
- Whether a new Work Order should be created (and if so, with what
  acceptance criteria).

The skill shall NOT auto-edit upstream artifacts; routing is
recommendation only.

### FR-5: Operational signal ingestion

Validator shall support ingestion of operational signals via:

- A CLI: `validator ingest --source slo_breach --file alert.json`.
- A skill: `pdlc-validator-ingest` for conversational use.
- An optional webhook endpoint (out of scope for v1; FR-7).

JSON / YAML inputs from common observability sources (Prometheus
alert payload, GitHub issue, generic JSON) shall map to the FR-1
schema via configurable adapters under
`plugins/pdlc-validator/adapters/`.

### FR-6: Feedback-to-discovery traceability

Validator shall produce a periodic traceability report
(`docs/pdlc/validator/reports/<period>.md`) summarizing:

- Counts by gap type (intent / spec / process).
- Top features by feedback volume.
- Top discovery artifacts implicated by intent gaps (e.g. "12
  records traced to incomplete persona definition for `Persona-IT-Admin`").

Rationale: this report is the operational evidence that the quality
ceiling thesis (slide 21) is or is not holding.

### FR-7: Webhook ingestion *(deferred)*

A long-running webhook endpoint to receive automated signals from
observability platforms. Out of scope for v1 — manual / CLI ingestion
first.

## Non-Functional Requirements

- **Auditability:** Every Validator record shall be immutable after
  creation; updates create new records that reference the original.
- **Privacy:** Records shall not contain raw PII. The skill shall
  redact common patterns (email, SSN, credit-card) on ingestion.
- **Portability:** Storage is file-based (markdown) so the loop works
  without a database; SQLite index optional for query performance.

## Acceptance Criteria

- [ ] A new plugin `pdlc-validator` exists with skills
      `pdlc-validator-ingest`, `pdlc-validator-classify`,
      `pdlc-validator-report`.
- [ ] A fixture feedback record can be ingested, classified, routed,
      and reported.
- [ ] Classification produces a routing report referencing the
      correct upstream artifact.
- [ ] Dangling upstream references trigger warnings.
- [ ] Records are stored under `docs/pdlc/validator/<YYYY>/<MM>/`
      with stable IDs.
- [ ] Periodic report aggregates counts by gap type and surfaces top
      implicated discovery artifacts.
- [ ] PII redaction tested for email / SSN / phone / CC patterns.
- [ ] Documentation in `plugins/pdlc-validator/README.md` describes
      ingestion adapters and the gap-classification rubric.

## Out of Scope

- Automated edits to PRDs / blueprints (recommend only).
- A long-running webhook server (FR-7 deferred to v2).
- Sentiment analysis or NLP classification of free-text feedback.
- Direct integration with specific ticketing systems (Jira, Linear) —
  use the adapter pattern to add later.

## Open Questions

- Should the gap-classification rubric live in the skill itself, or
  in a separate reference document under `references/`? (Lean: a
  reference doc, since the rubric is the core methodology and benefits
  from being citable.)
- How does this skill interact with `pdlc-sync-check` (Cap 6)?
  Probably: sync-check finds drift between code and blueprint;
  Validator finds drift between deployed reality and intent. They
  feed each other.
