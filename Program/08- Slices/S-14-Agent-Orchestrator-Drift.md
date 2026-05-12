# S-14 — Agent Orchestrator: Drift Detection + Sync

**Persona**: Agent Orchestrator (Senior Engineer, Tech Lead doing execution)
**Topic**: Cap 6 — Detecting when code has drifted from the spec and running sync gates
**Use When**: After an orchestrator completes their first few work orders; when integration failures can't be traced to a specific session; when a team discovers that independently-built nodes don't fit together
**Reading Time**: 7 minutes
**Presentation Time**: 25-30 minutes

---

## Who This Is For

For a Senior Engineer or Tech Lead who has been running atomic work order sessions and needs to understand when the accumulated output has drifted from the blueprint — and how to detect it before integration makes it expensive.

---

## The One Thing They Need to Leave With

Drift is invisible at the session level and expensive at the integration level. The sync gate exists to surface it in between — before two drifted nodes try to communicate with each other.

---

## Content

### What Drift Is and How It Accumulates

Drift is the gap between what the blueprint specifies and what the agent produced. It is almost never the result of one wrong session. It accumulates across sessions — small decisions in session one interact with small decisions in session three, and neither is visible until the two nodes integrate.

**What drift looks like in practice**:
- The blueprint specifies a 404 response for a missing resource. The agent returned 200 with an empty body. Two sessions later, a node that depends on the 404 to trigger a redirect is broken — but the cause is in the earlier session.
- The blueprint specifies a `user_id` UUID column. The agent indexed it as `userId`. The schema migration passes. The query that joins on `user_id` fails at integration.
- The blueprint specifies an auth check before database query. The agent put the auth check after. The performance test passes; the security audit doesn't.

None of these are catastrophic in isolation. Together, they represent the kind of integration failure that costs a week to trace and another week to fix.

---

### The Coherence Gradient

The Coherence Gradient is a shared vocabulary for describing output quality. Use it in session reviews, retrospectives, and sync gates.

```
Incoherent → Drifting → Aligned → Locked
```

**Locked**: Output matches the blueprint exactly. Every status code, every schema field, every failure behavior. No deviation. This is the target.

**Aligned**: Output is consistent with the blueprint's intent, with minor variations that don't affect downstream behavior. An additional log statement, a slightly different error message format that still conveys the right information. Acceptable with documentation.

**Drifting**: Output diverges from the blueprint in ways that may affect downstream behavior. A different status code, an added field in the response that wasn't specified, a schema column with a different type. This requires correction before the node is integrated.

**Incoherent**: Output cannot be clearly traced back to the blueprint. The agent made significant architectural decisions not specified in the blueprint, or implemented something different from what was specified. This indicates a blueprint gap (the spec was incomplete) or a session failure (the agent loaded the wrong context). Requires blueprint revision or session restart.

**Using the gradient in practice**: After each work order commit, assign a gradient position. If Drifting, correct before the next work order. If Incoherent, stop and review the blueprint before continuing. "Locked" is not a rubber stamp — it requires comparing output to the blueprint section by section.

---

### Running a Sync Gate

A sync gate is a planned checkpoint where you compare what was built against what was specified. It happens at the node level, not the work order level — after a node is complete, before it integrates with dependent nodes.

**Sync gate checklist**:

1. **API contract check**: Does every endpoint match the blueprint exactly?
   - HTTP method, path, request shape, response shape
   - Every status code and its response body
   - Edge case responses documented in the blueprint

2. **Schema check**: Does the database schema match the blueprint exactly?
   - Column names (exact, including case)
   - Column types (not just "compatible with" — exact match)
   - Nullable/not-null on every column
   - Every index, every foreign key constraint

3. **Failure behavior check**: Does each failure mode produce the specified response?
   - Run the Gherkin failure scenarios from the blueprint
   - Specifically check auth service unavailable, database timeout, and upstream API errors
   - "The app didn't crash" is not the same as "the app returned 503 with the specified body"

4. **Acceptance test check**: Do all Gherkin scenarios in the blueprint pass?
   - Happy path
   - Each failure mode
   - Edge cases specified in business rules

5. **Scope check**: Is there anything built that isn't in the blueprint?
   - Additional endpoints
   - Additional fields in responses
   - Additional database tables or columns
   - Additional behavior not specified in any acceptance scenario

**If the sync gate fails**: Do not integrate. Identify the specific deviation, trace it to the session that introduced it, and create a correction work order. Do not attempt to fix drift across multiple nodes simultaneously — address one node at a time.

---

### Drift vs. Blueprint Gap: The Diagnostic

When a sync gate fails, the root cause is either **execution drift** or a **blueprint gap**. These require different responses.

**Execution drift**: The blueprint specified the behavior clearly. The agent produced something different. The session failed to implement the specification.

Response: Correction work order. Load the blueprint, load the specific failing acceptance test, run a fresh session focused only on the correction. Do not restart the entire node implementation.

**Blueprint gap**: The behavior in question wasn't specified in the blueprint. The agent made a reasonable choice, but the blueprint is silent on what that choice should be.

Response: Do not correct the implementation yet. Return to the Architect. The blueprint needs to be updated before the implementation is corrected — otherwise the correction will also make a choice the blueprint doesn't specify, and you'll be back in the same position.

**How to tell the difference**: If you can point to a specific section of the blueprint that specifies the expected behavior — and the implementation differs — that's execution drift. If you cannot point to any blueprint section that covers the behavior in question — that's a blueprint gap. The test is always: where in the blueprint does it say what the correct behavior is?

---

### Escalation Paths

**Execution drift on one work order**: Correction work order. Handle in the next session.

**Execution drift across multiple work orders**: Pattern investigation. Review the session protocol — was the blueprint being loaded at session start? Were acceptance tests being run before commit? This is a process gap in how sessions are being run, not just a content gap in individual sessions.

**Blueprint gap**: Flag to the Architect. Do not build forward until the blueprint is updated. The gap will propagate to every work order that depends on the unspecified behavior.

**Incoherent output on a node**: Flag to the Architect and review the decomposition. If a node's output is incoherent, the node may be too large (implementation outran the spec) or the blueprint had structural gaps that the architect needs to address before implementation continues.

**Integration failure that can't be traced**: Run the sync gate on both nodes independently. At least one will show as Drifting or Incoherent. The one that drifted is where the correction work order starts.

---

### The Commit Record as Audit Trail

Every commit from a PDLC work order should include the work order reference. This is the audit trail that makes drift traceable.

When integration fails, the first question is: which session introduced the divergence? The commit record answers this — if commit messages reference work orders, and work orders reference blueprint sections, the chain from integration failure to blueprint spec is traceable in minutes.

Without traceable commits, integration debugging is archaeology. With them, it's a lookup.

**If commits don't reference work orders**: This is a process gap to address immediately. The next work order's commit message includes the work order ID. No exceptions. The audit trail is retroactively broken for previous commits, but the damage stops here.

---

## Presentation Outline

**Format**: Technical coaching session — slides + sync gate exercise on real output
**Delivery Time**: 25-30 minutes + live sync gate exercise
**Slide Count**: 6 slides

---

**Slide 1: Drift Is Invisible at Session Level, Expensive at Integration Level**
- Headline: "You can't see drift in a single session. You see it when two nodes try to talk to each other."
- Visual: Session timeline vs. integration timeline — drift introduced early, surfaced late
- Key point: Small session-level decisions accumulate into integration failures
- Speaker note: "Ask the room: has anyone spent a day debugging an integration failure and traced it back to a session from two weeks ago? That's the problem we're solving."

---

**Slide 2: The Coherence Gradient**
- Visual: Four-position gradient (Incoherent → Drifting → Aligned → Locked) with one-line description each
- Key usage: Assign a position to each work order output after review
- Target: Locked. Acceptable: Aligned with documentation. Requires action: Drifting or Incoherent.
- Speaker note: "The gradient is a shared vocabulary. 'This is Drifting' is more actionable than 'something seems off.' Use it in session reviews and retrospectives."

---

**Slide 3: Running the Sync Gate**
- Visual: Five-item checklist (API contracts / Schema / Failure behaviors / Acceptance tests / Scope)
- Key rule: Run at node completion, before integration — not after
- "Passed" is not subjective: each item is compared against the blueprint exactly
- Speaker note: "The most skipped item is the scope check — 'is there anything built that isn't in the blueprint?' Additional behavior isn't a bonus. It's unspecified and untested."

---

**Slide 4: Execution Drift vs. Blueprint Gap**
- Visual: Two-column decision tree — "Can you point to a blueprint section that specifies the expected behavior?"
  - Yes → Execution drift → Correction work order
  - No → Blueprint gap → Flag to Architect first
- Key line: "Don't correct implementation against a gap. You'll make another unspecified choice."
- Speaker note: "This is the diagnostic that prevents teams from chasing their own corrections in circles. If the blueprint doesn't specify it, correcting the implementation doesn't fix anything."

---

**Slide 5: Escalation Paths**
- Visual: Four scenarios with response for each
  - Single work order drift → correction work order
  - Pattern across multiple work orders → session protocol review
  - Blueprint gap → architect before any correction
  - Incoherent node → architect + decomposition review
- Key line: "One drift = correction. Pattern of drift = process gap. Incoherent = stop and review the spec."
- Speaker note: "The escalation to architect is the hardest one to execute under delivery pressure. Frame it this way: 'building forward from a blueprint gap guarantees more rework, not less.'"

---

**Slide 6: The Commit Audit Trail**
- Visual: Commit chain — work order ID → blueprint section → acceptance test → commit
- What good looks like: commit message references work order, work order references blueprint
- What broken looks like: "fix stuff" commit message, no reference chain
- Exercise: Pull three recent commits. Can you trace from the commit to the blueprint spec it implements?
- Speaker note: "The audit trail is worth nothing if it's retroactive. Start from the next session. No exceptions."

---

## Related Playbook Docs

- [Cap-6-Sync.md](../07-Playbook/02-Framework/Cap-6-Sync.md) — Full sync and drift detection guide with Coherence Gradient
- [Cap-5-Execution.md](../07-Playbook/02-Framework/Cap-5-Execution.md) — Session protocol that prevents drift from accumulating
- [S-07-Agent-Orchestrator-Execution.md](./S-07-Agent-Orchestrator-Execution.md) — Execution fundamentals (prerequisite to this slice)
- [Glossary.md](../07-Playbook/00-Introduction/Glossary.md) — Coherence Gradient definition

---

**Slice ID**: S-14
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous in sequence**: S-07 (Agent Orchestrator × Work Orders + Execution) — the session protocol that prevents drift
**Next in sequence**: S-13 (Internal Coach × Metrics) — drift rate is captured in Intent Preservation Rate

**Gamma Presentation**: https://gamma.app/docs/6pmo9tz2n8lavux
