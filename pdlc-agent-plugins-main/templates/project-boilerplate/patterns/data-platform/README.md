# Data platform pattern

Overlay for medallion-style data pipelines: bronze/silver/gold layers, contracts, quality, and governed evolution. Extends the [base template](../../README.md) with data-platform conventions and a quality-gate workflow.

Skills and rules for this pattern are sourced from the **`pdlc-data-quality`** plugin (`plugins/pdlc-data-quality/`). The template provides the AGENTS.md overlay, architecture doc, and CI workflow.

## Contents

| Component | Path | Source |
|-----------|------|--------|
| Agent guardrails | `AGENTS.md` | Template (appended to project AGENTS.md) |
| Architecture | `docs/ARCHITECTURE.md` | Template |

## Skills (from `pdlc-data-quality` plugin)

| Skill | Description |
|-------|-------------|
| pdlc-data-contract-validation | YAML contract schema + completeness/consistency checklist |
| pdlc-data-quality-review | Quality rule coverage, freshness, severity |
| pdlc-schema-evolution | Change classification, backward compatibility, migration testing |

## Rules (from `pdlc-data-quality` plugin)

| Rule | Description |
|------|-------------|
| pdlc-data-contracts | Contract file requirements, versioning, CI validation |
| pdlc-pii-classification | PII classification, masking/encryption, tagging |
| pdlc-retention-policy | Data lifecycle governance, purge/audit, legal hold |

## CI workflows

| Workflow | Path |
|----------|------|
| data-quality-gate | `workflows/data-quality-gate.yml` |

## How to apply

**Via template installer:**

```bash
template-install.sh --harness factory --pattern data-platform
```

**Manual setup:**

1. Install the `pdlc-data-quality` plugin for skills and rules.
2. Merge `AGENTS.md` into your project's agent instructions.
3. Copy `docs/ARCHITECTURE.md` into your project docs.
4. Add `data-quality-gate.yml` under `.github/workflows/`.

See the [patterns index](../README.md) for an overview of all patterns.
