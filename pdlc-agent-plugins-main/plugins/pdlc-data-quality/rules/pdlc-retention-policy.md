# Rule: Data Retention Policy

> Reviewed by: **data-quality-review** skill (Freshness section) and **data-contract-validation** skill (CO-3)

## MUST
- Every dataset MUST have a declared retention period in its contract
- Retention periods MUST comply with applicable regulations (GDPR, CCPA, industry-specific)
- Expired data MUST be purged on schedule (automated, not manual)
- Purge operations MUST be audited (what was deleted, when, by what process)
- Bronze layer retention MUST be >= Silver retention (raw data is the audit trail)

## MUST NOT
- Data MUST NOT be retained beyond its declared retention period without legal hold
- Backup copies MUST NOT circumvent retention policies (backups expire too)
- Retention periods MUST NOT be set arbitrarily — they must have business or regulatory justification

## SHOULD
- Retention policies SHOULD be enforced via automated lifecycle rules (ADLS lifecycle management, Delta Lake VACUUM)
- Legal hold mechanism SHOULD be documented (how to pause deletion for litigation)
- Storage cost SHOULD be monitored per dataset per layer; flag datasets exceeding expected size
- Archival tier SHOULD be used for data past active use but within retention window
