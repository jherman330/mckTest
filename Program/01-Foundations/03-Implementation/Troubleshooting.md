# Troubleshooting Common PDLC Issues

**TL;DR**: Solutions to common problems teams encounter. Check this first before escalating to coach.

**Reading Time**: 15 minutes

---

## Problem Categories

1. [Agent Hallucination](#agent-hallucination)
2. [Work Orders Too Big](#work-orders-too-big)
3. [Cross-Node Leakage](#cross-node-leakage)
4. [Drift Accumulation](#drift-accumulation)
5. [CI/CD Failures](#cicd-failures)
6. [Context Window Overload](#context-window-overload)

---

## Agent Hallucination

### **Symptoms**
- Agent adds features not in work order
- Agent makes assumptions not in blueprint
- Code doesn't match spec

### **Root Cause**
- Spec is ambiguous
- Work order is vague
- Agent's context is stale

### **Solution**

**Step 1**: Check the spec
```
Is the behavior explicitly described in the blueprint?
If no → Spec is incomplete. Update blueprint first.
```

**Step 2**: Be more explicit in work order
```
Don't write: "Add search functionality"
Write: "Add search: case-insensitive, max 100 results, shows 'No results' if empty"
```

**Step 3**: Fresh session
```
Start new Cursor session. Paste work order fresh.
```

---

## Work Orders Too Big

### **Symptoms**
- Work order takes > 1 hour
- Touches > 10 files
- Agent gets confused halfway through
- Multiple responsibilities in one work order

### **Root Cause**
- Work order wasn't decomposed enough
- Tried to do too much at once

### **Solution**

**Split the work order**:

**Before** (too big):
```
WO-123: Build user profile feature
- Create database table
- Build API endpoints (GET, PUT, DELETE)
- Build UI component
- Add routing
(Estimated: 4 hours, 12 files)
```

**After** (atomic):
```
WO-123: Create profiles table (15 min, 1 file)
WO-124: Add GET /profiles/:id API (30 min, 3 files)
WO-125: Add PUT /profiles/:id API (30 min, 3 files)
WO-126: Build profile UI component (40 min, 2 files)
WO-127: Add profile route (15 min, 1 file)
```

**Rule**: <7 files, <45 min per work order.

---

## Cross-Node Leakage

### **Symptoms**
- Can't build Node B without Node A's internals
- Changes in Node A break Node B
- Nodes share database tables directly

### **Root Cause**
- Decomposition failed independence test
- Nodes coupled via internals (not APIs)

### **Solution**

**Step 1**: Identify the leakage
```
Where does Node B depend on Node A's internals?
(Database tables, implementation details, internal state)
```

**Step 2**: Define public API
```
Node A should expose public API.
Node B should use only the public API.
```

**Example Fix**:

**Before** (leaky):
```
Node A: Writes to `users` table
Node B: Reads from `users` table directly
```

**After** (clean):
```
Node A: Exposes GET /api/users/:id
Node B: Calls GET /api/users/:id (doesn't touch database)
```

---

## Drift Accumulation

### **Symptoms**
- Code doesn't match blueprints
- Multiple "TBD" sections in specs
- No one knows which version is correct

### **Root Cause**
- Skipped sync after work orders
- Blueprints not updated when requirements changed

### **Solution**

**Step 1**: Stop new work
```
Don't start new work orders until drift is resolved.
```

**Step 2**: Reconcile drift
```
For each mismatch:
- Read blueprint
- Read code
- Decide: Is code right or blueprint right?
- Fix the wrong one
- Document why
```

**Step 3**: Re-lock
```
After fixing drift, mark blueprint as "locked" again.
```

**Prevention**: Sync after every 3-5 work orders.

---

## CI/CD Failures

### **Symptoms**
- Tests fail on CI but pass locally
- Linter fails on CI but passes locally
- Build fails on CI but works locally

### **Root Cause**
- Environment differences (local vs. CI)
- Missing dependencies
- Flaky tests

### **Solution**

**Step 1**: Reproduce locally
```bash
# Run exactly what CI runs
npm ci  # Clean install (not npm install)
npm test
npm run lint
```

**Step 2**: Fix environment issues
```
Check:
- Node version matches CI (.nvmrc file)
- Dependencies locked (package-lock.json committed)
- Environment variables set correctly
```

**Step 3**: Fix flaky tests
```
Flaky test = sometimes passes, sometimes fails.
Root cause: Test depends on timing, randomness, or external state.
Fix: Make test deterministic (mock time, seed random, isolate state).
```

---

## Context Window Overload

### **Symptoms**
- Agent forgets earlier instructions
- Agent contradicts itself
- Agent adds features you rejected earlier

### **Root Cause**
- Session too long (20+ messages)
- Agent's context window is full

### **Solution**

**Fresh session**:
```
Close Cursor, reopen.
Or type: "New work order. Forget everything from previous conversation."
```

**Best practice**: One session per work order.

---

## Quick Fixes Cheat Sheet

| Problem | Quick Fix |
|---------|-----------|
| Agent hallucinating | Make spec more explicit, fresh session |
| Work order too big | Split into <7 files, <45 min chunks |
| Cross-node leakage | Define public APIs, use contracts |
| Drift | Stop, reconcile, re-lock |
| CI failing | Reproduce locally, fix environment |
| Context overload | Fresh session per work order |
| Tests flaky | Make deterministic (mock, seed, isolate) |
| Spec ambiguous | Pass ambiguity test, resolve all TBDs |

---

## When to Escalate to Coach

Escalate if:
- Problem persists after trying solutions above
- Blocker affects multiple team members
- Fundamental decomposition issue (can't fix without redesign)
- CI/CD infrastructure issue (not code issue)

---

## Self-Help Checklist

Before escalating:
- [ ] Read relevant guide (Intent, Decomposition, Blueprints, etc.)
- [ ] Tried solutions in this troubleshooting guide
- [ ] Checked blueprint for completeness
- [ ] Verified work orders are atomic
- [ ] Ran tests locally
- [ ] Started fresh session

---

**Last Updated**: February 19, 2026
