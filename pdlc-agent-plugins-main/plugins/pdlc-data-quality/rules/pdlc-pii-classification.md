# Rule: PII Classification & Handling

> Reviewed by: **data-quality-review** skill (PII Compliance section)

## MUST
- Every dataset MUST be classified for PII content (none, indirect, direct, sensitive)
- Direct PII (name, email, SSN, phone) MUST be masked or hashed before Silver layer
- Sensitive PII (health, financial, biometric) MUST be encrypted at rest and in transit
- PII columns MUST be tagged in data contracts with classification level
- Access to PII-containing datasets MUST be role-restricted (no blanket access)
- PII handling decisions MUST be documented in an ADR

## MUST NOT
- Raw PII MUST NOT exist in Gold layer without explicit business justification and legal approval
- PII MUST NOT appear in logs, error messages, or monitoring dashboards
- PII MUST NOT be used as partition keys (creates PII in file paths)
- PII MUST NOT be included in sample/test datasets (use synthetic data)

## SHOULD
- PII detection SHOULD be automated as a Bronze→Silver quality check
- Data masking SHOULD be consistent (same input → same masked output for join-ability)
- PII access SHOULD be audited (who accessed which PII columns, when)
- DSAR (Data Subject Access Request) flow SHOULD be documented and tested
