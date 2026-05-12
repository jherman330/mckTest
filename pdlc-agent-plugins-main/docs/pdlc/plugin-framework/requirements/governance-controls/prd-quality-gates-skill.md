# Feature: PRD Quality-Gates Skill

> Source: 8090 Software Factory Training PDF, slides 42–44
> ("Quality gates – requirements") and slide 32
> ("Avoid Vague Terms"). Coverage gaps **B2** and **B3** in
> `.agents/work/20260506_1211-pdf-governance-gap-analysis.md`.

## Summary

A first-class skill `pdlc-prd-quality-gates` that runs the seven
PDF-named quality gates against a Product Requirements Document
individually or as a suite. Each gate produces structured findings
that map directly to the PDF section so traceability is explicit.

## Problem

The PDF lists seven specific quality gates to run on every PRD draft:

1. Completeness check
2. Ambiguity detector
3. Testability check
4. Scope boundaries check
5. Business value alignment
6. Dependency and integration review
7. Edge case and failure mode review
8. Non-functional requirements (NFR) inference

Today these checks are partially absorbed by the `pdlc-bdd` 52-check
review rubric, but:

- They are not invocable individually (e.g. "run only ambiguity
  detector").
- The mapping to the PDF's named gates is implicit, making it hard
  to demonstrate compliance.
- Vague-term detection (slide 32: "fast", "user-friendly", "support",
  "handle", "appropriate") has no automated scanner — it depends on
  the reviewer noticing.

## Personas

- **Product Manager** drafting a PRD who wants to self-check before
  inviting review.
- **Tech Lead / Architect** reviewing a PRD before blueprint authoring.
- **Agent Operator** preparing a PRD as input to blueprint generation
  and needing confidence the input is implementation-ready.

## Functional Requirements

### FR-1: Seven gates as discrete operations

The skill shall expose each PDF gate as a separately invocable
operation:

| Gate ID | Gate name | What it checks |
|---------|-----------|----------------|
| `G1` | Completeness | Missing user roles, business rules, edge cases, dependencies, NFRs, ACs, error handling, reporting |
| `G2` | Ambiguity | Vague wording, hidden assumptions, non-testable statements; flags banned terms (configurable) |
| `G3` | Testability | Each requirement has confirmable pass / fail criteria |
| `G4` | Scope boundaries | Out-of-scope items present and explicit |
| `G5` | Business value | Each requirement tied to business outcome |
| `G6` | Dependencies | External systems, upstream data, downstream consumers, APIs, identity, permissions, notifications, reporting, compliance |
| `G7` | Edge cases | Invalid input, partial data, timeouts, duplicate requests, permissions conflicts, stale data, concurrent updates, fallback behavior, auditability, recovery paths |
| `G8` | NFR inference | Performance, security, scalability, auditability, stability, observability, accessibility, localization, resilience, maintainability |

### FR-2: Banned-term scanner

`G2` (Ambiguity) shall include a banned-term scanner with a default
list:

```
fast, slow, simple, intuitive, easy, user-friendly, robust,
scalable, flexible, secure, performant, support, handle,
appropriate, sufficient, adequate, reasonable, modern,
seamless, real-time
```

Projects shall be able to override the list via
`.pdlc/prd-banned-terms.yaml`. Each finding shall reference the line
number and suggest a rewrite pattern (e.g. *"'fast' → quantify with
p99 latency target"*).

### FR-3: Suite mode

Invoking the skill without specifying a gate shall run all eight
in order and produce a single consolidated report grouped by gate
and severity.

### FR-4: Severity model

Each finding shall carry a severity:

- `must-fix` — PRD cannot proceed to blueprint authoring with this
  unresolved (e.g. no acceptance criteria for a stated requirement).
- `should-fix` — degrades downstream confidence (e.g. a banned term
  with no quantification).
- `nit` — style / consistency.

### FR-5: PRD selection

The skill shall accept:

- A path to a PRD file under `docs/pdlc/**/requirements/`.
- A directory → run gates against each PRD in the directory.
- A frontmatter selector: `--status draft|ready` to scope the run.

### FR-6: Integration with BDD review

Findings from `G3` (Testability) shall produce Gherkin-shaped
suggestions where possible, and the skill shall be able to hand off
to `pdlc-bdd` (expand mode) for any requirement that has no
acceptance criteria.

### FR-7: Output format

The report shall be:

- Markdown by default (human-readable).
- JSON when `--format json` is passed (for tooling integration).
- Emitted to stdout and optionally written to
  `docs/pdlc/.../requirements/_reviews/<prd-id>-<timestamp>.md`
  when `--persist` is passed.

### FR-8: Status-aware behavior

PRDs with frontmatter `status: ready` or `status: locked` shall fail
the suite if any `must-fix` finding exists. Drafts produce findings
as warnings and do not fail.

### FR-9: Documentation cross-reference

Each gate's documentation shall cite the PDF section / slide it
implements. This makes the traceability requirement (PDF audit chain)
visible at the artifact level.

## Non-Functional Requirements

- **Determinism:** Identical PRD input shall produce identical
  findings (no LLM-only checks unless scoped by a deterministic
  prompt with `temperature=0`).
- **Performance:** Suite run on a single PRD shall complete in
  < 5 seconds for non-LLM gates.
- **Composability:** Each gate shall be implementable as a Python
  function returning a structured finding list, so other skills
  (e.g. `pdlc-discipline-review`) can compose them.

## Acceptance Criteria

- [ ] Skill `pdlc-prd-quality-gates` exists with 8 invocable gates
      (G1–G8).
- [ ] Banned-term scanner detects defaults and respects override
      file.
- [ ] Suite mode produces consolidated report with severity grouping.
- [ ] Finding lines reference PRD line numbers and PDF source slide.
- [ ] `must-fix` findings on `ready` / `locked` PRDs cause non-zero
      exit.
- [ ] Markdown and JSON output formats both validated against
      fixtures.
- [ ] Persisted reports written under
      `docs/pdlc/.../requirements/_reviews/`.
- [ ] Unit tests cover each gate's positive and negative cases plus
      the override mechanism.
- [ ] `plugins/pdlc-artifacts/README.md` updated to list the skill
      and the per-gate trigger phrases.

## Out of Scope

- Auto-rewriting findings into compliant text (suggest only).
- Cross-PRD consistency (covered by `pdlc-index-refresh`).
- Discovery-level checks (problem framing, persona quality) —
  separate FRD.

## Open Questions

- Should `G5` (Business value) require a structured field
  (`business_outcome:` frontmatter) or accept free-text? Lean:
  structured, because free-text is what makes alignment
  ungovernable.
- How does this skill interact with `pdlc-discipline-review`?
  Probable answer: discipline-review runs first (style / convention),
  this skill runs second (semantic gates).
