# Traceability System

## Implementation Status

Deferred as of 2026-04-09. This requirement set is currently design intent;
there is no corresponding implemented traceability subsystem in the
`pdlc-quality-gates` plugin.

## Overview

The Traceability System provides end-to-end lineage across PDLC phases, ensuring that every requirement can be traced forward to a blueprint and work order, and every piece of implementation evidence can be traced backward to the requirement that motivated it. Without traceability, teams lose confidence that what was built actually satisfies what was specified — and auditors, reviewers, and future maintainers cannot verify coverage or identify orphaned work.

This feature is essential for both greenfield and brownfield projects. In greenfield work, traceability grows organically as artifacts are authored phase by phase. In brownfield work — where code predates formal documentation — traceability must be reconstructed by mapping existing source code back to reverse-engineered requirements and blueprints. In either case, the system must surface coverage gaps, detect stale or broken links, and give users confidence that the documented landscape matches reality.

## Terminology

- **Artifact**: Any versioned PDLC document — a requirement, blueprint, work order, or implementation record.
- **Trace Link**: A directional association between two artifacts (e.g., a requirement linked to the blueprint that designs for it).
- **Traceability Matrix**: A structured document that collects all trace links for a given scope (feature, domain, or project) and presents them with their evidence and derivation reasoning.
- **Coverage**: The proportion of artifacts in a given phase that have complete trace links to their upstream or downstream counterparts.
- **Validation Status**: A per-link assessment of completeness — fully traced, partially traced, or untraced.
- **Derivation Chain**: The reasoning path that explains how one artifact was produced from another (e.g., how a code observation became a documented requirement).
- **Source-to-Domain Mapping**: A lookup table that associates areas of a codebase with the PDLC domain or feature they belong to.

## Requirements

### REQ-TRACE-001: Cross-Phase Artifact Linking
**User Story:** As a project contributor, I want to create directional links between artifacts across PDLC phases, so that I can navigate from any artifact to its upstream rationale or downstream realization.

**Acceptance Criteria:**
- **AC-TRACE-001.1:** When a user creates a trace link, the system shall record the source artifact, the target artifact, and the direction of the relationship.
- **AC-TRACE-001.2:** When a trace link exists between a requirement and a blueprint, the system shall allow navigation from the requirement to the blueprint and from the blueprint back to the requirement.
- **AC-TRACE-001.3:** When a trace link exists between a blueprint and a work order, the system shall allow navigation from the blueprint to the work order and from the work order back to the blueprint.
- **AC-TRACE-001.4:** When a trace link exists between a work order and implementation evidence, the system shall allow navigation from the work order to the evidence and from the evidence back to the work order.
- **AC-TRACE-001.5:** When an artifact participates in multiple trace links, the system shall present all of its relationships without omission.

### REQ-TRACE-002: Traceability Matrix
**User Story:** As a project lead, I want a consolidated view of all trace links for a given scope, so that I can review the full lineage of a feature or domain in one place.

**Acceptance Criteria:**
- **AC-TRACE-002.1:** When a traceability matrix is generated for a scope (feature, domain, or project), it shall include every artifact within that scope and its associated trace links.
- **AC-TRACE-002.2:** When a trace link includes evidence (e.g., source code observations for a reverse-engineered requirement), the matrix entry shall display the evidence examined, the behavior observed, and the derivation reasoning.
- **AC-TRACE-002.3:** When the matrix is organized, entries shall be grouped by domain or category, with each group clearly labeled.
- **AC-TRACE-002.4:** When the matrix contains more than one group, it shall include a navigable table of contents with a brief content summary for each group.

### REQ-TRACE-003: Coverage Reporting
**User Story:** As a quality reviewer, I want to see at a glance what percentage of artifacts have complete trace links, so that I can identify coverage gaps before a quality gate.

**Acceptance Criteria:**
- **AC-TRACE-003.1:** When a coverage report is generated, it shall display the total number of traceable entries and the count and percentage in each validation status (traced, partial, untraced).
- **AC-TRACE-003.2:** When a coverage report is grouped by section, each section row shall show its own traced, partial, and untraced counts and an aggregate coverage indicator.
- **AC-TRACE-003.3:** When all entries in a section are fully traced, the section's coverage indicator shall reflect full coverage.
- **AC-TRACE-003.4:** When any entry in a section is partially traced and none are untraced, the section's coverage indicator shall reflect partial coverage.
- **AC-TRACE-003.5:** When any entry in a section is untraced, the section's coverage indicator shall reflect incomplete coverage regardless of other entries' status.

### REQ-TRACE-004: Validation Status Tracking
**User Story:** As a contributor, I want each trace link to carry a validation status, so that I know whether the link is fully substantiated, needs more evidence, or is missing entirely.

**Acceptance Criteria:**
- **AC-TRACE-004.1:** When a trace link has a complete derivation chain from source evidence to the documented artifact, the system shall assign it a "traced" status.
- **AC-TRACE-004.2:** When a trace link has some source evidence identified but the derivation chain is incomplete, the system shall assign it a "partial" status.
- **AC-TRACE-004.3:** When no source evidence has been identified for an artifact, the system shall assign it an "untraced" status.
- **AC-TRACE-004.4:** When a user views a trace link, the validation status shall be visually distinguishable without reading the link's detail.

### REQ-TRACE-005: Link Integrity Verification
**User Story:** As a maintainer, I want the system to detect when trace links become stale or broken, so that I can repair them before they erode trust in the traceability data.

**Acceptance Criteria:**
- **AC-TRACE-005.1:** When a referenced artifact has been renamed or moved, the system shall report the affected trace link as broken.
- **AC-TRACE-005.2:** When a referenced location within an artifact (e.g., a section anchor) no longer exists, the system shall report the affected trace link as broken.
- **AC-TRACE-005.3:** When link verification is performed, the system shall produce a summary listing all broken links, the type of breakage, and the affected trace entries.
- **AC-TRACE-005.4:** When an artifact's structure changes (e.g., headings reworded, sections reordered), the system should identify trace links whose anchors may have shifted.
- **AC-TRACE-005.5:** When link verification completes with no broken links, the system shall confirm that all links are intact.

### REQ-TRACE-006: Brownfield Traceability
**User Story:** As a team adopting PDLC on an existing codebase, I want to build traceability retroactively from source code to newly authored requirements and blueprints, so that legacy systems receive the same coverage assurance as greenfield work.

**Acceptance Criteria:**
- **AC-TRACE-006.1:** When working with a brownfield project, the system shall support creating a source-to-domain mapping that associates areas of the codebase with their corresponding PDLC domains.
- **AC-TRACE-006.2:** When a requirement or blueprint is reverse-engineered from source code, the system shall allow the user to record the specific source evidence and the derivation reasoning as part of the trace link.
- **AC-TRACE-006.3:** When a brownfield traceability effort begins, the system shall support a pre-work inventory checklist to track readiness (source scan, document identification, mapping table, entry structure decision, coverage skeleton).
- **AC-TRACE-006.4:** When a source-to-domain mapping exists, the system shall use it as the starting point for populating the traceability matrix.

### REQ-TRACE-007: Derivation Chain Documentation
**User Story:** As a reviewer, I want each trace link to explain how one artifact was derived from another, so that I can evaluate whether the reasoning is sound and the link is trustworthy.

**Acceptance Criteria:**
- **AC-TRACE-007.1:** When a trace entry is created, the system shall capture what evidence was examined (the source material).
- **AC-TRACE-007.2:** When a trace entry is created, the system shall capture what was observed in the evidence (the behavioral or structural finding).
- **AC-TRACE-007.3:** When a trace entry is created, the system shall capture the reasoning that connects the observation to the documented artifact (the derivation).
- **AC-TRACE-007.4:** When a reviewer reads a derivation chain, it shall be self-contained — understandable without requiring the reviewer to independently locate and re-examine the source material.

## Feature Behavior & Rules

### Coverage Aggregation
Coverage rolls up hierarchically. A section's coverage status is determined by its worst-status entry: any untraced entry forces the section to incomplete, any partial entry (with no untraced) forces partial, and only all-traced yields full coverage. Project-level coverage aggregates across all sections using the same rule.

### Bidirectional Navigation
Trace links are stored directionally but navigable in both directions. Creating a forward link (requirement → blueprint) implicitly enables backward navigation (blueprint → requirement). Users should not need to create separate links for each direction.

### Validation Status Transitions
Validation status progresses as evidence is added. An untraced entry becomes partial when initial evidence is recorded, and partial becomes traced when the derivation chain is complete. Status may also regress — a traced entry should revert to partial or untraced if its referenced evidence becomes broken and is not repaired.

### Scope Boundaries
A traceability matrix operates within a declared scope (a single feature, a domain, or the full project). Trace links that cross scope boundaries (e.g., a requirement in one feature linking to a shared blueprint component) shall still appear in both scopes' matrices.

### Brownfield vs. Greenfield
In greenfield projects, trace links are created forward as artifacts are authored. In brownfield projects, trace links are created backward from implementation evidence to newly documented requirements and blueprints. The traceability data model is the same in both cases; only the authoring workflow differs.

### Staleness and Repair
When link verification identifies broken links, the system reports them but does not auto-repair. The user is responsible for updating paths, re-anchoring references, or rebuilding the source mapping table after structural changes. Common breakage patterns include file renames, line-number shifts, heading slug changes, and directory restructuring.
