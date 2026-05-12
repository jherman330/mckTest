# Discovery Practices

**TL;DR**: Discovery is the practice of learning what problems are worth solving before you write a PRD. Without it, you build the right thing wrong or the wrong thing well.

**Reading Time**: 18 minutes

---

## Executive Brief

### What It Is

**Customer discovery** = Continuously learning from real customers to validate that a problem is worth solving before you build a solution.

**Not discovery**:
- Reading analyst reports and inferring what customers need
- Asking customers what features they want
- Having one kick-off call before a 6-month build

**Discovery**:
- Talking to real customers about real problems they experience today
- Observing behavior (what people do, not just what they say)
- Forming testable hypotheses about what to build
- Validating those hypotheses before significant investment

**The shift**: From "we think they need this" to "we've confirmed they need this."

---

### Why It Matters

**45% of shipped features are never or rarely used.**

The root cause isn't execution quality—it's that the wrong problems get specified. A team can build exactly what was specified, ship on time, stay on budget, and still miss the customer entirely.

**The gap**: The PDLC framework ensures you build what's specified (Cap 1) and that it ships correctly (Caps 2–6). Discovery ensures the specification is grounded in a real customer problem—not an assumption, a stakeholder request, or an analyst slide.

**In PDLC**: AI agents build faster than any team has built before. This makes discovery more important, not less. Fast execution without validated problems means you ship the wrong thing faster.

---

### What Good Looks Like

**High-discovery teams**:
- Talk to customers every week (not just during "discovery phases")
- Can name the specific customers whose problems they're solving
- PRDs start with "We validated this problem with 8 customers" — not "Stakeholders believe"
- Kill features when signals don't support them, before full build

**In PDLC**:
- The Intent Architect validates the problem before writing the PRD
- The PRD Problem Statement is a confirmed finding, not an assumption
- Discovery exit gate is passed before decomposition begins

---

## Implementation Guide

### The Discovery Loop

Discovery is not a phase. It's a continuous four-stage cycle that runs in parallel with delivery.

```
Listen → Synthesize → Hypothesize → Test → Listen → ...
```

**Listen**: Gather signals from customers and the world. Interviews, support tickets, analytics, competitive moves.

**Synthesize**: Turn raw signals into patterns. What's recurring? What's surprising? What's the underlying need?

**Hypothesize**: Form a testable statement about what to build and what outcome it will drive.

**Test**: Run the smallest possible experiment to validate or invalidate the hypothesis. Then listen again.

**The key insight**: Each stage outputs something the next stage uses. Listening without synthesizing is noise. Synthesizing without hypothesizing produces insights that never become decisions. Hypothesizing without testing produces confident assumptions.

---

### Three Types of Signals

Not all discovery happens through interviews. Triangulate across three signal types:

#### **Signal Type 1: User Signals**

Direct evidence from customers about their experience.

**Sources**:
- Customer interviews (highest signal quality — see below)
- Usability testing (watch people try to do things)
- Support tickets and feature requests (what's breaking, what's missing)
- NPS verbatims (why they stay or leave)
- Customer advisory board sessions

**What to look for**: Friction, workarounds, emotional intensity ("I can't believe it doesn't..."), recurring language.

**In practice**:
- [ ] Schedule 2 customer interviews per week as standing calendar time
- [ ] Read support tickets weekly — not for resolution, for pattern detection
- [ ] Track NPS verbatims in a running log, not just the score

---

#### **Signal Type 2: Behavioral Signals**

What customers actually do, versus what they say they do.

**Sources**:
- Product analytics (usage, drop-off, feature adoption)
- Funnel conversion data
- Session recordings
- A/B test results
- Feature adoption rates post-launch

**What to look for**: Gaps between stated behavior and actual behavior. Features that were requested but not used. High drop-off points. Unexpected usage patterns.

**In practice**:
- [ ] For every shipped feature, measure adoption at 2 weeks and 6 weeks
- [ ] Track where users exit during key flows
- [ ] Treat any feature with <20% adoption as an open question worth investigating

---

#### **Signal Type 3: Market Signals**

What's changing in the competitive environment.

**Sources**:
- Competitor releases and positioning changes
- Industry analyst reports
- Regulatory or compliance shifts
- Macro trends (AI adoption, remote work, etc.)
- Technology shifts that change what's possible

**What to look for**: Problems that competitors are newly solving (market is moving there), problems competitors aren't solving (opportunity), constraints that are lifting (what used to be impossible that's now possible).

**In practice**:
- [ ] Review competitor release notes quarterly
- [ ] Set Google Alerts for category keywords
- [ ] Distinguish "competitor doing it" from "customers needing it" — they're not the same

---

### Customer Interview Basics

Interviews are the highest-signal discovery method. A good interview gives you nuanced, contextual understanding that no survey or analytics tool can provide.

#### **When to Interview**

Interview when:
- Starting work on a problem area you haven't explored before
- Signals from analytics or support suggest a problem, but you don't understand the root cause
- A feature has low adoption and you don't know why
- You're considering a major change to an existing flow

Don't interview when:
- You're validating a solution you've already decided to build (that's fake discovery)
- The problem is well-understood and the priority is obvious
- You're debugging a technical issue (behavioral signals are more reliable here)

#### **Who to Interview**

**The right person**: Someone who has the problem today and is trying to solve it.

**Common mistakes**:
- Interviewing power users (they've worked around the problem — they don't represent the gap)
- Interviewing recent churners only (retention bias goes the other way)
- Interviewing internal stakeholders instead of actual customers

**Targeting rule**: Recruit for the job-to-be-done, not the persona. Find people who are trying to accomplish the specific outcome you're investigating.

#### **Question Types**

Use situational questions. Avoid solution questions.

| Type | Purpose | Example |
|------|---------|---------|
| **Situation** | Understand the context | "Walk me through how you handle [task] today." |
| **Problem** | Surface friction | "What's the hardest part of that process?" |
| **Implication** | Understand stakes | "What happens when that goes wrong?" |
| **Outcome** | Clarify success | "What would make this significantly better?" |

**What NOT to ask**:
- "Would you use a feature that..." (hypothetical; people say yes to everything)
- "Do you think X is important?" (leading; people agree with framing)
- "What features do you want?" (solution space; they'll describe existing features or guess)

**The rule**: Ask about the past and present. Never ask them to predict future behavior.

#### **How Many Interviews Is Enough**

**For a new problem space**: 8–10 interviews until you stop hearing new patterns (diminishing returns typically start at 6–8 for a narrow problem).

**For a known problem area**: 3–5 interviews to validate specific hypotheses.

**Signal of saturation**: When the last 2–3 interviews produce only small variations on patterns you've already seen.

---

### Synthesis: From Signals to Opportunity Statements

Raw signals aren't insights. Synthesis is the work of finding patterns and turning them into actionable statements.

**Step 1: Gather raw notes from all signals in one place.** (A synthesis session works with ~20–50 data points.)

**Step 2: Tag by theme.** Look for recurring words, recurring frustrations, recurring workarounds.

**Step 3: Identify patterns.** A pattern appears in 3+ observations across 2+ customer segments.

**Step 4: Name the underlying need.** Not the surface request — the underlying reason someone keeps doing the workaround or expressing the frustration.

**Step 5: Write an opportunity statement.**

**Opportunity Statement Template**:
```
We've observed [pattern] in [segment], which suggests [underlying need],
which we could address by [solution space].
```

**Example**:
```
We've observed that managers are exporting data to Excel to build
custom reports, which suggests they need more flexible aggregation
than the current dashboard provides, which we could address by
enabling custom metrics or exportable data with proper filtering.
```

**Note**: The opportunity statement doesn't commit to a solution. It identifies a need and a solution space. Multiple solutions might address the same opportunity — that's the prioritization question.

---

### Jobs-to-be-Done: The Right Lens for Discovery

**Jobs-to-be-Done (JTBD)** is a framework for understanding what customers are trying to accomplish — not what they say they want, not who they are.

**The hire/fire framing**: Customers don't buy products — they "hire" them to do a job. When the product does the job well, it stays hired. When it doesn't, they fire it and hire something else.

**The key question**: "What job is the customer hiring this product to do?"

**Why JTBD beats feature requests**: Feature requests describe solutions customers have already imagined. Jobs describe the underlying progress they're trying to make. Understanding the job often reveals solutions the customer wouldn't have thought to request.

**Example**:
- Feature request: "We need export to PDF"
- JTBD: "I need to share financial data with my CFO in a format she'll accept without requiring her to log into our system"
- Better solutions: PDF export, email summary, shareable link with view-only access, Slack integration

#### **Three Job Dimensions**

| Dimension | What it is | Example |
|-----------|-----------|---------|
| **Functional** | The practical task | "Send a report to my CFO" |
| **Emotional** | How they want to feel | "Confident I'm not missing anything" |
| **Social** | How they want to be perceived | "Seen as competent and on top of things" |

A good solution addresses the functional job and the emotional/social dimensions. A technically correct solution that triggers anxiety (e.g., complex UI) still fails the job.

#### **Applying JTBD to PRDs**

The Problem Statement in Cap 1 should describe the job, not the feature.

**Weak Problem Statement**: "Users need a better reporting dashboard."
**Strong Problem Statement** (JTBD-anchored): "Finance managers need to share key metrics with executive stakeholders on a weekly cadence without requiring those stakeholders to access the product directly. Currently this requires manual export, formatting in Excel, and email—a process that takes 45 minutes and produces inconsistent outputs."

The JTBD-anchored statement:
- Names the customer segment (finance managers)
- Describes the job (share metrics with execs on a cadence)
- Describes the constraint (execs don't access the product)
- Describes the current workaround (manual export)
- Makes the cost visible (45 minutes, inconsistent outputs)

---

### PDLC Connection

**Discovery is the gate before Cap 1.**

The PDLC loop begins at "Customer Problem." Discovery is what ensures that problem is real. Without discovery, the Customer Problem in the loop is an assumption — a hypothesis that happens to be held confidently.

**What discovery produces**:
- **Validated opportunity statements** → become the Problem Statement in the PRD
- **Confirmed customer segments** → become the User Story role ("As a finance manager...")
- **Behavioral evidence** → becomes the Current State in the Problem Statement
- **Job dimensions** → surface the emotional and social success criteria that pure functional specs miss

**What this means in practice**: When you open `01-Intent-Guide.md` at Step 1, the Problem Statement you write should reference validated evidence, not assumptions. If you can't say "We validated this with N customers who described [specific behavior or frustration]," you're not ready to write the PRD.

**See**: [03-Implementation/00-Discovery-Guide.md](../03-Implementation/00-Discovery-Guide.md) for the step-by-step discovery process.

---

## Anti-Patterns

### ❌ **Fake Discovery (Interviewing to Confirm)**

**What it looks like**:
- Leadership has already decided what to build
- Interviews are conducted to gather quotes that support the decision
- Contradicting findings are noted but not incorporated

**Root cause**: Discovery is treated as a political activity (get sign-off) rather than a learning activity (find the truth).

**Fix**: Pre-commit the discovery question before interviews start. "We believe X. We'll know we're wrong if we hear Y." If you hear Y, the decision changes.

---

### ❌ **Feature Request Collection (Surveys, Not Interviews)**

**What it looks like**:
- Teams run NPS surveys or feature request forms
- Most requested features go to the roadmap
- No investigation into why features are requested

**Root cause**: Confusing what people ask for with what they need.

**Fix**: Use surveys for signal detection, not discovery. When a survey reveals a pattern ("many people want export to PDF"), use that as the prompt for interviews — not as the specification.

---

### ❌ **Discovery as a Phase (Not a Practice)**

**What it looks like**:
- 3-month discovery phase at the start of a project
- No customer contact during build
- Post-launch surprise when customers react differently than expected

**Root cause**: Discovery is treated as front-loaded rather than continuous.

**Fix**: Discovery runs continuously alongside delivery. Keep a standing weekly interview. Process behavioral signals weekly. Synthesis happens monthly.

---

### ❌ **Building from Personas, Not Problems**

**What it looks like**:
- Team creates detailed persona cards ("Meet Sarah, 35, Ops Manager...")
- Features are designed for the persona, not the problem
- Sarah's features ship; actual ops managers don't use them

**Root cause**: Confusing demographic descriptions with job-to-be-done understanding.

**Fix**: Use personas to segment (different people need different things) — not as a substitute for understanding what job they're trying to do. Always anchor on the job first.

---

## Checklist: Is This Problem Ready for a PRD?

Use before opening `01-Intent-Guide.md`.

### Problem Validation
- [ ] We've talked to at least 5–8 customers about this problem
- [ ] We can name specific customers who have this problem today
- [ ] We've observed the problem directly (not just heard about it second-hand)
- [ ] The problem appears consistently across multiple customers (not just one)

### Opportunity Quality
- [ ] We have an opportunity statement (pattern → need → solution space)
- [ ] The underlying job-to-be-done is identified (not just the feature request)
- [ ] We understand the functional, emotional, and social dimensions of the job

### Readiness
- [ ] We can describe what success looks like in customer behavior terms
- [ ] We have a hypothesis about what to build and why it will work
- [ ] We've prioritized this over other opportunities (not just "it's important")

**If any checkbox is unchecked**: Continue discovery before writing the PRD.

---

## For Coaches: Fostering Discovery Practices

### Before Pilot Starts

- [ ] Does the Intent Architect talk to customers regularly? (If not, schedule this first.)
- [ ] Is there a signal log (support tickets, analytics) the team reviews?
- [ ] Does the team have a backlog of validated opportunities, or a backlog of feature requests?

### During Cohorts

1. **Enforce the PRD Problem Statement**: "How do you know this is a real problem for customers? What's the evidence?"
2. **Distinguish signal types**: When a PM says "customers asked for this," ask: "In an interview, a survey, or a support ticket? What's the underlying job?"
3. **Celebrate discoveries**: When a PM changes direction based on customer evidence, praise the learning — not the original assumption.

### After Graduation

- [ ] Are teams maintaining weekly customer contact?
- [ ] Are PRD Problem Statements traceable to specific customer evidence?
- [ ] Are features with low adoption triggering new discovery (not just being killed silently)?

---

## The Bottom Line

**Discovery is not research. It's the gate before you spend engineering time.**

A PRD written without discovery is a specification built on assumption. The PDLC machinery (Cap 1–6) will execute it faithfully. Faithfully executing a wrong assumption produces a well-built, well-delivered product that customers don't use.

**The sequence**:
1. Continuous discovery → validated opportunities
2. Validated opportunity → PRD Problem Statement (Cap 1)
3. PRD → decomposition, blueprints, work orders (Caps 2–6)
4. Shipped feature → behavioral signal → back to discovery

**Next**: For the step-by-step implementation, see [03-Implementation/00-Discovery-Guide.md](../03-Implementation/00-Discovery-Guide.md). For the hypothesis-forming layer, see [Hypothesis-Driven-Development.md](./Hypothesis-Driven-Development.md).

---

## Resources

### Books
- *Continuous Discovery Habits* by Teresa Torres — The definitive guide to discovery as a continuous practice
- *The Mom Test* by Rob Fitzpatrick — How to talk to customers without getting bad data
- *Competing Against Luck* by Clayton Christensen — Jobs-to-be-Done theory and application
- *Inspired* by Marty Cagan — Product discovery for product teams

### Tools
- Customer interview note template (see `03-Implementation/00-Discovery-Guide.md`)
- Opportunity statement canvas (see `03-Implementation/00-Discovery-Guide.md`)

---

**Last Updated**: February 27, 2026
**Audience**: Intent Architects, coaches, product teams
**Companion docs**: [Hypothesis-Driven-Development.md](./Hypothesis-Driven-Development.md) | [03-Implementation/00-Discovery-Guide.md](../03-Implementation/00-Discovery-Guide.md)
