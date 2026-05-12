# Data Retention

## Overview

Data platforms accumulate data indefinitely when retention policies are absent or unenforced. This creates escalating storage costs, increases the blast radius of data breaches, complicates regulatory compliance, and makes it difficult to determine whether data is still needed or should have been purged long ago. Without systematic retention management, organizations retain data by default — an approach that conflicts with data minimization principles required by privacy regulations and exposes the organization to unnecessary risk.

The Data Retention feature provides an enforcement rule (`pdlc-retention-policy`) that mandates retention period definitions, automated purge mechanisms, and audit trails for every dataset on the platform. The rule ensures that every dataset has a documented retention period, that purge processes are automated rather than manual, and that all retention actions (creation, extension, purge) are recorded in an auditable log. These controls bring the data platform into alignment with organizational data governance policies and regulatory requirements.

Teams need this capability because retention is easy to defer and hard to retrofit. Once a dataset has been in production for years without a retention policy, determining what can be safely purged requires archaeological analysis of consumer dependencies, regulatory requirements, and business value — work that becomes more expensive the longer it is postponed. Establishing retention policies at dataset creation time is dramatically simpler than retroactively applying them.

## Terminology

- **Retention Period**: The maximum duration that a dataset's data is retained before purge processing begins. Defined as a duration string (e.g., `90d`, `1y`, `7y`) in the data contract.
- **Automated Purge**: A scheduled, programmatic process that removes data that has exceeded its retention period. Replaces manual deletion with repeatable, auditable automation.
- **Audit Trail**: A chronological record of all retention-related actions on a dataset: policy creation, period modifications, purge executions, exemption grants, and exemption expirations.
- **Retention Exemption**: A documented exception allowing data to be retained beyond its defined retention period. Must include justification, approver, and expiration date.
- **Legal Hold**: A directive to suspend purge processing for a dataset due to ongoing or anticipated litigation, regulatory investigation, or audit. Overrides the retention period until the hold is lifted.
- **Data Lifecycle Stage**: The phase of a dataset's existence relevant to retention — active (in use), archive (retained for historical access), or purge-eligible (past retention period, awaiting deletion).
- **Purge Verification**: The process of confirming that purged data is actually removed from all storage locations, including backups, caches, and replicated copies.
- **Retention Clock**: The reference point from which a dataset's retention period is measured. Typically the data's creation timestamp, event timestamp, or last modification timestamp.

## Requirements

---

### REQ-DRET-001: Retention Period Definition

**User Story:** As a data platform lead, I want every dataset to have a defined retention period, so that the organization has explicit agreements on how long data is kept and when it should be purged.

**Acceptance Criteria:**

- **AC-DRET-001.1:** When a data contract is created, the system shall require a `retention_period` field specifying the maximum data retention duration.
- **AC-DRET-001.2:** When the `retention_period` field is present, the system shall validate that it is a parseable duration string (e.g., `30d`, `90d`, `1y`, `7y`).
- **AC-DRET-001.3:** When a dataset is classified as containing `direct` or `sensitive` PII, the system shall enforce a maximum retention period appropriate to the data classification.
- **AC-DRET-001.4:** When a retention period is modified, the system shall record the change in the audit trail including the previous period, new period, modifier identity, and justification.

---

### REQ-DRET-002: Automated Purge Mechanism

**User Story:** As a data engineer, I want data purge automated and scheduled, so that retention policies are enforced consistently without manual intervention.

**Acceptance Criteria:**

- **AC-DRET-002.1:** When a dataset has a defined retention period, the system shall require that an automated purge mechanism is configured.
- **AC-DRET-002.2:** When the automated purge runs, the system shall identify all data records that have exceeded the retention period based on the configured retention clock column.
- **AC-DRET-002.3:** When data is purged, the system shall record the purge execution in the audit trail including the dataset name, number of records purged, purge timestamp, and the retention period that triggered the purge.
- **AC-DRET-002.4:** When a legal hold is active on a dataset, the system shall suspend purge processing and record the suspension in the audit trail.

---

### REQ-DRET-003: Audit Trail

**User Story:** As a compliance officer, I want a complete audit trail of all retention actions, so that I can demonstrate regulatory compliance and investigate retention-related incidents.

**Acceptance Criteria:**

- **AC-DRET-003.1:** When a retention period is created, modified, or deleted, the system shall record the action with timestamp, actor identity, previous value, new value, and justification.
- **AC-DRET-003.2:** When a purge is executed, the system shall record the execution details including dataset, record count, execution timestamp, and outcome (success or failure with error detail).
- **AC-DRET-003.3:** When a retention exemption is granted or revoked, the system shall record the exemption details including justification, approver, and expiration date.
- **AC-DRET-003.4:** When a legal hold is placed or lifted, the system shall record the hold action with the directive reference, actor, and timestamp.
- **AC-DRET-003.5:** When the audit trail is queried, the system shall return entries in chronological order filtered by dataset, action type, or time range.

---

### REQ-DRET-004: Retention Policy Rule Enforcement

**User Story:** As a data platform lead, I want automated enforcement of retention policy rules during development, so that retention requirements are met before datasets reach production.

**Acceptance Criteria:**

- **AC-DRET-004.1:** When a data contract is created, the rule shall validate that a `retention_period` field is present (MUST-1).
- **AC-DRET-004.2:** When a data contract is created, the rule shall validate that a `retention_clock` field references a valid timestamp column in the schema (MUST-2).
- **AC-DRET-004.3:** When a data contract is created, the rule shall validate that an automated purge configuration is referenced or defined (MUST-3).
- **AC-DRET-004.4:** When a dataset contains PII columns (as determined by `pii_classification` tags), the rule shall validate that the retention period does not exceed the maximum allowed for that PII classification level (MUST-4).
- **AC-DRET-004.5:** When a data contract is created, the rule shall validate that bronze layer retention is >= silver layer retention, because raw data serves as the audit trail (MUST-5).
- **AC-DRET-004.5a:** When a data contract is created, the rule shall validate that a purge verification mechanism is documented (MUST-5a).
- **AC-DRET-004.6:** When a retention period is set to "indefinite" or exceeds 10 years, the rule shall reject the configuration without an explicit exemption record (MUST NOT-1).
- **AC-DRET-004.7:** When a purge mechanism is configured, the rule shall reject configurations that permanently delete data without a grace period (MUST NOT-2).
- **AC-DRET-004.8:** When an exemption is granted, the rule shall reject exemptions without an expiration date (MUST NOT-3).
- **AC-DRET-004.9:** When a retention period is defined, the rule should warn if no purge execution schedule is configured (SHOULD-1).
- **AC-DRET-004.10:** When a dataset spans multiple pipeline layers, the rule should warn if retention periods are not defined per layer (SHOULD-2).
- **AC-DRET-004.11:** When a dataset has consumers registered in its contract, the rule should verify that the retention period exceeds the longest consumer SLA (SHOULD-3).
- **AC-DRET-004.12:** When a retention period is modified, the rule should require a justification comment in the contract change (SHOULD-4).

---

### REQ-DRET-005: Retention Exemption Management

**User Story:** As a data governance lead, I want a formal exemption process for datasets that need to exceed their standard retention period, so that exceptions are documented, time-bounded, and auditable.

**Acceptance Criteria:**

- **AC-DRET-005.1:** When a retention exemption is requested, the system shall require a justification, approver identity, and expiration date.
- **AC-DRET-005.2:** When an exemption expires, the system shall automatically reinstate the standard retention period and flag the dataset for purge review.
- **AC-DRET-005.3:** When a legal hold is placed on a dataset, the system shall treat it as an indefinite exemption that overrides the retention period until the hold is explicitly lifted.

---

## Feature Behavior & Rules

### MUSTs (6 rules)

1. Every data contract MUST include a `retention_period` field.
2. Every data contract MUST include a `retention_clock` field referencing a valid timestamp column.
3. Every dataset with a retention period MUST have an automated purge mechanism configured.
4. Datasets containing PII MUST have retention periods that do not exceed the classification-appropriate maximum.
5. Bronze layer retention MUST be >= silver layer retention (raw data is the audit trail).
5a. Every dataset MUST have a documented purge verification mechanism.

### MUST NOTs (3 rules)

1. Retention periods MUST NOT be set to "indefinite" or exceed 10 years without an explicit exemption.
2. Purge mechanisms MUST NOT permanently delete data without a configurable grace period.
3. Retention exemptions MUST NOT be granted without an expiration date.

### SHOULDs (4 rules)

1. Datasets with retention periods SHOULD have a configured purge execution schedule.
2. Datasets spanning multiple pipeline layers SHOULD define per-layer retention periods.
3. Retention periods SHOULD exceed the longest registered consumer SLA.
4. Retention period modifications SHOULD include a justification comment.

### Interaction with PII Classification

The `pii-classification` feature requires that contracts with PII columns include a retention period. The `data-retention` feature enforces the retention period mechanics (purge, audit trail). Together they ensure that personal data has both a classified protection level and a bounded lifetime.

### Interaction with Data Contracts

Retention fields (`retention_period`, `retention_clock`) are part of the data contract schema. The `data-contracts` feature validates the structural correctness of these fields; the `data-retention` rule validates the operational adequacy of the retention configuration (purge mechanism, audit trail, exemption management).

### Legal Hold Precedence

A legal hold overrides all retention and purge processing. When a legal hold is active, no data may be purged from the affected dataset regardless of retention period, exemption status, or PII classification. The hold must be explicitly lifted by the same authority that placed it.

### Grace Period Rationale

The mandatory grace period before permanent deletion provides a safety net for accidental purge triggers, late-arriving data that may push records back into the retention window, and human review of purge candidates for datasets with irreplaceable content. The grace period duration is configurable per dataset but must be non-zero.
