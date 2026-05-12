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

## Think First, Then Do

The single most effective technique for improving agent output quality: separate analysis from implementation into two distinct prompts.

**Pre-production prompt (think)**: Ask the agent to read, analyze, and plan. Output is a document — not code.

```
Read this work order and blueprint section. Analyze what needs to be built.
List: (1) what you'll implement, (2) any assumptions you're making,
(3) any gaps you see in the spec. Do not write any code yet.
```

**Production prompt (do)**: Ask the agent to implement from the analysis document.

```
Re-read your analysis. Now implement exactly what you described.
Follow the blueprint. No additions not in the spec.
```

**Why this works**: Mixing analysis and implementation in one prompt produces shallow analysis and unfocused code. The agent tries to reason and build simultaneously. Separating them gives you a checkpoint — you review the analysis before a line of code is written.

**Coherence check**: After the think prompt, ask yourself: is the agent's understanding *Aligned* or *Drifting*? (See Glossary: Coherence Gradient.) Correct misalignment before the do prompt. Corrections at the analysis stage cost seconds. Corrections after implementation cost hours.

---

## Managing Context Windows (Fresh Session Doctrine)

**Agents have limited memory**. Long sessions cause drift.

**Best practice**: Fresh session per work order.

**Signs context window is full**:
- Agent forgets earlier instructions
- Agent contradicts itself
- Agent adds features you rejected earlier

**The doctrine**: When context fills, **start a fresh session and reload artifacts**. Do not ask the agent to "summarize the conversation so far" and continue in the same session.

Summarization is not a safe recovery strategy. It flattens behavioral constraints into prose, loses ordering of decisions, and corrupts the foundational guardrails. The agent continues generating plausible output — but it is no longer anchored to your specifications.

**Recovery protocol**:
1. Stop the current session.
2. Start a new session (CLAUDE.md / system prompt reloads automatically).
3. Paste: work order → relevant blueprint sections → any analysis documents from this session.
4. Verify the agent's understanding before continuing ("What are you about to build?").
5. Resume.

**Sessions are disposable. Artifacts are durable.** Everything worth preserving from a session should already be in a document — the work order, the blueprint, the analysis from your think prompt. If it's only in the conversation, it's already lost.

---

## Quality Dimensions: Reviewing Agent Output

Passing tests is necessary but not sufficient. Use these dimensions to review agent output before committing. Each work order type has a default threshold — flag anything below it.

| Dimension | What It Checks | Low Score Symptom |
|---|---|---|
| **Security Posture** | Vulnerability surface | SQL injection, hardcoded secrets, missing auth |
| **Test Coverage** | Paths exercised | Untested edge cases, missing regression tests |
| **Convention Adherence** | Project style match | Wrong patterns, inconsistent naming |
| **API Contract Fidelity** | Interface matches blueprint | Breaking changes, undocumented fields |
| **Error Handling** | Failure path coverage | Swallowed exceptions, bare catches |
| **Performance** | Efficiency under load | N+1 queries, unnecessary allocations |
| **Cognitive Complexity** | Readability | Deeply nested logic, god functions |

**Threshold by work order type**:

| Work Order Type | Priority Dimensions |
|---|---|
| REST API endpoint | Security Posture ✓✓, API Contract Fidelity ✓✓, Error Handling ✓✓ |
| Data pipeline | Performance ✓✓, Error Handling ✓✓, Test Coverage ✓ |
| Frontend component | Convention Adherence ✓✓, API Contract Fidelity ✓, Test Coverage ✓ |
| Auth / security feature | Security Posture ✓✓✓, Test Coverage ✓✓, Error Handling ✓✓ |

**Process**: Score the priority dimensions. Any below threshold → ask agent to revise that dimension specifically. Don't rewrite the whole output — fix the weak dimension and rescore.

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
