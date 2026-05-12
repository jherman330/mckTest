# How to Execute Work Orders with AI Agents

**TL;DR**: Direct Cursor/Claude Code to build from locked specs. Validate output, run tests, commit.

**Reading Time**: 15 minutes

---

## The Execution Workflow

```
1. Load work order + blueprint into Cursor
   ↓
2. Agent generates code
   ↓
3. Review output against spec
   ↓
4. Run tests
   ↓
5. If pass → Commit | If fail → Fix
   ↓
6. Start fresh session for next work order
```

---

## Step-by-Step

### **Step 1: Load the Work Order (2 minutes)**

**Open Cursor/Claude Code**, paste work order:

```
Execute this work order exactly as specified:

[Paste entire work order]

Relevant blueprint section:
[Paste API contract or schema from blueprint]

Rules:
- Follow the blueprint exactly
- Do not add features not in the spec
- Include tests for all acceptance criteria
- Use TypeScript strict mode
```

---

### **Step 2: Agent Generates Code (5-15 minutes)**

**Let the agent work.** It will:
- Generate implementation code
- Write tests
- Update relevant files

**Watch for**:
- Agent asking clarifying questions (spec might be incomplete)
- Agent adding unrequested features (reject them)
- Agent deviating from blueprint (redirect to spec)

---

### **Step 3: Review Output (5 minutes)**

**Check against blueprint**:
- [ ] Does code match the API contract?
- [ ] Are all acceptance criteria met?
- [ ] Did agent add anything not requested?
- [ ] Are tests included?

**If agent added unrequested features**:
```
Remove the [feature] you added. It's not in the work order.
Only implement what's specified.
```

---

### **Step 4: Run Tests (2 minutes)**

```bash
npm test
```

**If tests pass**: Move to Step 5.

**If tests fail**:
```
Tests are failing:
[Paste error]

Fix the implementation to match the acceptance criteria.
```

---

### **Step 5: Commit with Provenance (2 minutes)**

```bash
git add .
git commit -m "WO-123: Add GET /profiles/:id API

Implement profile retrieval endpoint with auth validation.

Work-Order: WO-123
Intent: PRD-12 (User Profile API)
Agent: Claude Sonnet 4.5 (Cursor)
Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"
git push
```

**One work order = one commit.** The Work-Order reference and agent attribution are required — not optional. See [Work Order Provenance](#work-order-provenance) below.

---

### **Step 6: Write Session Handoff Note, Then Reset**

Before closing the session, write a one-paragraph handoff note:

```
WO-123 complete: GET /profiles/:id API.

Files created:
- src/handlers/profile.ts — request handler with auth validation
- src/handlers/profile.test.ts — covers 200, 401, 404 responses

All pipeline checks pass. Next: WO-124 (PUT /profiles/:id).
```

**Then** close Cursor and start fresh for the next work order. Load: intent summary + blueprint + next scenario + handoff note + relevant files. Nothing else.

**Why**: The handoff note preserves what matters. Full conversation history accumulates context from decisions that may have changed, files that may have moved, and instructions that were specific to the last scenario.

---

## Managing Context Windows

**Agents have limited memory (~8K-32K tokens).**

**Signs context is full**:
- Agent forgets earlier instructions
- Agent contradicts itself
- Agent adds features you rejected

**Fix**: Start fresh session.

---

## Managing the Review Queue

Agents generate work orders faster than humans can review them. Left unmanaged, the review queue grows until reviewers feel pressure to approve quickly — and reviews become rubber-stamps.

**The rule: Maximum 3 work orders awaiting review at any time.**

When the queue hits 3, stop starting new sessions until reviews are complete.

**How to track it**:

```bash
# Create tracking labels (one-time setup)
gh label create "agent-generated" --color "7B2FBE"
gh label create "awaiting-review" --color "FBCA04"

# Check queue depth before starting a session
gh pr list --label "agent-generated,awaiting-review" --json number,title
```

**The rubber-stamp warning sign**: Reviews completing in under 5 minutes. A meaningful review of a work order — checking intent alignment, Blueprint compliance, code maintainability — takes at least 10–15 minutes. Consistently fast reviews mean queue pressure is overriding quality.

**Why 3**: Below 3, reviewers stay close to recent context and can review thoroughly. Above 3, reviews compress. The exact limit can be adjusted for your team's review capacity — but keep it low enough to be drainable in a single sitting.

---

## Work Order Provenance

Every agent-generated commit should carry a record of what work order drove it, which agent produced it, and which PRD authorized it.

**Why it matters**: Six months from now, when a deployment fails, you want to trace directly to the work order. Without provenance, post-mortems start with archaeology.

**Required commit fields for agent-generated work**:

```
feat: Add rate limiting middleware

Implement 429 responses for requests exceeding 100 req/min.

Work-Order: WO-123
Intent: PRD-45 (Search API Rate Limiting)
Agent: Claude Sonnet 4.5 (Cursor)
Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
```

**Minimum required**: `Work-Order` reference + `Agent` identity. The `Co-Authored-By` line is strongly recommended.

**Monthly audit**: Look at any rollbacks in the last 30 days. Provenance lets you ask: Were they from specific work order types? Specific agents? Specific prompt patterns? Use the data to improve templates.

---

## Work Order Session Checklist

Run this at the start and end of every session.

### Before Starting
- [ ] Pipeline is green (if red, restore first — no new work orders)
- [ ] Review queue is < 3 unreviewed work orders
- [ ] System Constraints loaded for this work order's domain
- [ ] Blueprint open with target scenario identified
- [ ] Session handoff note from prior work order loaded (if applicable)
- [ ] Context stripped to only what's needed for this scenario

### During the Session
- [ ] Agent is implementing exactly one scenario
- [ ] Agent writes acceptance tests before production code
- [ ] Agent flags missing context rather than guessing
- [ ] Agent does not modify files outside the work order scope

### Before Committing
- [ ] All pre-commit gates pass (lint, type check, secret scan, SAST)
- [ ] Tests pass and cover the scenario
- [ ] Code reviewed against Blueprint (not just "tests pass")
- [ ] Code reviewed against System Constraints
- [ ] Commit includes Work-Order reference and agent attribution

### After Committing
- [ ] Session handoff note written (scenario, files, pipeline status, what's next)
- [ ] Context reset before next session
- [ ] Review queue checked — if ≥ 3, review before starting next work order

---

## Common Mistakes

### ❌ **Letting Agents Decide ("I'll add pagination")**

**Fix**: "Check the blueprint. Does it mention pagination? No? Then don't add it."

### ❌ **Skipping the Handoff Note**

**Fix**: Write it before closing the session. 60 seconds now saves significant context confusion in the next session.

### ❌ **Long Sessions (20+ messages)**

**Fix**: Fresh session per work order. Use the handoff note to carry forward only what matters.

### ❌ **Not Validating Against Blueprint**

**Fix**: Always check code matches blueprint before committing.

### ❌ **Merging When Pipeline Is Red**

**Fix**: Red pipeline = restore only. No new work orders until green. See Rule 2 in [Cap-5-Execution.md](../02-Framework/Cap-5-Execution.md).

---

## Cursor Configuration

**`.cursorrules` file** (project root):

```markdown
# Project Rules for Agents

## General
- Follow blueprints and work orders exactly
- Do not add features not in the spec
- Include tests for all acceptance criteria
- Use TypeScript strict mode

## Code Style
- Use functional components (React)
- Prefer async/await over promises
- Use descriptive variable names

## Testing
- Jest for unit tests
- All new code must have tests
- Tests must pass before committing

## Security
- Never commit API keys or secrets
- Validate all user inputs
- Use prepared statements for SQL
```

---

## Next

Move to [06-Sync-Guide.md](06-Sync-Guide.md) to detect drift between specs and code.

---

**Last Updated**: February 19, 2026
