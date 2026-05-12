# Governance Controls — Requirements Index

> Project-level FRDs derived from the 8090 Software Factory Training
> PDF (`8090-Software-Factory-Immersive-Learning-Workshop v5.pdf`).
> Each FRD addresses a coverage gap identified in the gap analysis at
> `.agents/work/20260506_1211-pdf-governance-gap-analysis.md`.

## Source

- **PDF:** 8090 Software Factory Training — *From Intent to Production:
  A Practical Guide* (v5).
- **Gap analysis:** `.agents/work/20260506_1211-pdf-governance-gap-analysis.md`
  — full coverage matrix mapping every PDF-named control to existing
  artifacts in `pdlc-agent-plugins`.

## FRDs in this folder

| File | PDF coverage gap | PDF source | Plugin owner |
|------|------------------|------------|--------------|
| [`zero-tbds-blueprint-scanner.md`](./zero-tbds-blueprint-scanner.md) | C4 — Zero TBDs Rule | Slide 41 | `pdlc-quality-gates` (hook) + `pdlc-artifacts` (skill) |
| [`pdlc-validator-feedback-loop.md`](./pdlc-validator-feedback-loop.md) | L1 — Validator / post-deploy feedback | Slide 80 | New plugin: `pdlc-validator` |
| [`commit-provenance-and-blocking-verify.md`](./commit-provenance-and-blocking-verify.md) | F1 + E4 — Commit provenance & blocking verify | Slides 60, 62–63 | `pdlc-quality-gates` |
| [`prd-quality-gates-skill.md`](./prd-quality-gates-skill.md) | B2 + B3 — Named PRD quality gates | Slides 32, 42–44 | `pdlc-artifacts` |
| [`skill-governance-lifecycle.md`](./skill-governance-lifecycle.md) | H2 + H3 — Skill / rule lifecycle | Slides 67, 72 | Project-level |
| [`allowed-models-policy.md`](./allowed-models-policy.md) | I1 — Allowed-models policy | Slides 73, 75 | `pdlc-quality-gates` + `templates/project-boilerplate/` |

## Suggested sequencing

This is the recommended order, optimized for low blast radius first
and audit-chain coverage second:

1. **Zero-TBDs scanner** — pure read-only scanner, no harness
   coupling, immediate value at blueprint sign-off.
2. **PRD quality gates skill** — also read-only; promotes existing
   capability into named PDF gates.
3. **Skill governance lifecycle** — meta-control; needed before the
   plugin tree grows further.
4. **Commit provenance + blocking verify** — cross-harness hook
   work, needs spike on session-id surfacing per harness.
5. **Allowed-models policy** — depends on (4) for the `Agent:`
   trailer.
6. **PDLC Validator** — largest scope; closes the audit loop and
   benefits from (1)–(5) being in place to receive its routing
   recommendations.

## Cross-cutting dependencies

```
                ┌─────────────────────────┐
                │ Skill governance        │ ← gates new skills below
                └────────────┬────────────┘
                             │
   ┌─────────────────────────┼─────────────────────────┐
   │                         │                         │
   ▼                         ▼                         ▼
┌──────────────┐    ┌──────────────────┐    ┌──────────────────┐
│ Zero-TBDs    │    │ PRD quality gates │    │ Commit provenance │
└──────────────┘    └──────────────────┘    └────────┬──────────┘
                                                      │
                                                      ▼
                                            ┌──────────────────┐
                                            │ Allowed-models   │
                                            └────────┬──────────┘
                                                      │
                                                      ▼
                                            ┌──────────────────┐
                                            │ PDLC Validator   │
                                            │ (closes loop)    │
                                            └──────────────────┘
```

## Status

All FRDs are **draft**. Each requires:

- A blueprint document under
  `docs/pdlc/plugin-framework/foundry/governance-controls/`
  (or per-plugin foundry where the work is owned).
- Decomposition into Work Orders.
- Acceptance criteria validated against the parent gap analysis.

When promoting an FRD from draft to ready, update the **Status**
section of the FRD itself and remove this notice from the index.
