# Feature Blueprint: Data Retention

| Field | Value |
|-------|-------|
| **Feature** | Data Retention |
| **Plugin** | `pdlc-data-quality` |
| **Requirement** | `docs/pdlc/plugins/pdlc-data-quality/requirements/data-governance/data-retention.md` |
| **Status** | Draft |
| **Date** | 2026-03-26 |

---

## 1. Feature Summary

Data Retention establishes retention period requirements, automated purge
mechanisms, and audit trail obligations for every dataset on the platform
through an enforcement rule (`pdlc-retention-policy`) (REQ-DRET-001 through
REQ-DRET-005).

The architecture is built on four pillars:

1. **Retention Period Definition** — Every dataset must declare a retention
   duration and a retention clock column that determines when data becomes
   purge-eligible (REQ-DRET-001).
2. **Automated Purge** — Retention enforcement is automated through
   scheduled purge mechanisms that identify and remove expired data with
   mandatory grace periods (REQ-DRET-002).
3. **Audit Trail** — All retention actions (policy creation, modification,
   purge execution, exemptions, legal holds) are recorded in an auditable
   log (REQ-DRET-003).
4. **Exemption Management** — A formal process for granting time-bounded
   exceptions to standard retention periods, with automatic expiration and
   legal hold support (REQ-DRET-005).

The rule enforces 5 MUSTs, 3 MUST NOTs, and 4 SHOULDs that validate
retention configuration completeness and operational adequacy during
development (REQ-DRET-004).

---

## 2. Solution Design

### 2.1 Retention Model

Each dataset's retention configuration is embedded in its data contract as
defined by the `data-contracts` feature:

```yaml
retention_period: <duration>        # Required (REQ-DRET-001, AC-DRET-001.1)
retention_clock: <column_name>      # Required (REQ-DRET-004, AC-DRET-004.2)
retention_config:                   # Required (REQ-DRET-002)
  purge_mechanism: scheduled | event_driven
  purge_schedule: <cron_expression>
  grace_period: <duration>          # Required non-zero (MUST NOT-2)
  verification: <mechanism_ref>     # Required (MUST-5)
```

The retention clock column determines when data becomes purge-eligible.
A record is eligible for purge when:

```
current_time - record[retention_clock] > retention_period
```

### 2.2 Architecture Overview

| Component | Responsibility | Requirements |
|-----------|---------------|--------------|
| `RetentionPolicyRule` | Enforce MUST/MUST NOT/SHOULD checks on contracts | REQ-DRET-004 |
| `RetentionAuditLogger` | Record retention actions to audit trail | REQ-DRET-003 |
| `PurgeEligibilityChecker` | Identify records past retention period | REQ-DRET-002 |
| `ExemptionManager` | Manage retention exemptions and legal holds | REQ-DRET-005 |

```mermaid
flowchart TD
    subgraph Contract["Data Contract"]
        RP["retention_period"]
        RC["retention_clock"]
        RCONFIG["retention_config"]
    end

    subgraph Rule["Enforcement Rule (REQ-DRET-004)"]
        MUSTS["5 MUSTs"]
        MUSTNOTS["3 MUST NOTs"]
        SHOULDS["4 SHOULDs"]
    end

    subgraph Purge["Automated Purge (REQ-DRET-002)"]
        ELIG["PurgeEligibilityChecker"]
        GRACE["Grace Period"]
        EXEC["Purge Execution"]
        VERIFY["Purge Verification"]
    end

    subgraph Audit["Audit Trail (REQ-DRET-003)"]
        LOG["RetentionAuditLogger"]
    end

    subgraph Exempt["Exemptions (REQ-DRET-005)"]
        EM["ExemptionManager"]
        LEGAL["Legal Hold"]
    end

    Contract --> Rule
    Contract --> ELIG
    ELIG --> GRACE
    GRACE --> EXEC
    EXEC --> VERIFY
    EXEC --> LOG
    EM --> ELIG
    LEGAL --> ELIG
    EM --> LOG
    LEGAL --> LOG
```

### 2.3 Retention Period Validation (REQ-DRET-001)

The rule validates retention period definitions in data contracts:

| Validation | Description | Requirement |
|------------|-------------|-------------|
| Presence | `retention_period` field exists in contract | AC-DRET-001.1 |
| Format | Value is a parseable duration (`30d`, `90d`, `1y`, `7y`) | AC-DRET-001.2 |
| PII alignment | Period does not exceed PII-classification-appropriate maximum | AC-DRET-001.3 |
| Change audit | Modifications recorded with previous/new values and justification | AC-DRET-001.4 |

Duration parsing accepts the same format as the `data-contracts` feature's
freshness SLA parser: `\d+[smhdy]` for seconds, minutes, hours, days,
years, and compound forms.

PII-aligned retention maximums (AC-DRET-001.3):

| PII Classification | Maximum Retention |
|--------------------|------------------|
| `none` | No limit (subject to MUST NOT-1: 10y max without exemption) |
| `indirect` | 3 years |
| `direct` | 1 year |
| `sensitive` | 6 months |

These maximums are configurable defaults. Organizations may override them
through policy configuration, but the rule always validates that a maximum
is defined and enforced.

### 2.4 Automated Purge Pipeline (REQ-DRET-002)

The purge pipeline follows a four-phase lifecycle:

```mermaid
sequenceDiagram
    participant Scheduler
    participant Checker as PurgeEligibilityChecker
    participant Exempt as ExemptionManager
    participant Purge as PurgeExecutor
    participant Verify as PurgeVerifier
    participant Audit as RetentionAuditLogger

    Scheduler->>Checker: check(dataset)
    Checker->>Exempt: has_exemption(dataset)?
    alt Legal hold active
        Exempt-->>Checker: Legal hold (AC-DRET-002.4)
        Checker->>Audit: log_suspension(dataset, legal_hold)
    else Exemption active
        Exempt-->>Checker: Exempted until <date>
        Checker->>Audit: log_suspension(dataset, exemption)
    else No exemption
        Exempt-->>Checker: No exemption
        Checker->>Checker: identify_eligible_records()
        Note over Checker: current_time - record[clock] > period
        Checker-->>Purge: eligible_records (AC-DRET-002.2)
        Note over Purge: Grace period applies (MUST NOT-2)
        Purge->>Purge: apply_grace_period()
        Purge->>Purge: execute_purge()
        Purge->>Audit: log_purge(dataset, count, timestamp) (AC-DRET-002.3)
        Purge->>Verify: verify_purge()
        Verify->>Audit: log_verification(result)
    end
```

**Grace period:** All purge operations include a mandatory grace period
between eligibility determination and actual deletion (MUST NOT-2,
AC-DRET-004.7). During the grace period, records are marked as
purge-pending but not yet deleted. This provides a safety net for:
- Accidental purge triggers
- Late-arriving data that may push records back into the retention window
- Human review of purge candidates

### 2.5 Audit Trail (REQ-DRET-003)

All retention-related actions are recorded with full provenance:

| Action Type | Recorded Fields | Requirement |
|-------------|----------------|-------------|
| Policy created/modified/deleted | Timestamp, actor, previous value, new value, justification | AC-DRET-003.1 |
| Purge executed | Dataset, record count, timestamp, outcome (success/failure) | AC-DRET-003.2 |
| Exemption granted/revoked | Justification, approver, expiration date | AC-DRET-003.3 |
| Legal hold placed/lifted | Directive reference, actor, timestamp | AC-DRET-003.4 |

Audit trail query API supports filtering by dataset, action type, or time
range, with results returned in chronological order (AC-DRET-003.5).

```python
@dataclass
class AuditEntry:
    timestamp: datetime
    dataset: str
    action_type: str    # "policy_change" | "purge" | "exemption" | "legal_hold"
    actor: str
    details: dict[str, Any]
```

### 2.6 Enforcement Rule (REQ-DRET-004)

The `pdlc-retention-policy` rule validates retention configuration during
development:

**MUSTs (5 blocking rules):**

| Rule | Check | Requirement |
|------|-------|-------------|
| MUST-1 | `retention_period` field present | AC-DRET-004.1 |
| MUST-2 | `retention_clock` references valid timestamp column | AC-DRET-004.2 |
| MUST-3 | Automated purge mechanism referenced or defined | AC-DRET-004.3 |
| MUST-4 | PII retention period within classification maximum | AC-DRET-004.4 |
| MUST-5 | Purge verification mechanism documented | AC-DRET-004.5 |

**MUST NOTs (3 blocking rules):**

| Rule | Check | Requirement |
|------|-------|-------------|
| MUST NOT-1 | Retention > 10 years or "indefinite" without exemption | AC-DRET-004.6 |
| MUST NOT-2 | Purge without grace period | AC-DRET-004.7 |
| MUST NOT-3 | Exemption without expiration date | AC-DRET-004.8 |

**SHOULDs (4 advisory rules):**

| Rule | Check | Requirement |
|------|-------|-------------|
| SHOULD-1 | Purge execution schedule configured | AC-DRET-004.9 |
| SHOULD-2 | Per-layer retention periods for multi-layer datasets | AC-DRET-004.10 |
| SHOULD-3 | Retention period exceeds longest consumer SLA | AC-DRET-004.11 |
| SHOULD-4 | Justification comment for retention period changes | AC-DRET-004.12 |

### 2.7 Exemption Management (REQ-DRET-005)

Exemptions provide a formal process for extending retention beyond the
standard period:

| Exemption Type | Trigger | Duration | Override | Requirement |
|---------------|---------|----------|----------|-------------|
| Standard exemption | Business justification | Time-bounded (expiration required) | Overrides retention period until expiration | AC-DRET-005.1 |
| Legal hold | Legal directive | Indefinite (until explicitly lifted) | Overrides retention period and standard exemptions | AC-DRET-005.3 |

```mermaid
statediagram-v2
    [*] --> Standard: retention_period defined
    Standard --> Exempted: Exemption granted (AC-DRET-005.1)
    Exempted --> Standard: Exemption expires (AC-DRET-005.2)
    Standard --> LegalHold: Legal hold placed (AC-DRET-005.3)
    Exempted --> LegalHold: Legal hold placed
    LegalHold --> Standard: Legal hold lifted (AC-DRET-005.3)
    LegalHold --> Exempted: Legal hold lifted (if exemption still active)
```

When a standard exemption expires, the standard retention period is
automatically reinstated and the dataset is flagged for purge review
(AC-DRET-005.2). Expired exemptions are not renewable — a new exemption
must be requested.

Legal holds override both standard retention and standard exemptions. While
a legal hold is active, no data may be purged. The hold must be explicitly
lifted by the same authority that placed it (AC-DRET-005.3).

### 2.8 Multi-Layer Retention

Datasets that span multiple pipeline layers may have different retention
requirements per layer (SHOULD-2, AC-DRET-004.10):

| Layer | Typical Retention | Rationale |
|-------|------------------|-----------|
| Bronze | Shortest (30-90 days) | Raw data retained only for reprocessing |
| Silver | Medium (90 days - 1 year) | Cleaned data retained for analysis |
| Gold | Longest (1-7 years) | Business-ready data retained for reporting |

Per-layer retention is configured in the contract:

```yaml
retention_period: 1y          # Default for all layers
retention_per_layer:          # Override per layer
  bronze: 90d
  silver: 1y
  gold: 7y
```

---

## 3. System Contracts

### 3.1 Retention Policy Rule API

```python
class RetentionPolicyRule:
    def check(self, contract_path: Path) -> RetentionRuleResult:
        """Evaluate retention policy rules against a contract.

        Returns RetentionRuleResult with blocking violations and warnings.
        """

@dataclass
class RetentionRuleResult:
    passed: bool
    violations: list[RetentionViolation]  # MUST/MUST NOT failures
    warnings: list[RetentionWarning]      # SHOULD advisories
```

### 3.2 Audit Trail API

```python
class RetentionAuditLogger:
    def log(self, entry: AuditEntry) -> None:
        """Record a retention action to the audit trail."""

    def query(
        self,
        dataset: str | None = None,
        action_type: str | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
    ) -> list[AuditEntry]:
        """Query audit trail with optional filters.

        Returns entries in chronological order (AC-DRET-003.5).
        """
```

### 3.3 Exemption Manager API

```python
class ExemptionManager:
    def grant_exemption(
        self,
        dataset: str,
        justification: str,
        approver: str,
        expiration: date,
    ) -> Exemption:
        """Grant a retention exemption. Expiration is required (MUST NOT-3)."""

    def place_legal_hold(
        self,
        dataset: str,
        directive_reference: str,
        actor: str,
    ) -> LegalHold:
        """Place a legal hold, suspending all purge processing."""

    def has_active_exemption(self, dataset: str) -> bool:
        """Check if dataset has an active exemption or legal hold."""
```

**Parties:** Data platform team (rule enforcement), data governance team
(exemption approval), legal team (legal holds), compliance team (audit
trail consumers).

**Invariant:** Every dataset with a `retention_period` in its contract has
an associated purge mechanism. Purge execution never occurs without a
preceding grace period. All retention actions are recorded in the audit
trail.

**Violation behavior:** MUST and MUST NOT violations block contract changes.
SHOULD warnings are advisory. Legal holds block purge execution entirely.

### 3.4 Cross-Feature Contracts

**With Data Contracts:** Retention fields (`retention_period`,
`retention_clock`, `retention_config`) are part of the data contract schema.
The `pdlc-data-contracts` rule validates structural correctness; the
`pdlc-retention-policy` rule validates operational adequacy.

**With PII Classification:** The `pdlc-pii-classification` rule enforces that
contracts with PII columns include a `retention_period` (MUST NOT-2 in
PII rules). The `pdlc-retention-policy` rule enforces PII-appropriate retention
maximums (MUST-4). Together they ensure PII has both a classification level
and a bounded lifetime.

---

## 4. Architecture Decision Records

### ADR-001: Mandatory Grace Period

**Context:** Purge operations are destructive and irreversible
(REQ-DRET-002, REQ-DRET-004).

**Decision:** Require a non-zero grace period between purge eligibility
determination and actual data deletion (MUST NOT-2).

**Rationale:** Grace periods provide a safety net for accidental purge
triggers, late-arriving data, and human review. Without a grace period,
a misconfigured retention clock or a pipeline delay could result in
premature data deletion that is irreversible.

**Trade-off:** Grace periods delay storage reclamation. This is acceptable
because the cost of delayed purge is storage (which is cheap) while the
cost of premature purge is data loss (which may be unrecoverable).

**Grounding:** REQ-DRET-002, REQ-DRET-004, AC-DRET-004.7.

### ADR-002: Exemption Expiration by Default

**Context:** Retention exemptions can become permanent exceptions when no
expiration is enforced (REQ-DRET-005).

**Decision:** All exemptions must have an expiration date (MUST NOT-3).
Expired exemptions cannot be renewed — a new exemption must be requested.

**Rationale:** Mandatory expiration forces periodic review of exemptions,
preventing them from becoming permanent carve-outs that accumulate over
time. Requiring new exemption requests (rather than renewals) ensures that
the justification is re-evaluated in the current context.

**Trade-off:** Operational overhead for re-requesting exemptions. This is
intentional — the periodic review is the mechanism that prevents exemption
sprawl.

**Grounding:** REQ-DRET-005, AC-DRET-005.1, AC-DRET-004.8.

### ADR-003: Legal Hold Overrides Everything

**Context:** Legal holds arise from legal directives that supersede all
data management policies (REQ-DRET-005, AC-DRET-005.3).

**Decision:** Legal holds suspend all purge processing and override both
standard retention periods and standard exemptions. They are indefinite
and require explicit lifting by the placing authority.

**Rationale:** Legal compliance is non-negotiable. A legal hold that could
be overridden by a retention period or exemption expiration would create
legal risk. The hold must be absolute until explicitly resolved.

**Trade-off:** Long-running legal holds accumulate data beyond intended
retention. This is an accepted consequence of legal obligations.

**Grounding:** REQ-DRET-002, REQ-DRET-005, AC-DRET-002.4, AC-DRET-005.3.

### ADR-004: PII-Aligned Retention Maximums

**Context:** PII regulations require data minimization — personal data
should not be retained longer than necessary (REQ-DRET-001, AC-DRET-001.3).

**Decision:** Define PII-classification-specific maximum retention periods
(sensitive: 6 months, direct: 1 year, indirect: 3 years) that are enforced
by the retention rule (MUST-4).

**Rationale:** A single maximum retention period for all PII levels would
either under-protect sensitive data or over-restrict indirect data. Aligning
maximums with classification levels ensures proportionate controls.

**Trade-off:** The default maximums may not match all regulatory
frameworks. This is mitigated by making the maximums configurable while
always requiring that some maximum is defined and enforced.

**Grounding:** REQ-DRET-001, REQ-DRET-004, AC-DRET-001.3, AC-DRET-004.4.

---

## 5. Requirement Traceability Matrix

| Requirement | Implementing Component | Section |
|-------------|----------------------|---------|
| REQ-DRET-001 | Retention period validation, PII alignment | 2.3 |
| REQ-DRET-002 | Automated purge pipeline, grace period | 2.4 |
| REQ-DRET-003 | `RetentionAuditLogger`, audit entry model | 2.5 |
| REQ-DRET-004 | `RetentionPolicyRule` — MUST/MUST NOT/SHOULD checks | 2.6 |
| REQ-DRET-005 | `ExemptionManager`, legal hold lifecycle | 2.7 |
