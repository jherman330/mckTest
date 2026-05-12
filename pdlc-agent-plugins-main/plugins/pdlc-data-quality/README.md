# pdlc-data-quality

Data platform development pattern — skills and rules for data quality reviews,
data contract validation, PII classification, retention policy, and safe schema
evolution. Use this plugin when building or changing lakehouse-style pipelines,
contract-driven datasets, and governed data products.

---

## Table of Contents

1. [What This Plugin Does](#what-this-plugin-does)
2. [Installation](#installation)
3. [Skills Reference](#skills-reference)
4. [Rules](#rules)

---

## What This Plugin Does

This plugin provides three instruction-only skills that guide agents through
data quality assurance, contract discipline, and schema change review. It also
ships three rule files that set expectations for contracts, PII handling, and
retention. Together they help keep datasets documented, consumers protected,
and changes classifiable as additive or breaking before merge.

### Skills at a Glance

| Skill | Purpose |
|-------|---------|
| `pdlc-data-quality-review` | Reviews quality rules, validation, metrics, and freshness SLAs for datasets and pipelines |
| `pdlc-data-contract-validation` | Validates contract files for completeness, consistency, and enforceability |
| `pdlc-schema-evolution` | Reviews schema changes for backward compatibility, migrations, and consumer impact |

### Rules

Three rule files define platform-wide expectations:

- **pdlc-data-contracts.md** — Contract files for Silver and Gold, versioning, CI validation, and migration discipline for breaking changes
- **pdlc-pii-classification.md** — PII classification, masking, encryption, tagging in contracts, access control, and logging boundaries
- **pdlc-retention-policy.md** — Declared retention, regulatory alignment, automated purge, audit trail, and backup alignment

---

## Installation

Install via the pdlc-plugin-installer skill:

```
install plugin pdlc-data-quality
```

After installation, skills are available in your harness config directory:

- **Cursor**: `~/.cursor/skills/` (file copy by default; `--symlink` for symlinks)
- **Factory Droid**: `~/.factory/skills/` (symlink)
- **GitHub Copilot**: `.github/copilot/skills/` (symlink)

### Prerequisites

- No external dependencies required — all skills are instruction-only

Installing alongside `pdlc-quality-gates` is optional but often useful:
execution-phase testing and review skills complement this plugin’s focus on
data contracts, quality gates, and schema safety.

---

## Skills Reference

### pdlc-data-quality-review

Reviews data quality rules, validation implementations, and quality metrics
for correctness, completeness, and effectiveness across Bronze, Silver, and
Gold layers.

**Trigger phrases:** quality rules added or modified, new dataset introduced,
pipeline promoted to production, phase completion gate

### pdlc-data-contract-validation

Validates data contract files (`contracts/<dataset>.yml`) for required fields,
column metadata, freshness SLAs, quality rules, and consumer declarations.

**Trigger phrases:** contract created or modified, new dataset introduced,
phase completion gate

### pdlc-schema-evolution

Reviews schema changes for safety, backward compatibility, contract updates,
version bumps, and migration planning so consumers are not silently broken.

**Trigger phrases:** contract or transformation schema changed, PR touches
`contracts/` or table definitions

---

## Rules

Rule files under `rules/` are installed as harness-specific rule or instruction
files during plugin installation. They summarize non-negotiable expectations
(MUST / MUST NOT) and recommended practices (SHOULD) for contracts, PII, and
retention.
