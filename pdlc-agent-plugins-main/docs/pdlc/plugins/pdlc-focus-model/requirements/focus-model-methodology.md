# Focus Model Methodology

## Problem

Focus Model guidance was previously embedded inside domain-specific plugins,
which blurred ownership and made cross-plugin updates difficult.

## Requirement

Create a shared methodology plugin that owns think/do separation, coherence
pipeline guidance, and context recovery behavior.

## Acceptance Criteria

1. A standalone `pdlc-focus-model` plugin exists with canonical skill content.
2. Domain plugins reference `pdlc-focus-model` instead of duplicating the
   methodology.
3. The plugin includes supporting references for primer concepts and templates.
4. Session continuity is maintained via `handoff.md`: agents MUST read
   `handoff.md` on session start (if it exists) and write `handoff.md` on
   session end. The handoff document MUST include: what was worked on,
   what was completed, key decisions made, and files modified.
