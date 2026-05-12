# EY.ai for PDLC Playbook

**The comprehensive guide to implementing AI-native, customer and product-centric development organizations.**

This playbook is your complete resource for transforming your engineering organization using the **Product Development Lifecycle (PDLC)** framework—a systematized approach to AI-agent-native software development.

---

## Start Here: Choose Your Path

### 🏃 Quick Executive Path (3–4 hours)

**For**: VPs, C-suite, program leads, stakeholders

**Read in this order**:
0. **[PDLC-Two-Minute-Brief.md](00-Introduction/PDLC-Two-Minute-Brief.md)** (2 min)
   - The decision in two minutes: problem, solution, cost, what you decide this week
1. **[Quick-Start-Executive.md](00-Introduction/Quick-Start-Executive.md)** (15 min)
   - Full executive brief: what PDLC is, why it matters, what you need to decide
2. **[Program-Rollout.md](04-Scaling/Program-Rollout.md)** (90 min)
   - How to structure the transformation, timelines, risks
3. **[Strategic-Positioning.md](05-Reference/Strategic-Positioning.md)** (45 min)
   - How PDLC compares to Jira/Copilot/Atlassian
4. **[Economics-Drift-Cost-Analysis.md](05-Reference/Economics-Drift-Cost-Analysis.md)** (45 min)
   - ROI numbers, cost of intent-to-code drift, business case

**Why this order**: 2-minute decision brief → full context → execution plan → competitive case → ROI

---

### 🔧 Practitioner Deep Dive (20+ hours, progressive)

**For**: Engineering teams, architects, coaches, anyone implementing PDLC

**Read in this order** (but you don't read everything at once):

#### Phase 1: Foundation (2–3 hours)
1. **[Quick-Start-Practitioner.md](00-Introduction/Quick-Start-Practitioner.md)** (15 min)
   - What you'll build, the concepts you need
2. **[Glossary.md](00-Introduction/Glossary.md)** (20 min)
   - PDLC terminology, key terms, DDD terms, Product Discovery terms
3. **For Intent Architects / PMs** — also read these before Cap 1:
   - **[01-Foundations/Discovery-Practices.md](01-Foundations/Discovery-Practices.md)** (18 min) — discovery loop, JTBD framing, interview basics; the practice that precedes requirements
   - **[01-Foundations/Hypothesis-Driven-Development.md](01-Foundations/Hypothesis-Driven-Development.md)** (15 min) — treating every PRD as a testable hypothesis; pre-commitment discipline

#### Phase 2: Understand the Framework (4 hours)
4. **[02-Framework/Framework-Overview.md](02-Framework/Framework-Overview.md)** (45 min)
   - See all 7 capabilities, how they connect, Two Layers, Two Implementation Models
5. **[02-Framework/Implementation-Models.md](02-Framework/Implementation-Models.md)** (10 min)
   - Choose Pipeline Model (scaled delivery) or Focus Model (small team / solo) before selecting toolchain
6. **[02-Framework/](02-Framework/)** (read selectively based on current capability level)
   - Deep dive into your current capability
   - Preview the next level to understand progression

#### Phase 3: Do the Work (6+ hours, spread over time)
7. **[03-Implementation/](03-Implementation/)** (reference during actual work)
   - **Before Capability 1** (if problem is unvalidated): [00-Discovery-Guide.md](03-Implementation/00-Discovery-Guide.md) — 6-step customer discovery process with all templates
   - **Capability 1**: [01-Intent-Guide.md](03-Implementation/01-Intent-Guide.md) — writing machine-digestible PRDs
   - **Capabilities 2–6**: Read guides sequentially as you build each capability
8. **Setting up toolchain?** Read in this order:
   - [Tool-Setup-Guide.md](03-Implementation/Tool-Setup-Guide.md) — install and connect your stack
   - [Agent-Instructions-Guide.md](03-Implementation/Agent-Instructions-Guide.md) — configure PRD templates and agent instructions (do this after setup, before first real work order)
9. **Use katas** to practice in low-risk environments
   - See [03-Implementation/Katas/](03-Implementation/Katas/) for examples

#### Phase 4: Go Wider (4+ hours)
10. **[04-Scaling/OKRs-and-Metrics.md](04-Scaling/OKRs-and-Metrics.md)** (if measuring program success)
11. **[05-Reference/Prioritization-Framework.md](05-Reference/Prioritization-Framework.md)** (if managing a backlog of opportunities — RICE scoring, portfolio view)
12. **[05-Reference/Toolchain-Options.md](05-Reference/Toolchain-Options.md)** (if evaluating stack options — read Implementation-Models.md first)
13. **[05-Reference/](05-Reference/)** (as needed for deep questions)

**Why this order**: Start simple → understand the system → execute with guides → teach others

---

## Folder Overview

| Folder | For Whom | Purpose |
|--------|----------|---------|
| **00-Introduction** | Everyone | Navigation, quick-starts, shared language (glossary) |
| **01-Foundations** | Execs + Teams | Why this matters: culture, agile, lean, DevOps, product thinking |
| **02-Framework** | Teams | The 7 capabilities (Cap 0 → Cap 6) and progression |
| **03-Implementation** | Teams | How-to guides, troubleshooting, practice katas |
| **04-Scaling** | Execs + Program Leads | Rolling out the program: waves, dojos, coaching, OKRs |
| **05-Reference** | Deep Dives | Strategic context: positioning, economics, team topologies |
| **06-Appendices** | Reference | Checklists, visuals, surveys, bibliography |

---

## Key Files by Use Case

### "I need to validate a customer problem before writing a PRD"
→ [03-Implementation/00-Discovery-Guide.md](03-Implementation/00-Discovery-Guide.md)

### "I need to prioritize between competing opportunities"
→ [05-Reference/Prioritization-Framework.md](05-Reference/Prioritization-Framework.md)

### "I need JTBD or hypothesis framing for product decisions"
→ [01-Foundations/Discovery-Practices.md](01-Foundations/Discovery-Practices.md) + [01-Foundations/Hypothesis-Driven-Development.md](01-Foundations/Hypothesis-Driven-Development.md)

### "I need to understand the business case"
→ [Economics-Drift-Cost-Analysis.md](05-Reference/Economics-Drift-Cost-Analysis.md)

### "I need the 2-minute version for an executive"
→ [PDLC-Two-Minute-Brief.md](00-Introduction/PDLC-Two-Minute-Brief.md)

### "I need the whole picture on one page"
→ [PDLC-In-One-View.md](00-Introduction/PDLC-In-One-View.md)

### "I need to choose how to implement PDLC (solo/small team vs. scaled program)"
→ [Implementation-Models.md](02-Framework/Implementation-Models.md) — Pipeline Model vs. Focus Model; read this before choosing a toolchain

### "I'm a solo architect or small team — is all this ceremony necessary?"
→ [Implementation-Models.md](02-Framework/Implementation-Models.md) — Focus Model is designed for your context

### "I know DDD and want to understand how it maps to PDLC"
→ [Cap-2-Decomposition.md](02-Framework/Cap-2-Decomposition.md) — DDD vocabulary table and the agent quality connection
→ [Glossary.md](00-Introduction/Glossary.md) — Domain-Driven Design Terms section

### "I'm setting up the toolchain"
→ [Implementation-Models.md](02-Framework/Implementation-Models.md) — choose your model first
→ [Tool-Setup-Guide.md](03-Implementation/Tool-Setup-Guide.md) — covers 8090, Factory.ai, and Claude Code stacks
→ [Agent-Instructions-Guide.md](03-Implementation/Agent-Instructions-Guide.md) — **read after setup**: PRD template configuration and agent instructions
→ [Toolchain-Options.md](05-Reference/Toolchain-Options.md) — full comparison if choosing a stack

### "I need to measure program success"
→ [OKRs-and-Metrics.md](04-Scaling/OKRs-and-Metrics.md)

### "I'm training a team"
→ [Dojo-Learning-Model.md](01-Foundations/Dojo-Learning-Model.md)
→ [Program-Rollout.md](04-Scaling/Program-Rollout.md)

### "I need to survey my team"
→ [06-Appendices/Surveys/](06-Appendices/Surveys/) — team and executive surveys for before/mid/after

### "I'm stuck implementing capability X"
→ [03-Implementation/](03-Implementation/) (look for `0X-Guide.md`)

### "I want to compare PDLC to our current tools"
→ [Strategic-Positioning.md](05-Reference/Strategic-Positioning.md)

### "I need a hands-on kata to practice"
→ [03-Implementation/Katas/](03-Implementation/Katas/)

### "I need to assess where my team is"
→ [02-Framework/Capability-Assessment-Tool.md](02-Framework/Capability-Assessment-Tool.md)

---

## Structure Explained

### How This Playbook Works

**Two Parallel Paths**:
- **Executive Path**: Strategic decisions, timelines, risk mitigation (skim and jump)
- **Practitioner Path**: Implementation details, how-tos, examples (deep and sequential)

**Dual-Audience Documents** (marked with 🎯):
- Start with "Executive Brief" (2–3 pages)
- Skip to "Implementation Guide" as needed
- Practitioners read both; executives skim briefs

**Visual Anchors**:
- Every major section opens with a diagram
- See [06-Appendices/Visuals-Gallery.md](06-Appendices/Visuals-Gallery.md) for all images

**Checklists and Surveys**:
- Use quarterly to assess progress
- See [06-Appendices/Checklists-Consolidated.md](06-Appendices/Checklists-Consolidated.md)

---

## Reading Strategies

### Strategy 1: "Just Give Me the Answer" (Execs)
1. Read the bolded key takeaway in each section
2. Skim tables and bullet points
3. Skip paragraphs unless you need detail
4. Jump to "Next Steps" or "So What" sections

### Strategy 2: "I'm Implementing This" (Practitioners)
1. Read all headings to understand structure
2. Study the how-to section end-to-end
3. Find your specific use case in examples
4. Reference checklists while doing the work

### Strategy 3: "Show Me Examples First" (Visual Learners)
1. Look at the diagrams in each section
2. Read the image captions
3. Read the "What Good Looks Like" section
4. Then dive into the how-to guide

---

## Self-Assessment: Where Are You?

**Not sure where to start?** Answer these three questions:

1. **Have you read about PDLC before?**
   - No → Start with [Quick-Start-Executive.md](00-Introduction/Quick-Start-Executive.md)
   - Yes → Jump to [02-Framework/Framework-Overview.md](02-Framework/Framework-Overview.md)

2. **Are you responsible for**:
   - **Business decision** → [04-Scaling/Program-Rollout.md](04-Scaling/Program-Rollout.md)
   - **Building software** → [02-Framework/](02-Framework/) + [03-Implementation/](03-Implementation/)
   - **Training teams** → [04-Scaling/Dojo-Curriculum.md](04-Scaling/Dojo-Curriculum.md)

3. **Do you have 1 hour or 20+ hours?**
   - **1 hour** → Executive Path (above)
   - **20+ hours** → Practitioner Deep Dive (above)

---

## How to Use This Playbook

### Before You Start
- [ ] Confirm your goal (understand, implement, train, decide)
- [ ] Pick your path (executive or practitioner)
- [ ] Block time on your calendar

### While Reading
- [ ] Keep the [Glossary.md](00-Introduction/Glossary.md) open (new terms on your first read)
- [ ] Take screenshots of diagrams that resonate
- [ ] Note questions to ask your team

### When Implementing
- [ ] Keep [03-Implementation/](03-Implementation/) as your desk reference
- [ ] Use checklists before you submit work
- [ ] Refer back to [02-Framework/](02-Framework/) when you hit a blocker

### After 90 Days
- [ ] Run the [Team Assessment](02-Framework/Capability-Assessment-Tool.md) to measure progress
- [ ] Plan wave 2 using [04-Scaling/Wave-Planning-Details.md](04-Scaling/Wave-Planning-Details.md)
- [ ] Document lessons learned in your local wiki

---

## Where Things Are

```
07-Playbook/
├── 00-Introduction/           ← Navigation, quick-starts, glossary, one-views
│   ├── PDLC-Two-Minute-Brief.md   ← C-suite decision brief (2 min)
│   ├── PDLC-In-One-View.md        ← Full picture on one page (3 min)
│   ├── Quick-Start-Executive.md
│   ├── Quick-Start-Practitioner.md
│   └── Glossary.md
├── 01-Foundations/            ← Why this works: culture, agile, lean, DevOps, product
│   ├── Discovery-Practices.md    ← NEW: What discovery is; the gate before Cap 1
│   └── Hypothesis-Driven-Development.md ← NEW: Every PRD is a testable hypothesis
├── 02-Framework/              ← The 7-capability progression (Cap 0-6)
│   ├── Framework-Overview.md  ← 7 caps + Two Layers + Two Implementation Models + DDD framing
│   ├── Implementation-Models.md ← NEW: Pipeline vs. Focus Model — choose before toolchain
│   ├── Cap-2-Decomposition.md ← UPDATED: DDD Foundation section (nodes = bounded contexts)
│   └── Cap-0 through Cap-6-Sync.md
├── 03-Implementation/         ← How-to guides, katas, troubleshooting
│   ├── 00-Discovery-Guide.md  ← NEW: Step-by-step discovery before Cap 1 (gate before 01-Intent-Guide)
│   ├── Tool-Setup-Guide.md    ← Multi-stack setup: 8090, Factory.ai, Claude Code
│   ├── Agent-Instructions-Guide.md ← NEW: PRD template config + agent instructions (read after setup)
│   └── Katas/                 ← Practice scenarios
├── 04-Scaling/                ← Program rollout, waves, coaching, metrics
│   ├── Program-Rollout.md
│   └── OKRs-and-Metrics.md    ← Program OKRs + PDLC-specific + DORA metrics
├── 05-Reference/              ← Strategic positioning, economics, toolchain options
│   ├── Prioritization-Framework.md ← NEW: RICE scoring; opportunity queue to PRD queue
│   ├── Toolchain-Options.md   ← UPDATED: Implementation model framing + full stack comparison
│   ├── Strategic-Positioning.md
│   └── Economics-Drift-Cost-Analysis.md
└── 06-Appendices/             ← Checklists, visuals, surveys
    └── Surveys/               ← Team and executive surveys (Before / Mid / After)
```

---

## Quick Links

- **Validating a customer problem?** → [00-Discovery-Guide.md](03-Implementation/00-Discovery-Guide.md)
- **Prioritizing opportunities?** → [Prioritization-Framework.md](05-Reference/Prioritization-Framework.md)
- **New to PDLC?** → [PDLC-Two-Minute-Brief.md](00-Introduction/PDLC-Two-Minute-Brief.md) then [Quick-Start-Executive.md](00-Introduction/Quick-Start-Executive.md)
- **Need the full picture fast?** → [PDLC-In-One-View.md](00-Introduction/PDLC-In-One-View.md)
- **Implementing now?** → [Framework Overview](02-Framework/Framework-Overview.md)
- **Setting up toolchain?** → [Tool-Setup-Guide.md](03-Implementation/Tool-Setup-Guide.md)
- **Configuring agents and PRD templates?** → [Agent-Instructions-Guide.md](03-Implementation/Agent-Instructions-Guide.md)
- **Choosing Pipeline vs. Focus Model?** → [Implementation-Models.md](02-Framework/Implementation-Models.md)
- **Choosing a stack?** → [Toolchain-Options.md](05-Reference/Toolchain-Options.md)
- **DDD practitioner?** → [Cap-2-Decomposition.md](02-Framework/Cap-2-Decomposition.md) + [Glossary DDD section](00-Introduction/Glossary.md)
- **Measuring success?** → [OKRs-and-Metrics.md](04-Scaling/OKRs-and-Metrics.md)
- **Surveying your team?** → [Surveys/](06-Appendices/Surveys/)
- **Want examples?** → [Implementation Katas](03-Implementation/Katas/)
- **Need help?** → [Troubleshooting Guide](03-Implementation/Troubleshooting.md)
- **Skeptical?** → [Strategic Positioning](05-Reference/Strategic-Positioning.md)

---

## Questions?

This is v1.0 of the playbook. As you use it:
- ⚠️ **Found an error?** Document it with the section and page number
- 💡 **Have a suggestion?** Note what you'd add
- 🙋 **Stuck?** Check [Troubleshooting.md](03-Implementation/Troubleshooting.md) or your team's coaching resources

---

**Last Updated**: February 27, 2026
**Version**: 1.4
**Repository**: `/Volumes/vault/ogcrepos/PDLC/07-Playbook/`
