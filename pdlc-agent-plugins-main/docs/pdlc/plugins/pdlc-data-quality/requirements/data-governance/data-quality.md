# Data Quality

## Overview

Data platforms accumulate technical debt when data quality rules are absent, poorly written, or inconsistently enforced across pipeline layers. Without systematic review, teams discover data quality problems only after they reach downstream consumers — dashboards show incorrect metrics, ML models train on dirty data, and regulatory reports contain errors that erode stakeholder trust.

The Data Quality feature provides a structured review skill (`pdlc-data-quality-review`) that evaluates data quality posture across five dimensions: Rule Coverage, Rule Quality, Implementation, Freshness, and PII Compliance. Each dimension contains a defined set of checks totaling 26 inspection points. The review produces a severity-graded verdict (PASS, PASS WITH FINDINGS, or FAIL) that gives teams an actionable assessment of their data quality enforcement maturity. The skill references canonical contract schemas defined by the `pdlc-data-contract-validation` feature, ensuring alignment between quality rules and the contracts they enforce.

Teams need this capability because ad-hoc quality checks create blind spots — a dataset may have dozens of rules on cosmetic attributes while lacking any validation on critical business columns. The five-dimension rubric ensures balanced coverage: rules exist where they should (Coverage), rules are well-constructed (Quality), rules are actively enforced (Implementation), rules reflect current data patterns (Freshness), and PII is properly classified and protected (PII Compliance).

## Terminology

- **Rule Coverage**: The extent to which data quality rules exist for datasets at each pipeline layer (bronze, silver, gold). Gaps in coverage mean data quality issues go undetected.
- **Rule Quality**: The precision and correctness of individual data quality rules — whether they use appropriate check types, thresholds, and boundary conditions to catch real issues without false positives.
- **Implementation**: The operational enforcement of data quality rules — whether rules actually block bad data, produce actionable alerts, and integrate into the pipeline execution flow.
- **Freshness**: The timeliness and relevance of data quality rules — whether rules have defined SLAs, track data arrival, and are updated when underlying data patterns change.
- **PII Compliance**: The extent to which datasets are classified for PII content and appropriate protections (masking, encryption, access controls, log suppression) are enforced.
- **Review Dimension**: One of five categories (Rule Coverage, Rule Quality, Implementation, Freshness, PII Compliance) used to organize the 26-check inspection rubric.
- **Check**: A single inspection point within a review dimension, identified by a two-letter dimension code and numeric index (e.g., RC-1). Each check evaluates one specific aspect of data quality posture.
- **Verdict**: The overall assessment produced by a data quality review — PASS (no findings), PASS WITH FINDINGS (findings exist but none are P1), or FAIL (one or more P1 findings).
- **Severity**: A finding classification — P1 (critical gap that must be resolved), P2 (significant gap that should be addressed), or P3 (improvement opportunity).
- **Data Contract**: A YAML-formatted specification defining a dataset's schema, quality rules, freshness SLA, and ownership, as defined by the `pdlc-data-contract-validation` feature.
- **Pipeline Layer**: A tier in the data platform architecture — bronze (raw ingestion), silver (cleaned and conformed), or gold (business-ready aggregations).

## Requirements

---

### REQ-DQAL-001: Five-Dimension Review Framework

**User Story:** As a data engineer, I want data quality reviewed across five standardized dimensions, so that I receive balanced feedback covering rule existence, rule correctness, enforcement, timeliness, and PII compliance.

**Acceptance Criteria:**

- **AC-DQAL-001.1:** When a data quality review is initiated, the system shall evaluate the target dataset against all five dimensions: Rule Coverage (RC), Rule Quality (RQ), Implementation (IM), Freshness (FR), and PII Compliance (PC).
- **AC-DQAL-001.2:** When a dimension is evaluated, the system shall execute every check defined for that dimension (RC: 6 checks, RQ: 5 checks, IM: 5 checks, FR: 4 checks, PC: 6 checks) totaling 26 checks.
- **AC-DQAL-001.3:** When a check produces a finding, the system shall classify it with a severity (P1, P2, or P3) and a human-readable description including the check identifier.

---

### REQ-DQAL-002: Rule Coverage Dimension

**User Story:** As a data engineer, I want the system to verify that data quality rules exist where they are needed, so that I can identify datasets and columns lacking validation coverage.

**Acceptance Criteria:**

- **AC-DQAL-002.1:** When a silver-layer dataset has no data quality rules defined, the system shall report a P1 finding (RC-1).
- **AC-DQAL-002.2:** When a gold-layer dataset has no data quality rules defined, the system shall report a P1 finding (RC-2).
- **AC-DQAL-002.3:** When a column tagged as a primary key or business key lacks a uniqueness or not-null rule, the system shall report a P2 finding (RC-3).
- **AC-DQAL-002.4:** When a column with a foreign key relationship lacks a referential integrity rule, the system shall report a P2 finding (RC-4).
- **AC-DQAL-002.5:** When a numeric column used in downstream aggregations lacks a range or outlier rule, the system shall report a P3 finding (RC-5).
- **AC-DQAL-002.6:** When a bronze-layer dataset has no schema validation rule, the system shall report a P3 finding (RC-6).

---

### REQ-DQAL-003: Rule Quality Dimension

**User Story:** As a data engineer, I want the system to evaluate the correctness and precision of my data quality rules, so that I can improve rules that are too loose, too strict, or incorrectly configured.

**Acceptance Criteria:**

- **AC-DQAL-003.1:** When a not-null rule is applied to a column that legitimately contains nulls (nullable in contract schema), the system shall report a P2 finding (RQ-1).
- **AC-DQAL-003.2:** When a range check uses hardcoded bounds without referencing historical statistics or contract-defined thresholds, the system shall report a P2 finding (RQ-2).
- **AC-DQAL-003.3:** When a uniqueness rule is applied to a column that is not designated as a key in the contract schema, the system shall report a P3 finding (RQ-3).
- **AC-DQAL-003.4:** When a regex-based rule uses a pattern that matches all inputs (e.g., `.*`) or matches no inputs, the system shall report a P2 finding (RQ-4).
- **AC-DQAL-003.5:** When a custom SQL rule lacks a description explaining its business intent, the system shall report a P3 finding (RQ-5).

---

### REQ-DQAL-004: Implementation Dimension

**User Story:** As a data engineer, I want the system to verify that data quality rules are operationally enforced, so that I can ensure bad data is blocked or surfaced before it reaches consumers.

**Acceptance Criteria:**

- **AC-DQAL-004.1:** When data quality rules exist but are configured in warn-only mode on a gold-layer dataset, the system shall report a P2 finding (IM-1).
- **AC-DQAL-004.2:** When data quality rule failures do not block pipeline progression for silver or gold layers, the system shall report a P1 finding (IM-2).
- **AC-DQAL-004.3:** When rule execution results are not published to a monitoring or observability system, the system shall report a P2 finding (IM-3).
- **AC-DQAL-004.4:** When rule execution does not produce machine-readable output (structured logs or metrics), the system shall report a P3 finding (IM-4).
- **AC-DQAL-004.5:** When a rule failure notification channel is not configured for the dataset owner, the system shall report a P3 finding (IM-5).

---

### REQ-DQAL-005: Freshness Dimension

**User Story:** As a data engineer, I want the system to verify that data freshness is monitored and enforced, so that I can detect stale data before it affects downstream consumers.

**Acceptance Criteria:**

- **AC-DQAL-005.1:** When a dataset has no freshness SLA defined in its contract, the system shall report a P1 finding (FR-1).
- **AC-DQAL-005.2:** When a freshness check does not reference a timestamp or partition column, the system shall report a P2 finding (FR-2).
- **AC-DQAL-005.3:** When a dataset's freshness SLA has no automated check configured, the system shall report a P2 finding (FR-3).
- **AC-DQAL-005.4:** When data quality rules have not been updated in over 90 days and the underlying schema has changed, the system shall report a P3 finding (FR-4).

---

### REQ-DQAL-008: PII Compliance Dimension

**User Story:** As a data engineer, I want the system to verify that datasets are properly classified for PII content and that required protections are enforced, so that personal data handling meets regulatory and organizational standards.

**Acceptance Criteria:**

- **AC-DQAL-008.1:** When a dataset has not been classified for PII content (none, indirect, direct, sensitive), the system shall report a P1 finding (PC-1).
- **AC-DQAL-008.2:** When a dataset contains `direct` or `sensitive` PII without masking enforcement configured, the system shall report a P2 finding (PC-2).
- **AC-DQAL-008.3:** When a dataset contains `sensitive` PII without encryption at rest configured, the system shall report a P2 finding (PC-3).
- **AC-DQAL-008.4:** When a data contract does not include `pii_classification` tags for PII columns, the system shall report a P2 finding (PC-4).
- **AC-DQAL-008.5:** When `sensitive` PII exists and pipeline execution logs are not configured to suppress raw values, the system shall report a P2 finding (PC-5).
- **AC-DQAL-008.6:** When a dataset contains `direct` or `sensitive` PII without an access control policy referenced, the system shall report a P2 finding (PC-6).

---

### REQ-DQAL-006: Verdict Determination

**User Story:** As a data engineer, I want a clear overall verdict from the data quality review, so that I can quickly determine whether my dataset meets quality standards.

**Acceptance Criteria:**

- **AC-DQAL-006.1:** When no findings are produced across all four dimensions, the system shall return a verdict of PASS.
- **AC-DQAL-006.2:** When findings exist but none are classified as P1 severity, the system shall return a verdict of PASS WITH FINDINGS.
- **AC-DQAL-006.3:** When one or more P1 findings exist, the system shall return a verdict of FAIL.
- **AC-DQAL-006.4:** When a verdict is returned, the system shall include a summary listing the count of findings by severity (P1, P2, P3) and by dimension (RC, RQ, IM, FR, PC).

---

### REQ-DQAL-007: Contract Schema Integration

**User Story:** As a data engineer, I want the data quality review to reference my dataset's contract schema, so that rule coverage and rule quality checks are grounded in the authoritative dataset definition.

**Acceptance Criteria:**

- **AC-DQAL-007.1:** When a data quality review is initiated, the system shall locate and parse the dataset's contract file from the canonical location (`contracts/<dataset>.yml`).
- **AC-DQAL-007.2:** When the contract file is not found, the system shall report a P1 finding indicating that the dataset lacks a contract and skip contract-dependent checks.
- **AC-DQAL-007.3:** When evaluating rule coverage and rule quality, the system shall use the contract schema's column definitions, key designations, nullable flags, and freshness SLA as reference values.

---

## Feature Behavior & Rules

### Severity Classification

P1 findings represent critical gaps that expose the platform to data quality failures visible to consumers: no rules on silver/gold datasets, bad data not blocked from progressing, no freshness SLA, and unclassified PII (PC-1). P2 findings represent significant gaps that weaken the quality posture but do not immediately expose consumers: warn-only enforcement, missing monitoring, imprecise rules, and unprotected PII such as missing masking (PC-2) or missing encryption at rest (PC-3). P3 findings represent improvement opportunities that enhance maturity: missing descriptions, bronze schema validation, notification channels.

### Dimension Independence

Each dimension is evaluated independently. A dataset may score well on Rule Coverage but poorly on Implementation — having rules defined but not enforced. The five-dimension structure prevents teams from conflating rule existence with rule effectiveness.

### Contract Dependency

The data quality review depends on the contract schema defined by the `pdlc-data-contract-validation` feature. When a contract is present, checks RC-3, RC-4, RQ-1, RQ-3, and FR-1 use contract metadata (keys, nullable flags, freshness SLA) as reference values. When no contract exists, these checks are skipped and a P1 finding is reported for the missing contract.

### Review Scope

A single review targets one dataset. The review evaluates all quality rules associated with that dataset across all pipeline layers where the dataset appears. If a dataset exists at bronze, silver, and gold layers, rules at each layer are evaluated independently.

### Verdict Finality

The verdict is deterministic and based solely on finding severities. There is no manual override mechanism — the verdict reflects the objective state of the quality posture at review time.
