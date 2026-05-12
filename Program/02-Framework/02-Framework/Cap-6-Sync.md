# Capability 6: Sync

**TL;DR**: Detect when code drifts from specs. Without this, the factory lies to itself—specs say one thing, code does another.

**Reading Time**: 12 minutes

![Sync Capability](../images/pdlc-sync-capability.png)

---

## What It Is

**Sync** = Ensuring artifacts (blueprints, work orders) match reality (code).

**The drift problem**:
- Blueprint says: "Email is required"
- Code built: "Email is optional"
- You didn't notice until QA found it

**Sync fixes this**: Automated tools detect the mismatch before it ships.

---

## Why It Matters

**Drift is silent and expensive**:
- Specs say one thing
- Code does another
- No one notices until production breaks

**Sync catches drift early**:
- Blueprint says X
- Code does Y
- Alert fires before merge

**The ROI**: Catch drift before QA = 10x cheaper than catching in production.

---

## The Drift Question

After each work order: **"Does the code match the blueprint?"**

| If Code Is Right | If Blueprint Is Right |
|------------------|----------------------|
| Update blueprint | Update code |
| Document why | Document why |
| Re-lock | Re-lock |

**Never**: Leave drift unresolved.

---

## How to Sync

### **Manual Sync (Week 1-2)**

**After each work order batch**:
1. Read the blueprint
2. Read the code
3. Check: Do they match?
4. If no → Fix code or update blueprint

**Example**:
- Blueprint says: "Email is required"
- Code makes email optional
- Fix: Update code to require email, OR update blueprint if requirements changed

---

### **Automated Sync (8090 Software Factory)**

**Sync (8090 Software Factory)** detects drift automatically.

**How it works**:
1. Scans code
2. Compares to locked blueprints
3. Alerts when mismatch detected

**Example alert**:
```
Drift detected:
Blueprint: profiles.email is required
Code: profiles.email is nullable

Action needed: Update code or update blueprint
```

---

## Sync Checklist

After each work order batch:
- [ ] Blueprints match implementation
- [ ] Work orders marked complete
- [ ] Database migrations match schema docs
- [ ] No orphaned assumptions

---

## Anti-Patterns

### ❌ **Skipping Sync ("We'll do it later")**

**Fix**: Sync after every work order batch. Drift accumulates fast.

### ❌ **Artifacts Don't Match Reality**

**Fix**: One source of truth. If code changed, update blueprint. If blueprint is right, update code.

### ❌ **Undocumented Drift**

**Fix**: Document why drift was introduced. ("Email made optional per customer request 2024-02-15.")

---

## Exit Criteria

- [ ] **Drift detected automatically**
- [ ] **Teams reconcile drift** (update code or spec, re-lock)
- [ ] **Single source of truth maintained**
- [ ] **No orphaned assumptions**

**Test**: Introduce intentional drift. Does team detect and fix within 1 day?

---

## The Bottom Line

**Cap 6 closes the loop.**

Without Sync, specs drift from reality and no one notices.

With Sync, artifacts always match code.

**Congratulations**: If you've mastered Cap 0-6, you can run the full PDLC loop independently.

---

## Next Steps

- **Assess your team**: Use [Capability-Assessment-Tool.md](Capability-Assessment-Tool.md)
- **Implement**: Read [03-Implementation/](../03-Implementation/) for step-by-step guides
- **Scale**: See [04-Scaling/Program-Rollout.md](../04-Scaling/Program-Rollout.md) for rollout strategy

---

**Last Updated**: February 19, 2026
