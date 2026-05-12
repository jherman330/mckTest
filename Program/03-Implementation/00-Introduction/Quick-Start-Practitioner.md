# Quick Start for Practitioners (15 Minutes)

**TL;DR**: PDLC is how you use AI agents to build software without hallucinating. You write locked specs, agents execute them, you validate the output. Repeat.

---

## What You're About to Learn

Over the next 4 weeks, you'll master the **8090 Software Factory** loop. By week 4, you'll:
- Write machine-readable specifications (PRDs)
- Break features into independent, atomic work orders
- Direct AI agents (Cursor, Claude Code) to build from specs
- Detect when code drifts from spec
- Ship with confidence

**That's the whole thing.** Once you can do it, you're productive.

---

## The Seven Capabilities (In Plain English)

### **Cap 0: Guardrails** (Week 1)
**What it is**: Rules the AI can't break.
- Pre-commit hooks (tests must pass before you commit)
- Linting and security scanning (enforced automatically)
- Testing discipline (every feature has tests)

**Why**: Without guardrails, AI writes broken code fast instead of slow.

**You'll know you have it when**: Every commit that breaks tests is rejected automatically.

---

### **Cap 1: Intent** (Weeks 2-3)
**What it is**: Crystal-clear specs so AI can't hallucinate.

Instead of:
```
"Add a user profile page"
```

You write:
```
- Profile page shows: Name, Email, Avatar, Join Date
- Name and Email are editable; Avatar and Join Date are read-only
- Edits auto-save on blur (no submit button)
- Auto-save shows a brief "Saving..." message
- If save fails, show error and keep old value
- Security: Only logged-in user can edit their own profile
```

**Why**: Every ambiguity in the spec is a place AI will hallucinate.

**You'll know you have it when**: Your PRD can be executed by a machine with no human interpretation.

---

### **Cap 2: Decomposition** (Weeks 3-4)
**What it is**: Break big features into small, independent pieces.

Don't build the whole thing at once. Break it into:
- **Foundational nodes** (do these first): Database schema, API, authentication
- **Feature nodes** (parallelize these): User profile, dashboard, notifications

**The independence test**: Can this piece be built without knowing the internals of other pieces?

If not, there's leakage. Fix it.

**Why**: Independent nodes = parallel work = faster delivery.

**You'll know you have it when**: Nodes can be built in any order without breaking each other.

---

### **Cap 3: Blueprints** (Weeks 4-5)
**What it is**: Detailed, executable specs—the full design before coding.

Blueprints include:
- PRD (what you're building)
- Technical architecture (how it connects)
- API contracts (what each service exposes)
- Database schema (what data you store)
- Acceptance tests (how you know it works)

**Why**: Detailed specs prevent mid-stream architecture surprises.

**You'll know you have it when**: Blueprints are so detailed that AI can code from them without asking questions.

---

### **Cap 4: Work Orders** (Weeks 5-6)
**What it is**: Atomic tasks. One work order = one commit, <7 files, <45 minutes.

Instead of:
```
Build the user profile feature (40 hours)
```

You create:
```
Work Order 1: Create profile table schema (20 min, 1 file)
Work Order 2: Add GET /profiles/:id API (30 min, 3 files)
Work Order 3: Add PUT /profiles/:id API (25 min, 3 files)
Work Order 4: Build profile UI component (35 min, 2 files)
Work Order 5: Add profile page route (15 min, 1 file)
```

**Why**: Small tasks = AI fits in its context window = AI doesn't lose track = code actually works.

**You'll know you have it when**: Each work order takes 30-45 minutes, not hours.

---

### **Cap 5: Execution** (Weeks 6-8)
**What it is**: Direct AI agents (Cursor or Claude Code) to build from locked specs.

Your workflow:
1. Open work order in Cursor
2. Paste the spec
3. Give the agent clear instructions
4. Review the output
5. Accept or reject changes
6. Commit when tests pass

**Why**: AI is fast at code. Humans are essential at directions and validation.

**You'll know you have it when**: Agents generate code that passes tests first try 80% of the time.

---

### **Cap 6: Sync** (Weeks 8-10)
**What it is**: Detect when reality drifts from spec.

**The drift problem**:
- Spec says: "Profile name is required"
- Code built: "Profile name is optional"
- You didn't notice until QA found it

**Sync fixes this**: Automated tools detect the mismatch before it ships.

**Why**: Drift is silent and expensive. Catch it early.

**You'll know you have it when**: Drift is detected and fixed before code goes to production.

---

## The Loop You'll Run (Every Day)

```
1. Pick a work order
   ↓
2. Paste the spec into Cursor
   ↓
3. Let AI write the code
   ↓
4. Review the output
   ↓
5. Run tests
   ↓
6. If tests pass → Commit
   If tests fail → Ask AI to fix
   ↓
7. Done (under 45 minutes)
   ↓
8. Repeat with next work order
```

**That's it.** Once this loop feels natural, you're productive.

---

## What You'll Build in Week 1 (Immersion)

You'll work on a real, shippable feature with a coach. Not a tutorial. Real work.

**Example project**: Asset Management system
- Register company assets (computers, phones, furniture)
- Track who has each asset
- Generate reports on asset allocation
- Simple, but uses every capability

**By end of week 1, you'll have**:
- Written specs that describe exactly what to build
- Broken the feature into atomic work orders
- Built 3-5 work orders using Cursor
- Detected and fixed drift
- Shipped something real

---

## What Makes This Different from "Just Using Copilot"

| Copilot (What You Probably Do Now) | PDLC (What You'll Learn) |
|---|---|
| Write code first, spec is vague | Spec first, then code |
| AI helps you write faster | You direct AI, it executes |
| Hope tests catch bad code | Tests prevent bad code upfront |
| One developer per task | One developer commands AI agents |
| No safety rails | Guardrails enforce standards |

**PDLC is**: Spec discipline + AI execution + safety enforcement = 10-15x productivity.

---

## Before You Start: What You Need

### Technical
- [ ] Cursor or Claude Code (you'll be given access)
- [ ] Git (basic familiarity)
- [ ] Your preferred language (TypeScript, Python, Go, etc.)
- [ ] CI/CD pipeline that runs on every commit

### Mindset
- [ ] **Patience with specs** — Don't rush. Locked specs save time later.
- [ ] **Willingness to debug** — AI code isn't perfect. You validate.
- [ ] **Curiosity** — You'll learn new ways to think about coding.
- [ ] **Openness to change** — Your team is transforming how it works.

### Team Commitment
- [ ] 4 weeks protected time (no pulling people mid-cohort for fires)
- [ ] Daily standups (15 min)
- [ ] Weekly retrospectives (1 hour)
- [ ] Real work, not training exercises

---

## The Cohort: How This Works

### Structure
- **4 weeks**, full-time (40 hours/week)
- **10-12 people** per cohort
- **Driver-Navigator model**: You partner with a teammate
  - Driver: Uses the tools, writes code
  - Navigator: Reads specs, validates output, catches issues
  - Swap roles daily

### Daily Rhythm
- **9:00 AM**: Standup (what did we do yesterday, what today, blockers?)
- **9:15 AM - 12:00 PM**: Deep work (build 1-2 work orders)
- **12:00 PM - 1:00 PM**: Lunch
- **1:00 PM - 3:30 PM**: Deep work continued
- **3:30 PM - 4:00 PM**: Retrospective (what's working, what isn't, what to change)

### Coach Role
Your coach:
- Answers spec questions
- Reviews work orders before you code
- Helps debug when AI misbehaves
- Watches for anti-patterns
- Declares you "capable" when you graduate

---

## Success Looks Like (Week 4)

- [ ] You write PRDs that are unambiguous
- [ ] You decompose features into independent nodes without leakage
- [ ] You estimate work order size accurately (<45 min)
- [ ] Agents generate code that passes tests first try 80%+ of the time
- [ ] You catch and fix drift before it ships
- [ ] You ship a feature end-to-end (cap 0 through cap 6) independently
- [ ] Your team votes to make this your permanent way of working

If all 7 are true, **you graduate**.

---

## Common Questions

**Q: Will this make me less skilled?**
A: No. You're still debugging, reviewing, validating. You're just not writing every line. That's more strategic.

**Q: What if AI generates bad code?**
A: You catch it in code review. Tests fail. You ask the agent to fix it. This happens 20% of the time, and it's fine.

**Q: Do I need to be a "prompt engineer"?**
A: No. Clear specs are enough. If your spec is clear, the agent understands. Your job is to make the spec clear.

**Q: How long until I'm productive?**
A: By week 2, you'll feel productive. By week 4, you'll be 10-15x faster than baseline.

**Q: What if my team doesn't like this?**
A: That's feedback we need. Your coach will adjust. This model is human-centric—it only works if your team buys in.

---

## What Happens Next (Your 4-Week Journey)

### **Week 1**: Build Guardrails & Learn Intent
- Set up your environment (8090 Software Factory, Cursor, tests)
- Write your first PRD
- Build first work order
- **Goal**: Understand how specs prevent hallucination

### **Week 2**: Master Decomposition
- Take a big feature, break it into nodes
- Identify foundational vs. feature work
- Detect cross-node leakage
- **Goal**: Build independent nodes without blockers

### **Week 3**: Write Complete Blueprints
- Add architecture, API contracts, schema
- Write acceptance tests that define "done"
- **Goal**: Blueprint is so clear, AI can code without interpretation

### **Week 4**: Execute at Scale & Detect Drift
- Build 5-10 work orders using Cursor
- Find and fix drift before QA
- Ship a feature end-to-end
- **Goal**: Prove you can do this independently

---

## Your Coach Is Your Safety Net

- They've done this before
- They know the anti-patterns
- They'll catch you before you go down a rabbit hole
- They're not there to judge; they're there to accelerate

**Ask them questions.** That's why they're here.

---

## The Stakes (In Honest Terms)

**If this works**: Your team ships 10x faster, stays small, and focuses on strategy instead of code mechanics.

**If you rush specs**: You'll watch AI hallucinate and spend time debugging instead of building.

**If you skip the guardrails**: You'll have technical debt before you know it.

**If you stay patient and disciplined**: 4 weeks from now, you'll have a new superpower.

---

## Ready?

You start in **2 weeks**. Use this time to:
- [ ] Brush up on your language basics
- [ ] Get comfortable with Git
- [ ] Think about what feature your team will build

**See you at kickoff.**

---

**Last Updated**: February 19, 2026
**Reading Time**: 15 minutes
**Audience**: Engineers, architects, practitioners, anyone implementing PDLC
