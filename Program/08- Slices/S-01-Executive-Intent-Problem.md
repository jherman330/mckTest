# S-01 — Executive: The Intent Problem

**Persona**: Executive Sponsor (C-suite, VP, Director)
**Topic**: The Intent Problem — why AI without precise requirements makes delivery worse
**Use When**: First executive conversation; pre-engagement briefing; exec sponsor who has AI tools but isn't seeing productivity gains
**Reading Time**: 5 minutes
**Presentation Time**: 15-20 minutes

---

## Who This Is For

For a C-suite executive or VP who has invested in AI coding tools, sees output volume increasing, and is quietly confused about why quality and predictability haven't improved in proportion.

---

## The One Thing They Need to Leave With

AI doesn't make slow teams fast — it makes undisciplined teams fail faster, and the bottleneck that's slowing you down is no longer code, it's intent.

---

## Content

### The Output Trap

Your teams adopted AI coding tools. Output volume went up. Velocity reports look better. And yet delivery still misses, rework is still constant, and features still require significant revision after they're built.

This is the AI output trap. AI generates code fast. It also generates drift fast — code that looks right, compiles, passes basic checks, and quietly violates what you actually needed. The speed increase is real. The drift it creates is also real. And drift compounds. The faster the output, the faster the compounding.

This isn't a problem with the tools. It's a structural problem with how requirements are written.

---

### The Bottleneck Shifted

Software delivery used to be bottlenecked by code. Engineers wrote slowly, manually, line by line. AI changed that. Code is no longer the bottleneck.

**Intent is.**

Teams that can't write unambiguous requirements don't get faster with AI — they get faster at building the wrong thing. Every requirement gap becomes an AI hallucination. Every vague spec becomes a rework cycle. Every "we'll figure it out as we go" becomes a sprint of wasted capacity.

This is why AI adoption at most organizations produces a pattern that surprises people: throughput increases and change failure rate increases at the same time. More features shipped, more rollbacks, more incidents, more "that's not what we asked for." The tools aren't the problem. The absence of structured intent is.

The DORA State of AI-Assisted Development 2025 documents this directly: unstructured AI adoption consistently boosts deployment frequency while also increasing instability and recovery time. You get more output and more variance. That's not the deal you thought you were buying.

---

### What PDLC Does About It

PDLC is a Product Management and Architecture methodology that solves the intent problem. It develops three disciplines in your teams:

**Product Management discipline** — Write requirements so precise that AI has nothing to hallucinate. Lock intent before a line of code is written. The bottleneck shifts back to what it should have been all along: clear thinking about what to build.

**Architecture discipline** — Decompose features into independently executable pieces. Write specs so complete that agents need no clarifying questions. This eliminates the largest source of AI drift: underspecified design.

**Engineering discipline** — Automate quality gates agents can't bypass. Execute atomically. Detect drift before it compounds. This ensures what gets built matches what was specified.

The tools your team uses are a separate decision. The disciplines work with any AI platform you've already invested in.

---

### What They Do Next

Ask these questions of your engineering and product leaders before your next program decision:

1. **What percentage of features last quarter were delivered without material rework?** Industry baseline: 60-70%. Teams with structured intent: 90%+. The gap is your rework cost.

2. **If an AI agent read your last PRD with no other context, what would it build?** If the answer is "something different from what we wanted," you have an intent problem.

3. **What did AI tooling cost this year, and what did rework cost?** For most organizations, rework is 20-40% of total delivery cost. That number should be shrinking with AI adoption. If it isn't, the tools aren't the issue.

4. **Whose job is it to fix this?** If there's no clear owner for requirements quality and drift detection, there's your answer.

---

## Presentation Outline

**Format**: Executive briefing — slides + conversation
**Delivery Time**: 15-20 minutes + Q&A
**Slide Count**: 6 slides

---

**Slide 1: AI Made You Faster. At What?**
- Headline: "Output is up. Rework is up. Something isn't working."
- Visual: Single metric — deployment frequency vs. change failure rate, both trending up
- Speaker note: Open with the observation, not the solution. Let them confirm they recognize this pattern before moving on.

---

**Slide 2: The AI Output Trap**
- Visual: Two lines — code output volume (up sharply) vs. delivery predictability (flat or declining)
- Bullets:
  - AI generates code faster
  - AI also generates drift faster
  - The faster the output, the faster the compounding
- Key stat: DORA 2025 — AI adoption correlates with higher throughput *and* higher change failure rate
- Speaker note: "This is documented, not anecdotal. The tools aren't failing — the structure around them is missing."

---

**Slide 3: The Bottleneck Shifted**
- Visual: Before / After diagram — bottleneck was "writing code"; now bottleneck is "clear requirements"
- Key line (bold, large): "Teams that can't write unambiguous requirements don't get faster with AI — they get faster at building the wrong thing."
- Speaker note: Pause after this slide. It's the reframe everything else depends on. Ask: "Does this match what you're seeing?"

---

**Slide 4: What Intent Drift Costs**
- Visual: Three-column cost table
  - Traditional dev: $1.6M avg / $3.5M worst case per $1M project
  - AI (no method): $2.0M avg / $6.5M worst case
  - PDLC: $660K avg / $700K worst case
- Key stat: Industry rework = 20-40% of total project cost
- Speaker note: "The worst case under unstructured AI is nearly double traditional development. Speed without structure increases variance, not just throughput."

---

**Slide 5: What PDLC Does**
- Visual: Three disciplines diagram
  - Product Management → Lock intent before build
  - Architecture → Structure that leaves no room for agent guessing
  - Engineering → Quality gates agents can't bypass
- Key point: Tool-agnostic — works with Copilot, Cursor, Claude Code, or any platform
- Speaker note: "This is not a tool purchase. It's a methodology — your teams develop the discipline, and it works with whatever technology you've already invested in."

---

**Slide 6: The Questions Worth Asking This Week**
- What percentage of features last quarter required material rework after delivery?
- If an AI agent read your last PRD cold, what would it build?
- What did rework cost vs. what did AI tooling cost?
- Who owns requirements quality and drift detection?
- Speaker note: End with a question, not a call to action. "Which of these would you want to know the answer to?" Let them choose the entry point.

---

## Related Playbook Docs

- [PDLC-Two-Minute-Brief.md](../07-Playbook/00-Introduction/PDLC-Two-Minute-Brief.md) — The 2-minute version of this conversation
- [Economics-Drift-Cost-Analysis.md](../07-Playbook/05-Reference/Economics-Drift-Cost-Analysis.md) — Full cost model and rework analysis
- [Framework-Overview.md](../07-Playbook/02-Framework/Framework-Overview.md) — Three disciplines explained in full

---

**Slice ID**: S-01
**Last Updated**: February 25, 2026
**Version**: 1.0
**Next Slice**: S-02 (Executive × Economics + ROI) — when they ask "what does this cost?"

**Gamma Presentation**: https://gamma.app/docs/7qjlzm3sw4t5n6v
