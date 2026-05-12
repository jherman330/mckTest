# Capability 5: Execution

**TL;DR**: Direct AI agents (Cursor, Claude Code) to build from locked specs. Agents execute intent—they don't create it.

**Reading Time**: 12 minutes

---

## What It Is

**Execution** = Using AI agents to write code from locked work orders and blueprints.

**Your role** (Agent Orchestrator):
- Paste work order + blueprint into Cursor/Claude
- Review agent output against spec
- Accept or reject changes
- Commit when tests pass

**Agent's role**:
- Generate code from spec
- Write tests alongside code
- Follow blueprint architecture

**Not this** (agent decides):
```
Agent: "I'll add pagination because it seems useful"
You: "OK" (didn't check the spec)
Result: Drift. Pagination wasn't in the spec.
```

**This** (you decide):
```
Agent: "Should I add pagination?"
You: "Check the blueprint. Does it mention pagination?" (No.)
Agent: "Then no pagination. Build exactly what's spec'd."
```

---

## Why It Matters

**Agents are fast at code, bad at decisions.**

If you let agents make design decisions → Drift → Rework.

If you anchor agents to specs → Code matches intent → Ship confidently.

---

## The Anchor Principle

**Every decision during execution must trace to**:
1. The locked work order, OR
2. The locked blueprint

**If it's neither → Stop and ask.**

---

## How to Use Cursor/Claude Code

### **Step 1: Load the Work Order**

Paste the work order + relevant blueprint sections into Cursor.

**Example prompt**:
```
Build this work order exactly as spec'd:

[Paste work order #]

Relevant blueprint is tied to work order:

Follow the blueprint. Do not add features not in the spec.
```

---

### **Step 2: Review Agent Output**

**Check**:
- Does code match the spec?
- Are tests included?
- Did agent add anything not requested?

**If agent added unrequested features**: Reject them.

**If agent missed something in spec**: Ask agent to add it.

---

### **Step 3: Run Tests**

```bash
npm test
```

**If tests pass**: Commit.

**If tests fail**: Ask agent to fix.

---

### **Step 4: Commit**

One work order = one commit.

```bash
git add .
git commit -m "WO-123: Add GET /profiles/:id API"
```

---

## Managing Context Windows

**Agents have limited memory**. Long sessions cause drift.

**Best practice**: Fresh session per work order.

**Signs context window is full**:
- Agent forgets earlier instructions
- Agent contradicts itself
- Agent adds features you rejected earlier

**Fix**: Start a new session. Paste the work order fresh.

---

## Two Rules That Are Not Negotiable

### Rule 1: Agents Don't Ship Their Own Work

The Agent Orchestrator reviews and approves every work order before it merges. Always. No exceptions.

This is not about distrust — it's about the structure of the PDLC model. Agents implement. Humans decide. The moment an agent starts promoting its own changes without human review, the intent-to-code chain loses its checkpoint. Intent drift follows quietly.

**What this means in practice**:
- Every agent-generated work order requires a PR or explicit review step before merge
- The Agent Orchestrator confirms: Does this match the Blueprint? Does this match the Intent?
- Passing tests is a necessary condition, not a sufficient one — tests prove mechanical correctness, not intent alignment

### Rule 2: Red Pipeline = No New Work Orders

If the build is broken, the only valid work is restoring it.

When the pipeline is red:
- Stop starting new work orders immediately
- Direct the agent to fix only the failing tests or broken build
- Do not add new features during a restore session
- Do not merge unrelated work orders while the pipeline is broken

**Why**: A broken pipeline means your automated truth is broken. Adding new work orders on top of a broken foundation creates compounding failures — each new commit makes the root cause harder to isolate.

**In practice**: At the start of every work order session, check pipeline status. If red, the session objective is "restore green," not "implement the next scenario."

---

## Anti-Patterns

### ❌ **Letting Agents Make Design Decisions**

**Fix**: Design is in blueprints. Agents execute, not design.

### ❌ **Accepting Out-of-Scope "Improvements"**

**Fix**: Reject features not in the spec. Add them to backlog if valuable.

### ❌ **Long Sessions Causing Drift**

**Fix**: Fresh session per work order. Write a session handoff note before resetting.

### ❌ **Not Validating Against Blueprints**

**Fix**: Always check code against blueprint before committing.

### ❌ **Skipping Review Because Tests Pass**

**What it looks like**: Agent output passes all tests, so it merges without an Agent Orchestrator review.

**Why it fails**: Tests verify that the code does what the tests say. They cannot verify the tests are asking the right questions, that the architecture matches the Blueprint, or that the team can maintain this in six months.

**Fix**: Human review is non-negotiable, even when tests pass. Review checks what the pipeline cannot: intent alignment, architectural fitness, maintainability.

---

## Exit Criteria

- [ ] **Agents execute from locked specs**
- [ ] **Teams validate output against blueprints**
- [ ] **Context windows managed** (fresh sessions per work order)
- [ ] **Agents generate passing code 80%+ of the time**

**Test**: Execute 5 work orders. At least 4 should pass tests first try.

---

## Next

Move to [Cap-6-Sync.md](Cap-6-Sync.md) to detect drift between specs and reality.

---

**Last Updated**: February 19, 2026
