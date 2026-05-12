# Data Contracts

## Overview

Data platforms suffer from implicit assumptions about dataset structure, ownership, and quality expectations. Without formal contracts, schema changes break downstream consumers silently, freshness expectations go undocumented, and ownership disputes delay incident response. The absence of a canonical contract format means each team invents its own metadata conventions, creating fragmentation that compounds as the platform grows.

The Data Contracts feature provides a canonical contract schema, a validation skill (`pdlc-data-contract-validation`), and an enforcement rule (`pdlc-data-contracts`) that together establish a formal interface between data producers and consumers. Contracts are YAML files stored at `contracts/<dataset>.yml`, defining schema columns, quality rules, freshness SLAs, ownership, versioning, and consumer registration. The validation skill reviews contracts against a 14-check rubric across three dimensions (Completeness, Consistency, Enforceability), while the rule enforces structural and behavioral constraints during development.

Teams need data contracts because they formalize the expectations that currently exist only in tribal knowledge. A contract makes explicit what columns exist, who owns them, how fresh the data should be, and what quality rules apply — creating an auditable, versionable artifact that serves as the single source of truth for producer-consumer agreements.

## Terminology

- **Data Contract**: A YAML file defining a dataset's schema, quality rules, freshness SLA, ownership, versioning, and registered consumers. Stored at `contracts/<dataset>.yml`.
- **Contract Schema**: The structure of the data contract YAML file itself, defining required and optional fields that every contract must follow.
- **Semantic Version (Semver)**: A three-part version string (`MAJOR.MINOR.PATCH`) used to version data contracts. Major increments signal breaking changes, minor increments signal additive changes, and patch increments signal metadata corrections.
- **Pipeline Layer**: A tier in the data platform architecture — `bronze` (raw ingestion), `silver` (cleaned and conformed), or `gold` (business-ready aggregations). Each contract declares the layer it describes.
- **Freshness SLA**: A maximum allowable age for data in a dataset, defined as a duration (e.g., `1h`, `24h`) paired with a check column (timestamp or partition column) used to measure data age.
- **Quality Rule**: A declarative validation specification within a contract, defining what check to apply to which column with what parameters and what severity on failure.
- **Consumer**: A downstream system, team, or process registered in the contract that depends on the dataset. Consumer registration enables impact analysis during schema evolution.
- **Completeness**: A review dimension measuring whether all required contract fields are present and populated with meaningful values.
- **Consistency**: A review dimension measuring whether contract field values are internally coherent — types align with rules, versions follow semver, layers match naming conventions.
- **Enforceability**: A review dimension measuring whether contract definitions are precise enough to be machine-validated at pipeline runtime.

## Requirements

---

### REQ-DCON-001: Canonical Contract Schema

**User Story:** As a data engineer, I want a standardized contract format for all datasets, so that every dataset is described using the same structure and every tool can parse contracts consistently.

**Acceptance Criteria:**

- **AC-DCON-001.1:** When a data contract is created, the system shall require the following top-level fields: `name`, `version`, `layer`, `owner`, `schema`, `freshness`, `quality_rules`, and `consumers`.
- **AC-DCON-001.2:** When the `schema` field is defined, the system shall require a `columns` list where each column specifies at minimum `name` and `type`.
- **AC-DCON-001.3:** When the `freshness` field is defined, the system shall require both `sla` (duration string) and `check_column` (column name reference).
- **AC-DCON-001.4:** When the `version` field is defined, the system shall require it to follow semantic versioning format (`MAJOR.MINOR.PATCH`).
- **AC-DCON-001.5:** When the `layer` field is defined, the system shall require it to be one of `bronze`, `silver`, or `gold`.

---

### REQ-DCON-002: Contract Validation Skill

**User Story:** As a data engineer, I want my data contracts reviewed for completeness, consistency, and enforceability, so that I can identify and fix contract gaps before they cause downstream problems.

**Acceptance Criteria:**

- **AC-DCON-002.1:** When a contract validation review is initiated, the system shall evaluate the contract against all three dimensions: Completeness (CO, 5 checks), Consistency (CN, 5 checks), and Enforceability (EN, 4 checks) totaling 14 checks.
- **AC-DCON-002.2:** When a required top-level field is missing from the contract, the system shall report a Completeness finding (CO-1).
- **AC-DCON-002.3:** When a column in the schema lacks a `type` field, the system shall report a Completeness finding (CO-2).
- **AC-DCON-002.4:** When the `freshness` field is present but `sla` or `check_column` is missing, the system shall report a Completeness finding (CO-3).
- **AC-DCON-002.5:** When the `owner` field is empty or contains a placeholder value, the system shall report a Completeness finding (CO-4).
- **AC-DCON-002.6:** When the `consumers` list is empty, the system shall report a Completeness finding (CO-5).

---

### REQ-DCON-003: Consistency Validation

**User Story:** As a data engineer, I want the system to detect internal inconsistencies in my data contracts, so that I can fix contradictions before they cause enforcement failures.

**Acceptance Criteria:**

- **AC-DCON-003.1:** When a quality rule references a column name not present in the schema's column list, the system shall report a Consistency finding (CN-1).
- **AC-DCON-003.2:** When the `freshness.check_column` references a column not present in the schema, the system shall report a Consistency finding (CN-2).
- **AC-DCON-003.3:** When the `version` field does not conform to semantic versioning format, the system shall report a Consistency finding (CN-3).
- **AC-DCON-003.4:** When quality rule parameters are incompatible with the column type (e.g., a range check on a string column), the system shall report a Consistency finding (CN-4).
- **AC-DCON-003.5:** When duplicate column names exist in the schema, the system shall report a Consistency finding (CN-5).

---

### REQ-DCON-004: Enforceability Validation

**User Story:** As a data engineer, I want the system to verify that my contract definitions are precise enough for automated enforcement, so that quality rules and freshness checks can run without manual interpretation.

**Acceptance Criteria:**

- **AC-DCON-004.1:** When a quality rule lacks a `check_type` (e.g., not_null, unique, range, regex, custom_sql), the system shall report an Enforceability finding (EN-1).
- **AC-DCON-004.2:** When a quality rule of type `range` lacks `min` or `max` parameters, the system shall report an Enforceability finding (EN-2).
- **AC-DCON-004.3:** When the `freshness.sla` value cannot be parsed as a valid duration, the system shall report an Enforceability finding (EN-3).
- **AC-DCON-004.4:** When a quality rule lacks a `severity` field indicating the consequence of failure (warn, block), the system shall report an Enforceability finding (EN-4).

---

### REQ-DCON-005: Contract Enforcement Rule

**User Story:** As a data platform lead, I want automated enforcement of contract standards during development, so that contracts meet minimum quality bars before being merged into the repository.

**Acceptance Criteria:**

- **AC-DCON-005.1:** When a contract file is created or modified, the rule shall validate that all required top-level fields are present (MUST-1). Note: MUST-1 applies specifically to Silver and Gold layer datasets; Bronze contracts treat required top-level fields as SHOULD (advisory) because Bronze schemas are inherently volatile during early ingestion.
- **AC-DCON-005.2:** When a contract file is created or modified, the rule shall validate that `version` follows semantic versioning (MUST-2).
- **AC-DCON-005.3:** When a contract file is created or modified, the rule shall validate that `layer` is one of `bronze`, `silver`, or `gold` (MUST-3).
- **AC-DCON-005.4:** When a contract file is created or modified, the rule shall validate that every schema column has a `name` and `type` (MUST-4).
- **AC-DCON-005.5:** When a contract file is created or modified, the rule shall validate that `freshness` includes both `sla` and `check_column` (MUST-5).
- **AC-DCON-005.6:** When a contract file references a non-existent column in quality rules or freshness, the rule shall reject the change (MUST NOT-1).
- **AC-DCON-005.7:** When a contract file contains duplicate column names, the rule shall reject the change (MUST NOT-2).
- **AC-DCON-005.8:** When a contract file uses a `layer` value outside the allowed set, the rule shall reject the change (MUST NOT-3).
- **AC-DCON-005.9:** When a contract file is created, the rule should warn if no consumers are registered (SHOULD-1).
- **AC-DCON-005.10:** When a contract file is created, the rule should warn if no quality rules are defined (SHOULD-2).
- **AC-DCON-005.11:** When a contract modification changes a column type, the rule should warn about potential breaking change (SHOULD-3).

---

### REQ-DCON-006: Contract File Location

**User Story:** As a data engineer, I want a standardized location for contract files, so that tools and automation can discover contracts predictably.

**Acceptance Criteria:**

- **AC-DCON-006.1:** When a contract is created, the system shall store it at `contracts/<dataset>.yml` relative to the project root.
- **AC-DCON-006.2:** When the validation skill searches for a contract, it shall look in the `contracts/` directory using the dataset name as the filename stem.
- **AC-DCON-006.3:** When multiple contracts exist, the system shall treat each `.yml` file in `contracts/` as an independent dataset contract.

---

## Feature Behavior & Rules

### MUSTs (5 rules)

1. Every contract MUST include all required top-level fields: `name`, `version`, `layer`, `owner`, `schema`, `freshness`, `quality_rules`, `consumers`.
2. The `version` field MUST follow semantic versioning (`MAJOR.MINOR.PATCH`).
3. The `layer` field MUST be one of `bronze`, `silver`, or `gold`.
4. Every column in `schema.columns` MUST have both `name` and `type` fields.
5. The `freshness` block MUST include both `sla` and `check_column`.

### MUST NOTs (3 rules)

1. Quality rules MUST NOT reference columns not defined in the schema.
2. The schema MUST NOT contain duplicate column names.
3. The `layer` field MUST NOT use values outside the allowed set.

### SHOULDs (3 rules)

1. Contracts SHOULD register at least one consumer to enable impact analysis.
2. Contracts SHOULD define at least one quality rule per key column.
3. Contract modifications that change column types SHOULD include a version bump with a major increment.

### Validation-Rule Relationship

The `pdlc-data-contract-validation` skill performs deep review across 14 checks for thoroughness. The `pdlc-data-contracts` rule performs lightweight structural checks (5 MUSTs, 3 MUST NOTs, 3 SHOULDs) for fast enforcement during development. The rule is a subset of the skill — every rule violation is also a skill finding, but the skill catches additional issues the rule does not check.

### Contract Versioning

Version increments follow semantic versioning conventions applied to data contracts: major version for breaking changes (column removal, type change, SLA tightening), minor version for additive changes (new column, new quality rule, new consumer), and patch version for metadata corrections (description updates, owner changes). The `pdlc-schema-evolution` feature provides detailed change classification guidance.
