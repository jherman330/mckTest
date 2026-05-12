# Data Governance — Feature Blueprint

## Feature Summary

Data Governance provides a comprehensive data quality and compliance framework for data platform teams through five composable features: a canonical contract schema, multi-dimension quality review, retention and purge lifecycle management, PII classification with pipeline-layer enforcement, and schema evolution analysis. It serves data engineers, data governance teams, and compliance officers by ensuring that every dataset has a formalized producer-consumer interface, bounded lifetime, classified PII protections, and safe schema change workflows.

## Component Blueprint Composition

- **@Data Contracts** — Establishes the canonical YAML-based contract format (`contracts/<dataset>.yml`) with a 14-check validation skill across Completeness, Consistency, and Enforceability dimensions, plus a lightweight 11-check enforcement rule (5 MUSTs, 3 MUST NOTs, 3 SHOULDs) for development-time structural validation.
- **@Data Quality** — Provides a 20-check review skill across four dimensions (Rule Coverage, Rule Quality, Implementation, Freshness) with a deterministic three-verdict engine (PASS, PASS WITH FINDINGS, FAIL) driven by P1/P2/P3 severity classification.
- **@Data Retention** — Defines retention period requirements, automated purge pipelines with mandatory grace periods, audit trail obligations, and a formal exemption management system including legal hold support.
- **@PII Classification** — Establishes a four-level classification taxonomy (none, indirect, direct, sensitive) with cumulative protections, pipeline-layer enforcement at bronze-to-silver and silver-to-gold transitions, and a 14-check enforcement rule (6 MUSTs, 4 MUST NOTs, 4 SHOULDs).
- **@Schema Evolution** — Evaluates proposed schema changes across four dimensions (Change Classification, Backward Compatibility, Contract Integrity, Testing) with a three-verdict system (SAFE, REQUIRES MIGRATION, BLOCKED) and managed deprecation lifecycle.

## Cross-Cutting Concerns

**Shared contract schema.** The YAML data contract is the foundational data model for the entire group. The plugin is instruction-only: skills and rules read contract files directly rather than through a dedicated runtime resolver component. Data Retention requires retention policy fields defined by the retention requirements, PII Classification extends column definitions with `pii_classification` tags, and Schema Evolution uses the contract as the baseline for change classification and version discipline. All five children operate on `contracts/<dataset>.yml`.

**PII classification feeds retention and quality.** PII Classification's four-level taxonomy constrains retention policy and quality review expectations. The `pdlc-pii-classification` and `pdlc-retention-policy` rules validate required fields and consistency of policy metadata; Data Quality cross-references contract column metadata (including PII tags) to evaluate coverage and rule relevance.

**Schema evolution triggers contract re-validation.** When Schema Evolution classifies a change as breaking or additive, its Contract Integrity dimension enforces version progression according to the semver conventions defined in Data Contracts. Version discipline flows through all children: Data Contracts defines versioning rules, Schema Evolution checks change compatibility against those rules, and Data Quality reviews against the current contract state.

**Shared enforcement pattern.** Data Contracts, Data Retention, and PII Classification all use the same MUST/MUST NOT/SHOULD rule architecture with blocking violations and advisory warnings. Each rule is a strict subset of its companion validation skill, ensuring that development-time enforcement is fast while review-time analysis is thorough.

## System Contracts

### Key Contracts

- **Contract completeness.** Every dataset must have a contract at `contracts/<dataset>.yml` with all required top-level fields. Missing contracts produce P1 findings in Data Quality and block enforcement in Data Retention and PII Classification.
- **Semver discipline.** Breaking changes require major version increments, additive changes require minor, metadata changes require patch. Schema Evolution blocks changes that violate this contract.
- **Retention policy must be explicit and enforceable.** PII-classified columns must declare retention metadata and exception handling (including legal hold when applicable) so policy evaluation is auditable.

### Integration Contracts

- **Contract-to-rule layering.** The `pdlc-data-contracts` rule validates structural correctness; `pdlc-retention-policy`, `pdlc-pii-classification`, and `pdlc-schema-evolution` validate domain-specific constraints. All rules apply independently to the same contract file.
- **Consumer registry dependency.** Schema Evolution's backward compatibility analysis and Data Quality's rule coverage checks depend on the contract's `consumers` list. An empty consumer registry degrades these checks to advisory findings.

## Architecture Decision Records

### ADR-001: Data Contract as the Single Integration Surface

**Context:** Five independently developed features need to share dataset metadata, column definitions, quality rules, retention policies, and PII classifications. Each feature could define its own configuration format, or all could converge on a single schema.

**Decision:** The YAML data contract (`contracts/<dataset>.yml`) serves as the single integration surface for all five children. Each feature extends the contract schema with domain-specific fields (retention, PII, deprecation) rather than maintaining separate configuration files.

**Consequences:** All governance checks operate against one authoritative file per dataset, eliminating drift between feature-specific configurations. Trade-off: the contract schema grows as features are added, but each extension is optional and validated only by its owning feature's rule. A structural change to the contract schema requires coordinated updates across the validation skill and all enforcement rules that reference the affected fields.
