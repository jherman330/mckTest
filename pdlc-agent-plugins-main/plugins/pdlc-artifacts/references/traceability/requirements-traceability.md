# Tracing Source Code to Feature Requirements Documentation

## Purpose

When requirements are reverse-engineered from source code, every requirement
should point back to the specific code it was extracted from. This guide
describes how to build and maintain a traceability matrix that links each
REQ/AC to source code evidence.

## When to Use

- Brownfield projects where code exists but formal requirements do not
- After reverse-engineering FRDs from an existing codebase
- When auditing whether documented requirements match actual behavior

## Current State Checklist

Pre-work inventory for brownfield projects. Complete before building the
traceability matrix.

- [ ] Source tree scanned — key behaviors inventoried
- [ ] FRD documents identified — list all existing requirements docs
- [ ] Source-to-domain mapping table populated
- [ ] Entry structure decided (REQ-level, AC-level, or both)
- [ ] Coverage report skeleton created

## Traceability Matrix

A standalone document mapping each REQ/AC ID back to the specific source
code it was extracted from, with the reasoning chain that led from code
observation to documented requirement.

### Entry Structure

Each entry captures three things:

1. **What was read in the source** — the specific file, method, field, query,
   or config entry examined during reverse engineering
2. **What was observed in the code** — the behavioral evidence (logic
   branches, field constraints, query filters, API contracts) that reveals
   the system's actual behavior
3. **How the code produced the requirement** — the reasoning chain from
   source observation to the extracted requirement

### Validation Status Prefixes

| Prefix | Meaning |
|---|---|
| [TRACED] `[TRACED]` | Complete derivation chain from source code to requirement |
| [PARTIAL] `[PARTIAL]` | Some source code identified, but derivation is incomplete |
| [UNTRACED] `[UNTRACED]` | No source code identified — cannot be traced to implementation |

### Entry Example

```markdown
### [AC-{DOMAIN}-002.1](../features/domain-feature.md#ac-domain-0021)
> When an entity is marked with a filter flag, the system shall exclude it
> from standard listings.

**Code Examined:**
- [`<DomainModel>`](../../src/domain/model.py#L14-L16) — defines a boolean
  `<flag>` field with default `false`, persisted to `<table>.<column>`
- [`<ListAction>.execute()`](../../src/actions/list_action.py#L42) — calls
  `<Repository>.findVisible()`, which appends `WHERE <flag> = false` to
  the listing query

**Derivation:**
The domain model declares the flag, the listing query filters on it, and
the editor form allows toggling it. Together these prove the system supports
marking an entity and excluding it from listings. The AC was written to
capture this end-to-end behavior.
```

### Coverage Report

Begin the traceability matrix with a summary:

```markdown
## Coverage Report

**<N> entries total** — [TRACED] <traced> Traced (<pct>%) | [PARTIAL] <partial> Partial | [UNTRACED] <untraced> Untraced

| FRD Section | [TRACED] Traced | [PARTIAL] Partial | [UNTRACED] Untraced | Coverage |
|---|---|---|---|---|
| [<Feature Name>](#heading) | <n> | <n> | <n> | [TRACED] <pct>% |
```

Coverage color rules:
- [TRACED] if all entries are TRACED
- [PARTIAL] if any entry is PARTIAL (and none are UNTRACED)
- [UNTRACED] if any entry is UNTRACED

Group rows by domain or FRD category with bold subtotal rows. Each section
row should link to its heading anchor in the document.

### Table of Contents

Place a navigational ToC after the coverage report. Each entry should be
a clickable anchor link with a brief content summary (not just the heading
text).

```markdown
## Table of Contents

- [Source-to-Domain Mapping](#source-to-domain-mapping)
- **<Category A>**
  - [<Feature/Domain Name>](#<heading-anchor>) — <brief summary of
    requirements traced: REQ IDs, key behaviors>
- **<Category B>**
  - [<Feature/Domain Name>](#<heading-anchor>) — <brief summary>
```

Guidelines:
- Summaries should be short (one line) and enumerate the key REQ/AC IDs or
  behaviors traced in that section
- The ToC structure should mirror the coverage report grouping
- When a domain has many ACs, summarize by requirement group (e.g.,
  "REQ-MCAT-001 through 004: CRUD, listing, seeding, parameters") rather
  than listing every AC

## Building a Source-to-Domain Mapping

Start from the source tree. Scan the top-level package/module structure and
identify which FRD domain each source location feeds into:

| Primary Source Location | FRD Domain |
|---|---|
| `<package-or-module>/` | *Domain A* |
| `<key-file>` | *Domain B* |

This table becomes the starting point for populating the traceability matrix.

## Link Verification

After building or updating the matrix, verify every relative link resolves:

```bash
grep -oP '\]\(\K[^)]+' traceability.md | while read -r link; do
  file="${link%%#*}"
  if [ -n "$file" ] && [ ! -f "$file" ]; then
    echo "BROKEN: $link  (file not found: $file)"
  fi
done
```

### Automated Link Validation

For thorough checking, build or use a script that:

1. **Parses all relative links** from the traceability document
2. **Resolves each path** relative to the traceability document's location
3. **Checks file existence** — flag any path that does not resolve
4. **Validates line-number anchors** (`#L14`, `#L14-L20`) — confirm the
   file has at least that many lines
5. **Validates heading anchors** (`#ac-domain-0021`) — parse the target
   markdown and confirm the heading slug exists
6. **Reports results** in a summary table

### When to Run

- After initial creation of the traceability matrix
- After any code refactor that moves, renames, or deletes source files
- After editing FRDs that change heading structure
- In CI (if using automated verification) as part of the pipeline

### Common Breakage Patterns

| Pattern | Cause | Fix |
|---|---|---|
| File renamed or moved | Refactoring | Update relative path |
| Line numbers shifted | Code edits above referenced lines | Re-anchor to current lines |
| Heading slug changed | FRD heading text reworded | Update anchor fragment |
| Directory restructured | Package reorganization | Rebuild source mapping table |

## Automated Verification (Optional)

For CI pipelines, a verification script can validate document-to-code
traceability links:

1. Parse REQ-IDs from requirements documents
2. Search codebase for matching REQ-ID references in comments/tests
3. Report orphaned REQ-IDs (no code references) and stale references
   (code references to removed REQ-IDs)

This is an optional practice for mature codebases. It does not replace
human review but catches link rot automatically.
