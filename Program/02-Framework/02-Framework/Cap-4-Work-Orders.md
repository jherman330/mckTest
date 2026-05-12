# Capability 4: Work Orders

**TL;DR**: Atomic tasks—1 commit, <7 files, <45 minutes. This is where execution speed shows up.

**Reading Time**: 12 minutes

---

## What It Is

**Work Orders** = Atomic tasks small enough to fit in an agent's context window.

**The atomicity rule**:
- 1 work order = 1 commit
- Touches < 7 files
- Takes < 45 minutes
- Has single responsibility

**Not this** (too big):
```
Work Order: Build user profile feature
- Create database table
- Build API endpoints
- Build UI component
- Write tests
(Estimated: 8 hours, 15 files)
```

**This** (atomic):
```
Work Order 1: Create profiles table schema (20 min, 1 file)
Work Order 2: Add GET /profiles/:id API (30 min, 3 files)
Work Order 3: Add PUT /profiles/:id API (25 min, 3 files)
Work Order 4: Build profile UI component (35 min, 2 files)
Work Order 5: Add profile page route (15 min, 1 file)
```

---

## Why It Matters

**Big work orders → Agent loses track → Hallucination → Rework.**

**Atomic work orders → Agent stays focused → Code works → Ship confidently.**

**Context window limit**: Agents (Claude, GPT) have limited memory. Keep work orders small enough to fit.

---

## The Atomicity Test

| Question | Good Answer |
|----------|------------|
| How many commits? | Exactly one |
| How many concerns? | Exactly one |
| If it fails halfway? | Clean rollback |
| Can it be regenerated? | Yes, without losing design |

---

## Work Order Template

```markdown
## WO-XXX: [Title]

### Objective
[One sentence describing what this work order does]

### Scope
Files to modify: [list]
Files NOT to modify: [everything else]

### Acceptance Criteria
- [ ] [Specific, testable criterion]
- [ ] [Another criterion]

### Dependencies
- Requires: [WO-YYY must be complete first]
- Blocks: [WO-ZZZ can't start until this is done]

### Estimated Time
[20-45 minutes]
```

---

## The Natural Boundary for a Work Order

The clearest atomic boundary for a work order is **one Blueprint acceptance test scenario**.

This is how Cap 3 (Blueprints) and Cap 4 (Work Orders) connect. Your Blueprint defines all the acceptance test scenarios for a feature. Each scenario becomes one work order.

**Why scenarios are the right boundary**:
- Small enough to fit cleanly in an agent's working context
- Produces one verifiable outcome
- Can be sequenced — each work order builds on what the previous one established
- Large enough to be meaningful — it delivers observable behavior, not just internal plumbing

**Sequencing matters**: Before starting the first work order for a feature, enumerate all scenarios in the Blueprint and decide their order. Scenario 3 often depends on data structures that Scenario 1 established. Getting the order wrong means rework.

**Example** — Rate limiting on a search API. Blueprint has four acceptance scenarios:
1. Request within limit → 200 response with quota headers
2. Request exceeding limit → 429 response with Retry-After header
3. Window resets at expiry → counter clears and quota header updates
4. Unauthenticated requests → bypass rate limiting entirely

Four scenarios = four work orders. Each is one commit. The next session only starts after the previous scenario's tests pass and commit is clean.

---

## The Session Handoff Note

When a work order session completes, write a one-paragraph summary before resetting context. This is what the next session loads — not the full conversation history.

**What goes in a handoff note**:
- Which scenario was completed
- Files created or modified
- Tests added and what they verify
- Pipeline status
- What's next

**What does NOT go in it**:
- Full conversation history
- Rationale for implementation decisions (that belongs in commit messages)
- Unimplemented scenarios (those are already in the Blueprint)

**Example**:
```
Work Order 1 complete: Scenario 1 (request within limit returns 200 with quota headers).

Files created:
- src/redis.ts — Redis client with connection pooling
- src/middleware/rate-limit.ts — middleware checking request count, adding X-RateLimit headers

Tests added:
- src/middleware/rate-limit.test.ts — covers Scenario 1 only

All pipeline checks pass. Next: Scenario 2 (429 response when limit exceeded).
```

The next session loads: Intent summary (2 sentences) + Blueprint + next scenario + relevant files + this handoff note. Nothing else.

---

## Anti-Patterns

### ❌ **Work Orders with Multiple Responsibilities**

**Fix**: One work order = one responsibility. Split multi-concern work orders.

### ❌ **Embedded Design Decisions**

**Fix**: Design decisions go in blueprints, not work orders.

### ❌ **Unclear Dependencies**

**Fix**: Explicitly state which work orders must complete first.

### ❌ **Carrying Full Conversation History Between Sessions**

**What it looks like**: Starting the next work order session by continuing the previous chat, or loading the full prior conversation as context.

**Why it fails**: Context from the previous session is mostly irrelevant to the next scenario. It fills the context window with noise, causes agents to reference decisions that may have changed, and slows performance.

**Fix**: Write a session handoff note at the end of each session. Start the next session fresh with: intent + blueprint + next scenario + handoff note + relevant files only.

---

## Exit Criteria

- [ ] **Work orders are atomic** (1 commit, <7 files, <45 min)
- [ ] **Acceptance criteria clear and testable**
- [ ] **Dependencies explicit**
- [ ] **Work orders can be regenerated safely**

**Test**: Execute 5 work orders. At least 4 should complete in <45 minutes.

---

## Next

Move to [Cap-5-Execution.md](Cap-5-Execution.md) to execute work orders with AI agents.

---

**Last Updated**: February 19, 2026
