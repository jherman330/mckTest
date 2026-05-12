# Data Contract Schema

Use with `pdlc-data-contract-validation` when validating a contract file.

Required top-level fields:

- `name`
- `version`
- `layer`: `bronze`, `silver`, or `gold`
- `owner`
- `description`
- `schema.columns[]`
- `freshness.sla`
- `freshness.check_column`
- `quality_rules[]`
- `consumers[]` for gold-layer datasets

Column fields:

- `name`
- `type`: string, integer, long, double, boolean, date, timestamp
- `nullable`
- `description`
- optional `constraints`: unique, min, max, pattern, accepted values

Quality rule fields:

- `name`
- `type`: row_count, uniqueness, accepted_values, freshness, custom
- rule-specific fields
- `severity`: critical or warning

Consumer fields:

- `name`
- `version`
- `columns`

Contracts use semantic versioning and must be enforceable in CI.
