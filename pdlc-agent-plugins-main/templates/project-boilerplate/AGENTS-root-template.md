# {{PROJECT_NAME}}

<!-- CUSTOMIZE: One-line description of what this project does and who it serves. -->

This project uses the **PDLC Focus Model**: one human–agent pair carries work from intent through implementation. Artifacts are coherence checkpoints so a fresh session can realign without hidden context.

---

## Directory Structure

<!-- CUSTOMIZE: Adjust paths to match your repository layout. -->

```
{{PROJECT_NAME}}/
├── AGENTS.md                 # project-level agent guardrails (this file)
├── .github/
│   ├── workflows/            # CI from template bundle (quality-gate, coverage, etc.)
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
├── src/                      # application source (rename if your layout differs)
├── tests/                    # automated tests (rename if your layout differs)
└── docs/                     # ADRs, reviews, runbooks
    └── reviews/              # phase gate outputs (e.g. pdlc-principal-engineer-review)
```

<!-- CUSTOMIZE: Replace src/, tests/, and docs/ with your real top-level directories; add language-specific folders (e.g. packages/, infra/) as needed. -->

Optional **pattern overlays** (`web-app`, `agentic-ai`, `data-platform`) merge stack-specific workflows and documentation on top of this base.

---

## Core Commands

<!-- CUSTOMIZE: Replace every command with your real build, test, lint, and verify entrypoints. Agents should run these verbatim. -->

```bash
# <!-- e.g. npm run dev / uv run ... -->
# <!-- e.g. npm run build -->
# <!-- e.g. npm run typecheck or mypy . -->
# <!-- e.g. npm run lint / ruff check -->
# <!-- e.g. npm run test / pytest -->
# <!-- e.g. npm run test:e2e -->
# <!-- e.g. npm run verify — single command that must pass before commit -->
```

If nothing is filled in, the agent has no grounded way to prove the tree is green. Keep one **verify** command that matches your pre-commit or CI gate.

---

## Focus Model Essentials

- **Human** owns decisions; **agent** owns analysis, execution, and surfacing gaps.
- **Coherence gate:** Would a brand-new session stay aligned using only the latest artifacts and this file?
- **Capabilities (order matters):** guardrails, intent, decomposition, blueprints, work orders, execution, sync. Cap 0 failure (broken pipeline, hook failures) blocks new feature work until green.

### Maker–checker

Agent-opened changes need human review before merge. Do not self-merge, force-push to shared default branches, or bypass failing checks.

### Work order shape

One work order ≈ one commit, small blast radius, single responsibility, includes tests where code changed, and ends with the **verify** command passing.

### Session handoff

Before ending a session that delivered code, leave enough context for the next session or reviewer:

- Identifier for the work (WO id, ticket, or branch) and what was completed versus deferred.
- Files touched and new/updated tests; result of **verify** (pass/fail, command used).
- Open risks, assumptions, and explicit follow-ups.

Prefer a fresh session per work order or major stage boundary; avoid "summary only" handoffs that drop guardrails.

---

## Testing

<!-- CUSTOMIZE: Name your frameworks, directories, and naming conventions. -->

- Every change that affects behavior ships with tests at the appropriate layer unless explicitly documented as docs-only or config-only with rationale.
- Prefer red–green–refactor: failing test first when adding behavior.
- Keep tests deterministic: no flaky clocks, network, or shared mutable global state unless isolated.
- **Regression:** full unit/integration suite (and acceptance suite if your project uses one) must pass locally via your **verify** command before commit.
- Align scenario text and identifiers with blueprints, requirements, tickets, or work orders your team uses.

### Layering (adjust to your stack)

<!-- CUSTOMIZE: Map layers to your tools, e.g. unit vs component vs integration vs E2E. -->

| Layer | Typical scope | When to run |
|-------|-----------------|-------------|
| Fast unit | Pure logic, small modules | Every commit / verify |
| Integration | DB, HTTP, queues, multi-module | Every commit / verify |
| Acceptance / E2E | Critical user paths | CI and/or verify |

---

## Phase Completion Gate

Phases are planning boundaries (e.g. a milestone, epic, or Planner phase). **Transition rule:** no new phase work until the gate below is satisfied for the phase you are leaving.

When a **phase** of planned work is complete (all committed, pipeline green), run phase-close reviews before starting the next phase:

1. Run **`pdlc-test-review`** on tests touched in the phase; fix P1/P2 findings.
2. Run **`pdlc-principal-engineer-review`**; store the report under `docs/reviews/` (or your chosen location).
3. Remediate blocking P1 items; document intentional deferrals.
4. Write a short handoff note: work completed, test delta, review outcomes, and what starts the next phase.

Optional supporting skills during execution (not a substitute for the two reviews above): `pdlc-bdd` (review mode), `pdlc-acceptance-gate`, `pdlc-mutation-testing`, `pdlc-contract-testing`, `pdlc-sync-check` — use when the phase's risk profile warrants them.

If phase boundaries are ambiguous, confirm with the human owner before closing the gate.

---

## Sync and Drift

After material changes, ask whether code, tests, and specs still match. Use **`pdlc-sync-check`** when drift is suspected. Never leave known mismatch unowned: either update the spec or the implementation and record why.

---

## Vocabulary

PDLC documentation has two primary artifact types, each with a paired synonym (names trace to the 8090 Software Factory training):

| Artifact type | Synonym pair |
|---------------|--------------|
| The "what & why" — problem, acceptance criteria, constraints | `requirements` ≡ `refinery` |
| The "how" — technical design, component interactions, implementation approach | `foundry` ≡ `blueprints` |

<!-- CUSTOMIZE: pick one on-disk directory name per pair (e.g. `docs/pdlc/.../requirements/` and `docs/pdlc/.../foundry/`, or `refinery/` and `blueprints/`) and use it consistently. Hooks and scanners walk the on-disk name, not the synonym. -->

When working alongside `pdlc-foundation-starter`, treat its `software-factory/blueprints/<x>.md` files as the same artifact type as your project's blueprints — just generated rather than authored.

---

## Task Management

### When to Plan

- **3+ steps or touches 2+ files**: Write a plan to `.agents/work/todo-<session_uuid>.md` before starting, substituting `<session_uuid>` with the current session's ID.
- **Single-file, linear task**: Use inline task tracking (e.g. TodoWrite). No written plan needed.

### Plan Format (`.agents/work/todo-<session_uuid>.md`)

1. **Goal** — one sentence, what "done" looks like.
2. **Steps** — ordered, each step is a single testable action.
3. **Risks** — what could go wrong, what you're unsure about.
4. **Open questions** — things to ask the human before proceeding.

Update the plan as steps complete. If the plan becomes wrong mid-execution, stop and revise — don't keep executing a stale plan.

---

## Multi-Agent

One task per sub-agent. Sub-agents read context independently (no inheritance).

### When to Spawn a Sub-agent

| Situation | Action |
|-----------|--------|
| Task requires reading 3+ unrelated files/services to answer a question | Spawn parallel research agents |
| Two workstreams have no data dependency (e.g., backend fix + frontend fix) | Spawn parallel implementation agents |
| You need to explore multiple alternative approaches | Spawn one agent per approach, compare results |
| Task is a single file edit or linear investigation | Do it yourself — sub-agent overhead isn't worth it |

### Sub-agent Contracts

- Give each sub-agent a **specific deliverable** (not "look into X").
- Tell it what format to return results in.
- Each sub-agent should receive all context it needs; don't assume it can see the parent's state.

---

## Solution Originality

When a previous attempt fails or is rejected, treat the failure as a constraint, not a setback. The next attempt MUST differ structurally, not cosmetically.

### Divergence Checklist

Before proposing a retry, verify at least ONE of these changed:

- **Different abstraction layer** — if the last attempt was in the router, try the service layer; if it was application code, consider infrastructure (config, middleware, schema).
- **Different data flow direction** — push instead of pull, event-driven instead of request/response, lazy instead of eager.
- **Different failure boundary** — if the last fix handled the error at the call site, try preventing the error at the source.
- **Removed moving parts** — if the last approach added complexity, try deleting something instead.

### Anti-Patterns

- Same approach with different parameter values (timeout 30→60 is not a new solution).
- Same approach with added logging/retries (that's papering over it).
- Copying a pattern from a different service without understanding why it works there.

---

## Conflict Resolution

When guidance conflicts across rules, skills, hooks, or reference files:

1. Higher severity overrides lower (CRITICAL > MEDIUM > LOW).
2. More specific overrides more general.
3. Project-specific overrides generic/global.
4. Document the resolution reason so the next session understands the choice.

---

## Stack and Conventions

<!-- CUSTOMIZE: Languages, frameworks, package manager, deployment target. -->

<!-- CUSTOMIZE: Link or summarize house style. -->

## Commits and PRs

<!-- CUSTOMIZE: Ticket prefix, conventional commits, or internal WO format. -->

- Keep commits scoped to a single work order or logical change set.
- PR description should state intent, list test evidence (commands run), and call out any spec or migration updates.
- Use `.github/PULL_REQUEST_TEMPLATE.md` and issue templates from the bundle if they fit your process.
