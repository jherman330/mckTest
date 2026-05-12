# Schema Evolution

## Overview

Data platform schemas change frequently as business requirements evolve, new data sources are integrated, and existing models are refined. Without structured change management, schema modifications break downstream consumers, invalidate existing data contracts, and introduce incompatibilities that are discovered only at runtime. The cost of an unmanaged breaking change compounds as it propagates through pipeline layers — a column rename in bronze can cascade into failed silver transformations, broken gold aggregations, and incorrect dashboard metrics.

The Schema Evolution feature provides a review skill (`pdlc-schema-evolution`) that evaluates proposed schema changes across four dimensions: Change Classification (CC), Backward Compatibility (BC), Contract Integrity (CI), and Testing (T). The 18-check rubric classifies each change as Additive, Breaking, or Metadata, assesses backward compatibility impact, verifies contract alignment, and validates migration test coverage. The skill produces one of three verdicts — SAFE, REQUIRES MIGRATION, or BLOCKED — giving teams a clear signal on how to proceed.

Teams need this capability because schema changes are inherently risky and context-dependent. Adding an optional column is generally safe, but adding a non-nullable column without a default breaks existing inserts. Renaming a column is a breaking change that requires coordinated updates across all consumers. The four-dimension rubric ensures that every proposed change is evaluated for its full downstream impact before it reaches production.

## Terminology

- **Schema Evolution**: The process of modifying a dataset's structure (columns, types, constraints) over time while managing the impact on existing data and consumers.
- **Change Classification**: The categorization of a schema modification as Additive (non-breaking extension), Breaking (incompatible modification), or Metadata (documentation-only change with no structural impact).
- **Additive Change**: A schema modification that extends the schema without invalidating existing data or consumer expectations — e.g., adding an optional column, adding a new quality rule.
- **Breaking Change**: A schema modification that invalidates existing data or consumer expectations — e.g., removing a column, changing a column type, renaming a column, tightening a constraint.
- **Metadata Change**: A schema modification that affects only documentation or descriptive fields — e.g., updating a column description, changing the owner field.
- **Backward Compatibility**: The property of a schema change being consumable by systems designed for the previous schema version without modification.
- **Migration Plan**: A documented sequence of steps to transform existing data and update downstream consumers when a breaking change is applied.
- **Contract Integrity**: The alignment between a proposed schema change and the dataset's data contract — ensuring that the contract is updated to reflect the new schema.
- **Consumer Impact Analysis**: The assessment of which downstream systems, datasets, and processes are affected by a schema change, informed by the consumer registry in the data contract.
- **Deprecation Period**: A time window during which a column or feature marked for removal continues to exist, giving consumers time to migrate away from it.
- **Verdict**: The overall assessment produced by a schema evolution review — SAFE (change can proceed), REQUIRES MIGRATION (change needs a migration plan), or BLOCKED (change cannot proceed without resolving issues).

## Requirements

---

### REQ-SEVO-001: Change Classification Dimension

**User Story:** As a data engineer, I want every schema change automatically classified by type, so that I understand whether the change is safe, requires migration, or must be blocked.

**Acceptance Criteria:**

- **AC-SEVO-001.1:** When a new column is added with a default value or as nullable, the system shall classify the change as Additive (CC-1).
- **AC-SEVO-001.2:** When a column is removed, renamed, or has its type changed, the system shall classify the change as Breaking (CC-2).
- **AC-SEVO-001.3:** When a constraint is tightened (e.g., nullable to non-nullable, range narrowed), the system shall classify the change as Breaking (CC-3).
- **AC-SEVO-001.4:** When only descriptive fields are modified (description, tags, owner), the system shall classify the change as Metadata (CC-4).

---

### REQ-SEVO-002: Backward Compatibility Dimension

**User Story:** As a data engineer, I want proposed schema changes evaluated for backward compatibility, so that I can identify changes that will break existing consumers before deployment.

**Acceptance Criteria:**

- **AC-SEVO-002.1:** When a column used by a registered consumer is removed, the system shall report a backward compatibility finding (BC-1).
- **AC-SEVO-002.2:** When a column type is changed and the new type is not a widening conversion (e.g., int to long), the system shall report a backward compatibility finding (BC-2).
- **AC-SEVO-002.3:** When a non-nullable column is added without a default value, the system shall report a backward compatibility finding (BC-3).
- **AC-SEVO-002.4:** When a column is renamed, the system shall report a backward compatibility finding and identify all registered consumers that reference the old name (BC-4).
- **AC-SEVO-002.5:** When a freshness SLA is tightened, the system shall report a backward compatibility finding indicating that producers must increase update frequency (BC-5).

---

### REQ-SEVO-003: Contract Integrity Dimension

**User Story:** As a data engineer, I want the system to verify that schema changes are reflected in the data contract, so that contracts remain the single source of truth for dataset structure.

**Acceptance Criteria:**

- **AC-SEVO-003.1:** When a column is added to the schema but not to the contract, the system shall report a contract integrity finding (CI-1).
- **AC-SEVO-003.2:** When a column is removed from the schema but remains in the contract, the system shall report a contract integrity finding (CI-2).
- **AC-SEVO-003.3:** When a column type is changed in the schema but not updated in the contract, the system shall report a contract integrity finding (CI-3).
- **AC-SEVO-003.4:** When a breaking change is made, the system shall verify that the contract version has been incremented with a major version bump (CI-4).
- **AC-SEVO-003.5:** When an additive change is made, the system shall verify that the contract version has been incremented with at least a minor version bump (CI-5).

---

### REQ-SEVO-004: Testing Dimension

**User Story:** As a data engineer, I want the system to verify that schema changes have adequate test coverage, so that migrations and compatibility assumptions are validated before deployment.

**Acceptance Criteria:**

- **AC-SEVO-004.1:** When a breaking change is proposed, the system shall verify that a migration plan document exists (T-1).
- **AC-SEVO-004.2:** When a migration plan exists, the system shall verify that it includes rollback steps (T-2).
- **AC-SEVO-004.3:** When a breaking change affects downstream consumers, the system shall verify that consumer notification has been documented (T-3).
- **AC-SEVO-004.4:** When a column type change is proposed, the system shall verify that a data type compatibility test exists demonstrating that existing data can be cast to the new type (T-4).

---

### REQ-SEVO-005: Verdict Determination

**User Story:** As a data engineer, I want a clear overall verdict from the schema evolution review, so that I can quickly determine whether a schema change can proceed, needs migration planning, or is blocked.

**Acceptance Criteria:**

- **AC-SEVO-005.1:** When no findings are produced and the change is classified as Additive or Metadata, the system shall return a verdict of SAFE.
- **AC-SEVO-005.2:** When the change is classified as Breaking and a complete migration plan with rollback steps exists, the system shall return a verdict of REQUIRES MIGRATION.
- **AC-SEVO-005.3:** When the change is classified as Breaking and no migration plan exists, or the migration plan lacks rollback steps, the system shall return a verdict of BLOCKED.
- **AC-SEVO-005.4:** When contract integrity findings exist (contract not updated to match the schema change), the system shall return a verdict of BLOCKED regardless of change classification.
- **AC-SEVO-005.5:** When a verdict is returned, the system shall include a summary listing findings by dimension and the change classification.

> **Note — Severity vs. Verdict dual model:** The SKILL.md uses two
> complementary classification systems. **Severity** (P1/P2/P3) is assigned
> to individual findings and drives finding priority — P1 findings are
> critical and must be resolved before proceeding. **Verdict**
> (SAFE / REQUIRES MIGRATION / BLOCKED) is the overall assessment of the
> schema change as a whole. Severity drives which findings demand attention;
> verdict drives the schema change decision (proceed, plan migration, or
> halt).

---

### REQ-SEVO-006: Deprecation Support

**User Story:** As a data engineer, I want to deprecate columns with a defined transition period, so that consumers have time to migrate before the column is removed.

**Acceptance Criteria:**

- **AC-SEVO-006.1:** When a column is marked as deprecated in the contract, the system shall classify the marking as a Metadata change (not Breaking).
- **AC-SEVO-006.2:** When a deprecated column reaches its deprecation end date, the system shall reclassify the pending removal as a Breaking change requiring migration planning.
- **AC-SEVO-006.3:** When a deprecated column is still referenced by registered consumers, the system shall include the consumer list in the deprecation findings to support outreach.

---

## Feature Behavior & Rules

### Change Classification Hierarchy

Changes are classified into exactly one category. When a single commit includes both additive and breaking modifications, the overall classification is Breaking — the strictest classification governs. Metadata changes are only classified as such when no structural modifications are included.

### Consumer Impact Scope

Backward compatibility checks use the consumer registry from the dataset's data contract (as defined by the `data-contracts` feature). If no consumers are registered, the system still classifies the change but cannot perform consumer-specific impact analysis. A finding is reported noting that consumer impact is unknown due to an empty consumer registry.

### Contract Version Alignment

Contract integrity checks enforce version discipline: breaking changes require a major version bump, additive changes require at least a minor bump, and metadata changes require at least a patch bump. A schema change without a corresponding contract version increment is always flagged.

### Verdict Precedence

Verdicts follow strict precedence: BLOCKED > REQUIRES MIGRATION > SAFE. Any blocking condition overrides a migration condition, and any migration condition overrides a safe condition. The verdict reflects the most restrictive assessment across all four dimensions.

### Interaction with Data Contracts

Schema evolution reviews depend on the data contract defined by the `data-contracts` feature. The contract provides the baseline schema against which changes are compared, the consumer registry for impact analysis, and the version field for version discipline checks. Without a contract, the review can still classify changes but cannot perform contract integrity or consumer impact checks.
