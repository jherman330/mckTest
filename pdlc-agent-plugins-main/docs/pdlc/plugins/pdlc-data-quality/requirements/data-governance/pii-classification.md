# PII Classification

## Overview

Data platforms that process personal information face regulatory, reputational, and operational risks when PII handling is inconsistent or undocumented. Without systematic classification, sensitive data flows through pipeline layers unmasked, appears in analytics environments without access controls, and reaches gold-tier datasets in raw form where it becomes accessible to broad audiences. Regulatory frameworks (GDPR, CCPA, HIPAA) impose strict requirements on PII handling, and non-compliance carries both financial penalties and reputational damage.

The PII Classification feature provides an enforcement rule (`pdlc-pii-classification`) that establishes a four-level classification system (none, indirect, direct, sensitive) and mandates specific handling requirements at each classification level. The rule defines what protections must be applied at each pipeline layer — ensuring that direct PII is masked before reaching the silver layer, sensitive PII is encrypted at rest, and no raw PII appears in gold-layer datasets without explicit approval and audit trail.

Teams need this capability because PII handling requirements are context-dependent and easy to overlook. A column containing email addresses requires different treatment than a column containing anonymized session IDs, even though both relate to users. The four-level classification system provides clear, actionable guidance: classify the column, apply the required protections for that level, and the rule enforces that the protections are in place.

## Terminology

- **PII (Personally Identifiable Information)**: Any data element that can be used, alone or in combination, to identify an individual. Includes names, email addresses, phone numbers, government identifiers, biometric data, and location data.
- **Classification Level**: One of four designations applied to each column or data element — `none` (not PII), `indirect` (contributes to identification only in combination), `direct` (identifies an individual alone), or `sensitive` (direct PII with elevated risk, e.g., health data, financial data, government IDs).
- **Masking**: The process of replacing PII values with obfuscated versions that preserve data utility (format, distribution) while removing identifying content. Common techniques include hashing, tokenization, and partial redaction.
- **Encryption at Rest**: The application of cryptographic encryption to data stored on disk, ensuring that sensitive PII is protected even if storage is compromised.
- **Column Tag**: A metadata annotation on a schema column in the data contract indicating the PII classification level. Used by the rule to determine required protections.
- **Approval Record**: A documented, auditable exception granting permission for raw PII to exist in a gold-layer dataset. Must specify the approver, justification, expiration, and access controls applied.
- **Data Minimization**: The principle of collecting and retaining only the PII necessary for the stated purpose, removing or aggregating PII that is not needed at a given pipeline layer.
- **Re-identification Risk**: The probability that indirect PII columns, when combined, can identify an individual. Assessed through quasi-identifier analysis.

## Requirements

---

### REQ-PIIC-001: Four-Level Classification System

**User Story:** As a data engineer, I want a standardized PII classification system, so that every column in every dataset has a clear classification that determines its handling requirements.

**Acceptance Criteria:**

- **AC-PIIC-001.1:** When a column is classified, the system shall assign exactly one of four levels: `none`, `indirect`, `direct`, or `sensitive`.
- **AC-PIIC-001.2:** When a column is classified as `none`, the system shall impose no PII-related handling requirements on that column.
- **AC-PIIC-001.3:** When a column is classified as `indirect`, the system shall require documentation of re-identification risk and, when risk is elevated, require aggregation or generalization before the gold layer.
- **AC-PIIC-001.4:** When a column is classified as `direct`, the system shall require masking before the data reaches the silver layer.
- **AC-PIIC-001.5:** When a column is classified as `sensitive`, the system shall require both encryption at rest and masking before the silver layer.

---

### REQ-PIIC-002: Pipeline Layer Protections

**User Story:** As a data platform lead, I want PII protections enforced at specific pipeline layers, so that raw PII does not propagate beyond the layer where it is needed.

**Acceptance Criteria:**

- **AC-PIIC-002.1:** When a dataset transitions from bronze to silver, the system shall verify that all `direct` PII columns have masking applied.
- **AC-PIIC-002.2:** When a dataset transitions from bronze to silver, the system shall verify that all `sensitive` PII columns have both masking and encryption applied.
- **AC-PIIC-002.3:** When a gold-layer dataset contains raw (unmasked) PII, the system shall reject the configuration unless an approval record exists.
- **AC-PIIC-002.4:** When an approval record exists for raw PII in a gold-layer dataset, the system shall verify that the record includes approver identity, justification, expiration date, and access controls.
- **AC-PIIC-002.5:** When an approval record has expired, the system shall treat the raw PII as unapproved and report a violation.

---

### REQ-PIIC-003: Classification Rule Enforcement

**User Story:** As a data platform lead, I want automated enforcement of PII classification rules during development, so that PII handling violations are caught before deployment.

**Acceptance Criteria:**

- **AC-PIIC-003.1:** When a data contract is created or modified, the rule shall validate that every dataset is classified for PII content (none, indirect, direct, sensitive) — classification is at the dataset level, not per-column (MUST-1).
- **AC-PIIC-003.2:** When a column is tagged as `direct` or `sensitive`, the rule shall validate that a masking strategy is specified in the contract (MUST-2).
- **AC-PIIC-003.3:** When a column is tagged as `sensitive`, the rule shall validate that encryption at rest is specified (MUST-3).
- **AC-PIIC-003.4:** When a silver or gold layer contract references a `direct` or `sensitive` column, the rule shall validate that the column definition includes the masking transformation (MUST-4).
- **AC-PIIC-003.5:** When a gold-layer contract contains an unmasked `direct` or `sensitive` column, the rule shall validate the presence of an approval record (MUST-5).
- **AC-PIIC-003.6:** When PII handling decisions are made, the rule shall validate that an Architecture Decision Record (ADR) documenting those decisions exists (MUST-6).
- **AC-PIIC-003.7:** When a column is reclassified from a higher level to a lower level (e.g., `direct` to `none`), the rule shall reject the change without explicit justification (MUST NOT-1).
- **AC-PIIC-003.8:** When PII columns are present, the rule shall reject any contract that lacks a `retention_period` field (MUST NOT-2).
- **AC-PIIC-003.9:** When `sensitive` PII exists, the rule shall reject configurations that log raw column values in pipeline execution logs (MUST NOT-3).
- **AC-PIIC-003.10:** When `sensitive` PII exists, the rule shall reject configurations that expose raw values in error messages or stack traces (MUST NOT-4).
- **AC-PIIC-003.11:** When a column is classified as `indirect`, the rule should warn if no re-identification risk assessment is documented (SHOULD-1).
- **AC-PIIC-003.12:** When multiple `indirect` columns exist in the same dataset, the rule should warn about combinatorial re-identification risk (SHOULD-2).
- **AC-PIIC-003.13:** When a masking strategy is specified, the rule should verify that the strategy preserves referential integrity across related datasets (SHOULD-3).
- **AC-PIIC-003.14:** When `direct` or `sensitive` columns exist, the rule should verify that the dataset's access controls restrict access to authorized roles (SHOULD-4).

---

### REQ-PIIC-004: Classification Inventory

**User Story:** As a compliance officer, I want a comprehensive inventory of PII across the data platform, so that I can assess the organization's PII exposure and verify that protections are in place.

**Acceptance Criteria:**

- **AC-PIIC-004.1:** When requested, the system shall produce a PII inventory listing every column across all contracts that has a classification of `indirect`, `direct`, or `sensitive`.
- **AC-PIIC-004.2:** When producing the inventory, the system shall include the dataset name, column name, classification level, masking strategy (if any), and the pipeline layer.
- **AC-PIIC-004.3:** When a column lacks a `pii_classification` tag, the system shall include it in the inventory as `unclassified` and flag it for review.

---

## Feature Behavior & Rules

### MUSTs (6 rules)

1. Every dataset MUST be classified for PII content (none, indirect, direct, sensitive).
2. Columns classified as `direct` or `sensitive` MUST specify a masking strategy.
3. Columns classified as `sensitive` MUST specify encryption at rest.
4. Silver and gold layer datasets MUST apply masking transformations to `direct` and `sensitive` columns.
5. Gold-layer datasets with raw PII MUST have a valid, non-expired approval record.
6. PII handling decisions MUST be documented in an ADR.

### MUST NOTs (4 rules)

1. PII classification MUST NOT be downgraded without explicit, documented justification.
2. Contracts with PII columns MUST NOT omit a `retention_period` field.
3. Pipeline execution logs MUST NOT contain raw values from `sensitive` columns.
4. Error messages and stack traces MUST NOT expose raw values from `sensitive` columns.

### SHOULDs (4 rules)

1. Columns classified as `indirect` SHOULD have a documented re-identification risk assessment.
2. Datasets with multiple `indirect` columns SHOULD assess combinatorial re-identification risk.
3. Masking strategies SHOULD preserve referential integrity across related datasets.
4. Datasets with `direct` or `sensitive` columns SHOULD restrict access to authorized roles.

### Classification Level Hierarchy

The four levels form a strict hierarchy: `none` < `indirect` < `direct` < `sensitive`. Protections are cumulative — each level includes the requirements of all lower levels plus additional controls. Downgrading a classification requires justification because it removes protections that were previously deemed necessary.

### Interaction with Data Contracts

PII classification extends the data contract schema defined by the `data-contracts` feature. The `pii_classification` tag is an additional metadata field on each column definition. The `pdlc-data-contracts` rule validates structural contract correctness; the `pdlc-pii-classification` rule validates PII-specific protections. Both rules apply independently.

### Interaction with Data Retention

PII classification interacts with the `data-retention` feature. When PII columns are present, a retention period is required to ensure that personal data is not retained indefinitely. The retention period applies to the dataset as a whole — column-level retention is not supported in this version.

### Approval Record Lifecycle

Approval records for raw PII in gold-layer datasets have an expiration date. When the expiration passes, the approval is automatically treated as revoked. Teams must renew or remove the raw PII before the expiration to maintain compliance. The rule checks approval validity on every evaluation.
