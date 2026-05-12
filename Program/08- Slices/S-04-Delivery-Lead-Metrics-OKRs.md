# S-04 — Delivery Lead: Metrics + OKRs

**Persona**: Delivery Lead / Engineering Manager
**Topic**: Metrics + OKRs — what to track, what the targets are, what reporting looks like
**Use When**: Pre-Wave-1 planning; baseline setup; first exec sponsor reporting conversation; any time someone asks "how will we know this worked?"
**Reading Time**: 6 minutes
**Presentation Time**: 20-25 minutes

---

## Who This Is For

For a Delivery Lead or Engineering Manager who has committed to running a PDLC adoption and needs to know exactly what to measure, what the targets are, what to report to the exec sponsor, and — critically — what must be set up before Wave 1 starts.

---

## The One Thing They Need to Leave With

You cannot prove the program worked without a baseline — and the baseline must be captured before coaching starts, because it cannot be reconstructed afterward.

---

## Content

### The Setup Problem

You will be asked to prove PDLC worked. Before that conversation, two things need to be true:

1. You agreed on what success looks like before the program started
2. You captured baseline measurements before coaching changed anything

Most programs fail the second one. They run Wave 1, see improvements, and then realize they have no pre-PDLC reference point. "Teams are faster" is not a business case. "Intent Preservation Rate went from 67% to 89% in 90 days" is.

Run your baseline surveys and instrument your metrics before the first cohort session. Not during. Not after. Before.

---

### Three Tiers of Metrics

**Tier 1: Program OKRs** — Is the adoption on track?

These measure whether your program is progressing correctly — separate from whether PDLC itself is working. If the program stalls, these tell you where.

| OKR | Green | Yellow | Red |
|-----|-------|--------|-----|
| Graduation rate per wave | >80% | 60-80% | <60% |
| Internal coaches ready by Wave 2 | 2+ co-leading | 1 co-leading | 0 ready |
| External coaches on-call by Wave 3 | On-call only | Still co-leading | Still leading |
| Community of Practice active | >70% attendance | 40-70% | <40% |

---

**Tier 2: PDLC-Specific Metrics** — Is the methodology working?

These measure what makes PDLC different. Not industry-standard, but designed to be auditable.

**Intent Preservation Rate** — the most important metric.
What it measures: The percentage of features delivered without material rework after acceptance. Baseline is 60-70% for most teams. Target: >85% at Wave 1, >90% by Wave 3.
How to measure: Flag any feature requiring >4 hours of rework after acceptance sign-off. Track against total features delivered. Define "material rework" before Wave 1 — without this agreement, the metric will be disputed.
Value chain: Industry rework runs 20-40% of total project cost. Moving from 67% to 90% intent preservation directly recovers that cost.

**Work Order Cycle Time** — the leading signal.
What it measures: Time from work order creation to merged, production-ready commit.
How to measure: Merge timestamp minus work order creation timestamp. Use median, not mean — outliers are process problems, not statistics problems.
Target: <45 minutes at full maturity. Apply only to implementation work orders — exclude spike/research work.
Value chain: Shorter cycle time = more features per sprint = faster delivery.

**Capacity Reallocation Rate** — the structural proof.
What it measures: The percentage of engineering time recovered from non-value-add work (waiting, translating requirements, context-switching, rework) and redeployed to new delivery.
How to measure: Time allocation survey before PDLC, repeated at 30, 60, and 90 days after coaching begins.
Target: 40-50% reduction in NVA time within 90 days of Wave 1.
Warning: This metric requires a pre-Wave-1 baseline. It cannot be reconstructed. Administer the survey in 06-Appendices/Surveys/ before the first cohort session.

---

**Tier 3: DORA Standards** — Is engineering health improving?

DORA is what technical audiences know and trust. Run these alongside PDLC-specific metrics.

| Metric | What It Measures | Elite Benchmark |
|--------|-----------------|-----------------|
| Deployment Frequency | How often code ships | On-demand |
| Lead Time for Changes | Commit to production | <1 hour |
| Change Failure Rate | % of deployments causing incidents | 0-5% |
| Recovery Time (MTTR) | Incident recovery speed | <1 hour |
| Rework Rate (5th metric, 2024) | % of work requiring revision | Directly overlaps Intent Preservation Rate |

Also track: **Agent Change Failure Rate** — rollback rate for agent-generated deployments vs. human-generated. Not a DORA standard, but a useful trust signal as your teams ramp AI usage.

---

### What Not to Measure

These feel relevant but are traps:

| Trap Metric | Why It Fails |
|-------------|-------------|
| Story points / velocity | Meaningless when agents do execution — velocity appears infinite but doesn't correlate with value |
| Lines of code | AI generates more code, not necessarily better outcomes |
| AI adoption rate | How many people use a tool says nothing about value created |
| Test coverage % (alone) | Only valid paired with defect escape rate. Coverage without quality signal is theater. |
| % of code written by AI | McKinsey explicitly called this out as a "weak proxy" that does not correlate with delivery value |

---

### Reporting to the Exec Sponsor

Monthly minimum. Bring three things:

1. **Program health**: Graduation rate for most recent wave, coach development status, any gate at risk
2. **Metric progress**: Intent Preservation Rate trend, WO cycle time trend, Capacity Reallocation Rate vs. baseline
3. **Blockers requiring exec action**: Team time being pulled, tooling approvals pending, political obstacles

Keep it to 15 minutes. The exec does not need to understand the metrics framework — they need to see Green/Yellow/Red and know what you need from them.

---

### Instrumentation Checklist

Set this up before Wave 1, not after:

- [ ] **Baseline surveys administered** — Team Before and Executive Before surveys (06-Appendices/Surveys/)
- [ ] **"Material rework" defined** — >4 hours post-acceptance sign-off. Document and get agreement.
- [ ] **Rework logging in place** — Label in Linear/GitHub Issues; coaches log rework events against originating work order
- [ ] **WO cycle time captured** — CI pipeline timestamps connected to work order creation timestamps
- [ ] **DORA metrics instrumented** — Deploy frequency, lead time, change failure rate from CI/CD (most pipelines already have this)
- [ ] **Token cost tracking (optional)** — AI platform usage API for cost-per-work-order trending

---

## Presentation Outline

**Format**: Working session — slides + instrumentation planning
**Delivery Time**: 20-25 minutes + planning discussion
**Slide Count**: 7 slides

---

**Slide 1: What You'll Need to Prove This Worked**
- Headline: "Two things must be true: agreed success criteria + pre-PDLC baseline."
- Visual: Timeline showing baseline window (before Wave 1) vs. measurement window (during/after)
- Speaker note: "Most programs fail the second one. We're going to make sure you don't."

---

**Slide 2: Three Tiers of Metrics**
- Visual: Three-tier pyramid — Program OKRs / PDLC-Specific / DORA Standards
- One sentence per tier explaining what each measures and who cares
- Speaker note: "You own all three. They answer different questions for different audiences."

---

**Slide 3: Program OKRs — Is the Adoption On Track?**
- Visual: Green/Yellow/Red table (graduation rate, coach readiness, external exit, CoP attendance)
- Key point: These measure the program, not the methodology. If these go yellow, investigate the program structure before blaming PDLC.
- Speaker note: "Graduation rate below 80% for two consecutive waves is a program failure mode, not a team failure."

---

**Slide 4: The Three PDLC Metrics**
- Visual: Three cards — Intent Preservation Rate / WO Cycle Time / Capacity Reallocation Rate
- Per metric: what it measures, how to calculate, Wave 1 target, instrumentation requirement
- Callout box: "Capacity Reallocation Rate requires a baseline survey BEFORE Wave 1. No exceptions."
- Speaker note: "Intent Preservation Rate is the one the CFO will ask about. Make sure your definition of 'material rework' is agreed before you start counting."

---

**Slide 5: DORA Standards**
- Visual: Five-metric table with elite benchmarks
- Key point: These are what technical audiences trust. Running DORA alongside PDLC-specific metrics gives you cross-validation.
- Add: Agent Change Failure Rate as your AI-specific trust signal
- Speaker note: "The 2025 DORA report shows AI adoption boosts throughput and increases change failure rate simultaneously — without structure. Your Change Failure Rate trend is the evidence that PDLC's guardrails are working."

---

**Slide 6: What Not to Measure**
- Visual: Crossed-out list — story points, LOC, AI adoption rate, coverage alone, % AI-generated code
- One line per trap explaining why it fails
- Speaker note: "These will be suggested. Have a one-sentence answer ready for each. They measure activity, not outcomes."

---

**Slide 7: Instrumentation Checklist**
- Visual: Checklist — 6 items to complete before Wave 1
- Color code: Red = must have before Wave 1 / Green = nice to have
- Speaker note: End with: "Which of these can we commit to completing in the next two weeks, before the first cohort session?"

---

## Related Playbook Docs

- [OKRs-and-Metrics.md](../07-Playbook/04-Scaling/OKRs-and-Metrics.md) — Full metrics framework with value chains and instrumentation detail
- [06-Appendices/Surveys/](../07-Playbook/06-Appendices/Surveys/) — Baseline survey instruments (must run before Wave 1)
- [Program-Rollout.md](../07-Playbook/04-Scaling/Program-Rollout.md) — Wave OKRs per stage
- [Program-Failure-Modes.md](../07-Playbook/03-Implementation/Program-Failure-Modes.md) — Metrics Gamed failure mode

---

**Slice ID**: S-04
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous Slice**: S-03 (Delivery Lead × Program Rollout) — what you're running
**Next Slice**: S-08 (Internal Coach × Failure Modes) — what to watch for when metrics trend wrong

**Gamma Presentation**: https://gamma.app/docs/yjzaw8bir76i0r3
