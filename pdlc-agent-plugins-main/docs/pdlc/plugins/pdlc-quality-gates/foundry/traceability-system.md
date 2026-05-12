# Traceability System — Feature Blueprint

## Implementation Status

Deferred as of 2026-04-09. This blueprint remains a planned design and is not
implemented in the current `pdlc-quality-gates` plugin code.

## Feature Summary

The Traceability System enables end-to-end lineage across PDLC phases by linking requirements, blueprints, work orders, and implementation evidence through structured markdown documents with a consistent ID scheme and derivation chain format. It serves both greenfield projects — where trace links grow as artifacts are authored — and brownfield projects — where trace links are reconstructed retroactively from source code. The feature satisfies the requirements defined in @Traceability System Requirements.

## Solution Design

### Architecture

The traceability system is document-based, not runtime-service-based. It operates entirely within the PDLC artifact layer: structured markdown files authored by agents and humans, validated by link-verification scripts, and navigated via relative links and heading anchors. There is no database, no API, and no persistent process.

The system comprises four document types that work together:

1. **PDLC Artifacts** — Requirements (FRDs), blueprints, work orders, and implementation records. These are the nodes in the traceability graph. Each artifact carries a unique ID within its phase (REQ-TRACE-007).
2. **Traceability Matrices** — Standalone documents that collect all trace links for a given scope and present them with evidence and derivation reasoning (REQ-TRACE-002).
3. **Coverage Reports** — Summary tables embedded at the top of each traceability matrix, reporting traced/partial/untraced counts per section (REQ-TRACE-003).
4. **Source-to-Domain Mappings** — Lookup tables associating areas of a codebase with PDLC domains, used as the starting point for brownfield traceability (REQ-TRACE-006).

Two reference documents govern how matrices are authored:

- `references/traceability/requirements-traceability.md` — guides tracing from source code to feature requirements (REQ → AC level).
- `references/traceability/blueprint-traceability.md` — guides tracing from source code to blueprint claims (component, responsibility, contract level).

Both follow the same entry structure and coverage report format but differ in granularity: requirements traceability traces at the REQ/AC level; blueprint traceability traces at the component/responsibility level.

### ID Scheme

Every traceable artifact uses a hierarchical ID drawn from the PDLC syntax conventions (REQ-TRACE-001, REQ-TRACE-007).

**Requirement IDs:**
```
REQ-{PREFIX}-{NNN}        — e.g., REQ-TRACE-001
AC-{PREFIX}-{NNN}.{N}     — e.g., AC-TRACE-001.1
```

- PREFIX: 2-5 character abbreviation derived from the feature name.
- NNN: zero-padded three-digit sequential number within the feature.
- Child features append a suffix: `REQ-{PARENT}-{CHILD}-{NNN}`.
- Acceptance criteria inherit the parent REQ number with a dot-separated sub-number.

**Coverage IDs (Work Orders):**
```
COV_{PREFIX}_{NNN}         — e.g., COV_TRACE_001
@COV_{PREFIX}_{NNN}.{N}    — e.g., @COV_TRACE_001.1
```

Coverage IDs map directly from REQ/AC IDs, substituting underscores for hyphens to avoid markdown parsing conflicts.

**Blueprint Component IDs:**
Blueprint claims are identified by heading anchors rather than a numeric ID scheme. A component named `TraceValidator` is referenced as `#TraceValidator` (component mention) and linked via its heading slug `#tracevalidator`. This aligns with the `#Component`, `` `Element` ``, and `@SystemEntity` mention syntax defined in the syntax guide.

The ID scheme ensures that every artifact at every phase has a stable, unique identifier that can appear in trace links without ambiguity (REQ-TRACE-001, AC-TRACE-001.1).

### Linking Mechanisms

Trace links are encoded as markdown relative links with optional heading-anchor fragments. Links are directional in authoring but navigable bidirectionally — creating a forward link (requirement → blueprint) implicitly enables backward traversal (REQ-TRACE-001, AC-TRACE-001.2, AC-TRACE-001.3).

**Cross-phase link patterns:**

| Link Direction | Source → Target | Link Syntax |
|---|---|---|
| Requirement → Blueprint | FRD AC → Blueprint section | `<label>(../blueprints/traceability.md#linking-mechanisms)` |
| Blueprint → Work Order | Blueprint component → WO | `<label>(../work-orders/WO-042.md)` |
| Work Order → Evidence | WO → source file | `<label>(../../src/trace/validator.py#L14-L30)` |
| Source → Requirement (brownfield) | Source file → FRD AC | `<label>(../../src/trace/validator.py#L14-L30)` |

**Anchor types supported:**

- Heading slug anchors: `#ac-trace-0011` — derived from markdown heading text by lowercasing, stripping non-alphanumeric characters, and replacing spaces with hyphens.
- Line-number anchors: `#L14`, `#L14-L30` — reference specific line ranges in source files.
- Component anchors: `#component-name` — reference `component` block headings in blueprints.

When an artifact participates in multiple trace links, all relationships appear in the traceability matrix without omission (AC-TRACE-001.5). Cross-scope links — where a requirement in one feature links to a shared blueprint component — appear in both scopes' matrices.

### Traceability Matrices

A traceability matrix is a standalone markdown document scoped to a feature, domain, or project (REQ-TRACE-002, AC-TRACE-002.1). It collects all trace links within that scope, organized by domain or category with labeled group headings (AC-TRACE-002.3).

**Document structure:**

1. **Coverage Report** — summary table at the top (see Coverage Reporting below).
2. **Table of Contents** — navigable anchor links with brief content summaries, mirroring the coverage report grouping. Required when the matrix contains more than one group (AC-TRACE-002.4).
3. **Source-to-Domain Mapping** (brownfield only) — lookup table associating source locations with PDLC domains (AC-TRACE-006.1, AC-TRACE-006.4).
4. **Trace Entries** — grouped by domain/category.

**Trace entry structure** (REQ-TRACE-007):

Each entry captures a three-part derivation chain:

1. **What was examined** — the specific file, method, field, query, or config entry (AC-TRACE-007.1). Rendered as linked code references with line-number anchors.
2. **What was observed** — the behavioral or structural evidence found in the source (AC-TRACE-007.2). Rendered as prose describing logic branches, field constraints, API contracts, or structural patterns.
3. **How the observation produced the artifact** — the reasoning chain connecting the observation to the documented requirement or blueprint claim (AC-TRACE-007.3). Must be self-contained — a reviewer can evaluate the derivation without independently re-examining source material (AC-TRACE-007.4).

**Requirements-level entry format:**

```markdown
### [AC-{PREFIX}-{NNN}.{N}](../features/{feature}.md#req-prefix-nnn)
> Given [precondition/context], when [action/trigger], then the system shall/should/may [expected outcome].

**Code Examined:**
- [`<ClassName>`](../../src/package/module.py#L14-L16) — description
  of what was read

**Derivation:**
Paragraph explaining how the code observation produced the requirement.
```

AC links target the parent requirement section because acceptance criteria are
Markdown table rows and do not have stable row-level anchors.

**Blueprint-level entry format:**

```markdown
### [#ComponentName](../blueprints/foundation/{component}.md#component-name)
> Responsibility description from the blueprint.

**Code Examined:**
- [`<ClassName>`](../../src/package/module.py#L10-L25) — description
  of class structure and methods

**Derivation:**
Paragraph explaining how the code observation produced the blueprint claim.
```

Both formats follow the same three-part structure; they differ only in what is being traced (AC vs. component/responsibility) and how the target is identified (REQ/AC ID vs. heading anchor).

### Coverage Reporting

Every traceability matrix begins with a coverage report that quantifies trace completeness (REQ-TRACE-003).

**Summary line:**

```markdown
**{N} entries total** — 🟢 {traced} Traced ({pct}%) | 🟡 {partial} Partial | 🔴 {untraced} Untraced
```

**Section table:**

```markdown
| Section | 🟢 Traced | 🟡 Partial | 🔴 Untraced | Coverage |
|---|---|---|---|---|
| [Section Name](#heading) | {n} | {n} | {n} | 🟢 {pct}% |
```

**Validation status definitions** (REQ-TRACE-004):

| Status | Prefix | Condition | Visual |
|---|---|---|---|
| Traced | `[TRACED]` | Complete derivation chain from source evidence to artifact (AC-TRACE-004.1) | 🟢 |
| Partial | `[PARTIAL]` | Some source evidence identified but derivation chain is incomplete (AC-TRACE-004.2) | 🟡 |
| Untraced | `[UNTRACED]` | No source evidence identified for the artifact (AC-TRACE-004.3) | 🔴 |

Status is visually distinguishable via emoji prefix without reading the entry's detail (AC-TRACE-004.4).

**Aggregation rules** (AC-TRACE-003.2 through AC-TRACE-003.5):

Coverage rolls up hierarchically using worst-status semantics:

- 🟢 Full coverage: all entries in the section are TRACED (AC-TRACE-003.3).
- 🟡 Partial coverage: at least one entry is PARTIAL and none are UNTRACED (AC-TRACE-003.4).
- 🔴 Incomplete coverage: any entry is UNTRACED, regardless of other entries' status (AC-TRACE-003.5).

Project-level coverage aggregates across all sections using the same rule.

**Status transitions:**

Validation status progresses as evidence is added: untraced → partial (when initial evidence is recorded) → traced (when derivation chain is complete). Status may regress if referenced evidence becomes broken and is not repaired.

### Validation Rules

**Link integrity verification** (REQ-TRACE-005):

After building or updating a traceability matrix, every relative link must be verified:

1. **File existence** — resolve the path relative to the traceability document's location. If the file does not exist, the link is broken (AC-TRACE-005.1).
2. **Line-number anchors** — for `#L14` or `#L14-L20` references, confirm the target file has at least that many lines.
3. **Heading anchors** — for `#ac-trace-0011` references, parse the target markdown and confirm the heading slug exists (AC-TRACE-005.2).
4. **Structural drift** — when headings are reworded or sections reordered, identify trace links whose anchors may have shifted (AC-TRACE-005.4).

Verification produces a summary listing all broken links, the type of breakage, and the affected trace entries (AC-TRACE-005.3). When no broken links are found, the system confirms all links are intact (AC-TRACE-005.5).

**Common breakage patterns:**

| Pattern | Cause | Fix |
|---|---|---|
| File renamed or moved | Refactoring | Update relative path in trace entry |
| Line numbers shifted | Code edits above referenced lines | Re-anchor to current lines |
| Heading slug changed | FRD/blueprint heading text reworded | Update anchor fragment |
| Directory restructured | Package reorganization | Rebuild source-to-domain mapping table |

The system reports broken links but does not auto-repair. Users must update paths, re-anchor references, or rebuild the source mapping table after structural changes.

**When to run verification:**

- After initial creation of a traceability matrix.
- After any code refactor that moves, renames, or deletes source files.
- After editing FRDs or blueprints that change heading structure.
- In CI as part of the artifact validation pipeline.

### Brownfield Workflow

For existing codebases adopting PDLC retroactively (REQ-TRACE-006):

**Pre-work checklist** (AC-TRACE-006.3):

- [ ] Source tree scanned — key behaviors/packages inventoried
- [ ] PDLC documents identified — list all existing requirements/blueprint docs
- [ ] Source-to-domain mapping table populated (AC-TRACE-006.1)
- [ ] Entry structure decided (REQ-level, AC-level, component-level, or combination)
- [ ] Coverage report skeleton created

**Workflow:**

1. Build a source-to-domain mapping from the source tree, associating each package/module with a PDLC domain.
2. Use the mapping as the starting point for populating the traceability matrix (AC-TRACE-006.4).
3. For each reverse-engineered requirement or blueprint claim, record the specific source evidence and derivation reasoning as part of the trace entry (AC-TRACE-006.2).
4. Trace links are created backward — from implementation evidence to newly authored requirements and blueprints — using the same entry format and derivation chain structure as greenfield traces. The data model is identical; only the authoring direction differs.

## System Contracts

### Key Contracts

- **Derivation chain completeness.** A trace entry is only TRACED when all three parts of the derivation chain are present: evidence examined, observation recorded, and reasoning documented. Omitting any part forces PARTIAL or UNTRACED status. (REQ-TRACE-004, REQ-TRACE-007)
- **Worst-status aggregation.** Section and project coverage is always determined by the worst-status entry within the scope. A single UNTRACED entry forces the entire section to 🔴 regardless of how many entries are TRACED. (REQ-TRACE-003)
- **Bidirectional navigability.** Every directional trace link supports traversal in both directions. Authors create one link; the system (via matrix structure) enables navigation from either end. No separate reverse links are required. (REQ-TRACE-001)
- **Self-contained derivation.** A reviewer reading a derivation chain can evaluate the reasoning without independently locating and re-examining the source material. (AC-TRACE-007.4)

### Integration Contracts

- **Artifact ID stability.** Trace links depend on stable artifact IDs (REQ/AC IDs, heading anchors). Renaming a requirement or rewriting a heading breaks all inbound trace links. ID changes must be followed by link verification.
- **Cross-scope visibility.** When a trace link crosses scope boundaries (e.g., a requirement in one feature linking to a shared blueprint component), the link appears in both scopes' traceability matrices. Neither scope omits cross-boundary links.
- **Reference document conformance.** Requirements traceability matrices conform to the entry structure defined in `references/traceability/requirements-traceability.md`. Blueprint traceability matrices conform to the entry structure defined in `references/traceability/blueprint-traceability.md`. Both share the same coverage report format and validation status scheme.

## Architecture Decision Records

### ADR-001: Document-Based Traceability Over Runtime Service
**Context:** Traceability could be implemented as a runtime service with a database storing trace links, or as structured markdown documents navigated via relative links. The PDLC artifact system is entirely document-based — all requirements, blueprints, and work orders are markdown files in a git repository.
**Decision:** Traceability is implemented as structured markdown documents (traceability matrices) with relative links to other PDLC artifacts and source files. No runtime service, database, or API is introduced.
**Consequences:** Trace links are version-controlled alongside the artifacts they reference, diffs are human-readable, and no infrastructure is required. Trade-off: link integrity depends on manual or scripted verification rather than referential integrity enforced by a database. Broken links from renames or restructuring must be detected by link-verification scripts. (Grounds: REQ-TRACE-001, REQ-TRACE-005)

### ADR-002: Unified Entry Structure for Requirements and Blueprint Traceability
**Context:** Requirements traceability and blueprint traceability operate at different granularities — REQ/AC IDs vs. component/responsibility headings. Two approaches: (a) define separate, incompatible formats for each; (b) use a shared three-part entry structure with only the identifier and target differing.
**Decision:** Both requirements and blueprint traceability matrices use the same three-part entry structure (evidence examined, observation, derivation reasoning) and the same validation status scheme (TRACED/PARTIAL/UNTRACED). They differ only in what is identified (REQ/AC vs. component heading) and linked (FRD section vs. blueprint section).
**Consequences:** Authors learn one format and apply it across phases. Coverage reports are directly comparable. Trade-off: blueprint entries may feel over-structured for simple component-to-source mappings, but consistency outweighs the minor overhead. (Grounds: REQ-TRACE-002, REQ-TRACE-007)

### ADR-003: Worst-Status Coverage Aggregation
**Context:** Coverage could be reported as a percentage (count-based) or as a qualitative status per section. A 95%-traced section might still have a critical untraced requirement.
**Decision:** Section coverage is determined by worst-status semantics: any UNTRACED entry forces the section to 🔴 incomplete, any PARTIAL (with no UNTRACED) forces 🟡, and only all-TRACED yields 🟢. Percentages are also displayed for granularity, but the status indicator uses worst-status logic.
**Consequences:** Stakeholders cannot be misled by high percentages that mask critical gaps. A single missing trace forces the section to red, demanding attention. Trade-off: early-stage matrices will show mostly 🔴 until work is substantially complete, which may feel discouraging but accurately reflects the state. (Grounds: REQ-TRACE-003, AC-TRACE-003.3 through AC-TRACE-003.5)

### ADR-004: No Auto-Repair for Broken Links
**Context:** When link verification detects broken links (renamed files, shifted line numbers, changed heading slugs), the system could attempt auto-repair (e.g., fuzzy-matching new file paths) or report breakage for manual repair.
**Decision:** The system reports broken links with breakage type and affected entries but does not auto-repair. Users must manually update paths, re-anchor references, or rebuild the source mapping table.
**Consequences:** No risk of silent incorrect repairs. Users retain full control over the accuracy of trace links. Trade-off: more manual effort after large refactors, mitigated by running verification early and often. (Grounds: REQ-TRACE-005)
