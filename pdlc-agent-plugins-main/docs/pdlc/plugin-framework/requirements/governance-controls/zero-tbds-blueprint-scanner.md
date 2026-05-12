# Feature: Zero-TBDs Blueprint Scanner

> Source: 8090 Software Factory Training PDF, slide 41
> ("The Zero TBDs Rule"). Coverage gap **C4** in
> `.agents/work/20260506_1211-pdf-governance-gap-analysis.md`.

## Summary

A scanner that enforces the Zero-TBDs Rule on Foundation and Feature
blueprints: any blueprint marked `complete` must contain no `TBD`,
`TODO`, `???`, placeholder section headers, or unanswered questions.
Delivered as a skill with an optional pre-commit hook.

## Problem

The PDF makes Zero-TBDs a hard gate: *"If the blueprint has a TBD,
the agent will fill it in — likely wrong. If an agent would ask a
question, the blueprint isn't done."* Today nothing in this repo
detects placeholders before a blueprint feeds Work Order generation.
Agents downstream silently invent values for missing fields, producing
plausible-but-wrong implementations that surface only at review or
deployment.

## Personas

- **Architect / Tech Lead** authoring blueprints in `docs/pdlc/**/foundry/`.
- **Product Manager** reviewing feature blueprints before sign-off.
- **Agent Operator** about to execute a Work Order whose upstream
  blueprint may be incomplete.

## Functional Requirements

### FR-1: Placeholder detection

The scanner shall flag the following markers in any blueprint file
under `docs/pdlc/**/foundry/`:

- `TBD`, `TODO`, `FIXME`, `XXX`, `???` (case-insensitive, word boundary)
- HTML / Markdown placeholders: `<placeholder>`, `[fill in]`, `[TBD]`
- Empty required sections (heading present, body empty or whitespace)
- Trailing colons followed by no value (e.g. `**Latency target:**` with
  nothing after)

### FR-2: Required-section completeness

For Foundation Blueprints the scanner shall require non-empty sections:

- `Overview`, `Technology Decisions`, `Architecture`, `Standards`,
  `Data Models`, `Infrastructure`.

For Feature Blueprints:

- `Requirements (from PRD)`, `Design & Architecture`, `Data Model & Schema`,
  `API Specification`, `UI/UX Specification`, `Failure Modes & Error Handling`.

Section names shall be configurable via a `.pdlc/zero-tbds.yaml` so
projects with different blueprint outlines can override the defaults.

### FR-3: Unanswered-question detection

The scanner shall flag any line that begins with `Q:` or ends with
`?` inside a blueprint *unless* the next non-blank line begins with
`A:`. Rationale: the PDF's heuristic is "if an agent would ask a
question, the blueprint isn't done."

### FR-4: Status awareness

Blueprints carrying frontmatter `status: draft` shall pass with
warnings only. Blueprints with `status: ready` or `status: locked`
shall fail when any FR-1 / FR-2 / FR-3 violation is found.

### FR-5: Skill invocation

The scanner shall be invokable as a `pdlc-zero-tbds` skill that
accepts:

- A specific file path → scan that file.
- A directory → scan all `.md` files recursively.
- No argument → scan all `docs/pdlc/**/foundry/` blueprints.

Skill output shall be a structured report grouping findings by file
and severity (`error` for ready / locked blueprints, `warning` for
drafts).

### FR-6: Optional pre-commit hook

A pre-commit hook (in `pdlc-quality-gates/hooks/`) shall run the
scanner against staged blueprint files and exit non-zero on any
`error`. The hook shall respect `PDLC_HOOK_MODE`:

- `strict` — block commit on any error.
- `advisory` — print findings, allow commit.
- `permissive` — silent.

### FR-7: Per-blueprint waiver mechanism

A blueprint may waive specific findings via a frontmatter block:

```yaml
zero_tbds_waivers:
  - line: 47
    reason: "Pricing TBD pending vendor negotiation; tracked in WO-INT-104"
    expires: 2026-06-30
```

Expired waivers shall be reported as errors regardless of mode.

## Non-Functional Requirements

- **Performance:** Full repo scan over `docs/pdlc/` shall complete in
  < 2 seconds on a project with 200 blueprint files (no markdown
  parser dependencies — regex / line-scan only).
- **Determinism:** Identical input shall produce identical output
  (stable ordering of findings).
- **Portability:** Pure Python stdlib; no external libraries beyond
  what `pdlc-quality-gates` already requires.

## Acceptance Criteria

- [ ] Scanner flags `TBD`, `TODO`, `???`, empty required sections,
      and unanswered `Q:` lines in a fixture blueprint.
- [ ] Status-aware behavior: drafts produce warnings; ready / locked
      blueprints produce errors.
- [ ] Configurable required-sections via `.pdlc/zero-tbds.yaml`.
- [ ] Pre-commit hook blocks commit in `strict` mode and is silent
      in `permissive`.
- [ ] Frontmatter waivers honored when unexpired; expired waivers
      raise errors.
- [ ] Documented in `pdlc-quality-gates/README.md` Skills table and
      Hooks table.
- [ ] Unit tests in `plugins/pdlc-quality-gates/lib/tests/` cover all
      detection cases and waiver expiry.

## Out of Scope

- Semantic completeness (e.g. "is this API spec actually correct?") —
  that belongs to `pdlc-discipline-review` and human review.
- Cross-blueprint consistency checks (covered by `pdlc-sync-check`).
- Auto-filling TBDs — the rule explicitly forbids this.
