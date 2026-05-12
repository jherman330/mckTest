# Feature Blueprint: Schema Evolution

| Field | Value |
|-------|-------|
| **Feature** | Schema Evolution |
| **Plugin** | `pdlc-data-quality` |
| **Requirement** | `docs/pdlc/plugins/pdlc-data-quality/requirements/data-governance/schema-evolution.md` |
| **Status** | Draft |
| **Date** | 2026-03-26 |

---

## 1. Feature Summary

Schema Evolution provides a review skill (`pdlc-schema-evolution`) that evaluates
proposed schema changes across four dimensions — Change Classification (CC),
Backward Compatibility (BC), Contract Integrity (CI), and Testing (T) —
producing a deterministic verdict that signals whether a change is SAFE,
REQUIRES MIGRATION, or BLOCKED (REQ-SEVO-001 through REQ-SEVO-005).

The architecture is built on four pillars:

1. **Change Classification** — Automatic categorization of schema
   modifications as Additive, Breaking, or Metadata based on the nature
   of the modification (REQ-SEVO-001).
2. **Backward Compatibility Analysis** — Evaluation of the change's impact
   on registered consumers using the contract's consumer registry
   (REQ-SEVO-002).
3. **Contract Integrity Verification** — Ensuring that schema changes are
   reflected in the data contract with appropriate version increments
   (REQ-SEVO-003).
4. **Testing Validation** — Verifying that breaking changes have migration
   plans, rollback steps, consumer notification, and compatibility tests
   (REQ-SEVO-004).

The skill also supports deprecation workflows, allowing columns to be marked
for future removal with a defined transition period (REQ-SEVO-006).

---

## 2. Solution Design

### 2.1 Architecture Overview

The schema evolution skill compares a proposed schema against the current
contract schema and evaluates the change across four dimensions:

| Component | Responsibility | Requirements |
|-----------|---------------|--------------|
| `SchemaEvolutionReviewer` | Orchestrates review, computes verdict | REQ-SEVO-001, REQ-SEVO-005 |
| `ChangeClassifier` | Classifies each modification as Additive/Breaking/Metadata | REQ-SEVO-001 |
| `BackwardCompatibilityAnalyzer` | Evaluates consumer impact of proposed changes | REQ-SEVO-002 |
| `ContractIntegrityChecker` | Verifies contract alignment and version discipline | REQ-SEVO-003 |
| `TestingValidator` | Validates migration plans, rollback, notifications | REQ-SEVO-004 |
| `DeprecationManager` | Manages column deprecation lifecycle | REQ-SEVO-006 |

```mermaid
flowchart TD
    subgraph Input
        PROPOSED["Proposed Schema"]
        CURRENT["Current Contract"]
    end

    subgraph Diff["Schema Diff"]
        DIFF["SchemaDiff Engine"]
    end

    subgraph Review["Four-Dimension Review"]
        CC["Change Classification<br/>CC-1..CC-4"]
        BC["Backward Compatibility<br/>BC-1..BC-5"]
        CI["Contract Integrity<br/>CI-1..CI-5"]
        T["Testing<br/>T-1..T-4"]
    end

    subgraph Output
        FINDINGS["Finding[]"]
        VERDICT["SAFE | REQUIRES MIGRATION | BLOCKED"]
    end

    PROPOSED --> DIFF
    CURRENT --> DIFF
    DIFF --> CC
    DIFF --> BC
    DIFF --> CI
    DIFF --> T
    CC --> FINDINGS
    BC --> FINDINGS
    CI --> FINDINGS
    T --> FINDINGS
    FINDINGS --> VERDICT
```

### 2.2 Schema Diff Engine

The diff engine compares the proposed schema against the current contract
schema and produces a structured list of modifications:

```python
@dataclass
class SchemaModification:
    column: str
    modification_type: str  # "added" | "removed" | "renamed" | "type_changed"
                           # | "constraint_changed" | "metadata_changed"
    old_value: Any | None
    new_value: Any | None
```

The diff engine handles column matching by name. Renames are detected
heuristically when a column disappears and a new column with the same type
and similar position appears. Ambiguous renames are flagged for manual
confirmation.

### 2.3 Dimension: Change Classification (REQ-SEVO-001)

Each schema modification is classified into exactly one category:

| Check | Modification | Classification | Requirement |
|-------|-------------|----------------|-------------|
| CC-1 | New column added (nullable or with default) | Additive | AC-SEVO-001.1 |
| CC-2 | Column removed, renamed, or type changed | Breaking | AC-SEVO-001.2 |
| CC-3 | Constraint tightened (nullable -> non-nullable, range narrowed) | Breaking | AC-SEVO-001.3 |
| CC-4 | Only descriptive fields modified (description, tags, owner) | Metadata | AC-SEVO-001.4 |

**Composite classification rule:** When a single commit includes both
additive and breaking modifications, the overall classification is Breaking.
The strictest classification governs (requirement "Change Classification
Hierarchy").

```mermaid
flowchart TD
    MOD["Schema Modification"] --> TYPE{"Modification Type?"}
    TYPE -->|Column added nullable/default| ADDITIVE["Additive (CC-1)"]
    TYPE -->|Column removed/renamed/type changed| BREAKING["Breaking (CC-2)"]
    TYPE -->|Constraint tightened| BREAKING2["Breaking (CC-3)"]
    TYPE -->|Description/tags/owner only| METADATA["Metadata (CC-4)"]

    ADDITIVE --> OVERALL{"Other mods<br/>in commit?"}
    METADATA --> OVERALL
    BREAKING --> OVERALL_B["Overall: Breaking"]
    BREAKING2 --> OVERALL_B
    OVERALL -->|Has Breaking| OVERALL_B
    OVERALL -->|All Additive| OVERALL_A["Overall: Additive"]
    OVERALL -->|All Metadata| OVERALL_M["Overall: Metadata"]
```

### 2.4 Dimension: Backward Compatibility (REQ-SEVO-002)

Backward compatibility checks evaluate whether existing consumers can
continue operating with the proposed schema:

| Check | Description | Requirement |
|-------|-------------|-------------|
| BC-1 | Column used by registered consumer is removed | AC-SEVO-002.1 |
| BC-2 | Column type changed and not a widening conversion | AC-SEVO-002.2 |
| BC-3 | Non-nullable column added without default value | AC-SEVO-002.3 |
| BC-4 | Column renamed; identifies all affected consumers | AC-SEVO-002.4 |
| BC-5 | Freshness SLA tightened; producers must increase frequency | AC-SEVO-002.5 |

**Widening conversion matrix for BC-2:**

| From | Allowed Widening To |
|------|-------------------|
| `int` | `long`, `float`, `double`, `decimal` |
| `long` | `float`, `double`, `decimal` |
| `float` | `double`, `decimal` |
| `string(N)` | `string(M)` where M > N |

Type changes not in this matrix are flagged as non-widening and produce a
BC-2 finding.

Consumer impact for BC-1 and BC-4 is determined by cross-referencing the
affected column against the contract's `consumers` registry. When no
consumers are registered, the finding notes that impact is unknown due to
an empty consumer registry (requirement "Consumer Impact Scope").

### 2.5 Dimension: Contract Integrity (REQ-SEVO-003)

Contract integrity checks ensure that schema changes are reflected in the
contract with appropriate version discipline:

| Check | Description | Requirement |
|-------|-------------|-------------|
| CI-1 | Column added to schema but not to contract | AC-SEVO-003.1 |
| CI-2 | Column removed from schema but remains in contract | AC-SEVO-003.2 |
| CI-3 | Column type changed in schema but not in contract | AC-SEVO-003.3 |
| CI-4 | Breaking change without major version increment | AC-SEVO-003.4 |
| CI-5 | Additive change without minor version increment | AC-SEVO-003.5 |

Version discipline enforcement aligns with the semver conventions from the
`data-contracts` feature:

| Change Classification | Required Version Increment | Check |
|----------------------|---------------------------|-------|
| Breaking | Major (X.0.0) | CI-4 |
| Additive | Minor (x.Y.0) | CI-5 |
| Metadata | Patch (x.y.Z) | (advisory only) |

### 2.6 Dimension: Testing (REQ-SEVO-004)

Testing checks validate that breaking changes have adequate preparation:

| Check | Description | Requirement |
|-------|-------------|-------------|
| T-1 | Breaking change without migration plan | AC-SEVO-004.1 |
| T-2 | Migration plan without rollback steps | AC-SEVO-004.2 |
| T-3 | Consumer-affecting change without notification documentation | AC-SEVO-004.3 |
| T-4 | Type change without compatibility test | AC-SEVO-004.4 |

Migration plan discovery: the reviewer looks for a migration plan file in a
conventional location (e.g., `migrations/<dataset>/<version>.md`). The file
must contain sections for migration steps and rollback steps (T-1, T-2).

### 2.7 Verdict Engine (REQ-SEVO-005)

The verdict follows strict precedence rules:

```mermaid
flowchart TD
    FINDINGS["All Findings"] --> CI_BLOCK{"Contract integrity<br/>findings? (CI-1..CI-5)"}
    CI_BLOCK -->|Yes| BLOCKED["BLOCKED (AC-SEVO-005.4)"]
    CI_BLOCK -->|No| CLASS{"Change<br/>classification?"}
    CLASS -->|Breaking| HAS_PLAN{"Migration plan<br/>with rollback?"}
    HAS_PLAN -->|Yes| MIGRATION["REQUIRES MIGRATION (AC-SEVO-005.2)"]
    HAS_PLAN -->|No| BLOCKED2["BLOCKED (AC-SEVO-005.3)"]
    CLASS -->|Additive/Metadata| NO_FINDINGS{"Any findings?"}
    NO_FINDINGS -->|No| SAFE["SAFE (AC-SEVO-005.1)"]
    NO_FINDINGS -->|Yes| SAFE2["SAFE (with advisories)"]
```

| Condition | Verdict | Requirement |
|-----------|---------|-------------|
| Additive/Metadata, no findings | SAFE | AC-SEVO-005.1 |
| Breaking, complete migration plan | REQUIRES MIGRATION | AC-SEVO-005.2 |
| Breaking, incomplete/missing migration | BLOCKED | AC-SEVO-005.3 |
| Any contract integrity findings | BLOCKED | AC-SEVO-005.4 |

Verdict precedence: BLOCKED > REQUIRES MIGRATION > SAFE (requirement
"Verdict Precedence").

### 2.8 Deprecation Lifecycle (REQ-SEVO-006)

Column deprecation provides a managed transition path:

```mermaid
statediagram-v2
    [*] --> Active
    Active --> Deprecated: Mark deprecated (Metadata change, CC-4)
    Deprecated --> DeprecationExpired: End date reached (Breaking, CC-2)
    DeprecationExpired --> Removed: Column removed with migration
    Deprecated --> Active: Deprecation revoked
```

| State | Classification | Requirement |
|-------|---------------|-------------|
| Column marked deprecated | Metadata (AC-SEVO-006.1) | REQ-SEVO-006 |
| Deprecation end date reached | Breaking (AC-SEVO-006.2) | REQ-SEVO-006 |
| Consumer still references deprecated column | Finding with consumer list (AC-SEVO-006.3) | REQ-SEVO-006 |

Deprecation fields in the contract:

```yaml
columns:
  - name: legacy_customer_id
    type: string
    deprecated: true
    deprecation_end_date: 2026-06-30
    deprecation_replacement: customer_uuid
```

---

## 3. System Contracts

### 3.1 Schema Evolution Review API

```python
class SchemaEvolutionReviewer:
    def review(
        self,
        dataset_id: str,
        proposed_schema: SchemaDefinition,
        current_contract: Contract | None = None,
    ) -> EvolutionResult:
        """Execute four-dimension schema evolution review.

        When current_contract is None, resolves from contracts/.
        Returns EvolutionResult with findings, classification, and verdict.
        """

@dataclass
class EvolutionResult:
    dataset_id: str
    classification: str         # "Additive" | "Breaking" | "Metadata"
    verdict: str                # "SAFE" | "REQUIRES MIGRATION" | "BLOCKED"
    findings: list[EvolutionFinding]
    modifications: list[SchemaModification]
    summary: dict[str, int]
```

### 3.2 Schema Diff Contract

```python
class SchemaDiffEngine:
    def diff(
        self,
        current: SchemaDefinition,
        proposed: SchemaDefinition,
    ) -> list[SchemaModification]:
        """Compute structured diff between two schema definitions.

        Detects additions, removals, renames (heuristic), type changes,
        constraint changes, and metadata changes.
        """
```

**Invariant:** The diff engine produces one `SchemaModification` per
affected column. A column that is both renamed and has its type changed
produces two modifications.

**Violation behavior:** When rename detection is ambiguous (multiple
candidate matches), the engine produces a `removed` + `added` pair rather
than a `renamed` modification, and includes an advisory note.

### 3.3 Cross-Feature Contracts

**With Data Contracts:** Schema evolution reviews depend on the data
contract for the baseline schema, consumer registry, and version field.
CI-4 and CI-5 validate version discipline defined by the `data-contracts`
feature's semver conventions.

**With PII Classification:** When a schema change modifies a column's
`pii_classification` tag, the `pdlc-pii-classification` rule's downgrade
protection applies independently of the schema evolution review.

---

## 4. Architecture Decision Records

### ADR-001: Three-Verdict System

**Context:** Schema changes range from completely safe to completely blocked,
with a middle ground of "possible with preparation" (REQ-SEVO-005).

**Decision:** Use three verdicts — SAFE, REQUIRES MIGRATION, BLOCKED — with
strict precedence.

**Rationale:** Two verdicts (safe/blocked) would force migration-ready
changes into the blocked category, creating unnecessary friction. Four or
more verdicts would create ambiguity about how to proceed. Three verdicts
map cleanly to developer actions: proceed, prepare a migration, or stop
and fix.

**Trade-off:** The REQUIRES MIGRATION verdict does not distinguish between
simple and complex migrations. This is acceptable because the migration plan
document provides the necessary detail.

**Grounding:** REQ-SEVO-005, AC-SEVO-005.1 through AC-SEVO-005.5.

### ADR-002: Contract Integrity Findings Always Block

**Context:** Schema changes that are not reflected in the contract create
drift between the actual schema and the documented contract (REQ-SEVO-003).

**Decision:** Any contract integrity finding (CI-1 through CI-5)
results in a BLOCKED verdict, regardless of change classification
(AC-SEVO-005.4).

**Rationale:** The contract is the single source of truth for producer-
consumer agreements. A schema change without a contract update means the
contract is lying — consumers will make decisions based on outdated
information. Blocking ensures the contract is always current.

**Trade-off:** Even metadata changes that lack a patch version bump will be
blocked. This is strict but prevents version staleness from accumulating.

**Grounding:** REQ-SEVO-003, REQ-SEVO-005, AC-SEVO-005.4.

### ADR-003: Heuristic Rename Detection

**Context:** Schema diffs need to distinguish between a column removal +
addition and a column rename (REQ-SEVO-001, CC-2).

**Decision:** Use heuristic rename detection based on type match and
positional proximity. When detection is ambiguous, fall back to
removed + added pair.

**Rationale:** Perfect rename detection requires explicit annotation (which
adds authoring burden) or semantic understanding (which is unreliable).
Heuristic detection covers the common case (same type, adjacent position)
while the fallback ensures correctness — a false negative (missed rename)
is safer than a false positive (incorrectly paired columns).

**Trade-off:** False negatives produce two findings (BC-1 for removal +
information about the addition) instead of one (BC-4 for rename). This is
acceptable because the end result is the same: the change is flagged.

**Grounding:** REQ-SEVO-001, REQ-SEVO-002.

### ADR-004: Deprecation as Metadata Until Expiry

**Context:** Marking a column as deprecated should not trigger the breaking
change workflow until the column is actually removed (REQ-SEVO-006).

**Decision:** Classify deprecation marking as a Metadata change
(AC-SEVO-006.1). When the deprecation end date passes, reclassify the
pending removal as Breaking (AC-SEVO-006.2).

**Rationale:** The deprecation mark is an announcement of intent, not
a breaking change itself. Treating it as Breaking would force migration
planning at announcement time rather than at removal time. The two-phase
approach gives consumers a warning period followed by a migration
requirement.

**Trade-off:** Consumers may ignore deprecation warnings until the deadline.
This is mitigated by AC-SEVO-006.3, which lists affected consumers at
deprecation time to support proactive outreach.

**Grounding:** REQ-SEVO-006, AC-SEVO-006.1 through AC-SEVO-006.3.

---

## 5. Requirement Traceability Matrix

| Requirement | Implementing Component | Section |
|-------------|----------------------|---------|
| REQ-SEVO-001 | `ChangeClassifier` (CC-1..CC-4) | 2.3 |
| REQ-SEVO-002 | `BackwardCompatibilityAnalyzer` (BC-1..BC-5) | 2.4 |
| REQ-SEVO-003 | `ContractIntegrityChecker` (CI-1..CI-5) | 2.5 |
| REQ-SEVO-004 | `TestingValidator` (T-1..T-4) | 2.6 |
| REQ-SEVO-005 | Verdict Engine | 2.7 |
| REQ-SEVO-006 | `DeprecationManager` | 2.8 |
