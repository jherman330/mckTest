# PDLC In One View

**The complete picture on one page.**

---

## What PDLC Is

A **Product Management and Architecture methodology** that makes AI agents produce the right thing — not just produce things fast.

Three disciplines. Seven capabilities. Any technology.

---

## The Three Disciplines

```
┌─────────────────────────────────────────────────────────────────────────┐
│  PRODUCT MANAGEMENT DISCIPLINE          WHO: Intent Architect (PM)      │
│                                                                         │
│  "What are we building — with no room for interpretation?"              │
│                                                                         │
│  Cap 1: INTENT   Machine-readable PRDs. Locked before build begins.    │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│  ARCHITECTURE DISCIPLINE               WHO: Architect / Tech Lead       │
│                                                                         │
│  "How is it structured — so agents can't guess wrong?"                  │
│                                                                         │
│  Cap 2: DECOMPOSITION   Independent nodes. No cross-node leakage.      │
│  Cap 3: BLUEPRINTS      Executable specs: APIs, schema, tests, failures │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│  ENGINEERING DISCIPLINE                WHO: Agent Orchestrator (Eng)    │
│                                                                         │
│  "How do we execute safely — with guardrails agents can't bypass?"      │
│                                                                         │
│  Cap 0: GUARDRAILS    CI/CD gates. Quality enforced automatically.      │
│  Cap 4: WORK ORDERS   Atomic tasks. 1 commit, <7 files, <45 min.       │
│  Cap 5: EXECUTION     Agents build from locked specs. Humans validate.  │
│  Cap 6: SYNC          Code matches spec. Drift detected and fixed.      │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## The Seven Capabilities (In Order)

```
  Cap 0          Cap 1        Cap 2            Cap 3         Cap 4           Cap 5         Cap 6
GUARDRAILS  →   INTENT   →  DECOMP   →    BLUEPRINTS   →  WORK ORDERS  →  EXECUTION  →   SYNC
  Week 1       Wks 2-3      Wks 3-4         Wks 4-5         Wks 5-6        Wks 6-8      Wks 8-10

Safety          Write        Break into       Detailed        Atomic          Agents        Code ↔
foundation      clear        independent      executable      tasks           build         Spec
(prereq)        specs        nodes            specs           agents          from          aligned
                                                              can run         locked
                                                                              specs
```

**You cannot skip.** Cap 3 (Blueprints) requires Cap 1 (Intent). Cap 5 (Execution) requires Cap 4 (Work Orders).

---

## The Delivery Loop

```
  Customer Problem
        │
        ▼
  ┌──────────────┐    Intent Architect writes PRD
  │  Cap 1       │    "What to build — not how"
  │  INTENT      │    Locked. No TBDs.
  └──────┬───────┘
         │
         ▼
  ┌──────────────┐    Architect breaks feature into nodes
  │  Cap 2       │    Each node independent
  │  DECOMP      │    Foundational first, then features
  └──────┬───────┘
         │
         ▼
  ┌──────────────┐    Detailed spec per node
  │  Cap 3       │    Architecture + APIs + schema + tests
  │  BLUEPRINTS  │    So complete an agent has no questions
  └──────┬───────┘
         │
         ▼
  ┌──────────────┐    Atomic tasks per blueprint
  │  Cap 4       │    1 commit · <7 files · <45 min
  │  WORK ORDERS │    Agent can't lose context
  └──────┬───────┘
         │
         ▼
  ┌──────────────┐    Agent Orchestrator directs agents
  │  Cap 5       │    Think first → then do
  │  EXECUTION   │    Humans validate output
  └──────┬───────┘
         │
         ▼
  ┌──────────────┐    Detect drift (code ≠ spec)
  │  Cap 6       │    Reconcile immediately
  │  SYNC        │    Single source of truth
  └──────┬───────┘
         │
         ▼
    Production
    (Shipped)
         │
         └─────────────────── Loop repeats for next feature ──────────────────┐
```

---

## The Rollout Model

```
  PILOT        WAVE 1       WAVE 2        WAVE 3        WAVE 4
  Wks 1-8     Wks 9-16    Wks 17-24    Wks 25-32     Wks 33-44

  2-4 teams   8-12 teams  15-25 teams  25-35 teams   25-30 teams

  Prove it    Build        Internal      Sustained     ~100 teams
  works       internal     coaches       onboarding    External
              coaches      lead          without       on-call only
                           indep.        ext. coaches
```

Each wave requires a **readiness gate** before launch. Waves do not overlap until internal coaching capacity is established.

**Prerequisite**: CI/CD pipelines, automated testing, trunk-based development. If not in place, add 4-6 weeks.

---

## The Economics

| | Traditional Dev | AI (No Method) | PDLC |
|---|---|---|---|
| Cost per $1M project | $1.6M avg | $2.0M avg | $660K avg |
| Worst case | $3.5M | $6.5M | $700K |
| Predictability | Low | Very Low | **High** |

**The key insight**: Unorchestrated AI produces code faster — and drift faster. PDLC's value is variance reduction, not just speed.

**Payback period** (typical enterprise): 6-12 months.

---

## The Toolchain (Two Layers)

```
  LAYER 1 — DISCIPLINES (permanent, methodology)
  ┌──────────────────────────────────────────────────────┐
  │  Intent discipline · Architecture discipline         │
  │  Engineering discipline · Human-in-the-loop          │
  │  These work with any technology. Coached by EY.      │
  └──────────────────────────────────────────────────────┘

  LAYER 2 — TECHNOLOGY (client-chosen, interchangeable)
  ┌──────────────────────────────────────────────────────┐
  │  Reference:  8090 Software Factory + Cursor          │
  │  Alternative: Factory.ai + Linear + Spec Workflow MCP│
  │  Enterprise:  Factory.ai + Jira/Confluence           │
  └──────────────────────────────────────────────────────┘
```

---

## Output Quality: The Coherence Gradient

When reviewing agent output, use this scale:

```
  INCOHERENT ──────── DRIFTING ──────── ALIGNED ──────── LOCKED
  Contradicts         Plausible but      On track,         Matches spec.
  requirements        diverging          minor fixes       Cosmetic only.

  Root cause:         Root cause:        Root cause:       Ship it.
  Intent gap          Blueprint gap      Edge case miss
  (fix Cap 1)         (fix Cap 3)        (fix spec)
```

---

## What PDLC Is NOT

| NOT This | What It Actually Is |
|---|---|
| Just prompt engineering | Complete delivery methodology — intent to production |
| Just Copilot | Structured orchestration with human oversight at every gate |
| Just Agile with AI | Fundamental shift in who writes code and how specs are created |
| Just DevOps | DevOps is a prerequisite. PDLC is the methodology built on top. |
| Just a tool | Tool-agnostic disciplines that work across any AI platform |
| A shortcut past planning | The opposite — more upfront rigor, less downstream rework |

---

**Last Updated**: February 24, 2026
**Audience**: Everyone — this is the one-page reference
**Reading Time**: 3 minutes
