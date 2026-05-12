---
name: pdlc-data-contract-validation
description: Validate data contracts for schema compliance, SLA definitions, ownership metadata, and consumer compatibility.
triggers:
  - contract created
  - contract modified
  - new dataset introduced
  - validate contract
  - check contract
  - phase completion gate
---
# Skill: Data Contract Validation

Validate data contract files for completeness, consistency, and enforceability.
Data contracts are the API of the data platform — they define what consumers
can depend on.

## Trigger

Invoke when: a contract file in `contracts/` is created or modified, a new
dataset is introduced, or at phase completion gates.

## Procedure

1. Identify the contract file at `contracts/<dataset>.yml`.
2. Read the contract and parse its structure against
   `../_references/pdlc-data-quality/data-contract-schema.md`.
3. Read the transformation code that produces this dataset to verify schema alignment.
4. Identify listed consumers and locate their usage to verify dependency declarations.
5. Run the Review Checklist against what you found.
6. Format output per the Output template.

## Contract Schema

A valid contract file (`contracts/<dataset>.yml`) declares dataset
identity, schema columns, freshness, quality rules, and consumers. Load the
schema reference for exact fields and allowed values.

## Review Checklist

### Completeness (CO)
- [ ] CO-1: Contract has name, version, layer, owner, description
- [ ] CO-2: All columns have name, type, nullable, and description
- [ ] CO-3: Freshness SLA is defined with a check column
- [ ] CO-4: At least one quality rule is defined
- [ ] CO-5: Consumer list is populated (Gold layer only)

### Consistency (CN)
- [ ] CN-1: Column types match actual schema in transformation code
- [ ] CN-2: Quality rule thresholds are realistic for the data
- [ ] CN-3: Freshness SLA is achievable given pipeline schedule
- [ ] CN-4: Version follows semantic versioning
- [ ] CN-5: Consumer version constraints are satisfiable

### Enforceability (EN)
- [ ] EN-1: Quality rules can be translated to Great Expectations / Soda checks
- [ ] EN-2: Schema can be validated at pipeline runtime
- [ ] EN-3: Freshness can be measured from the declared check column
- [ ] EN-4: Contract validation is wired into CI pipeline

## Severity

- **P1 (Block)**: CO-1 (missing required fields), CN-1 (schema mismatch)
- **P2 (Fix before merge)**: CO-2/CO-3 (incomplete schema/SLA), EN-4 (not in CI)
- **P3 (Should fix)**: All other findings

## Output

```markdown
## Contract Validation: {dataset_name}

**Version**: {version} | **Layer**: {layer} | **Columns**: {count}
**Quality Rules**: {count} | **Consumers**: {count}
**Verdict**: VALID / INVALID

### Findings
| ID | Severity | Finding | Recommendation |
|----|----------|---------|----------------|
```
