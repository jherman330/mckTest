# {{PROJECT_NAME}} — Data Platform / Medallion Architecture

> Extends the PDLC Focus Model core with conventions specific to
> data pipelines, lakehouse architecture, and data quality governance.

<!-- CUSTOMIZE: Replace {{PROJECT_NAME}} with your project name -->

## Architecture Conventions

### Medallion Layer Rules
- **Bronze**: Append-only, never modify raw data. Schema-on-read. Partition by ingestion date.
- **Silver**: Schema-on-write enforced. Deduplication applied. Null handling explicit. Type casting validated.
- **Gold**: Business-defined schemas only. Aggregation logic tested. Serves specific consumption patterns.
- Data flows one direction: Bronze → Silver → Gold. No reverse dependencies.
- Each layer is independently queryable and has its own quality checks.

### Data Contracts
- Every dataset has a contract file (`contracts/<dataset>.yml`) defining:
  - Schema (columns, types, nullability, constraints)
  - Freshness SLA (max age of data before alerting)
  - Quality rules (min row count, uniqueness, referential integrity)
  - Owner (team/person responsible for this dataset)
- Contract changes require a PR review — they are the API of the data platform.
- Breaking contract changes (column removal, type change) require consumer notification.

### Schema Evolution
- Additive changes (new columns) are safe and deployed directly.
- Breaking changes (column removal, rename, type change) require a migration plan:
  1. Add new column alongside old
  2. Update consumers to use new column
  3. Remove old column after all consumers have migrated
- Schema version is tracked per dataset; consumers declare which version they depend on.
- Schema validation runs in CI on every PR that modifies a contract or transformation.

### Pipeline Idempotency
- All transformations MUST be idempotent (re-running produces the same result).
- Use merge/upsert patterns, not insert-only, for Silver and Gold layers.
- Partition-level reprocessing: re-run a single partition without affecting others.
- Pipeline state is tracked externally (watermarks, checkpoints), not in the data itself.

### Data Quality
- Quality checks run at every layer transition (Bronze→Silver, Silver→Gold).
- Critical quality failures block the pipeline (no bad data promoted to next layer).
- Warning-level quality issues are logged and reported but don't block.
- Quality metrics (pass rate, rule violations, freshness) are tracked over time.
- Monthly quality review: trend analysis of quality metrics, rule tuning.

### Lineage & Cataloging
- Every dataset is registered in the catalog with metadata:
  - Source, transformation logic, update frequency, owner, quality score
- Column-level lineage tracked (which source column maps to which target column).
- Impact analysis available before schema changes (who consumes this dataset?).

## Core Commands

```bash
# Development
spark-submit jobs/bronze/ingest_<source>.py --date 2024-01-01
spark-submit jobs/silver/transform_<dataset>.py --date 2024-01-01
spark-submit jobs/gold/aggregate_<domain>.py --date 2024-01-01

# Testing
pytest tests/ -v --cov=jobs --cov=lib --cov-report=term-missing
pytest tests/quality/ -v                     # Data quality rule tests
pytest tests/contracts/ -v                   # Schema contract tests

# Quality validation (against sample data)
great_expectations checkpoint run bronze_checkpoint
great_expectations checkpoint run silver_checkpoint

# Linting
ruff check jobs/ lib/ tests/
mypy jobs/ lib/ --strict

# Schema validation
python -m scripts.validate_contracts --dir contracts/
```

## Quality Dimensions (Pattern-Specific)

In addition to standard PDLC quality checks, data platform solutions must satisfy:

1. **Schema Correctness**: All contracts pass validation, no undeclared schema drift
2. **Data Quality**: Quality rules pass at every layer transition
3. **Pipeline Idempotency**: Re-running any transformation produces identical results
4. **Freshness Compliance**: Data arrives within declared SLA
5. **Lineage Completeness**: All datasets have source-to-target lineage documented
6. **Contract Coverage**: Every Silver/Gold dataset has a published contract
7. **Evolution Safety**: Breaking schema changes follow migration plan process
8. **Partition Independence**: Any partition can be reprocessed without side effects
