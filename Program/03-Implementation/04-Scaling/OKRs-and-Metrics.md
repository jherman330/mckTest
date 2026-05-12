# OKRs and Metrics

**TL;DR**: Three things drive value — Revenue, Cost, Customer Bond. Measure what has a clear causal chain to one of those. Everything else is theater.

**Reading Time**: 15 minutes
**Audience**: Program sponsors, coaches, engineering leads

---

## How to Think About Value

Before choosing metrics, agree on what value means. There are only three things that matter:

1. **Revenue** — Did this help you earn more?
2. **Cost / Profit Margin** — Did this reduce what it costs to deliver?
3. **Strength of Customer Bond** — Did clients stay, grow, and trust you more?

Every other metric is a proxy. A proxy is only worth tracking if it has a short, clear causal chain to one of the three above. This document names that chain for every metric recommended.

For regulated industries, add a fourth lens: **Compliance Posture** — did this reduce regulatory exposure, audit burden, or operational risk? In regulated environments, a deployment failure that triggers a regulatory event costs orders of magnitude more than one that doesn't.

---

## Program OKRs (Adoption Level)

These measure whether the PDLC adoption program is on track — separate from delivery quality metrics.

| OKR | Key Results | Green | Yellow | Red |
|-----|-------------|-------|--------|-----|
| **Pilot succeeds** | Teams graduate independently | 100% run loop unassisted | 50-99% | <50% |
| **Coaching capacity builds** | Internal coaches ready by Wave 2 | 2+ coaches leading Wave 2 solo | 1 co-leading | 0 ready |
| **Graduation rate holds at scale** | % of cohort teams passing capability assessment | >80% each wave | 60-80% | <60% |
| **External dependency phases out** | External coaches off-site by Wave 3 | On-call only | Still co-leading | Still leading |
| **Community of Practice active** | Monthly CoP attendance | >70% of team leads | 40-70% | <40% |

**Instrument at program kickoff.** Capacity Reallocation Rate and Intent Preservation Rate require baselines captured before Wave 1 — they cannot be reconstructed after the fact.

---

## PDLC-Specific Metrics

These metrics are specific to the PDLC methodology. They are not yet established industry standards, but they measure what makes PDLC different and are designed to be auditable.

---

### 1. Intent Preservation Rate

**What it measures**: The percentage of delivered features that match the original business intent — without material scope change, rework, or stakeholder revision after delivery.

**How to calculate**: Features delivered without rework revision ÷ Total features delivered × 100

**Targets by PDLC maturity**:

| Wave | Target | Typical Baseline |
|------|--------|-----------------|
| Wave 1 (months 1-3) | >85% | 60-70% |
| Wave 2 (months 4-6) | >88% | — |
| Wave 3+ (months 7+) | >90% | — |

**Value chain**: Industry average rework cost runs 20-40% of total project cost. For a 5-person team at $175K fully-loaded annually, that's $350K-$700K in annual rework exposure. Moving from 65% to 90% intent preservation directly reduces that pool.

**Exception**: Legitimate scope changes initiated by the business should not count against this metric. Track separately as "intent evolution" vs. "intent failure."

**Measurement note**: Define "material revision" before the program starts as: any feature requiring >4 hours of rework after acceptance sign-off. Without that agreement, this metric will be disputed.

**Instrumentation**: Requires consistent logging of rework events by work order. 8090 Software Factory provenance tracking handles this natively. Other stacks: add a rework label in Linear or GitHub Issues and log against the originating work order.

---

### 2. Work Order Cycle Time

**What it measures**: Time from work order creation to merged, production-ready commit.

**How to calculate**: Merge timestamp − Work Order creation timestamp

**Use median, not mean.** Outliers are usually blocked work orders that need a separate process conversation, not a statistics problem.

**Target**: <45 minutes per work order at full maturity (Wave 3+). This is a design target reflecting the atomic work-order format (small scope, bounded context, clear intent), not a claim about individual engineer speed. Industry top-quartile teams typically achieve 1-2 day PR cycle times. Apply this target only to implementation work orders — exclude spike/research work orders.

**Value chain**: Shorter cycle time → more features per sprint → faster time to client value.

**Instrumentation**: CI/CD pipeline timestamps + work order creation timestamp. GitHub Actions and Linear both capture this natively.

---

### 3. Capacity Reallocation Rate

**What it measures**: The percentage of engineering time recovered from non-value-add work and redeployed to new capability development.

**How to calculate**:
- Baseline: Time allocation survey + ticket/task analysis before PDLC adoption
- Post-PDLC: Repeat survey at 30, 60, and 90 days
- Rate = (NVA hours before − NVA hours after) ÷ NVA hours before

**Target**: 40-50% reduction in non-value-add time within 90 days of Wave 1.

**Value chain**: Recovered capacity either reduces headcount need (cost) or accelerates feature delivery (revenue). The structural change — from 10-12 person pods to 5-person delivery teams — is worth $750K-$1M annually per team in fully-loaded engineer costs before any speed gains.

**Instrumentation**: Baseline survey is required before Wave 1. This is the easiest metric to miss and hardest to reconstruct. Schedule it at program kickoff.

---

### 4. Token Cost Per Work Order

**What it measures**: Average AI compute cost per completed work order.

**How to calculate**: Total AI API spend in period ÷ Work orders completed in period

Track separately: input tokens, output tokens, cache hits. A rising cost per work order signals scope creep, context bloat, or poor model routing — all correctable.

**Framing**: This is primarily a delivery efficiency signal for the coaching team, not a client value metric. Use the trend (declining cost per work order over time) as evidence of growing delivery maturity.

**Instrumentation**: AI platform usage API. All major providers (Anthropic, OpenAI, Azure OpenAI) expose this via API or dashboard.

---

## Industry Standard Metrics (DORA)

These are established, well-benchmarked metrics from the DORA research program (now tracking five metrics as of 2024/2025). Name them explicitly when presenting to technical audiences — DORA is the most-cited framework in engineering delivery.

| Metric | What It Measures | Value Driver | Notes |
|--------|-----------------|-------------|-------|
| **Deployment Frequency** | How often code ships to production | Revenue: faster time to value | Elite: on-demand; High: daily-weekly |
| **Lead Time for Changes** | Commit-to-production time | Revenue: delivery speed | Elite: <1 hour; High: 1 day-1 week |
| **Change Failure Rate** | % of deployments causing incidents | Cost + Customer bond | Elite: 0-5%; High: 5-10% |
| **Failed Deployment Recovery Time (MTTR)** | Incident recovery speed | Cost: lower incident cost | Elite: <1 hour; High: <1 day |
| **Rework Rate** *(5th DORA metric, added 2024)* | % of delivered work requiring revision | Cost: direct labor recovery | Directly measured by Intent Preservation Rate |

**Note on AI and DORA**: The 2025 DORA report found that AI adoption consistently boosts deployment frequency and lead time — but also correlates with increased Change Failure Rate and longer recovery times when deployed without structural guardrails. PDLC's Cap 0 (Guardrails) and atomic work-order execution are specifically designed to prevent this AI-instability tradeoff.

---

### EY Proposed: Agent Change Failure Rate

| Metric | What It Measures | Value Driver |
|--------|-----------------|-------------|
| **Agent Change Failure Rate** | Agent-generated deployment rollback rate vs. human-generated | Customer bond: AI trust signal |

This metric — comparing rollback rates for agent-generated vs. human-generated deployments — is not an established DORA metric. It is a valuable internal quality signal during the AI maturity ramp. Track it per wave; the gap should close as PDLC capability matures.

---

## What Not to Measure

These metrics feel relevant but are traps:

| Trap Metric | Why It Fails |
|-------------|-------------|
| **Story points / velocity** | Human throughput measures. Meaningless when agents do execution. Velocity appears infinite if agents write all code; that doesn't mean value delivered scales equally. |
| **Lines of code** | AI generates more code, not necessarily better outcomes. |
| **AI adoption rate** | How many people use a tool says nothing about value created. Measure outcomes, not adoption. |
| **Test coverage % (alone)** | Only meaningful paired with defect escape rate. Coverage without quality signal is theater. |
| **% of code generated by AI** | McKinsey explicitly calls this a "weak proxy" that does not correlate with value delivery. |

---

## Summary: Metrics at a Glance

| Metric | Category | Leading/Lagging | Primary Value Driver |
|--------|----------|-----------------|---------------------|
| Intent Preservation Rate | PDLC-specific | Lagging | Cost (rework elimination) |
| Work Order Cycle Time | PDLC-specific | Leading | Revenue (delivery speed) |
| Capacity Reallocation Rate | PDLC-specific | Lagging | Cost (headcount efficiency) |
| Token Cost Per Work Order | PDLC-specific (internal) | Lagging | Cost (AI infrastructure) |
| Deployment Frequency | DORA standard | Leading | Revenue |
| Lead Time for Changes | DORA standard | Leading | Revenue |
| Change Failure Rate | DORA standard | Lagging | Cost + Customer bond |
| Recovery Time (MTTR) | DORA standard | Lagging | Cost |
| Rework Rate | DORA standard (5th metric) | Lagging | Cost |
| Agent Change Failure Rate | EY proposed | Lagging | Customer bond (trust) |

---

## Instrumentation Checklist

Set this up at program kickoff, not after Wave 1:

- [ ] **Capacity Reallocation Rate baseline** — Time allocation survey administered before coaching begins. Cannot be reconstructed.
- [ ] **Rework event logging** — Label in work order system; coaches log rework events against originating work order.
- [ ] **Work Order cycle time** — CI pipeline timestamps + work order creation timestamps connected.
- [ ] **Token cost tracking** — AI platform usage API integrated into reporting dashboard.
- [ ] **DORA pipeline instrumentation** — Deployment frequency, lead time, change failure rate captured in CI/CD (most modern pipelines do this already).
- [ ] **Agent vs. human change failure rate** — PR labels or commit trailers distinguish agent-generated from human-generated deployments.

---

**Sources**: DORA State of AI-Assisted Software Development 2025; McKinsey "Unlocking the Value of AI in Software Development" 2025; Lean Software Development (Poppendieck); EY.ai for PDLC program data.

---

**Last Updated**: February 24, 2026
**Audience**: Program sponsors, coaches, engineering leads
**Reading Time**: 15 minutes
