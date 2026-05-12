# How to Run Customer Discovery Before Writing a PRD

**TL;DR**: Step-by-step guide for the pre-Cap-1 discovery phase. Use this when you have an idea or assumption — not yet a validated customer problem.

**Reading Time**: 20 minutes

---

## When to Use This Guide

**Use this guide when**:
- Starting work on a new problem area (greenfield, new feature category)
- A pivot or significant change to existing functionality
- New product or new customer segment
- A problem space you haven't investigated with real customers

**Skip this guide when**:
- Bug fixes and well-understood technical improvements
- Incremental improvements to a problem space you've already validated
- Problems that are confirmed by clear behavioral signals (support ticket volume, analytics drop-off)

**If unsure**: Ask "Could I be wrong about whether this problem is real?" If yes, run discovery first.

---

## Pre-Requisite: Define the Outcome First

Before gathering signals, name what outcome you're trying to improve. This keeps discovery focused — without it, you'll gather interesting information that doesn't map to any decision.

**Outcome frame**: "We're trying to [increase/decrease/improve] [measurable thing] for [customer segment]."

**Examples**:
- "We're trying to increase week-2 retention for new enterprise customers"
- "We're trying to decrease time spent on manual reporting for finance managers"
- "We're trying to understand why the onboarding flow has 40% drop-off at step 3"

If you can't state the outcome you're investigating, you're not ready to start discovery.

---

## The 6-Step Discovery Process

### **Step 0: Define the Opportunity Space** (30 minutes)

Fill in the opportunity canvas before gathering any signals. This prevents you from doing open-ended discovery with no question to answer.

**Opportunity Canvas Template**:
```markdown
## Opportunity Canvas: [Working Title]

**Outcome we're trying to improve**:
[What metric or customer behavior do we want to change?]

**Current state we've observed**:
[What's happening today? What's the evidence?]

**Hypothesis about the problem**:
[What do we believe is causing the current state?]

**Customer segment most affected**:
[Who has this problem most acutely?]

**What success looks like**:
[If we solve this, what changes? How will we measure it?]

**What we don't know yet**:
[The specific questions we need discovery to answer]
```

**Example**:
```markdown
## Opportunity Canvas: Manager Reporting Workflow

**Outcome we're trying to improve**:
Reduce churn in the finance segment (currently 18%/year vs. 12% for other segments)

**Current state we've observed**:
Finance managers consistently export data to Excel for weekly exec reports.
Support ticket theme: "Can't share data with people outside the tool"

**Hypothesis about the problem**:
Finance managers need to share data with executive stakeholders who won't
access the product directly. The export-to-Excel workflow is a workaround.

**Customer segment most affected**:
Finance managers at enterprise customers (>500 employees)

**What success looks like**:
Finance managers share reports directly from the product (no manual export).
Adoption ≥60% at 6 weeks. Churn in finance segment drops toward 12%.

**What we don't know yet**:
- Is the export workflow a real pain point, or is it acceptable?
- Who are the "executive stakeholders" receiving reports? What format do they prefer?
- What information goes into the weekly report?
- Are there constraints we don't know about? (approval workflows, format requirements)
```

---

### **Step 1: Gather Signals** (1–2 weeks)

Before interviews, review what you already know. This prevents you from asking customers questions you could answer from existing data.

#### **Where to Look**

**Support tickets**: Search for recurring language around the problem area. Volume + language + emotional intensity.

**Analytics**: Where do users drop off? Which features have low adoption despite high visibility? What are power users doing differently?

**NPS verbatims**: What are low-score respondents citing? What are high-score respondents praising?

**Sales calls and churn interviews**: What are customers saying when they're evaluating or leaving?

**Signal Log Template**:
```markdown
| Date | Source | Signal | Segment | Quote/Data |
|------|--------|--------|---------|-----------|
| 2026-02-01 | Support | Export request | Enterprise | "We need to share this with our CFO but she won't log in" |
| 2026-02-03 | Analytics | Feature drop-off | All | 62% of users who visit export page don't complete |
| 2026-02-10 | NPS verbatim | Frustration | Enterprise | "Sharing with non-users is impossible" |
```

#### **Signal Review Checklist**
- [ ] Reviewed last 90 days of support tickets for relevant keywords
- [ ] Pulled analytics for relevant flow/feature (adoption, drop-off, frequency)
- [ ] Reviewed NPS verbatims from last survey cycle
- [ ] Checked with Sales/CS for recurring objections or requests in this area
- [ ] Logged 10–30 signals in signal log before starting interviews

---

### **Step 2: Conduct Customer Interviews** (1–2 weeks, 5–10 interviews)

Use signals from Step 1 to select interviewees and sharpen your questions. Don't ask about hypotheses — ask about current behavior.

#### **Recruiting**

**Target**: Customers in the affected segment who are experiencing the problem area today.

**Find them via**:
- Customer success team (ask for customers who've mentioned the topic)
- Support ticket authors (reach out to people who wrote tickets in this area)
- NPS respondents (especially low-score respondents who gave verbatims)
- Your own network within target companies

**Script for outreach**:
```
Hi [Name],

I'm [name] from [company]. We're talking to [segment] customers to understand
how you [specific workflow]. We're not selling anything — this is a 30-minute
listening session to help us understand what's working and what isn't.

Would you have 30 minutes in the next two weeks?
```

---

#### **Interview Script Template**

**Duration**: 30 minutes
**Format**: Video call. No slides. Just conversation.

```
[Opening — 2 minutes]
"Thanks for your time. I want to understand how you [workflow area] today —
I'm going to ask about your current process, not about our product.
There are no right answers. The goal is for us to learn."

[Situation questions — 10 minutes]
"Walk me through the last time you [did the relevant task]. What triggered it?"
"Who else is involved in that process?"
"What tools do you use for this?"
"How often does this come up?"

[Problem questions — 10 minutes]
"What's the hardest part of [that process]?"
"Where do you spend the most time?"
"What would you change about it if you could?"
"Has anything gone wrong with this recently? Tell me about it."

[Implication questions — 5 minutes]
"When [hard part] happens, what's the downstream impact?"
"Who else on your team feels this?"
"How much time does this add up to?"

[Closing — 3 minutes]
"Is there anything about this process I haven't asked about that you think
I should understand?"
"Who else on your team would have a strong perspective on this?"
```

**What to listen for**:
- Workarounds (what they do instead of what the product supports)
- Emotional intensity (frustration, embarrassment, pride)
- Frequency language ("every week," "every time we," "constantly")
- Quote-worthy specifics (exact numbers, exact language)
- References to other tools or processes

**What NOT to do**:
- Don't describe features you're considering
- Don't ask "Would you use X?" — hypotheticals don't predict behavior
- Don't defend the current product
- Don't interrupt patterns forming — let them talk

---

#### **Note-Taking Format**

Take notes as close to verbatim as possible. Interpretation comes in synthesis, not during the interview.

```markdown
## Interview: [Name], [Role], [Company] — [Date]

**Context**: [2 sentences on who this is and why they're in scope]

**Situation**: [How they described their current workflow]

**Hard parts** (direct quotes when possible):
- "[Quote]"
- "[Paraphrase of problem]"

**Workarounds they mentioned**:
- [Specific workaround]

**Surprise/unexpected**:
- [Anything that didn't fit the hypothesis]

**Follow-up questions I should have asked**:
- [Things I wish I'd probed further]
```

---

### **Step 3: Synthesize** (2–4 hours)

Turn raw notes into patterns. Do this within 48 hours of your last interview, while the signals are fresh.

**Step 3a: Tag notes by theme**

Read through all interview notes. Add tags for recurring themes:
- `workaround` — when they describe doing something manually that should be automatic
- `frustration` — emotional language, intensity
- `frequency` — how often this comes up
- `downstream-impact` — what breaks because of this problem
- `other-tools` — when they reach outside your product

**Step 3b: Cluster by pattern**

Group similar tags. Look for patterns that appear in 3+ interviews. Give each pattern a name.

Example patterns:
- "Share with non-users" — appears in 7/8 interviews
- "Consistent format for execs" — appears in 5/8 interviews
- "Manual assembly time" — appears in 6/8 interviews

**Step 3c: Write opportunity statements**

For each significant pattern, write an opportunity statement.

**Opportunity Statement Template**:
```
We've observed [pattern] in [segment], which suggests [underlying need],
which we could address by [solution space].
```

**Synthesis Canvas Template**:
```markdown
## Synthesis Canvas: [Topic]

**Interviews conducted**: [N]
**Interviews in scope**: [Segment]

### Pattern 1: [Name]
- **Appeared in**: [N/N interviews]
- **Representative quote**: "[Direct quote from interview]"
- **Opportunity statement**: "We've observed [X] in [segment], which suggests [Y], which we could address by [Z]."

### Pattern 2: [Name]
...

### Patterns We Expected That Didn't Appear
- [Hypothesis that wasn't confirmed — equally important to note]
```

---

### **Step 4: Form a Hypothesis** (30 minutes)

From your opportunity statements, choose the strongest one to pursue. Then write the solution hypothesis.

**See [Hypothesis-Driven-Development.md](../01-Foundations/Hypothesis-Driven-Development.md)** for the full framework. Use this template:

```
We believe [action/feature]
will result in [customer behavior change]
for [segment].

We'll know when [measurable signal] [moves in direction] by [amount]
within [timeframe].

We'll know it didn't work if [invalidating signal] by [timeframe].
```

**At this step, you're committing to one opportunity to pursue.** The others go into a prioritized backlog — they're not abandoned, they're sequenced.

---

### **Step 5: Prioritize** (1 hour)

If you have multiple opportunity statements worth pursuing, use RICE to choose which to address first.

**RICE Scoring** (see also [05-Reference/Prioritization-Framework.md](../05-Reference/Prioritization-Framework.md)):

```
RICE Score = (Reach × Impact × Confidence) / Effort
```

| Factor | Definition | Scale |
|--------|-----------|-------|
| **Reach** | How many customers affected per quarter | # of customers |
| **Impact** | How significantly does this move the outcome metric | 0.25 (minimal) / 0.5 / 1 (medium) / 2 / 3 (massive) |
| **Confidence** | How confident are you in Reach × Impact estimates | 50% (low) / 80% / 100% (high) |
| **Effort** | Person-weeks to build | # of person-weeks |

**RICE Scoring Template**:
```markdown
| Opportunity | Reach | Impact | Confidence | Effort | RICE |
|-------------|-------|--------|-----------|--------|------|
| [Opp 1]     | 200   | 2      | 80%       | 3 wks  | 107  |
| [Opp 2]     | 500   | 1      | 50%       | 2 wks  | 125  |
| [Opp 3]     | 100   | 3      | 100%      | 4 wks  | 75   |
```

**Highest RICE score** = highest priority. Exceptions require explicit justification (strategic bet, technical dependency, regulatory requirement).

---

### **Step 6: Discovery Exit Gate**

Before opening `01-Intent-Guide.md`, pass the exit gate. If any check fails, return to the relevant step.

```markdown
## Discovery Exit Gate

**Problem**: [Working title of the opportunity]

- [ ] **Problem validated**: Appeared in ≥5 customer interviews, not just assumed
- [ ] **Segment defined**: I can name the specific customers with this problem
- [ ] **Opportunity statement written**: Pattern → need → solution space
- [ ] **Hypothesis formed**: I know what I'm testing and what success looks like
- [ ] **Priority justified**: This is the highest-RICE opportunity available, or the exception is documented

**Next step**: [01-Intent-Guide.md](./01-Intent-Guide.md) — Step 1 is the Problem Statement, which should be drawn directly from the opportunity statement above.
```

---

## Common Mistakes

### ❌ **Starting Interviews Before Reviewing Existing Signals**

You'll ask customers questions the support tickets already answered. Worse, you'll miss patterns you would have seen if you'd read the tickets first.

**Fix**: Always run Step 1 (gather signals) before Step 2 (conduct interviews).

---

### ❌ **Asking Solution Questions in Interviews**

"Would you use a feature that..." / "Do you think X would help?" — These predict nothing. Customers say yes to features they'll never use.

**Fix**: Ask about current behavior. "What do you do today?" "What's the hardest part?" "Walk me through the last time you did this."

---

### ❌ **Stopping at 3 Interviews**

Three interviews confirm your prior belief. Eight interviews surface the exceptions that usually matter most.

**Fix**: Interview until saturation — when the last 2–3 interviews add no new patterns. For most problem areas, that's 6–10 interviews.

---

### ❌ **Skipping Synthesis**

Raw notes aren't insights. Patterns aren't visible in individual notes — they emerge from comparison across all interviews.

**Fix**: Block 2–4 hours for synthesis within 48 hours of your last interview. Do it before you share findings.

---

## Connecting Discovery to Cap 1

The discovery exit gate connects directly to the first step of `01-Intent-Guide.md`.

**Step 1 of 01-Intent-Guide.md asks for a Problem Statement**. That Problem Statement should be a validated finding, not an assumption.

**From discovery, you have**:
- The validated problem (from interview patterns)
- The customer segment (who has this problem)
- The current workaround (behavioral evidence)
- The cost (time, downstream impact)
- The success metric (from your hypothesis)

**In the PRD Problem Statement**:
```markdown
## Problem Statement

**Current State**: [Describe the workaround or friction from your interviews]
**Impact**: [Quantify from interviews — "8 of 10 customers interviewed; ~45 min/week"]
**Desired State**: [From your hypothesis — what behavior changes if solved]
**Success Metrics**: [Pre-committed metrics from your hypothesis statement]
```

The Problem Statement in the PRD is not a new document — it's the opportunity statement translated into PRD format.

---

**Last Updated**: February 27, 2026
**Audience**: Intent Architects, Product Managers
**Prerequisite for**: [01-Intent-Guide.md](./01-Intent-Guide.md) (Cap 1 Implementation)
**Companion docs**: [01-Foundations/Discovery-Practices.md](../01-Foundations/Discovery-Practices.md) | [05-Reference/Prioritization-Framework.md](../05-Reference/Prioritization-Framework.md) | [01-Foundations/Hypothesis-Driven-Development.md](../01-Foundations/Hypothesis-Driven-Development.md)
