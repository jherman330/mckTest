# Data Governance

## Overview

Data Governance provides the enforcement rules, validation skills, and
structural conventions that ensure data platform codebases maintain formal
contracts, quality standards, privacy protections, retention policies, and
controlled schema evolution. Without these guardrails, data platforms
accumulate implicit assumptions about dataset structure, ownership, and
quality expectations that break silently as teams and pipelines grow.

This feature area addresses the full lifecycle of data platform governance:
defining what a dataset looks like (contracts), ensuring it meets quality
bars (quality rules), classifying and protecting personal information (PII),
managing how long data is retained (retention), and evolving schemas without
breaking downstream consumers (schema evolution). Each child feature
provides both a validation skill for deep review and an enforcement rule
for lightweight continuous checking during development.

## Terminology

- **Data Contract**: A YAML file defining a dataset's schema, quality rules,
  freshness SLA, ownership, versioning, and registered consumers.
- **Pipeline Layer**: A tier in the data platform architecture — `bronze`
  (raw ingestion), `silver` (cleaned and conformed), or `gold`
  (business-ready aggregations).
- **PII Classification**: A four-level designation (`none`, `indirect`,
  `direct`, `sensitive`) applied to each column determining its handling
  requirements.
- **Schema Evolution**: A controlled process for modifying dataset schemas
  with backward compatibility analysis and consumer impact assessment.
- **Freshness SLA**: A maximum allowable age for data in a dataset, measured
  against a specified check column.

## Feature Composition

This feature area comprises five child features:

| Feature | Description |
|---------|-------------|
| [Data Contracts](data-governance/data-contracts.md) | Canonical contract schema, 14-check validation skill, and enforcement rule for producer-consumer agreements |
| [Data Quality](data-governance/data-quality.md) | Pipeline quality review covering completeness, accuracy, freshness, consistency, and anomaly detection |
| [Data Retention](data-governance/data-retention.md) | Retention policy enforcement ensuring datasets define and comply with data lifecycle rules |
| [PII Classification](data-governance/pii-classification.md) | Four-level PII classification with layer-specific masking, encryption, and access control enforcement |
| [Schema Evolution](data-governance/schema-evolution.md) | Backward-compatible schema change management with migration plans, version policies, and consumer impact analysis |

## Requirements

---

### REQ-DGOV-001: Contract-First Data Development

**User Story:** As a data platform lead, I want every dataset to have a
formal contract before pipelines are built against it, so that producer
and consumer expectations are explicit, versionable, and enforceable.

**Acceptance Criteria:**

- **AC-DGOV-001.1:** When a new dataset is created, the system shall
  require a data contract at `contracts/<dataset>.yml` defining schema,
  ownership, freshness SLA, quality rules, and consumers.
- **AC-DGOV-001.2:** When a contract is modified, the system shall validate
  structural correctness (required fields, semver versioning, valid layer)
  and internal consistency (column references, type compatibility).
- **AC-DGOV-001.3:** When a schema change would break downstream consumers,
  the system shall flag the change as a major version increment and require
  consumer impact analysis before proceeding.

---

### REQ-DGOV-002: Cross-Concern PII and Retention Integration

**User Story:** As a compliance officer, I want PII classification and
data retention to be enforced together, so that personal data is both
properly protected and not retained beyond its defined lifecycle.

**Acceptance Criteria:**

- **AC-DGOV-002.1:** When a dataset contains columns classified as
  `direct` or `sensitive` PII, the system shall require a
  `retention_period` field in the contract.
- **AC-DGOV-002.2:** When a gold-layer dataset contains raw (unmasked) PII,
  the system shall require a valid, non-expired approval record with
  approver identity, justification, and access controls.
- **AC-DGOV-002.3:** When PII classification and retention rules both apply
  to a dataset, both enforcement rules shall evaluate independently, and
  both must pass for the contract to be valid.

---

## Feature Behavior & Rules

**Rules and Skills Are Complementary.** Each child feature provides both an
enforcement rule (lightweight, runs on every contract change) and a
validation skill (deep, runs on demand). The rule is a subset of the
skill — every rule violation is also a skill finding, but the skill catches
additional issues the rule does not check.

**Cross-Feature Dependencies.** PII classification extends the data contract
schema with `pii_classification` column tags. Data retention adds
`retention_period` requirements when PII is present. Schema evolution
evaluates consumer impact using the consumer list from data contracts.
These features are designed to compose — each adds a governance dimension
to the shared contract artifact.

**Layer-Aware Enforcement.** Governance requirements vary by pipeline layer.
Bronze-layer datasets have fewer constraints (raw ingestion). Silver-layer
datasets must have masking applied to direct PII. Gold-layer datasets must
not contain raw PII without explicit approval. The enforcement rules are
layer-aware and apply the appropriate constraints based on the contract's
declared layer.
