# S-27 — Delivery Lead: Configuring Your PDLC Stack

**Persona**: Delivery Lead / Engineering Manager (P2)
**Topic**: Stack configuration — the principled decisions that affect every work order
**Use When**: After the toolchain is installed and connected (Tool-Setup-Guide.md complete); before the team runs their first real work order session. Deliver in the same week as S-03 (Program Rollout) for new program setups.
**Reading Time**: 5 minutes
**Presentation Time**: 20-25 minutes

---

## Who This Is For

For an Engineering Manager or Delivery Lead who has connected the tools but hasn't yet decided what to put *in* them. This is the gap between "it's installed" and "it works as intended." S-03 explains what you're running. This explains how to make the tools behave the way the program requires.

---

## The One Thing They Need to Leave With

**Agents act on what's in their context. Configuration is how PDLC discipline gets into that context — and every session runs from it.** A poorly configured stack produces rework on every work order. A well-configured stack encodes your standards once and enforces them automatically.

---

## Content

### The Gap Between "Connected" and "Configured"

After running Tool-Setup-Guide.md, most teams have:
- Tools installed and connected
- APIs and integrations working
- CI/CD and pre-commit hooks active

What they don't have: agent instructions that enforce PDLC discipline.

Without deliberate configuration, agents will:
- Build what seems reasonable, not what the work order specifies
- Add improvements they think are helpful (gold-plating)
- Skip reading blueprints unless instructed to read them
- Apply general coding judgment instead of PDLC discipline
- Write commits without provenance

The tools work. They're just not working the way PDLC requires yet.

---

### The Three Configuration Layers

Every PDLC stack has three places where discipline is encoded:

| Layer | What It Controls | Where It Lives |
|-------|-----------------|----------------|
| **PRD Template** | What a valid spec looks like | Refinery template / Linear template / Markdown template |
| **Project Rules** | What the agent must always do (and not do) | `.cursorrules` / `CLAUDE.md` |
| **Execution Instructions** | How to approach a specific work order | Work order body / Droid instructions |

**Each layer catches different failure modes**:
- PRD Template catches incomplete specs before they reach the agent
- Project Rules enforce discipline on every session
- Execution Instructions handle work-order-specific context

These layers reinforce each other. They also fail each other. A complete PRD template is less effective if the agent isn't instructed to read it carefully.

---

### The Five Decisions You Need to Make

These are the configuration decisions that belong to you as the Delivery Lead — not implementation details, but program-level choices.

**Decision 1: What fields are required in your PRD template?**

A PRD with an empty Problem Statement or undefined success metric will produce an agent session that invents the problem and guesses at what success looks like. Required fields are enforcement. Make these required: Problem Statement, Success Metrics, Scope Boundaries, Out of Scope, Acceptance Criteria.

**Decision 2: Where are blueprints stored and what's the path in your project rules?**

Agents read blueprints when instructed to — but only if the path is specified. "Read the blueprint" without a path produces agents that look in the wrong place or skip the step. Make the location unambiguous in your `.cursorrules` or `CLAUDE.md`.

**Decision 3: How do you handle out-of-scope observations?**

Agents notice things outside the work order and either build them (gold-plating) or suppress them (lost signal). The right answer is neither: configure agents to note out-of-scope observations in the PR description as "suggest follow-up WO." This captures the signal without building the scope.

**Decision 4: What does quality look like in absolute terms?**

"Should have tests" produces 40% coverage. "All new behavior must have a test, tests must pass before committing, never bypass pre-commit hooks" produces teams where quality gates are treated as non-negotiable. Use the word "must."

**Decision 5: Who updates the configuration, and when?**

Configuration is a living document. It should be updated when: teams repeatedly hit the same friction, a new failure mode appears, or a blueprint location changes. Assign this to your Agent Orchestrators and review it in your retrospectives.

---

### What This Looks Like in Practice

**Stack A (8090 + Cursor)**:
- Configure required fields in the Refinery PRD template
- Update `.cursorrules` with your blueprint path, scope rules, and quality gates
- Update the model setting (default Sonnet 4.6; Opus 4.6 for complex work orders)

**Stack B (Factory.ai + Droids)**:
- Feature Droid instructions: blueprint-read-first, scope enforcement, commit format
- Reviewer Droid instructions: blueprint alignment, scope drift detection, quality gates
- `CLAUDE.md` for Claude Code orchestration layer

**Stack C (Claude Code + Linear)**:
- `CLAUDE.md` with reading order, Think/Do step, scope rules, conflict protocol
- Blueprint directory created and referenced explicitly

For annotated templates and examples for each stack: [Agent-Instructions-Guide.md](../07-Playbook/03-Implementation/Agent-Instructions-Guide.md)

---

### The Cost of Not Doing This

Configuration errors compound. Every work order session runs from the project rules and PRD template. A scope rule that isn't written gets violated on session 1. An ambiguous blueprint path gets skipped on session 1. These aren't one-time mistakes — they're structural defects that appear in every session until fixed.

The fix is fast once you know the principles. The cost of deferring it is every work order your team runs before it's corrected.

---

## Presentation Outline

**Format**: Operational setup conversation — not theory, decisions and templates. Use their actual stack as the example.
**Delivery Time**: 20-25 minutes + setup walkthrough
**Slide Count**: 6 slides

---

**Slide 1: The Gap**
- Headline: "The tools are connected. They're not configured yet."
- Visual: Two-column table — "What Tool-Setup-Guide gives you" (connected, working CI) vs. "What's still missing" (agent discipline, blueprint paths, scope rules, quality enforcement)
- Key line: "Agents act on what's in their context. Configuration is how PDLC discipline gets into that context."
- Speaker note: "Open with: 'When did you last run a work order session? What did the agent do that it shouldn't have?' Almost every team has a gold-plating or blueprint-skipping story from their first week. That's a configuration gap, not an agent failure."

---

**Slide 2: The Three Configuration Layers**
- Headline: "Three layers, three failure modes"
- Visual: Stacked diagram — PRD Template → Project Rules → Execution Instructions, with the failure mode each catches
- Key line: "Each layer catches what the layer above missed. All three need to be configured."
- Speaker note: "Most teams configure one layer. They install the tool, maybe write a CLAUDE.md, and call it done. The PRD template and the execution instruction layer are usually untouched. That's where spec-to-code drift starts."

---

**Slide 3: The Five Decisions**
- Headline: "These are your decisions — not your engineers'"
- Visual: Five-row table — Decision / Why It Matters / Who Decides
- Key line: "Required PRD fields. Blueprint path. Out-of-scope protocol. Quality in absolute terms. Configuration ownership."
- Speaker note: "Walk through each decision. For each one, ask: 'Have you made this decision for your team?' The goal isn't to answer the questions in the session — it's to identify which ones are open and need to be closed before the next work order."

---

**Slide 4: The "Must" Rule**
- Headline: "'Should' creates optional. 'Must' creates enforcement."
- Visual: Side-by-side comparison
  - "Should have tests" → agent judgment → 40% coverage on good days
  - "All new behavior must have a test. Tests must pass before committing." → non-negotiable
- Key line: "PDLC quality gates are non-negotiable in the configuration or they're negotiable everywhere."
- Speaker note: "This is often the most actionable change teams make in this session. Read their current CLAUDE.md or .cursorrules aloud. Count the 'should' uses. Then rewrite them as 'must' together."

---

**Slide 5: Configuration Is a Living Document**
- Headline: "Assign it, review it, update it"
- Visual: Simple cycle — Run session → Identify friction → Update configuration → Run session
- Key line: "Assign configuration ownership to your Agent Orchestrators. Review it in retrospectives."
- Speaker note: "The failure mode here is treating configuration as a one-time setup. Teams that improve fastest are the ones who update their CLAUDE.md after every retro. Ask: 'Who on your team owns this file? When did it last change?'"

---

**Slide 6: Next Step**
- Headline: "Walk through Agent-Instructions-Guide.md together"
- Visual: The three-stack configuration options with annotated template examples
- Key line: "Pick your stack, update the five configuration decisions, run a session."
- Next step: [Agent-Instructions-Guide.md](../07-Playbook/03-Implementation/Agent-Instructions-Guide.md)
- Speaker note: "Don't leave this as homework. Walk through the annotated templates for their stack in the room. Block 30 minutes after this session to update their project rules file before the next work order."

---

## Related Playbook Docs

- [Agent-Instructions-Guide.md](../07-Playbook/03-Implementation/Agent-Instructions-Guide.md) — Full annotated configuration templates for all three stacks
- [Tool-Setup-Guide.md](../07-Playbook/03-Implementation/Tool-Setup-Guide.md) — Prerequisites: toolchain installation and connectivity
- [S-03-Delivery-Lead-Program-Rollout.md](./S-03-Delivery-Lead-Program-Rollout.md) — What you're running and your operational role (deliver before or alongside this slice)
- [S-07-Agent-Orchestrator-Execution.md](./S-07-Agent-Orchestrator-Execution.md) — How Agent Orchestrators run sessions (the configuration they'll inherit)
- [Cap-0-Guardrails.md](../07-Playbook/02-Framework/Cap-0-Guardrails.md) — What CI/CD gates must enforce (technical layer below configuration)

---

**Slice ID**: S-27
**Last Updated**: February 27, 2026
**Version**: 1.0
**Sequence**: S-03 (Program Rollout) → **S-27** (Stack Configuration) → first work order session

**Gamma Presentation**: https://gamma.app/docs/2wr3tuka42itvx0
