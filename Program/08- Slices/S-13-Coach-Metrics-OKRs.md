# S-13 — Internal Coach: Metrics + OKRs

**Persona**: Internal Coach (Senior practitioners running cohorts)
**Topic**: The metrics framework — how to explain it to teams, how to use it in coaching, and how to detect when it's being gamed
**Use When**: Coach preparing to run a metrics conversation with a cohort team; before Wave 1 metrics baseline; when a team asks "why are we measuring this?" or "can't we just track velocity instead?"
**Reading Time**: 7 minutes
**Presentation Time**: 25-30 minutes

---

## Who This Is For

For an Internal Coach who needs to explain the PDLC metrics framework to teams and Delivery Leads — not just what the metrics are, but why each one exists, what it actually measures, and how to use it as a coaching signal rather than a reporting exercise.

---

## The One Thing They Need to Leave With

Metrics that teams understand and believe in drive behavior change. Metrics that feel imposed produce gaming. Your job is not to report numbers — it's to make the numbers meaningful enough that teams use them to self-correct.

---

## Content

### Why Coaching the Metrics Matters

Most teams encounter PDLC metrics as something the Delivery Lead tracks. Coaches report them upward. Teams fill in the data. This is the wrong model.

When teams don't understand why a metric exists, two things happen:
1. They optimize for the metric rather than the outcome (Metrics Gamed failure mode)
2. They reject the metric as arbitrary overhead ("why are we tracking cycle time instead of story points?")

When teams understand the metric — why this specific number, what it's detecting, what a healthy trend looks like — the metric becomes a coaching tool. Teams start asking "why did our Intent Preservation Rate drop this sprint?" rather than waiting for the Delivery Lead to flag it.

Your job in the metrics conversation is to transfer that understanding, not to explain the framework.

---

### The Three-Tier Framework: What to Teach

---

**Tier 1: Program OKRs — Is the Adoption Working?**

These measure the program, not the team. Teams don't own these — Delivery Leads do. But teams need to understand what they are and why they matter.

| OKR | Green | Yellow | Red |
|-----|-------|--------|-----|
| Graduation rate | >80% | 60-80% | <60% |
| Internal coaches ready | 2+ co-leading | 1 co-leading | 0 ready |
| CoP attendance | >70% | 40-70% | <40% |

**Teaching point**: Graduation rate is not a completion metric — it's a capability metric. A team with 100% completion of artifacts but no demonstrated ability to run the loop independently is not at 80% graduation. This is the most important distinction to establish early, before teams start optimizing for completion.

**Coaching question to use**: "If a team completed all the sessions and all the artifacts but couldn't run Cap 1 through Cap 6 independently on a new feature — would you say they graduated?" (The answer is no. Make sure they agree before Wave 1 starts.)

---

**Tier 2: PDLC-Specific Metrics — Is the Methodology Working?**

These are what PDLC is specifically designed to move. Teams own these in partnership with coaches.

---

**Intent Preservation Rate** — the headline metric.

*What it measures*: The percentage of features delivered without material rework after acceptance sign-off. "Material rework" is defined as >4 hours of revision after the feature was accepted as complete.

*Why this number*: Industry rework runs 20-40% of total project cost — typically invisible, distributed across sprints as "bug fixes" and "refinements." Intent Preservation Rate makes the rework visible by requiring it to be logged against the originating work order. A rate below 85% means more than 1 in 7 features is coming back after acceptance. That's the cost PDLC is designed to eliminate.

*Baseline*: 60-70% for most teams before PDLC. Wave 1 target: >85%. Wave 3+ target: >90%.

*The critical definition*: "Material rework" must be agreed and documented before Wave 1 starts. If the definition drifts — if teams start calling rework "enhancements" to avoid counting it — the metric is gamed. The definition is the gate.

*Teaching this to teams*: "Think about the last three features your team delivered. How many required significant revision after the PM or architect signed off? That's your current intent preservation rate. PDLC is designed to move that number."

---

**Work Order Cycle Time** — the leading indicator.

*What it measures*: Time from work order creation to merged, production-ready commit. Measures how efficient atomic execution is.

*Why this number*: Cycle time is the early signal for execution quality. Teams with well-written work orders and well-loaded session contexts complete work orders faster — not because they code faster, but because they spend less time in context setup, scope clarification, and rework within the session. If cycle time is increasing, the work orders or blueprints have gaps.

*Target*: <45 minutes at full maturity. Apply only to implementation work orders — exclude spike/research work.

*Use median, not mean*: Outliers in cycle time are process problems (bloated work order, missing context, blueprint gap). Mean smooths them out. Median preserves the signal.

*Teaching this to teams*: "A work order that takes 3 hours is telling you something — what it's usually telling you is that the blueprint was incomplete, or the work order scope was too large. Use the outliers as diagnostic starting points, not exceptions to explain away."

---

**Capacity Reallocation Rate** — the structural proof.

*What it measures*: The percentage of engineering time recovered from non-value-add work (NVA) — rework, context-switching, waiting for requirements clarification, translating between tools — and redeployed to new delivery.

*Why this number*: This is the metric that makes the business case visible over time. Reducing rework from 30% to 10% of sprint capacity doesn't just improve quality — it frees 20% of the team's capacity for new work. At scale, this is the structural savings the exec sponsor approved the program for.

*Target*: 40-50% reduction in NVA time within 90 days of Wave 1.

*The critical requirement*: This metric requires a baseline survey before Wave 1. It cannot be reconstructed. If the Delivery Lead hasn't run the time allocation survey before the first cohort session, flag it immediately.

*Teaching this to teams*: "What percentage of your last sprint was spent revising work that had already been 'completed'? What percentage was spent waiting for clarification? What percentage was genuine new delivery? PDLC is designed to shift time from the first two categories to the third."

---

**Tier 3: DORA Standards — Is Engineering Health Improving?**

DORA metrics are what engineering leaders and technical audiences trust. Running them alongside PDLC-specific metrics provides cross-validation — if Intent Preservation Rate improves but Change Failure Rate stays flat, something is wrong.

| Metric | What It Catches | Elite Benchmark |
|--------|----------------|-----------------|
| Deployment Frequency | How often code ships | On-demand |
| Lead Time for Changes | Commit to production | <1 hour |
| Change Failure Rate | Deployments causing incidents | 0-5% |
| MTTR | Incident recovery speed | <1 hour |
| Rework Rate (2024 addition) | % work requiring revision | Directly overlaps IPR |

**Also track**: Agent Change Failure Rate — the rollback rate for agent-generated deployments vs. human-generated. As AI adoption increases, this is the trust signal that PDLC's quality gates are working.

**Teaching point**: In 2025, DORA data showed that AI adoption increases throughput and increases change failure rate simultaneously — without structure. If your Change Failure Rate is going down while Deployment Frequency is going up, that's the evidence that PDLC's guardrails are working.

---

### Metrics Coaching: What Healthy Looks Like vs. Gaming

Use this in retrospectives and mid-wave check-ins.

**Intent Preservation Rate**

Healthy: Teams proactively log rework events. The definition of "material rework" hasn't changed since Wave 1 started. The rate is improving sprint-over-sprint.

Gaming signals: Rework events are being categorized as "enhancements." The Delivery Lead hasn't seen a logged rework event in three sprints despite teams reporting "a few small revisions." The rate is improving but the team can't name specific features where the improvement was visible.

**If you see gaming**: Return to a specific sprint. Ask the team to walk through three features — "was there any revision after acceptance sign-off?" If yes, was it logged? The conversation is about accuracy, not judgment.

---

**Work Order Cycle Time**

Healthy: Cycle time distribution is consistent with some expected variation. Outliers are discussed and traced back to work order or blueprint quality. Median is moving toward target over the wave.

Gaming signals: Outlier work orders are being retroactively reclassified as "spike work" to exclude them from cycle time. Work orders are being scoped so narrowly that they're trivial — the cycle time looks great but the work isn't meaningful.

**If you see gaming**: Pull three "fast" work orders and review the commit diffs. If the commits don't represent meaningful implementation, the scope definition is the issue.

---

**Capacity Reallocation Rate**

Healthy: Time allocation surveys at 30/60/90 days show a consistent shift from NVA to new delivery. Teams can name specific process changes that freed time.

Gaming signals: Survey scores improve but teams can't describe what changed. Time previously logged as rework is now logged as "feature development." Surveys aren't being administered on schedule.

**If you see gaming**: Ask teams to name the last time they built something and had to rebuild it. The answer reveals whether rework has actually decreased or just been reclassified.

---

### The Metrics Conversation Cadence

**Week 1 of a wave**: Establish baselines. Run the time allocation survey. Define "material rework" with the team and get written agreement. Make sure cycle time instrumentation is in place.

**Mid-wave check-in**: Review Intent Preservation Rate trend and cycle time distribution. Ask: "What's one work order from the last sprint that took longer than expected? What does that tell us?"

**End of wave**: Full metrics review. Compare against baselines. For each metric: what moved, what didn't, and why. This is the graduation evidence — not just completion rates, but outcome evidence.

**Post-wave retrospective**: Share what the program-level data shows (with Delivery Lead). Connect team-level patterns to program-level outcomes. This is how internal coaches build the longitudinal understanding of what PDLC produces.

---

## Presentation Outline

**Format**: Team coaching session + metrics planning workshop
**Delivery Time**: 25-30 minutes + 20-minute instrumentation planning
**Slide Count**: 7 slides

---

**Slide 1: Metrics That Teams Believe In**
- Headline: "Metrics imposed from above produce gaming. Metrics that teams understand drive self-correction."
- Visual: Two behaviors — reporting (fill in number, send up) vs. coaching (number surfaces a question)
- Key line: "Your job is not to report numbers. It's to make the numbers meaningful."
- Speaker note: "Open by asking: 'What metrics does your team currently track? Do you believe they reflect how you're actually doing?' The gap between their answer and reality is what this session closes."

---

**Slide 2: Three Tiers**
- Visual: Three-tier pyramid — Program OKRs / PDLC-Specific / DORA
- One sentence per tier: who owns it, what it answers
- Key distinction: Teams contribute to all three but own primarily Tier 2
- Speaker note: "Teams often assume they own nothing. They own the most important tier — the PDLC-specific metrics that directly measure whether the methodology is working for them."

---

**Slide 3: Intent Preservation Rate**
- Visual: Metric card (what it measures / baseline / Wave 1 target / how to calculate / the critical definition)
- Key callout box: "Material rework = >4 hours post-acceptance sign-off. Agree on this definition now. It cannot drift."
- Diagnostic question: "In your last sprint — how many features required significant revision after acceptance?"
- Speaker note: "The definition conversation is the most important thing in this slide. Spend five minutes on it. Write it down. Both the coach and the team sign off on it."

---

**Slide 4: Work Order Cycle Time**
- Visual: Metric card + cycle time distribution chart (fast / normal / outliers)
- Key point: Use median not mean. Outliers are diagnostic, not exceptions.
- Diagnostic question: "What was your longest work order last sprint? Walk me through why it took that long."
- Speaker note: "The outlier conversation is where the coaching happens. Fast cycle times on trivially-scoped work orders is a gaming pattern. Outliers on well-scoped work orders reveal blueprint or context gaps."

---

**Slide 5: Capacity Reallocation Rate**
- Visual: Time allocation pie chart (before PDLC: rework / waiting / new delivery) → (target: significantly more new delivery)
- Critical note: "Baseline survey must happen before Wave 1. Cannot be reconstructed."
- Diagnostic: "What percentage of last sprint was rework? Waiting for clarification? New delivery?"
- Speaker note: "If the Delivery Lead hasn't run the baseline survey yet — stop. Flag this immediately. The 90-day trend is meaningless without a pre-Wave-1 baseline."

---

**Slide 6: DORA Standards + Gaming Detection**
- Visual: DORA 5-metric table (compact) + Agent Change Failure Rate
- Gaming signals (compact table): IPR / Cycle Time / Capacity Reallocation — one row each with gaming signal and diagnostic question
- Key line: "Gaming is usually visible in the gap between metric improvement and outcome improvement."
- Speaker note: "The gaming detection table is for coaches, not for team presentations. Use it in your own prep and retrospective reviews — not in the team session."

---

**Slide 7: The Metrics Conversation Cadence**
- Visual: Four checkpoints — Week 1 (baseline) / Mid-wave (trend check) / End of wave (graduation evidence) / Post-wave (longitudinal)
- Key action per checkpoint (one line each)
- Key line: "Metrics are not an end-of-wave exercise. They're a coaching signal throughout."
- Speaker note: "End with: 'Which of these checkpoints do you have instrumented? What's missing?' Work backward from what's not in place to what needs to happen before Wave 1 starts."

---

## Related Playbook Docs

- [OKRs-and-Metrics.md](../07-Playbook/04-Scaling/OKRs-and-Metrics.md) — Full metrics framework with value chains, instrumentation checklist, and gaming-resistant definitions
- [S-04-Delivery-Lead-Metrics-OKRs.md](./S-04-Delivery-Lead-Metrics-OKRs.md) — The Delivery Lead's view of the same framework
- [S-08-Coach-Failure-Modes.md](./S-08-Coach-Failure-Modes.md) — Metrics Gamed failure mode in context
- [06-Appendices/Surveys/](../07-Playbook/06-Appendices/Surveys/) — Baseline survey instruments for Capacity Reallocation Rate

---

**Slice ID**: S-13
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous in sequence**: S-09 (Internal Coach × Teaching Overview) — the full capability arc this metrics framework tracks
**Next in sequence**: S-14 (Agent Orchestrator × Drift Detection) — execution-level metrics and quality signals

**Gamma Presentation**: https://gamma.app/docs/4vbc6j6s427axx1
