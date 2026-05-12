# Feature: Commit Provenance Injection & Blocking Pre-Commit Verify

> Source: 8090 Software Factory Training PDF, slides 62–63
> ("Audit Trail and Work Order Provenance",
> "Tracing Work Order Provenance") and slide 60
> ("CI/CD Gates: Where Binary Validation Meets the Pipeline").
> Coverage gaps **F1** and **E4** in
> `.agents/work/20260506_1211-pdf-governance-gap-analysis.md`.

## Summary

Two coordinated upgrades to the commit-time hook lifecycle in
`pdlc-quality-gates`:

1. **Provenance injection** — automatically attach a Work Order ID,
   agent identifier, and intent reference to commit messages produced
   by an agent.
2. **Blocking verify** — promote `pdlc-pre-commit-verify.py` from
   advisory-only to a tier-aware blocker so `strict` mode actually
   prevents commits when verification has not been run.

## Problem

The PDF makes commit-level provenance the atomic unit of audit:
*"One Work Order = One Agent Session = One Commit. Recording work
order, agent, and intent at the commit level links code changes to
process origins for accountability."*

Today this repo:

- Has no hook that injects a WO id or agent id into commit messages.
  Provenance is documented as an aspiration in
  `git-commit-governance.md` but never enforced at the data layer.
- Has `pdlc-pre-commit-verify.py` that *only emits a reminder* —
  the agent can ignore it and commit anyway. The PDF policy is
  "no merge without WO linkage + green required checks."

The two are tightly coupled: blocking verify without provenance
means you block commits but can't trace them; provenance without
blocking means you can trace commits that weren't verified.

## Personas

- **Agent Operator** committing work; the hook should make the right
  thing easy and the wrong thing impossible.
- **Reviewer** reading a PR who needs to find the WO, blueprint, and
  PRD that authorized the change.
- **Incident Responder** tracing a production incident back through
  the audit chain.

## Functional Requirements

### FR-1: Provenance trailer schema

Commits authored by an agent shall carry the following trailers
(git-trailer format, RFC-822-style):

```
Work-Order: WO-1234
Blueprint: BP-help-desk-ticketing-api
PRD: FEAT-help-desk-ticketing
Agent: cursor/composer-2-fast
Session: <session-id>
Co-Authored-By: PDLC-Agent <agent@pdlc.local>
```

`Work-Order` is required; `Blueprint`, `PRD`, `Session`, and
`Co-Authored-By` are required when known. `Agent` shall identify the
harness and model where available.

### FR-2: Auto-injection hook

A `prepare-commit-msg` (or harness-equivalent pre-commit) hook
shall:

- Read the active WO id from `.pdlc/active-wo` (a file written by
  `pdlc-work-order-execute` when work begins).
- Read agent / session metadata from environment variables exported
  by the harness (`CURSOR_SESSION_ID`, `FACTORY_SESSION_ID`, etc.).
- Inject the FR-1 trailers into the commit message if they are not
  already present.
- Never overwrite trailers the human typed manually.

### FR-3: Blocking verify

`pdlc-pre-commit-verify.py` shall be upgraded to:

- Look for a verification marker (`.pdlc/last-verify.json` written
  by the project's `verify` command) within the last 30 minutes for
  the staged file set.
- Decide based on `PDLC_HOOK_MODE`:
  - `strict` → deny commit if marker missing or stale.
  - `advisory` → ask the user (Cursor `permission: ask`).
  - `permissive` → emit reminder only (current behavior).
- The marker schema shall include the verify command, exit code,
  duration, and a hash of staged files at verify time. Stale-detection
  triggers when staged files have changed since the marker was
  written.

### FR-4: WO linkage required for non-trivial commits

In `strict` mode, the hook shall reject commits that have no
`Work-Order:` trailer *unless* one of the following is true:

- Commit affects only `.agents/work/`, `docs/`, or top-level
  config files (allow-list configurable).
- Commit message starts with `chore:`, `docs:`, `revert:` (allow-list
  configurable).
- The user passes `git commit --allow-empty-trailer` (escape hatch).

### FR-5: Reverse-traceability index

A skill `pdlc-provenance-trace` shall accept a commit SHA and walk
the trailer chain to produce a report:

```
commit abc123
  └─ Work-Order: WO-1234 → docs/pdlc/.../planner/WO-1234.md
       └─ Blueprint: BP-help-desk-ticketing-api → docs/pdlc/.../foundry/...
            └─ PRD: FEAT-help-desk-ticketing → docs/pdlc/.../requirements/...
                 └─ Discovery: persona/it-admin, competitive/servicenow-features
```

Dangling links (referenced WO not found, blueprint deleted, etc.)
shall be reported as drift.

### FR-6: Mode-aware messaging

When the hook denies or asks, the agent message shall:

- Tell the agent exactly what is missing (WO id, verify marker, or
  both).
- Suggest the corrective command (`pdlc-work-order-execute --resume`
  to restore an active WO, or `make verify` to refresh the marker).
- Include a one-line reference to the active hook mode and how to
  change it (`pdlc-hook-mode.sh`).

### FR-7: Harness compatibility

The provenance injection hook shall work for:

- **Cursor** — via `prepare-commit-msg` git hook installed by
  `template-install.sh`, since Cursor's hook surface does not
  include commit-msg events.
- **Droid / Factory** — via the harness's pre-commit-style hook
  surface where available; fallback to git hook.
- **Copilot** — via git hook.

Implementation shall reuse `lib/hook_helpers.py` for shared logic
where possible.

## Non-Functional Requirements

- **Performance:** Provenance injection shall add < 50 ms to commit
  time. Verify-marker check shall add < 100 ms.
- **Reliability:** A missing or malformed `.pdlc/active-wo` shall
  degrade to advisory behavior, never crash the commit.
- **Backwards compatibility:** Existing advisory behavior shall be
  preserved as the default for `permissive` and `advisory` modes;
  `strict` mode is opt-in.

## Acceptance Criteria

- [ ] Commits authored under an active WO carry `Work-Order:`,
      `Blueprint:`, `PRD:`, and `Agent:` trailers.
- [ ] `strict` mode blocks commit when WO trailer missing or verify
      marker stale; allow-list paths bypass cleanly.
- [ ] `advisory` mode prompts the user; `permissive` mode preserves
      current reminder-only behavior.
- [ ] `pdlc-provenance-trace` produces a multi-level report and
      flags dangling links.
- [ ] Hook runs across Cursor, Droid, and Copilot (manual test
      matrix in `lib/tests/`).
- [ ] Documentation updated in `pdlc-quality-gates/README.md`
      Hooks table and a new "Commit Provenance" section.
- [ ] Unit tests cover trailer injection, stale-marker detection,
      allow-list paths, and the `--allow-empty-trailer` escape
      hatch.

## Out of Scope

- Server-side enforcement (GitHub branch protection rule that
  rejects pushes without WO trailers) — out of scope for v1; the
  Definition of Done is the local hook. A follow-on FRD can specify
  server-side enforcement.
- Auto-detection of WO id from branch name — explicit
  `.pdlc/active-wo` is the source of truth; branch-name fallback
  can be added in v2.
- Rewriting historical commits to add trailers.

## Open Questions

- Which exact harness env-var contains a session id? Need spike for
  Cursor and Factory.
- Should `Agent:` trailer include the model name (e.g. `composer-2-fast`)
  or just the harness? Lean: both, with `harness/model` format,
  because PDF slide 73 specifically calls out "documented allowed
  models per activity" — the trailer becomes audit evidence for I1.
