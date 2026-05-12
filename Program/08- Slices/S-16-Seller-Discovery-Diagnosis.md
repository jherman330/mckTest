# S-16 — EY Seller: Discovery + Diagnosis

**Persona**: EY Seller / BD Lead (EY practitioners, account leads, solution architects)
**Topic**: How to qualify a client and surface the problem they haven't named
**Use When**: Pre-call preparation; first client meeting; account planning; before handing off to a technical coach
**Reading Time**: 7 minutes
**Presentation Time**: 20-25 minutes (internal enablement) / Used as conversation guide in client meetings

---

## Who This Is For

For an EY practitioner who is opening a PDLC conversation with a client — not pitching a product, but diagnosing whether the client has the problem PDLC solves. The goal of discovery is not to sell. It's to determine whether PDLC is the right fit and surface the evidence that makes that case in the client's own words.

---

## The One Thing They Need to Leave With

A client who describes their own problem clearly is five times more likely to engage than a client who was told about a problem they might have. Your job in discovery is to get them talking about their rework, their drift, their AI results — not to talk about PDLC.

---

## Content

### What Discovery Is Not

Discovery is not a pitch in question form. Asking "Have you experienced the challenge of AI agents building the wrong thing?" is still a pitch. The client hears it as leading. They either agree to be polite or disagree defensively.

Discovery is diagnostic. A diagnostic conversation starts with their current state — what they're building, how they're using AI, what outcomes they're seeing — and listens for the specific patterns that indicate a PDLC problem. You only connect it to PDLC once you've heard them describe the problem.

If you're talking more than 40% of the time in a discovery session, you're pitching.

---

### Who to Have the Conversation With

PDLC discovery works best with two types of client contacts:

**The technical decision-maker** (VP Engineering, Head of Product, CTO): Has visibility into delivery outcomes — rework rates, sprint resets, AI tool adoption results. Will engage on specifics if you're credible technically. Use the diagnostic questions below.

**The economic decision-maker** (CFO, COO, CEO): Has visibility into budget overruns and project cost variance. Less interested in methodology specifics — more interested in what the problem is costing them. Lead with cost framing (see S-02).

**Who not to start with**: A skeptical middle manager who didn't request the conversation. Discovery with someone who didn't ask for the meeting produces defensive answers, not diagnostic ones. Qualify your contact first.

---

### The Diagnostic Conversation: Six Questions

Run these in sequence. They build context. Don't skip ahead.

**Q1: "How is your team using AI in the development workflow today?"**

Listen for: Tools named (GitHub Copilot, Cursor, ChatGPT), adoption level, whether it's ad-hoc or structured.

What you're diagnosing: Are they using AI for code generation? If yes, they have the AI output problem PDLC addresses — even if they don't know it yet.

If they say "we're not really using AI yet" — PDLC is still relevant (it's how to adopt AI correctly) but the problem is less acute. Adjust framing.

---

**Q2: "What percentage of AI-generated code makes it to production without significant revision?"**

Listen for: Hesitation, hedging, "it depends," numbers below 80%.

What you're diagnosing: The intent gap. If significant revision is happening, the agent is making design decisions the team didn't intend. They may not have this number — that's also diagnostic.

If they don't know: "What's your sense of how often a feature that was 'completed' by an agent came back for rework?" They'll have a gut answer. That gut answer is the problem.

---

**Q3: "Tell me about the last feature where the AI output didn't match what was needed."**

Listen for: "The agent built what we asked for, but..." / "We had to redo the whole thing because..." / "The requirements were clear to us but the agent interpreted them differently."

What you're diagnosing: The specific failure mode. Is it a requirements gap (Cap 1), a design decision made by the agent (Caps 2-3), or an execution drift (Caps 4-6)? The story they tell tells you where the problem lives.

This question is the most important one. Let it breathe. Don't fill the silence.

---

**Q4: "How do you currently validate that what the agent built matches what was specified?"**

Listen for: "We review the PR," "QA tests it," "the PM checks it," "we run our test suite." Also listen for: hesitation, "we don't have a formal process," "we're working on that."

What you're diagnosing: Whether there's a systematic quality gate or whether validation is ad-hoc. No systematic gate = drift accumulates until it's visible at integration. That's expensive.

---

**Q5: "When a feature comes back for rework, how do you track whether the rework was avoidable?"**

Listen for: "We don't track that separately," "it's in our bug backlog," "we call it enhancement work."

What you're diagnosing: Whether the rework cost is visible or invisible. Most organizations have significant rework that's distributed across sprints as "bugs" and "refinements." They're paying the cost but can't see it in their project tracking. If you can help them see it, you've created the business case without making it up.

---

**Q5b: "How many engineers are making architecture decisions on this project — and will the same people be building from those decisions?"**

Listen for: "It's mostly me and one other person" vs. "We have a PM, a tech lead, and two delivery teams." This is the implementation model question — Pipeline vs. Coherence. It should be answered early, because it changes what you're recommending.

If they describe a small technically-sophisticated team where roles overlap: the Focus Model is the right framing (agent-as-collaborator, minimal ceremony). If they describe multiple teams or specialized planning roles: Pipeline Model framing applies.

You don't need to explain the model distinction in discovery — just flag it internally so you're recommending the right fit in the next conversation.

---

**Q6: "If you could solve one problem in your AI-assisted development workflow in the next 90 days, what would it be?"**

Listen for: "Get agents to stop asking so many questions," "reduce the back-and-forth," "make output more consistent," "figure out why different teams get such different results."

What you're diagnosing: How they frame the problem. If they name a behavior symptom (agents ask questions, output varies), the root cause is upstream specification. If they name a process symptom (no consistency, no quality gates), the root cause is structure. Either maps to PDLC — but differently.

---

### Qualifying the Fit

Not every client is a PDLC fit. Qualify before advancing to a technical conversation.

**Strong fit signals**:
- Active AI-assisted development with meaningful adoption (>30% of engineers using AI for code generation)
- Rework or sprint resets visible in the last 90 days
- No systematic pre-build specification process
- Leadership willing to invest in a structured adoption program
- Multiple teams or plans to scale AI use *(Pipeline Model fit)*
- Small technically-sophisticated team where roles overlap *(Focus Model fit — different engagement shape, equally valid)*

**Weak fit signals**:
- AI adoption is experimental / minimal
- Rework exists but is attributed to factors other than AI (scope change, unclear business requirements)
- Organization wants AI tooling help, not methodology

**Not a fit**:
- Client believes their current process is working well and is looking for tooling
- Client wants a training course (completion), not capability transfer
- Delivery speed is the primary goal and quality outcomes are secondary

A weak or no-fit client handed to a technical coach wastes everyone's time and creates an unhappy engagement. Better to disqualify in discovery than to lose credibility in delivery.

---

### The Handoff to the Executive Conversation

When discovery produces strong fit signals, the next conversation is executive economics (S-02) — not a technical deep-dive. Get to the economic buyer before going technical.

What to take into the executive conversation:
- Two or three specific examples from discovery (in the client's own words) of rework, drift, or inconsistency
- A rough estimate of what rework is costing them (engineering spend × 0.25 as a starting point)
- A clear statement of what PDLC addresses at the root cause level

What not to take: Methodology slides. The executive doesn't need to understand PDLC to approve the investment. They need to understand the problem and the business case.

---

## Presentation Outline

**Format**: Internal enablement session — slides + role play practice
**Delivery Time**: 20-25 minutes + 20 minutes role play
**Slide Count**: 7 slides

---

**Slide 1: Discovery Is Diagnostic, Not Persuasive**
- Headline: "A client who describes their problem is five times more likely to engage than a client who was told about it."
- Visual: Two conversation arcs — pitch (you talk, they evaluate) vs. diagnostic (they talk, you listen)
- Key rule: If you're talking more than 40% of the time, you're pitching.
- Speaker note: "Every question in this framework is designed to get them talking. Your job is to listen for the pattern, not to confirm your hypothesis."

---

**Slide 2: Who to Have the Conversation With**
- Visual: Two target contacts (technical decision-maker / economic decision-maker) + one "not yet" (skeptical middle manager)
- Key qualifier: Did they ask for the meeting, or were they nominated?
- Speaker note: "A skeptical contact who didn't request the conversation produces defensive answers. Qualify your contact before running discovery."

---

**Slide 3: The Six Diagnostic Questions**
- Visual: Six questions in sequence (numbered, one line each)
- Emphasis: Q3 is the most important. Let it breathe.
- Key instruction: "Build context. Don't skip ahead."
- Speaker note: "Print these. Have them in front of you. The temptation to pivot to a pitch is strongest after Q2, when you hear the first positive signal. Don't."

---

**Slide 4: What to Listen For — Q1 and Q2**
- Visual: Q1 and Q2 with "Listen For" and "What You're Diagnosing" columns
- Q1: Tools + adoption level → do they have the AI output problem?
- Q2: Revision rate → is the intent gap visible?
- Note: If they don't have the number for Q2, that's also diagnostic.
- Speaker note: "The absence of measurement is itself a signal. Organizations that track rework carefully are often already trying to solve this problem."

---

**Slide 5: Q3 — The Feature Story**
- Visual: Large slide with Q3 prominent: "Tell me about the last feature where the AI output didn't match what was needed."
- Listen for: Where in the loop the failure happened (requirements / design / execution)
- Don't fill the silence: "Let it breathe."
- Speaker note: "This question produces the case study you'll take into the executive conversation. Whatever they say — write it down verbatim. Their words are more credible than your framing."

---

**Slide 6: Qualifying the Fit**
- Visual: Three-column table — Strong Fit / Weak Fit / Not a Fit
- Key instruction: Disqualify early. A weak fit client handed to a coach wastes everyone's time.
- Speaker note: "The hardest thing to do is walk away from a conversation that's going well but has weak fit signals. Weak fit engagements have high churn. They don't generate references."

---

**Slide 7: The Handoff — What to Take to the Executive**
- Visual: Three-item checklist (specific examples in client's own words / rough rework cost estimate / root cause framing)
- Key: No methodology slides in the executive meeting.
- Connection: "The executive conversation is S-02. Discovery creates it."
- Speaker note: "You are not selling PDLC in the executive meeting. You are presenting a problem diagnosis with numbers. The client's words from discovery are your evidence."

---

## Related Playbook Docs

- [S-02-Executive-Economics-ROI.md](./S-02-Executive-Economics-ROI.md) — The executive conversation discovery creates
- [S-01-Executive-Intent-Problem.md](./S-01-Executive-Intent-Problem.md) — The intent problem framing for executive audiences
- [S-17-Seller-Objection-Handling.md](./S-17-Seller-Objection-Handling.md) — Responses to "we already have Copilot / Jira / Agile"
- [Economics-Drift-Cost-Analysis.md](../07-Playbook/05-Reference/Economics-Drift-Cost-Analysis.md) — The rework cost model for discovery quantification

---

**Slice ID**: S-16
**Last Updated**: February 26, 2026
**Version**: 1.0
**Next in sequence**: S-17 (EY Seller × Objection Handling) — what to do when discovery surfaces resistance

**Gamma Presentation**: https://gamma.app/docs/buwr0liysv90znb
