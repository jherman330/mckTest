---
name: pdlc-data-quality-review
description: Review data pipelines and datasets for completeness, accuracy, freshness, consistency, and PII compliance.
triggers:
  - quality rules added
  - quality rules modified
  - new dataset introduced
  - pipeline promoted to production
  - review data quality
  - phase completion gate
---
# Skill: Data Quality Review

Review data quality rules, validation implementations, and quality metrics
for correctness, completeness, and effectiveness.

## Trigger

Invoke when: quality rules are added or modified, a new dataset is introduced,
a pipeline is promoted to production, or at phase completion gates.

## Procedure

1. Identify the dataset and its layer (Bronze, Silver, or Gold).
2. Locate quality rule definitions (contract file, Great Expectations suite, or Soda checks).
3. Read the pipeline code that enforces these rules at layer transitions.
4. Check monitoring and alerting configuration for quality failures.
5. Run the Review Checklist against what you found.
6. Format output per the Output template.

## Review Checklist

### Rule Coverage (RC)
- [ ] RC-1: Every Silver dataset has quality rules defined
- [ ] RC-2: Every Gold dataset has quality rules defined
- [ ] RC-3: Rules cover: nullability, uniqueness, referential integrity, range/format
- [ ] RC-4: Rules cover: row count bounds (min/max expected), freshness SLA
- [ ] RC-5: Rules cover: cross-dataset consistency (e.g., foreign key lookups)
- [ ] RC-6: Negative test cases exist (data that SHOULD fail quality checks)

### Rule Quality (RQ)
- [ ] RQ-1: Rules are specific enough to catch real issues (not just "column is not null")
- [ ] RQ-2: Rules have meaningful thresholds (not 0% or 100% where inappropriate)
- [ ] RQ-3: Rules distinguish critical (pipeline-blocking) from warning (logging-only)
- [ ] RQ-4: Rules are deterministic (same data always produces same result)
- [ ] RQ-5: Rules run within acceptable latency (< 5 min for standard checks)

### Implementation (IM)
- [ ] IM-1: Quality checks run at every layer transition (Bronze→Silver, Silver→Gold)
- [ ] IM-2: Critical failures block pipeline promotion
- [ ] IM-3: Quality results are persisted for trend analysis
- [ ] IM-4: Alerting configured for critical failures and SLA breaches
- [ ] IM-5: Quality dashboard shows historical trends

### Freshness (FR)
- [ ] FR-1: Every dataset has a declared freshness SLA
- [ ] FR-2: SLA monitoring is automated (not manual checks)
- [ ] FR-3: SLA breach triggers alert to dataset owner
- [ ] FR-4: Historical freshness tracked for reliability reporting

### PII Compliance (PC)
- [ ] PC-1: Dataset is classified for PII content (none, indirect, direct, sensitive)
- [ ] PC-2: Direct PII is masked or hashed before Silver layer
- [ ] PC-3: Sensitive PII is encrypted at rest and in transit
- [ ] PC-4: PII columns are tagged in the data contract with classification level
- [ ] PC-5: PII does not appear in logs, error messages, or sample/test data
- [ ] PC-6: Access to PII-containing datasets is role-restricted

## Severity

- **P1 (Block)**: RC-1/RC-2 (no rules), IM-2 (bad data not blocked), FR-1 (no SLA), PC-1 (unclassified PII)
- **P2 (Fix before merge)**: RQ-1 through RQ-3 (weak rules), IM-3/IM-4 (no monitoring), PC-2/PC-3 (unprotected PII)
- **P3 (Should fix)**: All other findings

## Output

```markdown
## Data Quality Review: {dataset_name}

**Layer**: Bronze/Silver/Gold | **Rules**: {count} | **Score**: {passed}/{total}
**Verdict**: PASS / PASS WITH FINDINGS / FAIL

### Findings
| ID | Severity | Finding | Recommendation |
|----|----------|---------|----------------|
```
