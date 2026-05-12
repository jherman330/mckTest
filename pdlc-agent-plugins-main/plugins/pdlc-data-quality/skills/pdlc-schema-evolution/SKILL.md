---
name: pdlc-schema-evolution
description: Manage backward-compatible schema changes with migration plans, version policies, and consumer impact analysis.
triggers:
  - schema changed
  - contract modified
  - PR touches contracts
  - breaking change
  - migration plan
  - backward compatibility
---
# Skill: Schema Evolution

Review schema changes for safety, backward compatibility, and proper migration
planning. Ensures breaking changes follow the migration process and consumers
are not silently broken.

## Trigger

Invoke when: a data contract file is modified, a transformation schema changes,
or a PR includes changes to `contracts/` or table definitions.

## Procedure

1. Diff the old and new contract versions to identify changed columns, types, and constraints.
2. Classify each change as additive, breaking, or metadata-only using the Version Policy below.
3. Identify all downstream consumers from the contract's `consumers` list.
4. For breaking changes, locate the migration plan and rollback strategy.
5. Run the Review Checklist against what you found.
6. Format output per the Output template.

## Version Policy

Contract versions use semantic versioning. Apply the bump that matches the
highest-risk change in the PR:

- **Major** (breaking): column removal, column rename, type narrowing
  (long→int), partition key change, enum value removal
- **Minor** (additive): new nullable column, new table, new enum value,
  new quality rule, widening type change (int→long)
- **Patch** (metadata): description update, owner change, SLA adjustment,
  constraint relaxation

## Review Checklist

### Change Classification (CC)
- [ ] CC-1: Change is correctly classified (additive, breaking, or metadata-only)
- [ ] CC-2: Additive changes (new column, new table) have default values or nullable
- [ ] CC-3: Breaking changes (remove, rename, type change) have a migration plan
- [ ] CC-4: Migration plan includes: timeline, consumer notification, rollback strategy

### Backward Compatibility (BC)
- [ ] BC-1: Existing consumers can still read data after this change
- [ ] BC-2: No column removals without confirmed consumer migration
- [ ] BC-3: Type changes are widening only (int→long OK, long→int NOT OK)
- [ ] BC-4: Enum additions are safe; enum removals require migration
- [ ] BC-5: Partition key changes are treated as table recreation (highest risk)

### Contract Integrity (CI)
- [ ] CI-1: Contract file updated to reflect schema change
- [ ] CI-2: Contract version incremented
- [ ] CI-3: Contract validation passes in CI
- [ ] CI-4: Consumer dependency list is current (who reads this dataset?)
- [ ] CI-5: Impact analysis documented for breaking changes

### Testing (T)
- [ ] T-1: Schema validation test covers the new/changed columns
- [ ] T-2: Transformation tests updated to handle new schema
- [ ] T-3: Backward compatibility test exists (old data readable with new schema)
- [ ] T-4: Migration script tested on sample data

## Severity

- **P1 (Block)**: CC-3 (breaking change without migration plan), BC-1 (breaks consumers)
- **P2 (Fix before merge)**: CI-1/CI-2 (contract not updated), T-3 (no compat test)
- **P3 (Should fix)**: All other findings

## Output

```markdown
## Schema Evolution Review: {dataset_name}

**Change Type**: Additive / Breaking / Metadata
**Consumers Affected**: {count} ({list})
**Verdict**: SAFE / REQUIRES MIGRATION / BLOCKED

### Change Details
| Column | Change | Old Type | New Type | Risk |
|--------|--------|----------|----------|------|

### Findings
| ID | Severity | Finding | Recommendation |
|----|----------|---------|----------------|
```
