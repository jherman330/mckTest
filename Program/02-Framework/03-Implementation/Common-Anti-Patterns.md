# Common PDLC Anti-Patterns and How to Avoid Them

**TL;DR**: Patterns that kill PDLC adoption. Recognize them early, fix them fast.

**Reading Time**: 15 minutes

---

## Anti-Pattern Categories

1. [Spec Anti-Patterns](#spec-anti-patterns)
2. [Decomposition Anti-Patterns](#decomposition-anti-patterns)
3. [Execution Anti-Patterns](#execution-anti-patterns)
4. [Cultural Anti-Patterns](#cultural-anti-patterns)

---

## Spec Anti-Patterns

### ❌ **"We'll Figure It Out Later" (Deferred Decisions)**

**What it looks like**:
- Blueprint has "TBD" sections
- "We'll decide error handling during implementation"
- Locking specs with unresolved ambiguities

**Why it fails**: Agent guesses → Wrong guesses → Rework.

**Fix**: Resolve all TBDs before locking. If uncertain, prototype first.

---

### ❌ **"Make It User-Friendly" (Vague Requirements)**

**What it looks like**:
- "Add an intuitive dashboard"
- "Improve the UX"
- No specific behaviors defined

**Why it fails**: Agent hallucinates what "user-friendly" means.

**Fix**: Describe specific behaviors. "User can filter by date. Default = last 30 days."

---

### ❌ **"Use React" (Solution Constraints in Specs)**

**What it looks like**:
- PRD dictates tech stack
- "Build this using Redux and TypeScript"

**Why it fails**: Spec describes **how**, not **what**.

**Fix**: Describe **what** to build. Let engineers decide **how**.

---

## Decomposition Anti-Patterns

### ❌ **"Everything Depends on Everything" (Leaky Nodes)**

**What it looks like**:
- Node A reads Node B's database tables
- Node C depends on Node A's internal caching strategy

**Why it fails**: Can't parallelize. Changes break everything.

**Fix**: Nodes communicate only via public APIs.

---

### ❌ **"Build Features Before Foundations" (Wrong Order)**

**What it looks like**:
- Start building UI before API exists
- Build reporting before database schema is locked

**Why it fails**: Features make assumptions about foundations that turn out wrong.

**Fix**: Build foundational nodes first. Lock their APIs. Then build features.

---

## Execution Anti-Patterns

### ❌ **"The Agent Knows Best" (Letting Agents Decide)**

**What it looks like**:
- Agent: "I'll add pagination"
- You: "OK" (didn't check spec)

**Why it fails**: Drift. Agent added feature not in spec.

**Fix**: Every decision traces to blueprint or work order. If neither, stop and ask.

---

### ❌ **"Accept All" (No Output Validation)**

**What it looks like**:
- Agent generates code
- You click "Accept All" without reviewing

**Why it fails**: Agent might have hallucinated, broken tests, or violated blueprint.

**Fix**: Review every change against blueprint before accepting.

---

### ❌ **"Marathon Sessions" (Context Overload)**

**What it looks like**:
- Single Cursor session for 5+ work orders
- Agent forgets earlier instructions

**Why it fails**: Context window fills → Agent drifts.

**Fix**: Fresh session per work order.

---

## Cultural Anti-Patterns

### ❌ **"Checkbox Dojo" (Fake Learning)**

**What it looks like**:
- Team attends Dojo but doesn't change behavior
- Capability assessment is rubber-stamped
- "We passed!" but team still struggles

**Why it fails**: Learning is theater, not real.

**Fix**: Rigorous assessments. Teams must demonstrate mastery.

---

### ❌ **"Skip the Guardrails to Move Faster" (Reckless Speed)**

**What it looks like**:
- `git commit --no-verify` (bypass hooks)
- "Tests are failing but we need to ship"

**Why it fails**: Technical debt accumulates fast.

**Fix**: Guardrails are non-negotiable. Fix tests, then commit.

---

### ❌ **"PDLC = Tools" (Forgetting Capabilities)**

**What it looks like**:
- "We bought Cursor, so we're AI-native"
- No training, no coaching, just tools

**Why it fails**: Tools without capabilities = expensive hallucination machines.

**Fix**: PDLC is about capabilities, not tools. Invest in learning.

---

## Agent-Specific Anti-Patterns

These patterns emerge specifically when teams scale AI agent usage. They don't show up in early sessions — they accumulate gradually.

---

### ❌ **Review Queue Pileup (Uncontrolled Agent Velocity)**

**What it looks like**:
- 10+ agent-generated PRs awaiting review
- Reviewers feel pressure to approve quickly
- Reviews drop below 5 minutes each
- Drift, architectural violations, and intent misalignment slip through

**Why it happens**: Agent sessions keep starting while reviews pile up. Orchestrators prioritize generating over reviewing because generating feels productive.

**Why it fails**: The review step is the last human checkpoint before code ships. When it becomes a rubber-stamp, the entire intent-to-code chain loses its verification. The pipeline catches mechanical errors — it cannot catch "this solves the wrong problem" or "this violates our architecture."

**Fix**: WIP limit of 3 unreviewed work orders. When the queue hits 3, stop generating. Review. Then continue.

**See**: [05-Execution-Guide.md — Managing the Review Queue](05-Execution-Guide.md)

---

### ❌ **Ghost Commits (Missing Work Order Provenance)**

**What it looks like**:
- Agent-generated commits look identical to human commits
- No work order reference, no agent attribution
- When a deployment breaks, the trace-back requires reading code diffs to piece together context

**Why it happens**: Provenance isn't in the commit template. It's treated as optional. Teams are in a hurry.

**Why it fails**: When a deployment fails at 3am, you want to immediately know which work order caused it, which agent generated it, and which PRD authorized it. Without provenance, every post-mortem starts with archaeology instead of root cause analysis.

**Fix**: Git commit template with required Work-Order and Agent fields. Set it up once in Tool-Setup-Guide; it prevents this permanently.

**See**: [05-Execution-Guide.md — Work Order Provenance](05-Execution-Guide.md)

---

### ❌ **Green Tests, Wrong Solution (False Pipeline Confidence)**

**What it looks like**:
- All tests pass
- Pipeline is green
- Work order merged without Agent Orchestrator review
- Three weeks later: the code is architecturally wrong, solves the wrong problem, or is unmaintainable

**Why it happens**: "Tests pass" is conflated with "correct." Agents are very good at making tests pass. They are not good at knowing whether the tests are asking the right questions.

**Why it fails**: Tests verify that code does what the tests say. They cannot verify that the tests are testing the right thing, that the architecture matches the Blueprint, or that the team can maintain this in six months.

**Fix**: Human review is non-negotiable, even when tests pass. The review checks three things the pipeline cannot: intent alignment (does this match the PRD?), architectural fitness (does this match the Blueprint?), maintainability (can the team work with this in six months?).

**See**: [Cap-5-Execution.md — Rule 1: Agents Don't Ship Their Own Work](../02-Framework/Cap-5-Execution.md)

---

### ❌ **Stale Templates (Unversioned Agent Configuration)**

**What it looks like**:
- `.cursorrules` file hasn't changed in months but the stack has
- Work order template references a deprecated tool or pattern
- Agents are consistently misinterpreting the same section of every work order

**Why it happens**: Agent configuration is treated as set-and-forget. Teams update the codebase but forget the files that configure how agents work on it.

**Why it fails**: Agent configuration files shape every session. Stale rules produce subtly wrong outputs session after session, accumulating incorrectness that nobody traces back to the source.

**Fix**: Version-control all agent configuration in `/team-config/`. Review on the same cadence as CI/CD changes. Update immediately when any agent session requires the same correction twice.

**See**: [Agentic-Maintenance-Practices.md — Practice 1: Version-Control Your Configuration](Agentic-Maintenance-Practices.md)

---

## How to Recognize You're in an Anti-Pattern

**Warning signs**:
- Rework is common (>20% of work is redoing previous work)
- Agents hallucinate frequently
- Drift accumulates faster than you can fix it
- Teams resist PDLC ("This is slowing us down")
- Work orders routinely take >1 hour

---

## Recovery Plan

**If you're in an anti-pattern**:

**Step 1: Stop**
- Don't start new work orders until anti-pattern is fixed

**Step 2: Diagnose**
- Which anti-pattern?
- How widespread?

**Step 3: Fix**
- Follow the "Fix" for that anti-pattern
- Update templates/processes to prevent recurrence

**Step 4: Resume**
- Restart with corrected approach
- Monitor for regression

---

**Last Updated**: February 19, 2026
