# Feature Blueprint: PII Classification

| Field | Value |
|-------|-------|
| **Feature** | PII Classification |
| **Plugin** | `pdlc-data-quality` |
| **Requirement** | `docs/pdlc/plugins/pdlc-data-quality/requirements/data-governance/pii-classification.md` |
| **Status** | Draft |
| **Date** | 2026-03-26 |

---

## 1. Feature Summary

PII Classification establishes a four-level classification system (none,
indirect, direct, sensitive) and an enforcement rule (`pdlc-pii-classification`)
that mandates specific handling requirements at each classification level
across pipeline layers (REQ-PIIC-001, REQ-PIIC-002, REQ-PIIC-003).

The architecture is built on three pillars:

1. **Classification Taxonomy** — A strict four-level hierarchy with
   cumulative protections that determine what masking, encryption, and
   access control requirements apply to each column (REQ-PIIC-001).
2. **Pipeline Layer Enforcement** — Layer-specific protection requirements
   ensuring that direct PII is masked before silver, sensitive PII is
   encrypted at rest, and no raw PII reaches gold without approval
   (REQ-PIIC-002).
3. **Rule Enforcement** — A comprehensive rule (6 MUSTs, 4 MUST NOTs, 4
   SHOULDs) that validates PII handling during development, preventing
   misclassification, missing protections, and PII leakage through logs
   and error messages (REQ-PIIC-003).

The feature extends the data contract schema (from `data-contracts`) by
adding a `pii_classification` tag to each column definition and interacts
with `data-retention` to ensure PII datasets have bounded lifetimes.

---

## 2. Solution Design

### 2.1 Classification Taxonomy (REQ-PIIC-001)

The four classification levels form a strict hierarchy where each level
includes the protections of all lower levels:

```mermaid
flowchart LR
    NONE["none<br/>No PII requirements"] --> INDIRECT["indirect<br/>+ Risk assessment<br/>+ Aggregation guidance"]
    INDIRECT --> DIRECT["direct<br/>+ Masking before silver<br/>+ Access control"]
    DIRECT --> SENSITIVE["sensitive<br/>+ Encryption at rest<br/>+ Log suppression<br/>+ Error message filtering"]
```

| Level | Description | Required Protections | Requirements |
|-------|-------------|---------------------|--------------|
| `none` | Not PII | None | AC-PIIC-001.2 |
| `indirect` | Identifies only in combination | Risk assessment documentation; aggregation/generalization before gold when risk is elevated | AC-PIIC-001.3 |
| `direct` | Identifies an individual alone | Masking before silver layer | AC-PIIC-001.4 |
| `sensitive` | Direct PII with elevated risk | Masking before silver + encryption at rest | AC-PIIC-001.5 |

Classification is stored as a `pii_classification` tag on each column in the
data contract schema (REQ-PIIC-003, AC-PIIC-003.1).

### 2.2 Pipeline Layer Protection Matrix (REQ-PIIC-002)

Protections are enforced at pipeline layer transition boundaries:

| Transition | `none` | `indirect` | `direct` | `sensitive` |
|------------|--------|-----------|----------|-------------|
| Bronze -> Silver | -- | -- | Masking required (AC-PIIC-002.1) | Masking + encryption required (AC-PIIC-002.2) |
| Silver -> Gold | -- | Aggregation if high risk (AC-PIIC-001.3) | Raw PII blocked without approval (AC-PIIC-002.3) | Raw PII blocked without approval (AC-PIIC-002.3) |

```mermaid
flowchart TD
    subgraph Bronze["Bronze Layer"]
        B_RAW["Raw data<br/>(all classifications)"]
    end

    subgraph Silver["Silver Layer"]
        S_CHECK{"direct or<br/>sensitive?"}
        S_MASK["Apply masking<br/>(AC-PIIC-002.1)"]
        S_ENC["Apply encryption<br/>(AC-PIIC-002.2)"]
        S_PASS["Pass through"]
    end

    subgraph Gold["Gold Layer"]
        G_CHECK{"Raw PII<br/>present?"}
        G_APPROVE{"Approval<br/>record?"}
        G_BLOCK["BLOCKED<br/>(AC-PIIC-002.3)"]
        G_VALID{"Valid &<br/>non-expired?"}
        G_ALLOW["Allowed with controls"]
    end

    B_RAW --> S_CHECK
    S_CHECK -->|direct| S_MASK
    S_CHECK -->|sensitive| S_MASK
    S_MASK -->|sensitive| S_ENC
    S_CHECK -->|none/indirect| S_PASS

    S_MASK --> G_CHECK
    S_ENC --> G_CHECK
    S_PASS --> G_CHECK
    G_CHECK -->|Yes| G_APPROVE
    G_CHECK -->|No| G_ALLOW
    G_APPROVE -->|No| G_BLOCK
    G_APPROVE -->|Yes| G_VALID
    G_VALID -->|Expired| G_BLOCK
    G_VALID -->|Valid| G_ALLOW
```

### 2.3 Approval Record Schema (REQ-PIIC-002)

Approval records for raw PII in gold-layer datasets must contain:

```yaml
pii_approvals:
  - column: <column_name>
    approver: <identity>          # Required (AC-PIIC-002.4)
    justification: <text>         # Required (AC-PIIC-002.4)
    expiration: <YYYY-MM-DD>      # Required (AC-PIIC-002.4)
    access_controls:              # Required (AC-PIIC-002.4)
      - role: <authorized_role>
        scope: read | write
```

Expiration enforcement: the rule checks approval expiration on every
evaluation. An expired approval is treated as if no approval exists
(AC-PIIC-002.5).

### 2.4 Enforcement Rule (REQ-PIIC-003)

The `pdlc-pii-classification` rule enforces PII handling during development.
It operates on data contract files and validates classification tags,
protection specifications, and operational constraints.

**MUSTs (6 blocking rules):**

| Rule | Check | Requirement |
|------|-------|-------------|
| MUST-1 | Every column has a `pii_classification` tag | AC-PIIC-003.1 |
| MUST-2 | `direct`/`sensitive` columns specify masking strategy | AC-PIIC-003.2 |
| MUST-3 | `sensitive` columns specify encryption at rest | AC-PIIC-003.3 |
| MUST-4 | Silver/gold contracts apply masking to `direct`/`sensitive` columns | AC-PIIC-003.4 |
| MUST-5 | Gold-layer raw PII has valid approval record | AC-PIIC-003.5 |
| MUST-6 | `sensitive` columns reference access control policy | AC-PIIC-003.6 |

**MUST NOTs (4 blocking rules):**

| Rule | Check | Requirement |
|------|-------|-------------|
| MUST NOT-1 | Classification downgrade without justification | AC-PIIC-003.7 |
| MUST NOT-2 | PII columns without `retention_period` | AC-PIIC-003.8 |
| MUST NOT-3 | Raw `sensitive` values in pipeline logs | AC-PIIC-003.9 |
| MUST NOT-4 | Raw `sensitive` values in error messages/stack traces | AC-PIIC-003.10 |

**SHOULDs (4 advisory rules):**

| Rule | Check | Requirement |
|------|-------|-------------|
| SHOULD-1 | `indirect` column re-identification risk documented | AC-PIIC-003.11 |
| SHOULD-2 | Multiple `indirect` columns assessed for combinatorial risk | AC-PIIC-003.12 |
| SHOULD-3 | Masking preserves referential integrity | AC-PIIC-003.13 |
| SHOULD-4 | `direct`/`sensitive` datasets have role-based access | AC-PIIC-003.14 |

### 2.5 PII Inventory (REQ-PIIC-004)

The inventory aggregates PII metadata across all contracts in the
`contracts/` directory:

| Field | Source | Requirement |
|-------|--------|-------------|
| Dataset name | Contract `name` field | AC-PIIC-004.2 |
| Column name | Schema column `name` | AC-PIIC-004.2 |
| Classification | Column `pii_classification` tag | AC-PIIC-004.2 |
| Masking strategy | Column masking config | AC-PIIC-004.2 |
| Pipeline layer | Contract `layer` field | AC-PIIC-004.2 |
| Status | Classified / Unclassified | AC-PIIC-004.3 |

Columns without a `pii_classification` tag are included as `unclassified`
and flagged for review (AC-PIIC-004.3). The inventory includes only columns
classified as `indirect`, `direct`, `sensitive`, or `unclassified` — columns
classified as `none` are excluded from the PII inventory (AC-PIIC-004.1).

### 2.6 Classification Downgrade Protection

Classification downgrades (e.g., `direct` to `none`, `sensitive` to
`indirect`) are treated as high-risk changes because they remove protections
previously deemed necessary (AC-PIIC-003.7).

The rule blocks downgrades by comparing the proposed classification against
the current classification in the existing contract. When a downgrade is
detected, the change is rejected unless a `downgrade_justification` field
is present with non-empty content. The justification is recorded in the
contract for audit purposes.

### 2.7 Log and Error Message Filtering

MUST NOT-3 and MUST NOT-4 address PII leakage through operational channels.
The rule validates that contracts with `sensitive` columns include a
`log_filtering` configuration block that specifies:

```yaml
log_filtering:
  sensitive_columns: [<column_names>]
  strategy: redact | hash | omit
```

When this block is missing on a contract with `sensitive` columns, the rule
reports a MUST NOT violation (AC-PIIC-003.9, AC-PIIC-003.10).

---

## 3. System Contracts

### 3.1 PII Classification Rule API

```python
class PIIClassificationRule:
    def check(self, contract_path: Path) -> PIIRuleResult:
        """Evaluate PII classification rules against a contract.

        Returns PIIRuleResult with blocking violations and warnings.
        """

    def inventory(self, contracts_dir: Path) -> PIIInventory:
        """Generate PII inventory across all contracts.

        Scans contracts/ directory, aggregates PII columns.
        """

@dataclass
class PIIRuleResult:
    passed: bool
    violations: list[PIIViolation]  # MUST/MUST NOT failures
    warnings: list[PIIWarning]      # SHOULD advisories
```

### 3.2 Approval Validation Contract

**Parties:** Data governance team (approvers) and data engineers (requestors).

**Invariant:** A valid approval record contains all four required fields
(approver, justification, expiration, access_controls) and the expiration
date is in the future (REQ-PIIC-002, AC-PIIC-002.4, AC-PIIC-002.5).

**Violation behavior:** Missing or expired approvals block gold-layer
configurations with raw PII. The rule reports a MUST-5 violation identifying
the affected column and the missing/expired approval field.

### 3.3 Cross-Feature Contracts

**With Data Contracts:** PII classification extends the column definition
in the canonical contract schema. The `pii_classification` tag is an
additional metadata field. The `pdlc-data-contracts` rule validates structural
correctness; the `pdlc-pii-classification` rule validates PII-specific protections.
Both rules apply independently to the same contract file.

**With Data Retention:** The `pdlc-pii-classification` rule enforces MUST NOT-2
(PII columns require `retention_period`). This delegates the retention
mechanics (purge, audit trail) to the `data-retention` feature while
ensuring the field is present when PII is involved.

---

## 4. Architecture Decision Records

### ADR-001: Four-Level Classification Hierarchy

**Context:** PII spans a wide spectrum from completely anonymous data to
highly sensitive health and financial records (REQ-PIIC-001).

**Decision:** Use a four-level hierarchy (none, indirect, direct, sensitive)
with cumulative protections at each level.

**Rationale:** Four levels provide sufficient granularity to distinguish
between data that needs no protection (none), data that poses risk only in
combination (indirect), data that directly identifies individuals (direct),
and data with elevated regulatory risk (sensitive). A binary (PII / not-PII)
scheme would over-protect indirect data while under-protecting sensitive
data. More than four levels would create classification ambiguity.

**Trade-off:** The boundary between `indirect` and `direct` can be
subjective (e.g., email address vs. zip code). This is mitigated by the
SHOULD-2 check for combinatorial re-identification risk assessment.

**Grounding:** REQ-PIIC-001, AC-PIIC-001.1 through AC-PIIC-001.5.

### ADR-002: Masking at Bronze-to-Silver Boundary

**Context:** PII must be protected early in the pipeline to minimize
exposure (REQ-PIIC-002).

**Decision:** Require masking at the bronze-to-silver transition — the
earliest point where data is transformed.

**Rationale:** Bronze data is raw ingestion and may need to retain original
values for debugging and reprocessing. Silver is the first cleaned layer
where consumers begin to access data. Masking at this boundary ensures that
all downstream layers (silver, gold) receive only masked PII. Masking at
gold would leave PII exposed across the entire silver layer.

**Trade-off:** Bronze data retains raw PII, creating a concentrated risk
zone. This is mitigated by access controls on the bronze layer and the
retention period requirement that limits how long raw PII is retained.

**Grounding:** REQ-PIIC-002, AC-PIIC-002.1, AC-PIIC-002.2.

### ADR-003: Approval Records with Expiration

**Context:** Some gold-layer datasets legitimately need raw PII (e.g.,
customer service lookup tables) (REQ-PIIC-002, AC-PIIC-002.3).

**Decision:** Allow raw PII in gold with an approval record that must
include approver, justification, expiration date, and access controls.
Expired approvals are automatically treated as revoked.

**Rationale:** A blanket prohibition on raw PII in gold would be
impractical for legitimate business needs. Approval records provide
accountability and time-bounding. Automatic expiration prevents approvals
from becoming permanent exceptions that outlive their justification.

**Trade-off:** Expiration creates operational overhead for renewal. This is
intentional — periodic review forces teams to re-evaluate whether the
raw PII need still exists.

**Grounding:** REQ-PIIC-002, AC-PIIC-002.3 through AC-PIIC-002.5.

### ADR-004: Classification Downgrade Protection

**Context:** Reclassifying a column from a higher PII level to a lower level
removes protections (REQ-PIIC-003, AC-PIIC-003.7).

**Decision:** Block classification downgrades unless explicit justification
is provided in the contract change.

**Rationale:** Downgrades may be legitimate (e.g., a column previously
thought to contain email addresses is actually an internal identifier), but
they remove protections that were deemed necessary. Requiring justification
creates an audit trail and forces the engineer to explicitly acknowledge the
risk reduction.

**Trade-off:** Legitimate downgrades require additional documentation.
This is acceptable because the cost of documenting a justification is
trivial compared to the cost of accidentally removing PII protections.

**Grounding:** REQ-PIIC-003, AC-PIIC-003.7.

---

## 5. Requirement Traceability Matrix

| Requirement | Implementing Component | Section |
|-------------|----------------------|---------|
| REQ-PIIC-001 | Classification taxonomy, hierarchy definition | 2.1 |
| REQ-PIIC-002 | Pipeline layer protection matrix, approval record schema | 2.2, 2.3 |
| REQ-PIIC-003 | `PIIClassificationRule` — MUST/MUST NOT/SHOULD checks | 2.4, 2.6, 2.7 |
| REQ-PIIC-004 | PII inventory aggregation | 2.5 |
