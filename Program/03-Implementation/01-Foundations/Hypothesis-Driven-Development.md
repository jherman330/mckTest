# Hypothesis-Driven Development

**TL;DR**: Every PRD encodes a hypothesis. Treating feature work as hypothesis testing changes how teams make decisions — and catches wrong assumptions before they become expensive.

**Reading Time**: 15 minutes

---

## Executive Brief

### What It Is

**Hypothesis-driven development** = Treating every feature as a testable prediction about customer behavior, with explicit decision rules for what constitutes success or failure.

**Traditional approach**:
- Team builds feature X
- Launches feature X
- Checks if "users like it"
- No clear success criteria defined in advance
- Feature stays live regardless of outcome

**Hypothesis-driven approach**:
- Team states: "We believe feature X will increase metric Y by Z% for segment S within N weeks"
- Defines what confirms the hypothesis (metric Y moves)
- Defines what invalidates it (metric Y doesn't move, or moves in wrong direction)
- Ships the minimum test to find out
- Acts on the result

**The shift**: From building to learn at the end to testing to learn before full investment.

---

### Why It Matters

**Every PRD encodes a belief about what customers will do.** The choice is whether that belief is explicit (and testable) or implicit (and unexamined).

When hypotheses are implicit:
- Success is defined after results are known (HARKing — hypothesizing after results known)
- Teams rationalize any result as expected ("it's early, give it time")
- Low-performing features stay live because there's no decision rule to kill them
- Learning doesn't accumulate — each feature is a one-off

When hypotheses are explicit:
- Teams commit to decision rules before they can be influenced by results
- Conflicting data triggers investigation, not rationalization
- Features that don't perform are killed quickly (low sunk cost)
- Learning accumulates — each test informs the next hypothesis

**In PDLC**: AI agents execute work orders in 45 minutes. Speed means more tests per quarter. More tests only produce faster learning if each test is designed to teach something specific.

---

### What Good Looks Like

**High-hypothesis-hygiene teams**:
- Every PRD has an explicit success metric defined before build starts
- Teams can describe what would falsify their assumption
- Features that don't move the metric are killed or pivoted within 6 weeks
- Post-mortems include "what did we learn about the hypothesis"

---

## Implementation Guide

### The Hypothesis Stack

Product decisions involve three levels of hypothesis. Keeping them separate prevents mixing evidence types.

#### **Level 1: Product Hypothesis**
*Does this problem deserve a solution?*

"We believe [problem] is real and frequent enough for [segment] that solving it will [business outcome]."

This is validated by discovery (see [Discovery-Practices.md](./Discovery-Practices.md)). Before writing the PRD.

**Example**: "We believe finance managers spend significant time on manual report assembly because they need to share data with executives who won't log into the system. Solving this will reduce churn in the finance segment."

---

#### **Level 2: Solution Hypothesis**
*Will our specific solution solve the problem?*

"We believe [this approach] will result in [customer behavior change] for [segment]. We'll know when [metric] moves by [amount] within [timeframe]."

This is validated by shipping and measuring. Cap 4 (Work Orders) executes it. Cap 6 (Sync) checks that what shipped matches what was specified.

**Example**: "We believe email-based report delivery will result in finance managers reducing their manual export workflow by 80%. We'll know when: adoption >60% of eligible managers at 6 weeks, and support ticket volume for 'export' drops >40%."

---

#### **Level 3: Technical Hypothesis**
*Will our architecture handle the load?*

"We believe [this design decision] will perform within [constraints] under [conditions]."

This is validated by technical testing. Blueprint (Cap 3) defines the architecture. Guardrails (Cap 0) enforce quality gates.

**Example**: "We believe a serverless email delivery queue will handle burst traffic up to 10,000 reports/hour with <2 second p95 delivery latency."

---

### Hypothesis Statement Template

```
We believe [action/feature]
will result in [customer behavior change]
for [segment].

We'll know when [measurable signal] [moves in direction] by [amount]
within [timeframe].

We'll know it didn't work if [invalidating signal] by [timeframe].
```

**Example — complete**:
```
We believe adding email-based report sharing
will result in finance managers completing their weekly exec reporting
without manual data export.

We'll know when:
- Feature adoption ≥60% of finance managers at 6 weeks
- Manual export actions for affected reports drop ≥40% at 6 weeks

We'll know it didn't work if:
- Adoption <30% at 6 weeks despite notification and onboarding
- Support tickets for "sharing" increase (suggests UX problems)
```

---

### Experiment Design: Minimum Viable Tests

The hypothesis determines the test. The test should be the smallest thing that produces a decision-quality signal.

#### **Option 1: Prototype + User Test**

**When**: Testing whether the solution approach makes sense to users before full build.

**What**: Build a clickable mockup or Figma prototype. Show 5–8 users. Watch them use it. Ask about their mental model.

**Decision rule**: If ≥6/8 users can complete the task without assistance → build. If not → redesign.

**Time**: 1–2 weeks.

---

#### **Option 2: Fake Door Test**

**When**: Testing whether customers want a capability before building it.

**What**: Add a button or link for the feature. When clicked, show "Coming Soon — would you use this? [Yes / No]." Measure click rate.

**Decision rule**: If ≥15% of relevant users click → there's demand. If <5% → revisit priority.

**Time**: 1 week to ship, 2 weeks of measurement.

---

#### **Option 3: Concierge (Manual First)**

**When**: Testing whether customers value the outcome before building the automation.

**What**: Do the thing manually for 5–10 customers. If they value it, automate it.

**Example**: Before building automated email reports, manually send reports to 10 finance managers for 3 weeks. Measure adoption and feedback.

**Decision rule**: If customers use the manual version consistently → automate. If they don't → the hypothesis was wrong.

**Time**: 2–4 weeks of manual operation.

---

#### **Option 4: Ship Small + Measure**

**When**: The risk of building is low, and the measurement is the test.

**What**: Ship the minimum implementation. Measure against pre-committed metrics. Act on the result.

**Decision rule**: Pre-committed in the hypothesis statement. Don't change the decision rule after you see the results.

**Time**: Build (variable), plus measurement window (2–6 weeks).

---

### Decision Rules: Pre-Commit to What Validated Means

**The most important discipline in hypothesis-driven development**: Decide what constitutes validation before running the experiment.

**Why**: Humans are skilled at rationalizing results after the fact. "Adoption was only 20%, but the people who used it really loved it" is not a validated hypothesis. It's a story built from survivors.

**Pre-commitment prevents**:
- Changing the goalposts after seeing low numbers
- Declaring success because a subset of users responded
- HARKing (presenting after-the-fact discoveries as if they were pre-planned)

**Template**:
```
This hypothesis is confirmed if: [specific measurable signal by specific date]
This hypothesis is invalidated if: [specific measurable signal by specific date]
If results are ambiguous, we will: [specific action — extend measurement / narrow segment / pivot]
```

**The invalidation condition matters as much as the confirmation condition.** A hypothesis without a falsification criterion isn't a hypothesis — it's an assertion.

---

### Build-Measure-Learn in PDLC

PDLC's structure maps directly to the scientific method:

| Scientific Method | PDLC Step | What It Produces |
|------------------|-----------|-----------------|
| Observation | Discovery Practices | Validated customer problem |
| Hypothesis | PRD Problem Statement | Testable prediction |
| Experiment design | Decomposition + Blueprints | Smallest buildable test |
| Data collection | Work Orders (execution) | Shipped feature |
| Analysis | OKRs + Metrics measurement | Signal vs. prediction |
| Conclusion | Sync + team retrospective | Validated or invalidated |
| New hypothesis | Next PRD | Refined understanding |

**The PDLC-specific advantage**: Atomic work orders (< 45 min) make experiments cheap. A hypothesis that takes 3 work orders to test is a 2-hour investment. You can run many tests per quarter. Each test produces signal. Signal accumulates into understanding.

---

## Anti-Patterns

### ❌ **Untestable Hypotheses ("Users Will Love This")**

**What it looks like**:
- "Customers want a better experience"
- "This will improve engagement"
- "Users have been asking for this"

**Root cause**: Hypothesis is stated in outcome language that can't be falsified.

**Fix**: Attach a metric, a direction, a magnitude, and a timeframe. "Better experience" → "Support ticket volume for [flow] drops ≥30% within 60 days of ship."

---

### ❌ **HARKing (Hypothesizing After Results Known)**

**What it looks like**:
- Feature shipped with no success criteria
- Adoption was 12%
- Team reports: "We expected early adopters to engage deeply — that's what we saw"
- Decision: Continue

**Root cause**: No pre-commitment. The story is written after the data.

**Fix**: Write the hypothesis statement before the build starts. Make it visible to the whole team. Don't change it.

---

### ❌ **Survivor Bias in Measurement**

**What it looks like**:
- Feature adoption is 15%
- The 15% report high satisfaction
- Team reports: "Our power users love it"
- Decision: Keep and expand

**Root cause**: Measuring only users who stayed, not users who didn't start.

**Fix**: Include both engagement (adoption) and retention in the measurement window. "15% adopted" is not a success metric if your hypothesis was about broader adoption.

---

### ❌ **Hypothesis Theater (Going Through the Motions)**

**What it looks like**:
- Team writes a hypothesis statement
- Feature builds regardless of hypothesis outcome
- Hypothesis is never referenced again

**Root cause**: Hypothesis is a ritual, not a decision mechanism.

**Fix**: Put the hypothesis in the PRD header. Put the decision rules in the team's OKR tracker. Review outcomes at the next retrospective. Act on the result.

---

## Checklist: Is This PRD a Testable Hypothesis?

- [ ] **Product hypothesis stated**: "We believe [problem] is real for [segment] because [evidence from discovery]"
- [ ] **Solution hypothesis stated**: "We believe [approach] will result in [behavior change] for [segment]"
- [ ] **Confirmation signal defined**: Specific metric + direction + magnitude + timeframe
- [ ] **Invalidation signal defined**: Specific metric + threshold that tells us to stop
- [ ] **Minimum viable test chosen**: Prototype / fake door / concierge / ship small
- [ ] **Decision rule pre-committed**: Written and visible before the build starts

---

## For Coaches: Building Hypothesis Discipline

### During Cohorts

1. **Add hypothesis to the PRD template**: "What do you believe, and how will you know you're wrong?"
2. **Review outcomes of previous work orders**: "Last week's work order shipped. What were the pre-committed success criteria? What did the data show?"
3. **Celebrate invalidation**: "You shipped, measured, and discovered you were wrong. That's the system working. What's your next hypothesis?"

### After Graduation

- [ ] Are PRDs including success metrics defined before build?
- [ ] Are features with low adoption triggering investigation, not just being deprioritized silently?
- [ ] Is the team accumulating learning across hypotheses (pattern across features), or treating each feature as a one-off?

---

## The Bottom Line

**Every feature build is a prediction. The question is whether the prediction is visible.**

Hypothesis-driven development makes the prediction explicit, attaches it to a measurement, and creates a decision rule that forces action when the prediction is wrong.

In PDLC, this maps directly to the pipeline:
- Cap 1 (Intent) → encodes the solution hypothesis in the PRD
- Caps 2–4 (Decompose, Blueprint, Work Orders) → design and execute the minimum test
- OKRs + Metrics → track whether the hypothesis was confirmed
- Cap 6 (Sync) → checks that what shipped matches what was tested

**The discipline**: Pre-commit before you build. Measure honestly. Act on the result.

**Next**: See [Discovery-Practices.md](./Discovery-Practices.md) for how to form good product hypotheses from customer evidence, and [03-Implementation/00-Discovery-Guide.md](../03-Implementation/00-Discovery-Guide.md) for the step-by-step process.

---

## Resources

### Books
- *Lean Startup* by Eric Ries — Build-Measure-Learn loop; minimum viable product
- *Testing Business Ideas* by Bland & Osterwalder — Experiment design catalog
- *Continuous Discovery Habits* by Teresa Torres — Hypothesis formation in product practice

---

**Last Updated**: February 27, 2026
**Audience**: Intent Architects, coaches, delivery leads
**Companion docs**: [Discovery-Practices.md](./Discovery-Practices.md) | [04-Scaling/OKRs-and-Metrics.md](../04-Scaling/OKRs-and-Metrics.md)
