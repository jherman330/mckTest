# S-17 — EY Seller: Objection Handling

**Persona**: EY Seller / BD Lead
**Topic**: Confident responses to the seven most common PDLC objections
**Use When**: Pre-call preparation; after discovery surfaces resistance; any time a client says "we already have..." or "our engineers will resist"
**Reading Time**: 7 minutes
**Presentation Time**: 20-25 minutes (internal enablement) / Reference during live conversations

---

## Who This Is For

For an EY seller or BD lead who has run discovery and encountered resistance — or who is preparing for a meeting where objections are predictable. Each response below is designed to acknowledge the client's position, reframe the problem, and return control to the diagnostic rather than the pitch.

---

## The One Thing They Need to Leave With

An objection is not a rejection. It's a misunderstanding about what PDLC is and isn't. Your job is not to overcome the objection — it's to understand what the client thinks is true and correct the specific gap.

---

## Content

### How to Use These Responses

Each response below follows the same structure:
1. **Acknowledge** — validate the client's position without conceding that it solves the problem
2. **Reframe** — shift from what they have to what problem is still unsolved
3. **Diagnostic question** — return to discovery rather than advocacy

Do not memorize these as scripts. Know the structure. Use your own words.

---

### The Seven Objections

---

**Objection 1: "We already have GitHub Copilot / Cursor / an AI coding tool."**

*What the client thinks*: AI tool + engineers = the AI problem is handled.

*What's actually true*: AI tools solve the wrong bottleneck. The bottleneck in AI-assisted development is not code generation speed — engineers type fast. The bottleneck is the gap between what's intended and what gets built. AI tools make that gap appear faster and at higher volume.

**Acknowledge**: "That's a strong starting point — you're already generating code faster."

**Reframe**: "The challenge we're seeing is that speed in code generation surfaces a different problem: the gap between what the team intended and what the agent produced. When agents are generating more code, they're also generating more decisions — about which status code to return, which table to index, what happens when an upstream service fails. Those decisions were previously made by engineers slowing down to think. Now they're being made by the agent, at speed, without a spec to validate against."

**Diagnostic question**: "In the last quarter, what percentage of features your team generated with AI needed significant revision before they were production-ready?"

---

**Objection 2: "We're already Agile. We do sprints, retrospectives, backlog refinement."**

*What the client thinks*: Agile is the methodology. PDLC is redundant.

*What's actually true*: Agile was designed for human development teams. It wasn't designed for human-AI collaborative development. Agile's answer to the wrong-output problem is retrospectives and refinement — iterate until it's right. PDLC's answer is: don't build the wrong thing in the first place. At AI speed, Agile iteration costs more than Agile anticipated.

**Acknowledge**: "Agile is exactly the right operating model for human development teams — it handles ambiguity through iteration."

**Reframe**: "Where Agile runs into friction with AI is the speed differential. A human developer who misunderstands a requirement produces one incorrect feature in a sprint. An AI agent with the same misunderstanding produces the same feature — but in 45 minutes, across a full implementation, with tests. By the time the sprint review surfaces the misunderstanding, there's significantly more rework than the Agile model anticipated. PDLC is additive to Agile — it adds a precision layer before the sprint, so agents execute correctly on the first attempt."

**Diagnostic question**: "When you look at your sprint velocity over the last quarter, what proportion of the sprint was spent revising work that was technically complete but didn't match what was needed?"

---

**Objection 3: "We have Jira / Linear / project tracking in place."**

*What the client thinks*: Project tracking = structured delivery.

*What's actually true*: Project tracking records work. It doesn't specify work. Jira has a ticket with a user story; the agent reads the ticket. But the ticket doesn't contain the API contracts, the database schema, the accepted failure behaviors, or the Gherkin test scenarios. The agent fills those gaps with assumptions — and Jira doesn't tell you those assumptions were made.

**Acknowledge**: "Project tracking is essential — it gives you the workflow and the record."

**Reframe**: "What we find is that tracking tools capture what was requested and what was built, but not the specification between those two points. The gap is where agents make design decisions that aren't visible in the ticket — HTTP status codes, database indexes, error message wording. Those decisions are invisible in Jira. They surface as rework in the next sprint."

**Diagnostic question**: "If I looked at your current sprint in Jira, how many of the user stories contain the information an agent would need to implement them with zero clarifying questions?"

---

**Objection 4: "This is too expensive / we don't have budget for a methodology program."**

*What the client thinks*: PDLC is an additional cost on top of existing development spend.

*What's actually true*: The question isn't what PDLC costs. It's what the current approach is costing. For most organizations, rework runs 20-40% of total development spend — distributed across sprints as "bug fixes" and "refinements." That's the budget PDLC attacks.

**Acknowledge**: "The engagement investment is real — and it's fair to weigh it carefully."

**Reframe**: "The math that changes the framing is the rework cost. Industry benchmarks put avoidable rework at 20-40% of total development budget. For a $10M annual development portfolio, that's $2M-$4M per year in work that was built and rebuilt. PDLC's engagement cost is a fraction of that, and the payback period on typical enterprise portfolios is 6-12 months."

**Diagnostic question**: "Do you track rework separately from new development? If you ran that number — features requiring >4 hours of revision after acceptance sign-off — what would you estimate it to be as a percentage of last quarter's sprint capacity?"

---

**Objection 5: "Our engineers will resist adding more process."**

*What the client thinks*: Engineers hate methodology overhead; this will create adoption friction.

*What's actually true*: Engineers resist process that slows them down without visible benefit. Engineers don't resist structure that eliminates the rework cycle they hate. Most engineers have experienced building something to spec, shipping it, and having it come back wrong — that's frustrating. PDLC's pitch to engineers isn't "follow more process." It's "stop building things twice."

**Acknowledge**: "Engineering resistance to process overhead is legitimate — and it's the right instinct when process adds friction without reducing problems."

**Reframe**: "What's different here is what PDLC removes from engineers' experience. It removes the rework cycle — the thing engineers find most demoralizing is building something correctly and having it come back wrong because the requirements were loose. It removes the 'agent asked me 12 questions mid-session' experience. It removes the integration failure that surfaces two sprints after the code was written. The engineers who've gone through a PDLC cohort consistently report that their agent sessions produce better output — not that they have to do more work."

**Diagnostic question**: "What percentage of your engineering team would say they've had an AI session in the last month where the output wasn't usable? That's the problem PDLC addresses from the engineer's perspective."

---

**Objection 6: "We're not ready for AI yet. We're still figuring out our process."**

*What the client thinks*: AI adoption requires maturity they don't have yet.

*What's actually true*: PDLC is what "being ready for AI" looks like. If they adopt AI without the three disciplines in place, they'll have the problems PDLC solves — they just won't know why. There's no stage of "figuring out your process" that naturally produces machine-readable requirements, clean decomposition, and atomic execution. PDLC is the shortcut to being ready, not the result of getting ready.

**Acknowledge**: "Starting with the right foundation before scaling AI is exactly the right instinct."

**Reframe**: "PDLC is what the foundation looks like. The organizations that wait to 'get their process right' before adopting AI typically adopt AI under pressure, without the structure, and then try to retrofit the methodology afterward — which costs significantly more than building it from the start. PDLC is designed to be the path from 'not ready' to 'ready,' not a program for teams that are already there."

**Diagnostic question**: "What would 'ready for AI' look like in your organization? What would need to be true for you to feel confident scaling AI-assisted development?"

---

**Objection 7: "We already tried a methodology program. It didn't stick."**

*What the client thinks*: They've been through this before; transformation programs fade.

*What's actually true*: Most methodology programs teach knowledge. PDLC transfers capability — and it's designed to end. External coaches exit. Internal coaches remain. The structure is embedded in the delivery loop, not maintained as a separate program. Previous programs that didn't stick were likely training programs (attendance, completion) rather than capability transfer (independent execution).

**Acknowledge**: "That experience is common — and the skepticism is earned. Most transformation programs produce people who attended sessions, not teams that work differently."

**Reframe**: "PDLC is specifically designed around that failure mode. External coaches are in-engagement for 6-10 months, then gone. Internal coaches develop alongside them and take over. The goal is that by Wave 3, the program runs without us. What doesn't stick is a dependency on external coaches who never transfer capability. PDLC's success metric is that the client doesn't need us."

**Diagnostic question**: "In the program that didn't stick — how was 'done' defined? Was it attendance, or was it independent execution by teams that had gone through it?"

---

**Objection 8: "This is too much process for our small team / our scale."**

*What the client thinks*: PDLC is designed for large programs. It will create overhead that buries a 2-5 person team.

*What's actually true*: PDLC has two implementation models. The Pipeline Model — with specialized planning tools and formal handoffs — is designed for scale. There is a second model, the Focus Model, specifically designed for small technically-sophisticated teams where the same person or pair drives requirements, architecture, and implementation. Minimal ceremony. No planning tool overhead. The agent collaborates from Stage 1 rather than receiving finished specs.

**Acknowledge**: "You're right that the Pipeline Model — with dedicated planning tools and formal handoffs between roles — is built for scale. That's not your context."

**Reframe**: "PDLC has a second model for exactly your situation. When the same person writes the requirements and builds from them, formal handoffs are overhead without benefit. The Focus Model keeps the same seven disciplines but implements them through a continuous human-agent collaboration — no specialized tooling, no pre-separated planning phase. The artifact discipline is lighter: checkpoints to survive context resets, not contracts for a different system. The cap on ceremony is matched to a team of two, not a team of twenty."

**Diagnostic question**: "How many people are making architecture decisions on this project — and will the same people be building from those decisions? If yes, that's the model."

**Note**: This objection is often the right signal, not a disqualifier. A small technically-sophisticated team may be the easiest PDLC engagement — high discipline, low organizational friction, clear outcomes. Don't conflate "small team" with "not ready." Qualify on discipline and technical sophistication, not headcount.

---

### When to Stop Handling Objections

Not every objection can be handled. Some are disqualifiers.

**Stop and disqualify if**:
- The client believes AI tools alone are sufficient and doesn't engage with the rework framing
- Leadership is not willing to invest in protected coaching time for engineers
- The primary goal is speed of delivery, and quality outcomes are explicitly secondary
- The client wants a training course (completion), not a capability transfer

**Don't confuse persistence with opportunity.** A client who resists two reframes on the same objection is telling you something. Take the signal.

---

## Presentation Outline

**Format**: Internal enablement — slides + objection role play
**Delivery Time**: 20-25 minutes + 25 minutes role play (3-4 rounds)
**Slide Count**: 9 slides

---

**Slide 1: An Objection Is a Misunderstanding**
- Headline: "An objection is not a rejection. It's a specific misunderstanding about what PDLC is."
- Visual: Objection → Acknowledge → Reframe → Diagnostic question
- Key rule: Don't overcome the objection. Understand the gap and correct it.
- Speaker note: "The structure — acknowledge, reframe, diagnostic question — is non-negotiable. If you skip the acknowledge, the client feels steamrolled. If you skip the diagnostic question, you're back to pitching."

---

**Slide 2: The Seven Objections**
- Visual: Seven objection cards (one-line each)
  1. "We already have Copilot / Cursor"
  2. "We're already Agile"
  3. "We have Jira"
  4. "Too expensive / no budget"
  5. "Engineers will resist"
  6. "We're not ready for AI yet"
  7. "We tried a methodology program — it didn't stick"
- Speaker note: "One of these will come up in every enterprise discovery conversation. All seven will come up across your first five accounts."

---

**Slide 3: Objection 1 — "We Already Have an AI Tool"**
- Visual: The response structure for Objection 1
- Reframe: "AI tools solve code generation speed. The bottleneck is the intent gap."
- Diagnostic question: revision rate in the last quarter
- Speaker note: "This is the most common objection in 2025-2026. The more pervasive AI coding tools become, the more confident clients are that tooling is sufficient."

---

**Slide 4: Objections 2 and 3 — "We're Agile" / "We Have Jira"**
- Visual: Side-by-side response cards
- Agile reframe: "Agile handles ambiguity through iteration. At AI speed, iteration is more expensive than PDLC anticipated."
- Jira reframe: "Jira records work. It doesn't specify work. The gap is where agents make invisible design decisions."
- Speaker note: "These two often come together. A client who says both is telling you they have tracking and process — but neither is designed for AI-assisted development."

---

**Slide 5: Objection 4 — "Too Expensive"**
- Visual: The reframe calculation
  - Engineering spend × 0.25 = rework pool
  - PDLC engagement cost vs. rework pool
  - Payback: 6-12 months
- Key line: "The question isn't what PDLC costs. It's what the current approach is costing."
- Speaker note: "Don't defend the engagement cost. Move to the rework cost immediately. If they don't know their rework cost, the diagnostic question makes that visible — and that's the problem you're solving."

---

**Slide 6: Objections 5 and 6 — "Engineers Resist" / "Not Ready"**
- Visual: Side-by-side response cards
- Engineers reframe: "Engineers resist process that slows them down. They don't resist structure that stops rework."
- Not ready reframe: "PDLC is what 'ready' looks like — not the result of getting ready."
- Speaker note: "Objection 5 is actually an opening — ask them what their engineers find most frustrating about current AI sessions. The answer is usually the thing PDLC solves."

---

**Slide 7: Objection 7 — "We Tried This Before"**
- Visual: Training vs. Capability Transfer (the table from S-03)
- Reframe: "Capability transfer is embedded in the delivery loop. It doesn't require external dependency to maintain."
- Disqualifier check: Was the previous program attendance or independent execution?
- Speaker note: "This objection requires the most trust to handle. Don't rush to the reframe. Acknowledge the experience fully before pivoting. The client has a legitimate reason to be skeptical."

---

**Slide 8: Objection 8 — "Too Much Process for Our Small Team"**
- Visual: Two-model diagram — Pipeline (scale, specialized roles) vs. Coherence (small team, same person drives requirements + implementation)
- Reframe: "Pipeline ceremony is built for scale. There's a model for your context."
- Key points: Focus Model — agent as collaborator, minimal ceremony, checkpoint artifacts instead of handoff contracts
- Diagnostic question: "Who writes requirements and who builds from them? Same person? That's the Focus Model."
- Note: Small technically-sophisticated team = strong fit, not weak fit. Different model, same disciplines.
- Speaker note: "This objection is often a fit signal, not a disqualifier. Don't treat it as resistance. Treat it as 'I haven't heard the right description of PDLC yet.' Give them the Focus Model description and watch the conversation change."

---

**Slide 9: When to Stop**
- Visual: Disqualifier signals — enumerated list
- Key line: "Don't confuse persistence with opportunity."
- Rule: Two reframes on the same objection = take the signal
- Speaker note: "Walking away from a non-fit client is the right call. It protects your credibility, your team's time, and the client relationship for a future moment when the fit is real."

---

## Related Playbook Docs

- [S-16-Seller-Discovery-Diagnosis.md](./S-16-Seller-Discovery-Diagnosis.md) — Discovery conversation that precedes this
- [S-02-Executive-Economics-ROI.md](./S-02-Executive-Economics-ROI.md) — The ROI model behind the cost objection response
- [S-03-Delivery-Lead-Program-Rollout.md](./S-03-Delivery-Lead-Program-Rollout.md) — Capability transfer vs. training distinction (Objection 7)
- [S-25-Focus-Model-Engineer-Audience.md](./S-25-Focus-Model-Engineer-Audience.md) — The Focus Model in detail (leave-behind for Objection 8)
- [Implementation-Models.md](../07-Playbook/02-Framework/Implementation-Models.md) — Full Pipeline vs. Coherence comparison
- [Economics-Drift-Cost-Analysis.md](../07-Playbook/05-Reference/Economics-Drift-Cost-Analysis.md) — Full rework cost model

---

**Slice ID**: S-17
**Last Updated**: February 26, 2026
**Version**: 1.0
**Previous in sequence**: S-16 (EY Seller × Discovery + Diagnosis) — the conversation where objections surface
**Next in sequence**: S-18 (EY Seller × Competitive Positioning) — where PDLC wins and where it doesn't

**Gamma Presentation**: https://gamma.app/docs/in9n64edxr382cj
