# Prioritization Framework

**TL;DR**: Discovery surfaces more opportunities than any team can build. Without a framework, the loudest voice wins. RICE scoring turns opinion into structured judgment.

**Reading Time**: 12 minutes

---

## The Prioritization Problem

**Discovery gives you a list of validated opportunities. Prioritization determines which one to pursue first.**

Without a framework:
- The most recently requested feature wins (recency bias)
- The most enthusiastic stakeholder wins (HiPPO — Highest Paid Person's Opinion)
- The team builds what they find interesting (builder bias)
- Strategic opportunities get deferred indefinitely because urgent tactical requests fill the queue

With a framework:
- Every opportunity is evaluated on the same dimensions
- Trade-offs are explicit and visible
- Overrides require explanation (and are documented)
- Patterns emerge across decisions over time

**The goal**: Not to automate the decision, but to make the factors explicit so the team reasons from the same inputs.

---

## RICE Scoring

RICE is the primary prioritization method in PDLC. It scores opportunities on four dimensions and produces a comparable score.

```
RICE Score = (Reach × Impact × Confidence) / Effort
```

### **Reach**

How many customers are affected by this opportunity per quarter?

**Count**: Unique customers (not sessions, not page views). The number of distinct people who encounter this problem.

**Timeframe**: Per quarter (13 weeks). This normalizes across opportunities that affect different volumes.

**Examples**:
- 200 customers use the report export flow per quarter
- 1,500 customers go through the onboarding sequence per quarter
- 50 customers are enterprise finance managers with the sharing problem

---

### **Impact**

How significantly does solving this opportunity improve the outcome metric?

**Use a fixed scale** (don't invent your own):

| Score | Meaning |
|-------|---------|
| 3 | Massive impact — will substantially move the outcome metric |
| 2 | High impact — significant improvement, clearly felt |
| 1 | Medium impact — noticeable improvement |
| 0.5 | Low impact — marginal improvement |
| 0.25 | Minimal impact — barely noticeable |

**The outcome metric** should be named (e.g., "week-4 retention," "churn rate," "time-to-first-value"). Impact is assessed against that specific metric, not vaguely.

---

### **Confidence**

How confident are you in your Reach and Impact estimates?

**Use percentages**:

| Confidence | Meaning |
|------------|---------|
| 100% | High confidence — strong quantitative and qualitative data |
| 80% | Good confidence — mixed qualitative and quantitative evidence |
| 50% | Low confidence — mostly qualitative, limited data |
| 20% | Very low — gut feeling or secondhand information |

**Confidence factors**:
- Number of customer interviews that confirmed this problem
- Strength of behavioral signals (analytics drop-off, support volume)
- Whether Reach is measured or estimated
- Whether Impact has any precedent from past features or experiments

---

### **Effort**

How many person-weeks does this take to build?

**Count**: Total person-weeks across all roles (engineering, design, PM time for spec). Not calendar time — actual people × weeks.

**Be conservative**: Teams consistently underestimate. Build in at least 20% buffer for unknowns.

**Examples**:
- Small feature (UI change, minor API addition): 1–2 person-weeks
- Medium feature (new flow, backend + frontend): 3–6 person-weeks
- Large feature (new capability, architectural change): 8–15 person-weeks

---

### **Worked Example**

| Opportunity | Reach | Impact | Confidence | Effort | RICE |
|-------------|-------|--------|-----------|--------|------|
| Email report sharing | 150 | 2 | 80% | 3 wks | **80** |
| Onboarding checklist | 600 | 1 | 80% | 2 wks | **240** |
| Custom dashboard builder | 80 | 3 | 50% | 10 wks | **12** |
| Bulk user import (admin) | 30 | 2 | 100% | 2 wks | **30** |
| Mobile app improvements | 400 | 0.5 | 80% | 4 wks | **40** |

**Reading this table**:
- Onboarding checklist scores highest (240). High reach, good confidence, low effort.
- Custom dashboard builder scores lowest (12). Despite high impact potential, low reach, low confidence, and very high effort combine badly.
- Email report sharing is the second-lowest — but it may still be worth doing if the finance churn problem is strategic (see "When to Override RICE" below).

---

## Opportunity Sizing: Connecting to Business Terms

RICE gives a relative score. For significant investments, translate impact into business terms.

**Retention impact template**:
```
If [N] customers have this problem and [X%] churn annually due to it,
solving it could retain [N × X%] customers per year.
At [$ACV] average contract value, that's [$X] in retained ARR.
```

**Time savings template**:
```
If [N] customers spend [M minutes] per [period] on this workaround,
solving it saves [N × M / 60] hours per [period] for customers.
Mapped to internal productivity: [X FTE equivalent] hours per year.
```

**This calculation isn't for the RICE score** — it's for communicating the priority decision to stakeholders who think in dollar terms, not RICE scores.

---

## Portfolio View: Managing Multiple Opportunities

At any time, a team should have 3–5 opportunities in different stages of discovery and development.

**Healthy portfolio**:
```
[Building Now]   — 1-2 opportunities in active development
[Validated]      — 2-3 opportunities with exit gate passed, queued for PRD
[In Discovery]   — 2-3 opportunities being researched
[Signal Watch]   — 3-5 emerging signals being monitored, not yet in discovery
```

**Why this matters**: Discovery takes 2–4 weeks. If you only start discovery when the current build is done, you have a gap. The portfolio keeps discovery and delivery running in parallel.

---

## When to Override RICE

RICE is a structured input to the decision, not the decision itself. Override is sometimes justified — but requires documentation.

### **Override 1: Strategic Bets**

**Situation**: A low-RICE opportunity is central to a new market or segment entry.

**Justification**: "We're entering the finance vertical. The email sharing feature is table stakes for that segment even if the RICE score is low based on current finance customer count."

**Documentation**: State the strategic rationale. State what "validated" means for the bet (what would you need to see to continue investing in that direction?).

---

### **Override 2: Technical Dependencies**

**Situation**: A low-RICE feature must be built before a high-RICE feature can be built.

**Justification**: "The bulk import feature (RICE: 30) is a prerequisite for the enterprise onboarding flow (RICE: 180). We build bulk import to unblock the higher-value opportunity."

**Documentation**: Name the dependency explicitly. Confirm the high-RICE opportunity will actually ship (don't build prerequisites for features that might get deprioritized).

---

### **Override 3: Regulatory or Compliance Requirements**

**Situation**: A feature is legally required regardless of RICE score.

**Justification**: "SOC 2 Type II audit requires audit logging of admin actions. This is non-negotiable."

**Documentation**: Name the regulatory driver. Date-bound if applicable.

---

## Prioritization Table Template

Copy this for your team's opportunity backlog:

```markdown
## Opportunity Backlog: [Product Area] — [Date]

**Outcome metric we're optimizing**: [Metric name]

| Opportunity | Reach | Impact | Confidence | Effort | RICE | Status |
|-------------|-------|--------|-----------|--------|------|--------|
| [Opp 1]     |       |        |           |        |      | In Discovery |
| [Opp 2]     |       |        |           |        |      | Validated |
| [Opp 3]     |       |        |           |        |      | Building |

**Overrides (if any)**:
- [Opportunity]: [Rationale for override of RICE order]
```

---

## Connecting to Cap 1

**RICE output feeds directly into the PRD queue.**

When an opportunity clears the discovery exit gate (`00-Discovery-Guide.md` Step 6) and reaches the top of the RICE-sorted backlog, it's ready to become a PRD.

**The RICE score informs the PRD Problem Statement's "Impact" section**:
```markdown
## Problem Statement

**Impact**: 150 enterprise customers affected quarterly. At current churn rates,
this segment loses $420K ARR annually. RICE: 80. Validated in 8 interviews.
```

This makes the "why we're building this" traceable from the PRD back to the discovery and prioritization work.

---

## Anti-Patterns

### ❌ **Scoring to Justify Pre-Made Decisions**

**What it looks like**: Team decides what to build, then fills in RICE numbers that produce the "right" answer.

**Fix**: Score before the discussion. Surface the numbers first, then discuss.

---

### ❌ **Ignoring Confidence**

**What it looks like**: Team assigns Impact: 3, Reach: 500, but has no customer interviews and no data. Confidence is 100%.

**Fix**: Confidence reflects evidence quality. If you have only one interview, Confidence is 50% maximum. If you have no interviews, Confidence is 20%.

---

### ❌ **Optimizing for Output, Not Outcome**

**What it looks like**: Team measures Effort in story points or features shipped. Measures Impact in "users will like it."

**Fix**: Impact must connect to a named outcome metric (retention, churn, adoption rate, time-to-value). Effort should be in person-weeks.

---

### ❌ **Treating RICE as the Final Word**

**What it looks like**: Team applies RICE, top-ranked opportunity wins, no discussion.

**Fix**: RICE is input to a conversation, not a calculator output. The conversation matters — specifically, are the estimates grounded in evidence? Does the outcome metric matter to the business this quarter? Are there overrides to document?

---

## The Bottom Line

**Prioritization is a discipline, not a vote.**

RICE makes trade-offs visible and keeps the loudest voice from automatically winning. It's not perfect — it depends on the quality of the estimates. But it forces the team to think about the same four dimensions and make the judgment explicit.

**Where this connects**:
- Discovery (00-Discovery-Guide.md) → produces validated opportunity statements
- RICE scoring → sequences validated opportunities
- Top-RICE opportunity → becomes next PRD (01-Intent-Guide.md)
- PRD success metrics → confirm the hypothesis (OKRs-and-Metrics.md)

---

**Last Updated**: February 27, 2026
**Audience**: Intent Architects, Delivery Leads, coaches
**Companion docs**: [03-Implementation/00-Discovery-Guide.md](../03-Implementation/00-Discovery-Guide.md) | [04-Scaling/OKRs-and-Metrics.md](../04-Scaling/OKRs-and-Metrics.md)
