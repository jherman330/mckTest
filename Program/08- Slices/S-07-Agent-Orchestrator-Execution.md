# S-07 — Agent Orchestrator: Work Orders + Execution

**Persona**: Agent Orchestrator (Senior Engineer, Tech Lead doing execution)
**Topic**: Caps 4-5 — Running atomic work order sessions and producing committed, tested code
**Use When**: First coaching session with a senior engineer taking the orchestrator role; after an agent produces drifted or incomplete output; when teams report agents going off-track mid-session
**Reading Time**: 8 minutes
**Presentation Time**: 30-35 minutes

---

## Who This Is For

For a Senior Engineer or Tech Lead who receives locked blueprints and is responsible for directing AI agents to execute them — producing working, tested, committed code through atomic work order sessions, one at a time.

---

## The One Thing They Need to Leave With

One work order. One agent session. One commit. Every time. If you're running more than one work order per session, you're not orchestrating — you're hoping.

---

## Content

### Your Position in the Loop

You receive blueprints from the Architect. You produce working code that passes the acceptance tests defined in those blueprints. Between receipt and delivery, you direct the agent.

Your job is not to write code. Your job is to:
1. Create a precise work order from the blueprint
2. Load a clean agent session with exactly the right context
3. Validate output against the blueprint's acceptance criteria
4. Commit what passes, reject what doesn't

What you don't do: make design decisions, extend scope, merge two work orders into one session because they seem related.

---

### What a Work Order Is

A work order is a single, atomic unit of agent execution. It specifies one piece of implementation — specific enough that the agent has no ambiguity about what to build, bounded enough that it can be completed in one session.

**Work order structure**:
```
Work Order: [Node Name] — [Specific Task]
Blueprint Reference: [path/to/blueprint.md]

Objective: [One sentence. What the agent will produce.]

Scope — Build This:
- [Item 1]
- [Item 2]
- [Item 3]

Scope — Do Not Build:
- [Out of scope item 1]
- [Out of scope item 2]

Acceptance Criteria:
- [Specific, testable condition 1]
- [Specific, testable condition 2]
- [Specific, testable condition 3]

Commit Message (use exactly):
[type]: [description]
```

**The explicit Out of Scope section is not optional.** Agents are helpful by default. Without a clear boundary, they will extend scope because it seems logical. Scope extension = context overrun = incomplete work order = broken downstream.

---

### The One Work Order Rule

One work order. One session. One commit.

This rule exists because of how agent context works. A context window is a finite resource. A complete work order — loading the blueprint, reading existing code, writing implementation, running tests — consumes significant context. Attempting two work orders in one session means the second starts with a degraded context, incomplete test results, and higher hallucination risk.

**What violates the rule**:
- "While we're in here, let's also add..." — restart a new session
- Stacking refactoring into an implementation session — separate work orders
- Running a spike and an implementation in the same session — separate sessions

**When you're tempted to break it**: note the additional work, create a new work order, and address it in the next session after committing the current one.

---

### The Session Protocol

**Start every session with a clean state**. Do not summarize and continue from a previous session. Agents carry no memory across sessions. A "continuing from last time" session begins with corrupted context — the agent's understanding of what was built is based on your summary, not on the actual codebase state. Read the codebase fresh.

**Session open sequence**:
1. State the work order explicitly (paste it in full)
2. Point the agent to the blueprint: "Read `docs/blueprints/<node>.md` before writing any code"
3. Point to relevant existing code only: "The auth service is at `src/auth/`. Read it. Don't read anything else yet."
4. Confirm understanding before coding: "Summarize what you're going to build and how, then wait for my go-ahead"

**The confirmation step prevents misalignment before code exists.** If the agent's summary doesn't match the work order, correct it before any code is written. Correcting direction after 200 lines of code costs more than 30 seconds of upfront alignment.

---

### Validating Output

When the agent presents output, validate against the blueprint — not against intuition, not against "does this look right."

**Validation checklist**:
- [ ] All acceptance tests from the blueprint's Gherkin section pass
- [ ] API endpoints match the blueprint's contract exactly (status codes, response shapes)
- [ ] Schema matches the blueprint (types, nullable/not-null, indexes)
- [ ] Failure modes handled as specified (no unhandled exceptions for documented failures)
- [ ] No scope creep — nothing built that wasn't in the work order

**When output fails validation**:
- If a specific test fails: show the agent the Gherkin scenario, ask it to fix
- If the agent diverges on a design decision: point to the blueprint, ask it to match
- If output is substantially wrong: close the session, restart clean, load the work order again

**Do not iterate on bad output indefinitely.** If three targeted corrections don't resolve the issue, the work order or blueprint has a gap. Flag it to the Architect before continuing.

---

### Commit Discipline

One commit per work order. The commit message is specified in the work order — use it exactly.

**What a clean commit looks like**:
```
feat(auth): add token validation endpoint

Implements POST /auth/validate per Blueprint Node: Auth
- Returns 200 + userId on valid token
- Returns 401 on expired or invalid token
- No database query on invalid token (auth service lookup only)

Acceptance tests: all 4 Gherkin scenarios pass
Work Order: WO-Auth-02
```

**Before committing**:
- All specified tests pass
- No tests regress from prior commits
- No debug code, no commented-out blocks, no TODO left by the agent
- Work order scope was respected (nothing extra)

**After committing**: close the session. Do not continue in the same session for the next work order. Open fresh.

---

### Drift Detection in Execution

Drift is the accumulation of decisions the agent made that weren't specified in the blueprint. It's often invisible until integration — when a node that looked fine in isolation breaks something it wasn't supposed to touch.

**Signs of drift during a session**:
- Agent asks a design question the blueprint should have answered → blueprint gap; stop and flag to Architect
- Agent proposes a different approach than the blueprint specifies → redirect to blueprint; do not evaluate the alternative
- Agent adds something "for completeness" not in the work order → it's out of scope; instruct the agent to remove it

**After-commit drift check**:
Run the Gherkin acceptance tests from the blueprint. If any fail post-merge, the work order is not complete and the commit should not count toward delivery. Reopen the work order.

---

## Presentation Outline

**Format**: Technical coaching session — slides + live work order exercise
**Delivery Time**: 30-35 minutes + live session
**Slide Count**: 8 slides

---

**Slide 1: Your Role in the PDLC Loop**
- Visual: Pipeline — Blueprint → Work Order → Agent Session → Validated Commit → Next Work Order
- Key line: "You don't write code. You direct, validate, and commit."
- Speaker note: "The most common orchestrator mistake is treating the agent like a collaborator and themselves like a co-author. The agent executes. You validate. Those are different jobs."

---

**Slide 2: What a Work Order Is**
- Visual: Work order structure (Objective, Scope — Build This, Scope — Do Not Build, Acceptance Criteria, Commit Message)
- Key callout: "The Out of Scope section is not optional. Without it, the agent extends."
- Speaker note: "Show a real work order from your stack. Blank templates don't build the right mental model."

---

**Slide 3: The One Work Order Rule**
- Visual: Single line — One WO → One Session → One Commit
- What violates it: "While we're in here..." / refactoring stacked into implementation / spike + implementation combined
- Key line: "Two work orders in one session means the second starts with a corrupted context."
- Speaker note: "This is the rule teams break first and regret most. The commit record tells the story — look for commits that touch 12 files when the work order specified 4."

---

**Slide 4: Session Protocol**
- Visual: Four-step sequence (State WO → Point to Blueprint → Scope Existing Code → Confirm Before Coding)
- Emphasis: "Confirmation step is mandatory. Correcting direction after 200 lines costs more than 30 seconds upfront."
- Speaker note: "The confirmation step is the most skipped step. It feels slow. It's the fastest thing you can do."

---

**Slide 5: Clean vs. Dirty Session Start**
- Visual: Two columns
  - Dirty: "Continue from last session — here's a summary of what we built..."
  - Clean: "Read blueprint at docs/blueprints/auth.md. Read src/auth/. Summarize what you're going to build. Wait for go-ahead."
- Key line: "Agents carry no memory. Summaries produce false context. Read fresh every time."
- Speaker note: "This is the Fresh Session Doctrine from Cap 5. The agent's 'memory' of the previous session is only as good as your summary — which is incomplete by definition."

---

**Slide 6: Validating Output**
- Visual: Validation checklist (Gherkin tests pass / API contracts match / Schema matches / Failure modes handled / No scope creep)
- Key point: Validate against the blueprint, not intuition
- Trigger for restart: "If three targeted corrections don't resolve it, the work order or blueprint has a gap."
- Speaker note: "The most common validation failure is checking 'does this work' instead of 'does this match the spec.' Both matter. Only the second one is your job."

---

**Slide 7: Commit Discipline**
- Visual: Example commit message (feat/fix/chore prefix, WO reference, acceptance test count)
- Before-commit checklist (tests pass, no regressions, no debug code, scope respected)
- After-commit rule: close the session
- Speaker note: "The commit is the unit of delivery. If the commit message doesn't reference the work order, you'll lose traceability in two weeks."

---

**Slide 8: Start Today**
- Exercise:
  - Take the smallest blueprint node not yet implemented
  - Write a work order for its first atomic piece (not the whole node — one piece)
  - Open a fresh session, run the session protocol, confirm before coding
  - Validate output against Gherkin criteria — pass/fail
  - Commit or flag the gap
- Speaker note: "The exercise works on real blueprints. If you don't have a locked blueprint to work from, that's the first problem to fix — not an orchestration problem."

---

## Related Playbook Docs

- [Cap-4-Work-Orders.md](../07-Playbook/02-Framework/Cap-4-Work-Orders.md) — Full work order guide with template and anti-patterns
- [Cap-5-Execution.md](../07-Playbook/02-Framework/Cap-5-Execution.md) — Full execution guide with Think/Do separation, Fresh Session Doctrine, Quality Dimensions
- [04-Work-Order-Guide.md](../07-Playbook/03-Implementation/04-Work-Order-Guide.md) — Step-by-step work order creation
- [05-Execution-Guide.md](../07-Playbook/03-Implementation/05-Execution-Guide.md) — Step-by-step session protocol
- [Cap-6-Sync.md](../07-Playbook/02-Framework/Cap-6-Sync.md) — Drift detection and sync gates

---

**Slice ID**: S-07
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous in sequence**: S-06 (Architect × Decomposition + Blueprints) — the blueprints this slice executes from
**Next in sequence**: S-08 (Internal Coach × Failure Modes) — what to watch for when execution goes wrong

**Gamma Presentation**: https://gamma.app/docs/5yq794tyi1uh4zf
