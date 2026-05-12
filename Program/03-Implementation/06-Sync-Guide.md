# How to Detect and Fix Drift

**TL;DR**: After each work order batch, check if code matches blueprints. Fix drift immediately.

**Reading Time**: 12 minutes

---

## What Is Drift?

**Drift** = Code doesn't match the specification.

**Example**:
- Blueprint says: "Email is required"
- Code makes email optional
- **This is drift.**

---

## The Sync Workflow

```
1. Complete work order batch (3-5 work orders)
   ↓
2. Read blueprint
   ↓
3. Read code
   ↓
4. Compare: Do they match?
   ↓
5. If no → Fix drift (update code OR update blueprint)
   ↓
6. Re-lock as source of truth
```

---

## Manual Sync (Week 1-4)

### **Step 1: Read the Blueprint (5 minutes)**

Open the blueprint. Note:
- API contracts (endpoints, request/response)
- Database schema (tables, columns, constraints)
- Business rules (validations, edge cases)

---

### **Step 2: Read the Code (10 minutes)**

Open the implementation. Check:
- Does API match blueprint?
- Does database schema match blueprint?
- Are validations implemented as spec'd?

---

### **Step 3: Identify Drift (5 minutes)**

**Compare blueprint vs. code**:

| Blueprint Says | Code Does | Drift? |
|----------------|-----------|--------|
| Email required | Email nullable | ✅ YES |
| Max 255 chars | No validation | ✅ YES |
| Return 404 if not found | Returns 500 | ✅ YES |
| Auto-save on blur | Manual save button | ✅ YES |

---

### **Step 4: Reconcile Drift (10 minutes)**

**For each drift**, decide:

**Option A: Code is wrong → Fix code**
- Blueprint says email is required
- Code makes it optional
- **Fix**: Update code to require email

**Option B: Blueprint is wrong → Fix blueprint**
- Requirements changed mid-implementation
- Email is now optional per customer request
- **Fix**: Update blueprint, document why, re-lock

**Never**: Leave drift unresolved.

---

### **Step 5: Re-Lock (2 minutes)**

After fixing drift:
- Update blueprint if it changed
- Mark blueprint as "locked" again
- Document the change

---

## Automated Sync (8090 Software Factory)

**Sync (8090 Software Factory)** detects drift automatically.

**How it works**:
1. Scans code
2. Compares to locked blueprints
3. Alerts when drift detected

**Example alert**:
```
⚠️ Drift Detected

Blueprint: profiles.email is required (NOT NULL)
Code:      profiles.email is nullable

File: migrations/001_create_profiles.sql
Line: 15

Action needed: Fix code or update blueprint
```

---

## Sync Checklist

After each work order batch:
- [ ] API endpoints match blueprint
- [ ] Database schema matches blueprint
- [ ] Validations match business rules
- [ ] Error handling matches failure modes
- [ ] No undocumented assumptions

---

## Documenting Drift

**When you fix drift, document why**:

```markdown
## Drift Log

### 2026-02-19: Email Made Optional

**What changed**: profiles.email changed from required to nullable

**Why**: Customer requested optional emails for privacy

**Impact**: Blueprint updated, re-locked. Code already correct.

**Approval**: Product Manager (Jane Doe)
```

---

## Common Drift Patterns

### **Drift 1: Agent Hallucinated**

**Blueprint**: Feature X not mentioned
**Code**: Feature X implemented

**Fix**: Remove Feature X from code (or add to blueprint if valuable).

---

### **Drift 2: Requirements Changed**

**Blueprint**: Email required
**Code**: Email optional (per new requirement)

**Fix**: Update blueprint, document change, re-lock.

---

### **Drift 3: Developer Shortcut**

**Blueprint**: Validate email format with regex
**Code**: No validation

**Fix**: Add validation to code.

---

## Next

**You've completed the full loop** (Cap 0-6)!

- Return to [02-Framework/](../../02-Framework/) to review capabilities
- Use [02-Framework/Capability-Assessment-Tool.md](../../02-Framework/Capability-Assessment-Tool.md) to measure progress

---

**Last Updated**: February 19, 2026
