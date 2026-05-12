# Tracing Source Code to Blueprints

Foundry is the legacy name for the 8090 Blueprints surface. Prefer
Blueprints in new traceability output.

## Purpose

When blueprints are reverse-engineered from source code, every architectural
claim should point back to the specific code it was extracted from. This guide
describes how to build and maintain a traceability matrix that links each
blueprint component, responsibility, and contract to source code evidence.

## When to Use

- Brownfield projects where code exists but formal architecture docs do not
- After reverse-engineering blueprints from an existing codebase
- When auditing whether documented architecture matches actual code structure

## Current State Checklist

Pre-work inventory for brownfield projects. Complete before building the
traceability matrix.

- [ ] Source tree scanned — key packages/modules inventoried
- [ ] Blueprint documents identified — list all existing blueprints
- [ ] Source-to-blueprint mapping table populated
- [ ] Entry structure decided (file-level, class-level, or method-level granularity)
- [ ] Coverage report skeleton created

## Traceability Matrix

A standalone document mapping each blueprint claim back to the specific
source code it was extracted from, with the reasoning chain that led from
code observation to documented blueprint content.

### Entry Structure

Each entry captures three things:

1. **What was read in the source** — the specific file, class, method, route
   decorator, ORM model, or config entry examined during reverse engineering
2. **What was observed in the code** — the structural evidence (class
   hierarchy, method signatures, field definitions, route bindings,
   integration clients)
3. **How the code produced the blueprint claim** — the reasoning chain from
   source observation to the extracted component, responsibility, contract,
   or data model

### Validation Status Prefixes

| Prefix | Meaning |
|---|---|
| 🟢 `[TRACED]` | Complete derivation chain from source code to blueprint claim |
| 🟡 `[PARTIAL]` | Some source code identified, but derivation is incomplete |
| 🔴 `[UNTRACED]` | No source code identified — claim cannot be traced |

### Entry Example

```markdown
### [#<ComponentName>](../blueprints/foundation/<component-blueprint>.md#component-name)
> <Responsibility description from the blueprint>

**Code Examined:**
- [`<ClassName>`](../../src/<package>/<module>.py#L10-L25) — defines the
  class with methods `<method_a>()`, `<method_b>()`, and `<method_c>()`
- [`<ClassName>.<method_a>()`](../../src/<package>/<module>.py#L30-L55) —
  performs <observed behavior>, delegating to `<Dependency>` for <operation>

**Derivation:**
The class exists at the expected location, implements the described methods,
and is wired into the routing layer as documented. The responsibility was
extracted from observing the methods working together.
```

### Coverage Report

Begin the traceability matrix with a summary:

```markdown
## Coverage Report

**<N> entries total** — 🟢 <traced> Traced (<pct>%) | 🟡 <partial> Partial | 🔴 <untraced> Untraced

| Blueprint Section | 🟢 Traced | 🟡 Partial | 🔴 Untraced | Coverage |
|---|---|---|---|---|
| [<Section Name>](#heading) | <n> | <n> | <n> | 🟢 <pct>% |
```

Coverage color rules:
- 🟢 if all entries are TRACED
- 🟡 if any entry is PARTIAL (and none are UNTRACED)
- 🔴 if any entry is UNTRACED

Group rows by blueprint category (e.g., Foundation Blueprints, System
Diagrams, Feature Blueprints) with bold subtotal rows. Each section row
should link to its heading anchor in the document.

### Table of Contents

Place a navigational ToC after the coverage report. Each entry should be
a clickable anchor link with a brief content summary (not just the heading
text).

```markdown
## Table of Contents

- [Source-to-Blueprint Mapping](#source-to-blueprint-mapping)
- **<Category A>**
  - [<Section Name>](#<heading-anchor>) — <brief summary of what is traced>
- **<Category B>**
  - [<Section Name>](#<heading-anchor>) — <brief summary>
```

Guidelines:
- Summaries should be short (one line) and enumerate the key claims or
  components traced in that section
- The ToC structure should mirror the coverage report grouping
- System diagram sections should describe what relationship types are
  traced (e.g., "container-to-container relationships")
- Feature sections should name the specific behaviors traced

## Building a Source-to-Blueprint Mapping

Start from the source tree. Scan the top-level package/module structure and
identify which blueprint domain each source location feeds into:

| Primary Source Location | Blueprint Domain |
|---|---|
| `<package-or-module>/` | *Foundation: Component A* |
| `<key-file>` | *Feature: Domain B* |

This table becomes the starting point for populating the traceability matrix.

## Link Verification

After building or updating the matrix, verify every relative link resolves:

```bash
rg -oN --no-filename '\]\(([^)]+)\)' -r '$1' traceability.md | while read -r link; do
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
5. **Validates heading anchors** (`#component-name`) — parse the target
   markdown and confirm the heading slug exists
6. **Reports results** in a summary table

### When to Run

- After initial creation of the traceability matrix
- After any code refactor that moves, renames, or deletes source files
- After editing blueprints that change heading structure
- In CI (if using automated verification) as part of the pipeline

### Common Breakage Patterns

| Pattern | Cause | Fix |
|---|---|---|
| File renamed or moved | Refactoring | Update relative path |
| Line numbers shifted | Code edits above referenced lines | Re-anchor to current lines |
| Heading slug changed | Blueprint heading text reworded | Update anchor fragment |
| Directory restructured | Package reorganization | Rebuild source mapping table |

## Automated Verification (Optional)

For CI pipelines, a verification script can validate blueprint-to-code
traceability links:

1. Parse `#Component` and `` `Element` `` mentions from blueprint documents
2. Search codebase for matching class, module, or type definitions
3. Report orphaned mentions (no code matches) and stale references
   (code symbols renamed or removed since the blueprint was written)

This is an optional practice for mature codebases. It does not replace
human review but catches mention rot automatically.
