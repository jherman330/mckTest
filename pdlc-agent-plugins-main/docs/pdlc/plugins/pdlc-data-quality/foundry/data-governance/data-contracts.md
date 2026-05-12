# Feature Blueprint: Data Contracts

| Field | Value |
|-------|-------|
| **Feature** | Data Contracts |
| **Plugin** | `pdlc-data-quality` |
| **Requirement** | `docs/pdlc/plugins/pdlc-data-quality/requirements/data-governance/data-contracts.md` |
| **Status** | Draft |
| **Date** | 2026-03-26 |

---

## 1. Feature Summary

Data Contracts establishes a canonical YAML-based contract format, a
validation skill (`pdlc-data-contract-validation`), and an enforcement rule
(`pdlc-data-contracts`) that together formalize the interface between data
producers and consumers (REQ-DCON-001, REQ-DCON-002, REQ-DCON-005).

The architecture is built on three pillars:

1. **Canonical Schema** — A standardized contract format stored at
   `contracts/<dataset>.yml` defining schema columns, quality rules,
   freshness SLAs, ownership, semantic versioning, and consumer registration
   (REQ-DCON-001, REQ-DCON-006).
2. **Validation Skill** — A 14-check rubric across three dimensions
   (Completeness, Consistency, Enforceability) for deep contract review
   (REQ-DCON-002 through REQ-DCON-004).
3. **Enforcement Rule** — A lightweight structural rule (5 MUSTs, 3 MUST
   NOTs, 3 SHOULDs) for fast enforcement during development
   (REQ-DCON-005).

The validation skill and enforcement rule are complementary: the rule catches
structural violations at development time, while the skill performs deeper
semantic analysis during review cycles.

---

## 2. Solution Design

### 2.1 Canonical Contract Schema (REQ-DCON-001)

The contract schema defines the structure every dataset contract must follow.
Contracts are stored at `contracts/<dataset>.yml` (REQ-DCON-006,
AC-DCON-006.1).

```yaml
name: <dataset_name>                    # Required (AC-DCON-001.1)
version: <MAJOR.MINOR.PATCH>            # Required, semver (AC-DCON-001.4)
layer: bronze | silver | gold           # Required (AC-DCON-001.5)
owner: <team_or_individual>             # Required (AC-DCON-001.1)

schema:                                 # Required (AC-DCON-001.1)
  columns:                              # Required (AC-DCON-001.2)
    - name: <column_name>               # Required
      type: <data_type>                 # Required
      nullable: true | false            # Optional, default true
      description: <text>               # Optional
      pii_classification: none | indirect | direct | sensitive  # Optional (exercised by pii-classification rule)
      tags: [<tag>, ...]                # Optional

freshness:                              # Required (AC-DCON-001.1)
  sla: <duration>                       # Required (AC-DCON-001.3)
  check_column: <column_name>           # Required (AC-DCON-001.3)

quality_rules:                          # Required (AC-DCON-001.1)
  - column: <column_name>
    check_type: not_null | unique | range | regex | custom_sql
    parameters: { ... }
    severity: warn | block
    description: <text>

consumers:                              # Required (AC-DCON-001.1)
  - name: <consumer_name>
    contact: <email_or_channel>
    usage: <description>

retention_period: <duration>            # Optional (exercised by data-retention rule)
retention_clock: <column_name>          # Optional (exercised by data-retention rule)
```

### 2.2 Architecture Overview

| Component | Responsibility | Requirements |
|-----------|---------------|--------------|
| `ContractParser` | Parse and validate YAML structure against canonical schema | REQ-DCON-001 |
| `ContractValidator` | Execute 14-check validation rubric across 3 dimensions | REQ-DCON-002, REQ-DCON-003, REQ-DCON-004 |
| `ContractRule` | Enforce 5 MUSTs, 3 MUST NOTs, 3 SHOULDs during development | REQ-DCON-005 |
| `ContractRegistry` | Discover and index all contracts in `contracts/` directory | REQ-DCON-006 |

```mermaid
flowchart TD
    subgraph Input
        YAML["contracts/dataset.yml"]
    end

    subgraph Parse["Contract Parsing (REQ-DCON-001)"]
        CP["ContractParser"]
        SCHEMA["Canonical Schema"]
    end

    subgraph Validate["Skill: Validation (REQ-DCON-002..004)"]
        CO["Completeness<br/>CO-1..CO-5"]
        CN["Consistency<br/>CN-1..CN-5"]
        EN["Enforceability<br/>EN-1..EN-4"]
    end

    subgraph Enforce["Rule: Enforcement (REQ-DCON-005)"]
        MUSTS["5 MUSTs"]
        MUSTNOTS["3 MUST NOTs"]
        SHOULDS["3 SHOULDs"]
    end

    YAML --> CP
    CP --> SCHEMA
    SCHEMA --> CO
    SCHEMA --> CN
    SCHEMA --> EN
    SCHEMA --> MUSTS
    SCHEMA --> MUSTNOTS
    SCHEMA --> SHOULDS
```

### 2.3 Validation Skill: Completeness Dimension (REQ-DCON-002)

The Completeness dimension verifies that all required contract fields are
present and populated with meaningful values:

| Check | Description | Requirement |
|-------|-------------|-------------|
| CO-1 | Required top-level field missing (`name`, `version`, `layer`, `owner`, `schema`, `freshness`, `quality_rules`, `consumers`) | AC-DCON-002.2 |
| CO-2 | Column in schema lacks `type` field | AC-DCON-002.3 |
| CO-3 | `freshness` present but `sla` or `check_column` missing | AC-DCON-002.4 |
| CO-4 | `owner` field empty or contains placeholder value (e.g., `TBD`, `TODO`, `CHANGEME`) | AC-DCON-002.5 |
| CO-5 | `consumers` list is empty | AC-DCON-002.6 |

Placeholder detection for CO-4 uses a configurable list of known placeholder
patterns. The default set includes `TBD`, `TODO`, `CHANGEME`, `N/A`, and
empty string.

### 2.4 Validation Skill: Consistency Dimension (REQ-DCON-003)

The Consistency dimension detects internal contradictions within a contract:

| Check | Description | Requirement |
|-------|-------------|-------------|
| CN-1 | Quality rule references column not in schema | AC-DCON-003.1 |
| CN-2 | `freshness.check_column` references column not in schema | AC-DCON-003.2 |
| CN-3 | `version` does not conform to semver (`MAJOR.MINOR.PATCH`) | AC-DCON-003.3 |
| CN-4 | Quality rule parameters incompatible with column type (e.g., range on string) | AC-DCON-003.4 |
| CN-5 | Duplicate column names in schema | AC-DCON-003.5 |

CN-4 type compatibility matrix:

| Check Type | Compatible Types | Incompatible Types |
|------------|-----------------|-------------------|
| `range` | int, long, float, double, decimal | string, boolean, date, timestamp |
| `regex` | string | int, long, float, double, boolean |
| `not_null` | all | (none) |
| `unique` | all | (none) |

### 2.5 Validation Skill: Enforceability Dimension (REQ-DCON-004)

The Enforceability dimension verifies that contract definitions are precise
enough for automated enforcement at pipeline runtime:

| Check | Description | Requirement |
|-------|-------------|-------------|
| EN-1 | Quality rule lacks `check_type` | AC-DCON-004.1 |
| EN-2 | Range rule lacks `min` or `max` parameter | AC-DCON-004.2 |
| EN-3 | `freshness.sla` cannot be parsed as valid duration | AC-DCON-004.3 |
| EN-4 | Quality rule lacks `severity` field (`warn` or `block`) | AC-DCON-004.4 |

Duration parsing for EN-3 accepts patterns: `\d+[smhd]` (seconds, minutes,
hours, days) and compound forms like `1d12h`. Values that do not match are
flagged.

### 2.6 Enforcement Rule (REQ-DCON-005)

The `pdlc-data-contracts` rule provides lightweight validation during development.
It is a subset of the validation skill — every rule violation is also a skill
finding (REQ-DCON-005).

**MUSTs (blocking):**

| Rule | Check | Requirement |
|------|-------|-------------|
| MUST-1 | All required top-level fields present | AC-DCON-005.1 |
| MUST-2 | `version` follows semver | AC-DCON-005.2 |
| MUST-3 | `layer` is `bronze`, `silver`, or `gold` | AC-DCON-005.3 |
| MUST-4 | Every column has `name` and `type` | AC-DCON-005.4 |
| MUST-5 | `freshness` includes `sla` and `check_column` | AC-DCON-005.5 |

**MUST NOTs (blocking):**

| Rule | Check | Requirement |
|------|-------|-------------|
| MUST NOT-1 | Quality rule references non-existent column | AC-DCON-005.6 |
| MUST NOT-2 | Duplicate column names in schema | AC-DCON-005.7 |
| MUST NOT-3 | `layer` value outside allowed set | AC-DCON-005.8 |

**SHOULDs (advisory):**

| Rule | Check | Requirement |
|------|-------|-------------|
| SHOULD-1 | No consumers registered | AC-DCON-005.9 |
| SHOULD-2 | No quality rules defined | AC-DCON-005.10 |
| SHOULD-3 | Column type change without version bump | AC-DCON-005.11 |

### 2.7 Contract Discovery (REQ-DCON-006)

The `ContractRegistry` discovers contracts by scanning the `contracts/`
directory for `.yml` files (AC-DCON-006.3). Each file is treated as an
independent dataset contract. The dataset name is derived from the filename
stem (AC-DCON-006.2).

```
contracts/
  customer_orders.yml    -> dataset: customer_orders
  product_catalog.yml    -> dataset: product_catalog
  user_sessions.yml      -> dataset: user_sessions
```

### 2.8 Version Discipline

Contract versioning follows semantic versioning conventions applied to data
contracts (REQ-DCON-001, AC-DCON-001.4):

| Change Type | Version Increment | Examples |
|-------------|------------------|----------|
| Breaking | Major (X.0.0) | Column removal, type change, SLA tightening |
| Additive | Minor (x.Y.0) | New column, new quality rule, new consumer |
| Metadata | Patch (x.y.Z) | Description update, owner change, tag modification |

The `pdlc-schema-evolution` feature provides detailed change classification that
aligns with these version increment rules.

---

## 3. System Contracts

### 3.1 Contract Parser API

```python
class ContractParser:
    def parse(self, path: Path) -> Contract:
        """Parse YAML contract file into typed Contract object.

        Raises ContractParseError if YAML is malformed.
        Returns Contract with all fields populated (missing optional
        fields default to None).
        """

@dataclass
class Contract:
    name: str
    version: str
    layer: str
    owner: str
    schema: SchemaDefinition
    freshness: FreshnessConfig
    quality_rules: list[QualityRule]
    consumers: list[Consumer]
    retention_period: str | None
    retention_clock: str | None
```

### 3.2 Contract Validator API

```python
class ContractValidator:
    def validate(self, contract: Contract) -> list[ValidationFinding]:
        """Execute 14-check validation rubric.

        Returns ValidationFinding[] with check_id, dimension, message,
        and remediation guidance.
        """

@dataclass
class ValidationFinding:
    check_id: str      # e.g., "CO-1", "CN-3", "EN-2"
    dimension: str     # "completeness" | "consistency" | "enforceability"
    message: str       # Human-readable finding
    remediation: str   # Actionable fix guidance
    field: str | None  # Affected field path (e.g., "schema.columns[2].type")
```

### 3.3 Contract Rule API

```python
class ContractRule:
    def check(self, contract_path: Path) -> RuleResult:
        """Execute MUST/MUST NOT/SHOULD checks.

        Returns RuleResult with blocking violations (MUSTs, MUST NOTs)
        and advisory warnings (SHOULDs).
        """

@dataclass
class RuleResult:
    passed: bool                    # True if no blocking violations
    violations: list[RuleViolation] # MUST/MUST NOT failures
    warnings: list[RuleWarning]     # SHOULD advisories
```

**Parties:** Data engineers (producers) create and maintain contracts.
Downstream consumers reference contracts for schema expectations.
The validation skill and enforcement rule are the automated reviewers.

**Invariant:** A contract that passes all 5 MUSTs and 3 MUST NOTs is
structurally valid. It may still have validation findings from the skill
(e.g., CO-4 owner placeholder, CN-4 type incompatibility) because the
skill performs deeper semantic analysis.

**Violation behavior:** MUST and MUST NOT violations block the contract
change. SHOULD warnings are advisory and do not block.

---

## 4. Architecture Decision Records

### ADR-001: YAML as Contract Format

**Context:** Contracts need a human-readable, version-controllable format
that supports complex nested structures (REQ-DCON-001).

**Decision:** Use YAML as the contract file format, stored at
`contracts/<dataset>.yml`.

**Rationale:** YAML is widely used in data engineering tooling (dbt, Great
Expectations, Soda), supports comments for documentation, diffs cleanly in
version control, and has mature parsing libraries in Python. JSON was
considered but lacks comment support. TOML was considered but handles nested
structures less naturally.

**Trade-off:** YAML's whitespace sensitivity creates occasional formatting
issues. This is mitigated by the parser validating structure and providing
clear error messages.

**Grounding:** REQ-DCON-001, REQ-DCON-006.

### ADR-002: Skill and Rule as Complementary Layers

**Context:** Contracts need both deep review and fast enforcement
(REQ-DCON-002, REQ-DCON-005).

**Decision:** Implement two separate validation mechanisms: a 14-check
skill for thorough review and an 11-check rule (5 MUST + 3 MUST NOT + 3
SHOULD) for development-time enforcement. Every rule check is a subset of
the skill's checks.

**Rationale:** The skill runs during review cycles and performs semantic
analysis (type compatibility, placeholder detection). The rule runs during
development and catches structural issues quickly. Merging them would either
slow development with deep checks or weaken review with shallow checks.

**Trade-off:** Two validation paths increase maintenance surface. This is
mitigated by the rule being a strict subset — any check added to the rule
must also exist in the skill.

**Grounding:** REQ-DCON-002, REQ-DCON-005.

### ADR-003: Semver for Contract Versioning

**Context:** Contracts evolve over time and consumers need to understand the
impact of changes (REQ-DCON-001, AC-DCON-001.4).

**Decision:** Use semantic versioning (MAJOR.MINOR.PATCH) for contract
versions with data-specific increment rules: major for breaking changes,
minor for additive changes, patch for metadata changes.

**Rationale:** Semver is well-understood and provides machine-readable change
impact signals. Consumers can pin to major versions for stability while
accepting minor and patch updates automatically.

**Trade-off:** Semver's three-level scheme may not capture all nuances of
data contract changes (e.g., "soft-breaking" changes that only affect some
consumers). This is acceptable because the `pdlc-schema-evolution` feature
provides more detailed change classification.

**Grounding:** REQ-DCON-001, AC-DCON-001.4, REQ-DCON-003, AC-DCON-003.3.

### ADR-004: File-Per-Dataset Contract Organization

**Context:** Contracts need to be discoverable and independently
version-controllable (REQ-DCON-006).

**Decision:** Store one contract per YAML file in a flat `contracts/`
directory, with the filename matching the dataset name.

**Rationale:** File-per-dataset enables independent change tracking in
version control (each contract has its own commit history), parallel
editing by different teams, and simple discovery via filesystem listing.
A single monolithic contracts file would create merge conflicts and make
it harder to attribute ownership.

**Trade-off:** Large platforms with hundreds of datasets will have hundreds
of files. This is manageable with standard filesystem tooling and indexing.

**Grounding:** REQ-DCON-006, AC-DCON-006.1 through AC-DCON-006.3.

---

## 5. Requirement Traceability Matrix

| Requirement | Implementing Component | Section |
|-------------|----------------------|---------|
| REQ-DCON-001 | `ContractParser`, canonical schema definition | 2.1 |
| REQ-DCON-002 | `ContractValidator` — Completeness dimension | 2.3 |
| REQ-DCON-003 | `ContractValidator` — Consistency dimension | 2.4 |
| REQ-DCON-004 | `ContractValidator` — Enforceability dimension | 2.5 |
| REQ-DCON-005 | `ContractRule` — MUST/MUST NOT/SHOULD checks | 2.6 |
| REQ-DCON-006 | `ContractRegistry` — file discovery and indexing | 2.7 |
