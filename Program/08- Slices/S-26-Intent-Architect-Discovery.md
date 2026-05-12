# S-26 — Intent Architect: Customer Discovery Before the PRD

**Persona**: Intent Architect (Product Manager, Product Owner, Business Analyst)
**Topic**: Customer discovery — the step that precedes machine-readable requirements
**Use When**: Before a PM begins their first PRD; when a PM's features consistently don't get adopted; when requirements are clearly stakeholder-driven rather than customer-validated. Deliver before S-05 (Writing Machine-Readable Requirements) with PMs who haven't done structured discovery.
**Reading Time**: 5 minutes
**Presentation Time**: 20-25 minutes

---

## Who This Is For

For a Product Manager who has been told to write better requirements (S-15) and is now ready to learn where good requirements come from. This is step 1 (discovery) before S-05's step 2 (how to write machine-readable PRDs).

**Sequence**: S-15 (why your requirements are the problem) → **S-26** (how to validate the problem before writing requirements) → S-05 (how to write machine-readable requirements)

---

## The One Thing They Need to Leave With

**A clear PRD built on an unvalidated assumption is still a hallucination.** The PDLC machinery will execute it faithfully. Faithfully executing the wrong problem delivers the wrong product — right on time, on budget, and at full quality.

Discovery is not research. It's the gate before you spend engineering time.

---

## Content

### The Gap in the PDLC Loop

The PDLC framework starts at "Customer Problem." But there's a prior question: **how do you know you've identified the right customer problem?**

S-15 made the case that your requirements need to be more precise. That's true. But even a perfectly precise requirement built on a false premise will produce rework.

**The two ways to waste time with AI agents**:
1. Imprecise requirements → agent hallucinates → rework (S-15's territory)
2. Precise requirements for the wrong problem → agent executes correctly → customer doesn't use it

Discovery is what prevents #2.

---

### Discovery vs. Requirements: Not the Same Activity

Many PMs treat requirement-writing as discovery. They write requirements as they figure out what they want. This conflates two separate questions:

**Discovery**: Is this problem real? Does this problem deserve a solution? What's the underlying job the customer is trying to do?

**Requirements**: What exactly should we build to address the validated problem?

**Why they must be separate**: Once you start writing requirements, you've committed to a problem. Cognitive bias kicks in — you interpret evidence to confirm your chosen direction. Discovering the problem and specifying the solution in the same motion means neither is done well.

**In PDLC**: Discovery outputs the validated opportunity statement. The opportunity statement becomes the Problem Statement in the PRD. Requirements writing starts with a confirmed problem, not an open question.

---

### The Discovery Exit Gate

Before opening a PRD template, pass five checks:

| Check | What It Means |
|-------|--------------|
| **Problem validated** | Appeared in ≥5 customer interviews or strong behavioral signals — not assumed |
| **Segment defined** | You can name the specific customers with this problem (not "users") |
| **Opportunity statement written** | "We've observed [pattern] in [segment], suggesting [underlying need]" |
| **Hypothesis formed** | You know what you're testing and what success looks like |
| **Priority justified** | This is the highest-value opportunity, or the exception is documented |

**If any check fails**: You're not writing a PRD yet. You're still in discovery.

This isn't a bureaucratic gate — it's a quality check. A PRD that passes the gate is 5x more likely to produce a feature customers actually use.

---

### Interview vs. Survey: Why Surveys Aren't Discovery

PMs often run surveys and call it discovery. Surveys are useful for signal detection. They're not discovery.

**Surveys tell you**: What percentage of a large group agrees with a statement.

**Interviews tell you**: Why someone behaves the way they do; what workarounds they've invented; what job they're actually trying to do; what would change if the problem were solved.

**The specific failure of surveys for discovery**:
- Customers say yes to features they'll never use ("Yes, that sounds useful!")
- Survey questions encode assumptions (you're asking about your hypothesis, not theirs)
- Surveys confirm — they rarely surprise. Discovery requires surprise.
- The sample answers the question asked. It doesn't reveal the question you should have asked.

**The rule**: Use surveys for measurement (after you know what to measure). Use interviews for discovery (to find out what matters).

---

### The JTBD Lens on Problem Statements

Jobs-to-be-Done (JTBD) is the lens that turns "the customer asked for X" into "the customer is trying to accomplish Y."

**The hire/fire framing**: Customers don't buy features. They hire products to do jobs. When the product does the job well, it stays hired. When it doesn't, customers fire it.

**Why this matters for your PRD Problem Statement**:

| Weak (feature-first) | Strong (JTBD-anchored) |
|---------------------|----------------------|
| "Users need PDF export" | "Finance managers need to share data with executives who won't log into the system" |
| "Improve the dashboard" | "Operations leads need visibility into team status without attending status meetings" |
| "Add bulk actions" | "Admins need to onboard 50+ users at once without repeating the same steps" |

The JTBD-anchored statement:
- Reveals solutions you wouldn't have thought of (not just PDF export — also shareable links, email summaries, read-only view)
- Makes the impact of not solving it clear (executive access gap = churn risk)
- Gives agents better context when they generate acceptance criteria

---

### From Validated Opportunity to PRD Problem Statement

**The output of discovery is an opportunity statement**:
> "We've observed [pattern] in [segment], which suggests [underlying need], which we could address by [solution space]."

**The PRD Problem Statement is the opportunity statement formalized**:
```
Current State: [Describe the workaround or friction from your interviews]
Impact: [Quantify — "8 of 10 customers interviewed; ~45 min/week"]
Desired State: [What changes if solved]
Success Metrics: [Pre-committed from your hypothesis]
```

**You're not rewriting what you know**. You're translating validated evidence into the format the PRD template requires. If you can't fill in the "Current State" field with direct customer evidence, go back to discovery.

---

## Presentation Outline

**Format**: PM-to-PM, practical — not theoretical. Use their actual work as the example material.
**Delivery Time**: 20-25 minutes + open discussion
**Slide Count**: 7 slides

---

**Slide 1: The Two Ways AI Makes Things Worse**
- Headline: "We already talked about ambiguous requirements. There's a second problem."
- Visual: Two failure modes — (1) Imprecise requirements → agent hallucinates; (2) Precise requirements for wrong problem → customer doesn't use it
- Key line: "The PDLC machinery executes what you specify. If you specify the wrong problem with precision, you get the wrong product built right."
- Speaker note: "Open with a question: 'Has your team ever shipped something that worked exactly as specified — and still had low adoption?' That's failure mode 2. This session is about preventing it."

---

**Slide 2: Discovery vs. Requirements**
- Headline: "These are two different questions. They require two different activities."
- Visual: Two-column table — Discovery (Is this problem real? Does it deserve a solution?) vs. Requirements (What exactly should we build?)
- Key line: "Once you start writing requirements, you've committed to a problem. Discovery has to happen first."
- Speaker note: "Most PMs conflate these. They write requirements as they figure out what they want. The reframe: discovery closes the question of what problem to solve; requirements specifies how to solve it."

---

**Slide 3: The Discovery Exit Gate**
- Headline: "Five checks before you open the PRD template"
- Visual: The five checks as a checklist (Problem validated / Segment defined / Opportunity statement written / Hypothesis formed / Priority justified)
- Key line: "A PRD written without passing this gate is a specification built on assumption."
- Speaker note: "Walk through each check. Ask: 'For your current backlog, how many items would pass all five?' The answer is usually uncomfortable. That's the point."

---

**Slide 4: Interview vs. Survey**
- Headline: "Surveys confirm. Interviews discover."
- Visual: Side-by-side — Survey output (% agreement, feature votes) vs. Interview output (workarounds, emotional language, unexpected jobs)
- Key line: "Use surveys for measurement. Use interviews for discovery."
- Speaker note: "This is usually a reframe. Many PMs have been running surveys and calling it research. Acknowledge the value of surveys — they're not useless. But clarify what they can and can't reveal."

---

**Slide 5: The JTBD Lens**
- Headline: "What job is the customer hiring this feature to do?"
- Visual: Three-row table — Feature request / What it actually is / Better solution space
  - "PDF export" → "Share data with non-users" → PDF, email summary, shareable link
- Key line: "Understanding the job reveals solutions you wouldn't have thought to build."
- Speaker note: "Use an example from their domain if possible. Ask: 'What's the most-requested feature on your backlog right now?' Then workshop the job behind it together."

---

**Slide 6: Opportunity Statement → PRD Problem Statement**
- Headline: "Discovery outputs become PRD inputs"
- Visual: Template transformation — Opportunity statement format → PRD Problem Statement format
- Key line: "You're not rewriting what you know. You're translating validated evidence into the format the template requires."
- Speaker note: "The practical exercise: for an opportunity they've validated recently, try filling in both templates together. Where does it break? That's where discovery gaps live."

---

**Slide 7: Next Step — Writing the PRD**
- Headline: "With a validated problem, S-05 gives you the how"
- Visual: The sequence: Discovery (this session) → Machine-Readable PRD Writing (S-05)
- Key line: "S-05 assumes the problem is real. Now it is."
- Next step: [S-05-Intent-Architect-PRD-Writing.md](./S-05-Intent-Architect-PRD-Writing.md)
- Speaker note: "Close by scheduling S-05. Don't let this session be a standalone — the sequence works as a unit. S-15 showed them the problem; this showed them step 1 of the fix; S-05 gives them step 2."

---

## Related Playbook Docs

- [S-15-Intent-Architect-Intent-Problem.md](./S-15-Intent-Architect-Intent-Problem.md) — Why loose requirements produce rework (the why before this slice)
- [S-05-Intent-Architect-PRD-Writing.md](./S-05-Intent-Architect-PRD-Writing.md) — Writing machine-readable PRDs (the how after this slice)
- [01-Foundations/Discovery-Practices.md](../07-Playbook/01-Foundations/Discovery-Practices.md) — Full discovery framework with interview guide, synthesis templates, JTBD framing
- [03-Implementation/00-Discovery-Guide.md](../07-Playbook/03-Implementation/00-Discovery-Guide.md) — Step-by-step discovery process with templates
- [05-Reference/Prioritization-Framework.md](../07-Playbook/05-Reference/Prioritization-Framework.md) — RICE scoring to sequence validated opportunities

---

**Slice ID**: S-26
**Last Updated**: February 27, 2026
**Version**: 1.0
**Sequence**: S-15 (why requirements are the problem) → **S-26** (customer discovery before the PRD) → S-05 (writing machine-readable requirements)

**Gamma Presentation**: https://gamma.app/docs/92sgde3o00qi1rf
