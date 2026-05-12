# Feature Blueprint: Data Quality

| Field | Value |
|-------|-------|
| **Feature** | Data Quality |
| **Plugin** | `pdlc-data-quality` |
| **Requirement** | `docs/pdlc/plugins/pdlc-data-quality/requirements/data-governance/data-quality.md` |
| **Status** | Draft |
| **Date** | 2026-03-26 |

---

## 1. Feature Summary

Data Quality provides a structured review skill (`pdlc-data-quality-review`) that
evaluates data quality posture across five dimensions — Rule Coverage (RC),
Rule Quality (RQ), Implementation (IM), Freshness (FR), and PII Compliance
(PC) — producing severity-graded findings and a deterministic verdict
(REQ-DQAL-001, REQ-DQAL-006).

The architecture is built on three pillars:

1. **Five-Dimension Rubric** — A 26-check inspection framework organized
   into five dimensions with defined severity mappings that ensure balanced
   coverage across rule existence, correctness, enforcement, timeliness,
   and PII compliance (REQ-DQAL-001 through REQ-DQAL-005, REQ-DQAL-008).
2. **Contract Integration** — Review checks reference the dataset's data
   contract for column metadata, key designations, nullable flags, and
   freshness SLAs, grounding checks in the authoritative dataset definition
   (REQ-DQAL-007).
3. **Verdict Engine** — A deterministic verdict algorithm that maps finding
   severities to one of three outcomes: PASS, PASS WITH FINDINGS, or FAIL
   (REQ-DQAL-006).

P1 findings (no rules on silver/gold, bad data not blocked, no freshness SLA,
unclassified PII) drive a FAIL verdict. P2 findings (weak rules, warn-only
enforcement, missing monitoring, unprotected PII) produce PASS WITH FINDINGS.
P3 findings (improvement opportunities) do not affect the verdict.

---

## 2. Solution Design

### 2.1 Architecture Overview

The data quality review skill is implemented as a single review engine that
orchestrates evaluation across five dimension modules and a contract resolver:

| Component | Responsibility | Requirements |
|-----------|---------------|--------------|
| `DataQualityReviewer` | Orchestrates review lifecycle, collects findings, computes verdict | REQ-DQAL-001, REQ-DQAL-006 |
| `RuleCoverageDimension` | Evaluates RC-1 through RC-6 | REQ-DQAL-002 |
| `RuleQualityDimension` | Evaluates RQ-1 through RQ-5 | REQ-DQAL-003 |
| `ImplementationDimension` | Evaluates IM-1 through IM-5 | REQ-DQAL-004 |
| `FreshnessDimension` | Evaluates FR-1 through FR-4 | REQ-DQAL-005 |
| `PIIComplianceDimension` | Evaluates PC-1 through PC-6 | REQ-DQAL-008 |
| `ContractResolver` | Locates and parses dataset contract from `contracts/<dataset>.yml` | REQ-DQAL-007 |

```mermaid
flowchart TD
    subgraph Input
        DS["Dataset Identifier"]
        RULES["Quality Rules Config"]
    end

    subgraph Resolution["Contract Resolution (REQ-DQAL-007)"]
        CR["ContractResolver"]
        CONTRACT["contracts/dataset.yml"]
    end

    subgraph Review["Five-Dimension Review (REQ-DQAL-001)"]
        RC["Rule Coverage<br/>RC-1..RC-6"]
        RQ["Rule Quality<br/>RQ-1..RQ-5"]
        IM["Implementation<br/>IM-1..IM-5"]
        FR["Freshness<br/>FR-1..FR-4"]
        PC["PII Compliance<br/>PC-1..PC-6"]
    end

    subgraph Output
        FINDINGS["Finding[]"]
        VERDICT["Verdict"]
    end

    DS --> CR
    CR --> CONTRACT
    CONTRACT --> RC
    CONTRACT --> RQ
    CONTRACT --> PC
    RULES --> RC
    RULES --> RQ
    RULES --> IM
    RULES --> FR
    RULES --> PC
    RC --> FINDINGS
    RQ --> FINDINGS
    IM --> FINDINGS
    FR --> FINDINGS
    PC --> FINDINGS
    FINDINGS --> VERDICT
```

### 2.2 Review Lifecycle

The review follows a defined sequence that ensures contract resolution
precedes dimension evaluation (REQ-DQAL-007):

```mermaid
sequenceDiagram
    participant User
    participant Reviewer as DataQualityReviewer
    participant Resolver as ContractResolver
    participant RC as RuleCoverage
    participant RQ as RuleQuality
    participant IM as Implementation
    participant FR as Freshness
    participant PC as PIICompliance
    participant Verdict as VerdictEngine

    User->>Reviewer: review(dataset_id)
    Reviewer->>Resolver: resolve(dataset_id)
    alt Contract found
        Resolver-->>Reviewer: Contract
    else Contract not found
        Resolver-->>Reviewer: P1 finding (AC-DQAL-007.2)
    end

    Reviewer->>RC: evaluate(rules, contract)
    RC-->>Reviewer: Finding[]
    Reviewer->>RQ: evaluate(rules, contract)
    RQ-->>Reviewer: Finding[]
    Reviewer->>IM: evaluate(rules, contract)
    IM-->>Reviewer: Finding[]
    Reviewer->>FR: evaluate(rules, contract)
    FR-->>Reviewer: Finding[]
    Reviewer->>PC: evaluate(rules, contract)
    PC-->>Reviewer: Finding[]

    Reviewer->>Verdict: determine(all_findings)
    Verdict-->>Reviewer: PASS | PASS WITH FINDINGS | FAIL
    Reviewer-->>User: ReviewResult
```

### 2.3 Dimension: Rule Coverage (REQ-DQAL-002)

The Rule Coverage dimension evaluates whether data quality rules exist where
they are needed. Six checks cover layer-level coverage and column-level
coverage:

| Check | Description | Severity | Requirement |
|-------|-------------|----------|-------------|
| RC-1 | Silver-layer dataset has no quality rules | P1 | AC-DQAL-002.1 |
| RC-2 | Gold-layer dataset has no quality rules | P1 | AC-DQAL-002.2 |
| RC-3 | PK/BK column lacks uniqueness or not-null rule | P2 | AC-DQAL-002.3 |
| RC-4 | FK column lacks referential integrity rule | P2 | AC-DQAL-002.4 |
| RC-5 | Numeric aggregation column lacks range/outlier rule | P3 | AC-DQAL-002.5 |
| RC-6 | Bronze-layer dataset has no schema validation rule | P3 | AC-DQAL-002.6 |

RC-3 and RC-4 depend on contract column metadata (key designations, FK
relationships). When no contract exists, these checks are skipped and the
missing-contract P1 finding from the resolver subsumes them
(AC-DQAL-007.2, AC-DQAL-007.3).

### 2.4 Dimension: Rule Quality (REQ-DQAL-003)

The Rule Quality dimension evaluates whether individual rules are correctly
configured:

| Check | Description | Severity | Requirement |
|-------|-------------|----------|-------------|
| RQ-1 | Not-null rule on nullable column (per contract) | P2 | AC-DQAL-003.1 |
| RQ-2 | Range check with hardcoded bounds, no statistical/contract basis | P2 | AC-DQAL-003.2 |
| RQ-3 | Uniqueness rule on non-key column | P3 | AC-DQAL-003.3 |
| RQ-4 | Regex rule with trivial pattern (`.*` or unmatchable) | P2 | AC-DQAL-003.4 |
| RQ-5 | Custom SQL rule without business intent description | P3 | AC-DQAL-003.5 |

RQ-1 and RQ-3 cross-reference the contract schema to determine nullable
flags and key designations (AC-DQAL-007.3). RQ-4 evaluates regex patterns
for degeneracy — patterns that match all possible inputs or match no inputs
provide no quality value.

### 2.5 Dimension: Implementation (REQ-DQAL-004)

The Implementation dimension evaluates operational enforcement of quality
rules:

| Check | Description | Severity | Requirement |
|-------|-------------|----------|-------------|
| IM-1 | Gold-layer rules in warn-only mode | P2 | AC-DQAL-004.1 |
| IM-2 | Silver/gold rule failures do not block pipeline | P1 | AC-DQAL-004.2 |
| IM-3 | Rule results not published to monitoring | P2 | AC-DQAL-004.3 |
| IM-4 | Rule execution lacks structured output | P3 | AC-DQAL-004.4 |
| IM-5 | No failure notification channel configured | P3 | AC-DQAL-004.5 |

IM-2 is a P1 finding because rules that do not block pipeline progression
allow bad data to reach consumers — the most critical implementation gap.

### 2.6 Dimension: Freshness (REQ-DQAL-005)

The Freshness dimension evaluates timeliness monitoring:

| Check | Description | Severity | Requirement |
|-------|-------------|----------|-------------|
| FR-1 | No freshness SLA defined in contract | P1 | AC-DQAL-005.1 |
| FR-2 | Freshness check lacks timestamp/partition column reference | P2 | AC-DQAL-005.2 |
| FR-3 | Freshness SLA has no automated check | P2 | AC-DQAL-005.3 |
| FR-4 | Rules not updated in 90+ days with schema changes | P3 | AC-DQAL-005.4 |

FR-1 uses the contract's `freshness.sla` field as the reference
(AC-DQAL-007.3). When no contract exists, a missing-contract P1 finding
is reported instead.

### 2.7 Dimension: PII Compliance (REQ-DQAL-008)

The PII Compliance dimension evaluates whether datasets are properly classified
for PII content and that required protections are in place:

| Check | Description | Severity | Requirement |
|-------|-------------|----------|-------------|
| PC-1 | Dataset has no PII classification | P1 | AC-DQAL-008.1 |
| PC-2 | Direct/sensitive PII without masking enforcement | P2 | AC-DQAL-008.2 |
| PC-3 | Sensitive PII without encryption at rest | P2 | AC-DQAL-008.3 |
| PC-4 | Contract missing `pii_classification` tags | P2 | AC-DQAL-008.4 |
| PC-5 | Sensitive PII values not suppressed from logs | P2 | AC-DQAL-008.5 |
| PC-6 | Direct/sensitive PII without access control policy | P2 | AC-DQAL-008.6 |

PC-1 is a P1 finding because an unclassified dataset cannot be assessed for
PII risk — protections cannot be applied to data whose sensitivity is unknown.
PC-2 through PC-6 are P2 findings representing specific protection gaps for
known PII. PC-2, PC-3, and PC-4 cross-reference the contract schema for
column metadata and PII tags (AC-DQAL-007.3).

### 2.8 Verdict Engine (REQ-DQAL-006)

The verdict is computed deterministically from the collected findings:

```mermaid
flowchart TD
    FINDINGS["All Findings"] --> HAS_P1{"Any P1?"}
    HAS_P1 -->|Yes| FAIL["FAIL"]
    HAS_P1 -->|No| HAS_ANY{"Any findings?"}
    HAS_ANY -->|Yes| PASS_WF["PASS WITH FINDINGS"]
    HAS_ANY -->|No| PASS["PASS"]
```

| Condition | Verdict | Requirement |
|-----------|---------|-------------|
| No findings | PASS | AC-DQAL-006.1 |
| Findings but no P1 | PASS WITH FINDINGS | AC-DQAL-006.2 |
| One or more P1 | FAIL | AC-DQAL-006.3 |

The verdict summary includes finding counts by severity and dimension
(AC-DQAL-006.4):

```
Verdict: FAIL
  P1: 2 (RC: 1, FR: 1)
  P2: 3 (RQ: 1, IM: 2)
  P3: 1 (RC: 1)
```

### 2.9 Finding Data Model

All findings use a unified structure:

```python
@dataclass
class Finding:
    check_id: str       # e.g., "RC-1", "IM-2"
    dimension: str      # "rule_coverage" | "rule_quality" | "implementation" | "freshness" | "pii_compliance"
    severity: str       # "P1" | "P2" | "P3"
    message: str        # Human-readable finding description
    column: str | None  # Affected column name, if applicable
    remediation: str    # Actionable fix guidance
```

Severity is validated at construction — only P1, P2, P3 are accepted
(AC-DQAL-001.3). The `check_id` field links each finding to its rubric
definition for traceability.

---

## 3. System Contracts

> **Note — Instruction-only plugin:** These APIs describe the conceptual
> evaluation model. The plugin is instruction-only — the AI agent executes
> this logic by following skill instructions, not by invoking runtime code.

### 3.1 Review API

```python
class DataQualityReviewer:
    def review(
        self,
        dataset_id: str,
        rules_config: dict[str, Any] | None = None,
    ) -> ReviewResult:
        """Execute four-dimension data quality review.

        Resolves contract from contracts/<dataset_id>.yml.
        When rules_config is None, discovers rules from pipeline config.
        Returns ReviewResult with findings and verdict.
        """

@dataclass
class ReviewResult:
    dataset_id: str
    verdict: str            # "PASS" | "PASS WITH FINDINGS" | "FAIL"
    findings: list[Finding]
    summary: dict[str, int] # Counts by severity and dimension
```

### 3.2 Contract Resolver API

```python
class ContractResolver:
    def resolve(self, dataset_id: str) -> Contract | None:
        """Locate and parse contract from contracts/<dataset_id>.yml.

        Returns parsed Contract or None if not found.
        When not found, caller is responsible for creating a P1 finding.
        """
```

### 3.3 Dimension Evaluation Contract

Each dimension module implements a common interface:

```python
class ReviewDimension(Protocol):
    dimension_name: str

    def evaluate(
        self,
        rules: list[QualityRule],
        contract: Contract | None,
    ) -> list[Finding]:
        """Evaluate all checks in this dimension.

        Returns Finding[] for each triggered check.
        Contract may be None — dimension must handle gracefully.
        """
```

**Invariant:** Every dimension always evaluates all its checks. When a check
cannot be evaluated due to missing data (e.g., no contract), the check is
skipped silently rather than producing a false finding.

**Violation behavior:** If a dimension raises an exception, the reviewer
catches it, logs the error, and continues with remaining dimensions. The
failed dimension contributes zero findings — it does not block the review.

---

## 4. Architecture Decision Records

### ADR-001: Four Independent Dimensions

**Context:** Data quality posture has multiple facets — rule existence is
different from rule correctness, which is different from operational
enforcement (REQ-DQAL-001).

**Decision:** Organize checks into four independent dimensions (RC, RQ, IM,
FR) with separate evaluation modules. Each dimension is evaluated
independently and contributes findings to a unified collection.

**Rationale:** Independence prevents conflation of concerns. A dataset may
have excellent rule coverage (RC) but poor implementation (IM) — having
rules defined but not enforced. Separating dimensions makes this gap visible.

**Trade-off:** Four separate modules increase code surface area compared to
a flat check list. This is acceptable because the organizational clarity
outweighs the maintenance cost.

**Grounding:** REQ-DQAL-001 through REQ-DQAL-005.

### ADR-002: Deterministic Verdict from Severity

**Context:** The review must produce a clear, actionable verdict
(REQ-DQAL-006).

**Decision:** The verdict is computed purely from finding severities: any P1
triggers FAIL, any findings without P1 triggers PASS WITH FINDINGS, no
findings triggers PASS. There is no manual override or weighted scoring.

**Rationale:** Deterministic verdicts are reproducible and auditable. Teams
cannot dispute the verdict because it follows directly from the findings.
Manual overrides would undermine trust in the review process.

**Trade-off:** No nuance between "one P1 on a minor dataset" and "five P1s
on a critical pipeline." This is acceptable because P1 findings represent
issues that must be resolved regardless of count.

**Grounding:** REQ-DQAL-006, AC-DQAL-006.1 through AC-DQAL-006.3.

### ADR-003: Contract as Optional Dependency

**Context:** Not all datasets have data contracts when the review is first
run (REQ-DQAL-007).

**Decision:** The review proceeds when no contract is found, reporting a P1
finding for the missing contract and skipping contract-dependent checks
(RC-3, RC-4, RQ-1, RQ-3, FR-1).

**Rationale:** Blocking the review on contract absence would prevent teams
from getting any quality feedback on uncontraced datasets. The missing-contract
P1 finding signals the gap while still providing value from non-contract-dependent
checks.

**Trade-off:** Skipped checks reduce review thoroughness for uncontraced
datasets. This is acceptable because the missing-contract P1 already drives
a FAIL verdict, motivating teams to create contracts.

**Grounding:** REQ-DQAL-007, AC-DQAL-007.2, AC-DQAL-007.3.

### ADR-004: P1 Severity for Pipeline Non-Blocking

**Context:** Rules that exist but do not block pipeline progression allow bad
data to reach consumers (REQ-DQAL-004).

**Decision:** IM-2 (rule failures do not block pipeline) is classified as P1,
the highest severity.

**Rationale:** Non-blocking rules provide a false sense of security. The
presence of rules suggests quality is enforced, but warn-only mode means bad
data still flows through. This is more dangerous than having no rules at all
(which at least signals the gap clearly).

**Trade-off:** Teams with intentionally warn-only rules (e.g., during
initial rollout) will receive FAIL verdicts. This is acceptable because even
during rollout, the team should have a plan to enable blocking.

**Grounding:** REQ-DQAL-004, AC-DQAL-004.2.

---

## 5. Requirement Traceability Matrix

| Requirement | Implementing Component | Section |
|-------------|----------------------|---------|
| REQ-DQAL-001 | `DataQualityReviewer`, five dimension modules | 2.1, 2.2 |
| REQ-DQAL-002 | `RuleCoverageDimension` (RC-1..RC-6) | 2.3 |
| REQ-DQAL-003 | `RuleQualityDimension` (RQ-1..RQ-5) | 2.4 |
| REQ-DQAL-004 | `ImplementationDimension` (IM-1..IM-5) | 2.5 |
| REQ-DQAL-005 | `FreshnessDimension` (FR-1..FR-4) | 2.6 |
| REQ-DQAL-008 | `PIIComplianceDimension` (PC-1..PC-6) | 2.7 |
| REQ-DQAL-006 | Verdict Engine | 2.8 |
| REQ-DQAL-007 | `ContractResolver` | 2.2, 2.3, 2.4, 2.6, 2.7 |
