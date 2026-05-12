# Architecture: Data Platform / Medallion

## Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Data Sources                                 │
│  APIs │ Databases │ Files (CSV/JSON) │ Streams │ SaaS Exports       │
└───────────────────────────┬─────────────────────────────────────────┘
                            │ Ingest (ADF / Airflow / custom)
┌───────────────────────────▼─────────────────────────────────────────┐
│                     Bronze Layer (Raw)                              │
│  Append-only │ Schema-on-read │ Partitioned by ingestion date       │
│  Storage: ADLS Gen2 / Delta Lake                                    │
│  Quality: Source fidelity checks (row counts, schema presence)      │
└───────────────────────────┬─────────────────────────────────────────┘
                            │ Transform + Validate
┌───────────────────────────▼─────────────────────────────────────────┐
│                     Silver Layer (Cleaned)                          │
│  Schema-on-write │ Deduped │ Type-safe │ Null-handled               │
│  Storage: Delta Lake (merge/upsert)                                 │
│  Quality: Data contracts enforced (Great Expectations / Soda)       │
│  Contract: contracts/<dataset>.yml                                  │
└───────────────────────────┬─────────────────────────────────────────┘
                            │ Aggregate + Curate
┌───────────────────────────▼─────────────────────────────────────────┐
│                     Gold Layer (Business)                           │
│  Business schemas │ Aggregations │ Curated views                    │
│  Storage: Delta Lake (optimized for reads)                          │
│  Quality: Business rule validation + consistency checks             │
│  Contract: contracts/<dataset>.yml (with consumer list)             │
└───────────────────────────┬─────────────────────────────────────────┘
                            │ Serve
┌───────────────────────────▼─────────────────────────────────────────┐
│                      Consumers                                      │
│  BI Dashboards │ ML Models │ APIs │ Reports │ Data Products         │
└─────────────────────────────────────────────────────────────────────┘
```

## Key Architectural Decisions

### AD-01: Delta Lake as Storage Format

**Decision:** Use Delta Lake (or Iceberg) as the table format for all layers.

**Rationale:**
- ACID transactions on data lake storage
- Time travel (query previous versions, rollback bad data)
- Schema enforcement and evolution support
- MERGE/UPSERT operations for Silver/Gold layer updates
- VACUUM for retention policy enforcement
- Z-ORDER for query optimization on Gold layer

### AD-02: Data Contracts as First-Class Artifacts

**Decision:** Every Silver and Gold dataset has a YAML contract file
that defines schema, quality rules, freshness SLA, and consumers.

**Rationale:**
- Contracts are the API of the data platform — consumers depend on them
- Schema validation in CI catches breaking changes before they reach data
- Quality rules codified in contracts are testable and enforceable
- Consumer lists enable impact analysis for schema changes

### AD-03: Quality Gates at Layer Transitions

**Decision:** Quality checks run between every layer transition.
Critical failures block promotion to the next layer.

```
Bronze ──[source fidelity]──▶ Silver ──[contract rules]──▶ Gold ──[business rules]──▶ Consumer
          row counts                   null checks              aggregation consistency
          schema presence              type validation          referential integrity
          duplicate detection          range/format checks      freshness SLA
```

**Rationale:**
- Bad data is cheaper to catch early than to fix after consumption
- Layer transitions are natural checkpoints (already processing data)
- Critical vs warning severity allows balance between safety and throughput

### AD-04: Partition Strategy

**Decision:** Partition by business date (or ingestion date for Bronze).
Never partition by PII columns.

| Layer | Partition Key | Rationale |
|-------|--------------|-----------|
| Bronze | `ingestion_date` | Enables partition-level reprocessing |
| Silver | `business_date` or `event_date` | Aligns with query patterns |
| Gold | `business_date` or domain-specific | Optimized for consumer queries |

**Rationale:**
- Date partitioning enables efficient reprocessing of single partitions
- Avoids small-file problems (daily partitions have meaningful data volume)
- PII in partition keys would embed PII in storage paths (compliance violation)

### AD-05: Pipeline Orchestration

**Decision:** Use Azure Data Factory (or Airflow/Dagster) for orchestration.
Pipeline logic lives in PySpark jobs, not in the orchestrator.

```
ADF Pipeline:
  1. Trigger (schedule / event)
  2. Run Bronze ingestion job (PySpark)
  3. Run quality check (Great Expectations)
  4. If quality passes → run Silver transformation
  5. Run quality check
  6. If quality passes → run Gold aggregation
  7. Run quality check
  8. Notify consumers (event / API call)
```

**Rationale:**
- Orchestrator handles scheduling, retries, dependencies, alerting
- Business logic in PySpark is testable, version-controlled, and portable
- Separation enables switching orchestrators without rewriting transformations

## Directory Structure

```
jobs/
  bronze/
    ingest_<source>.py              # One job per source system
  silver/
    transform_<dataset>.py          # One job per Silver dataset
  gold/
    aggregate_<domain>.py           # One job per Gold domain
lib/
  quality.py                        # Quality check utilities
  schema.py                         # Schema validation utilities
  transforms.py                     # Shared transformation functions
contracts/
  <dataset>.yml                     # Data contract per dataset
tests/
  unit/                             # Pure logic tests (transforms, validations)
  quality/                          # Data quality rule tests
  contracts/                        # Contract-code consistency tests
  integration/                      # Pipeline integration tests (with sample data)
  fixtures/
    sample_<dataset>.parquet        # Sample data for testing
scripts/
  validate_contracts.py             # Contract schema validation
  generate_quality_checks.py        # Generate GE suites from contracts
  lineage_report.py                 # Column-level lineage report
docs/
  ARCHITECTURE.md                   # This file
  adrs/                             # Architecture Decision Records
  reviews/                          # PE and quality review reports
```

## Testing Strategy

```
                    ┌───────────────────────┐
                    │ Pipeline Integration  │  ← End-to-end: sample data through
                    │ Tests                 │     Bronze → Silver → Gold
                    └───────────┬───────────┘
                                │
              ┌─────────────────▼─────────────────┐
              │ Data Quality Rule Tests           │  ← Rules produce expected
              │ (Great Expectations / Soda)       │     pass/fail on sample data
              └─────────────────┬─────────────────┘
                                │
        ┌───────────────────────▼───────────────────────┐
        │ Contract Consistency Tests                    │
        │ (schema in contract matches transformation    │  ← Contract = code
        │  output schema)                               │
        └───────────────────────┬───────────────────────┘
                                │
    ┌───────────────────────────▼───────────────────────────┐
    │ Unit Tests                                            │
    │ (transform functions, validation logic, utilities)    │  ← Deterministic
    └───────────────────────────────────────────────────────┘
```
