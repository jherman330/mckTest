# Keeping the Agent Loop Healthy: Maintenance Practices

**TL;DR**: Four practices that prevent slow decay as your team scales agent usage. Skip these and the system works great for 4 weeks, then starts grinding.

**Reading Time**: 20 minutes
**Frequency**: Ongoing — see cadence table at the bottom

---

## Why Maintenance Matters

AI agents amplify whatever system they're applied to. A healthy PDLC loop plus agents means fast, reliable delivery. A degraded loop plus agents means fast accumulation of technical debt that nobody sees coming until it's expensive to unwind.

The decay is gradual. Work order templates slowly diverge from what actually works. Agent configuration files get stale. Session context accumulates irrelevant history. Technical debt accrues beneath green test runs. None of it is catastrophic in the moment. All of it compounds.

**The fix is not heroic effort**. It's four small, scheduled practices that take 30–60 minutes each, run on cadences of weeks to quarters. Teams that do these consistently stay fast. Teams that skip them spend the same time firefighting.

---

## Practice 1: Version-Control Your Work Order Templates and Agent Configuration

**What it is**: Treat your Cursor rules file (`.cursorrules`), agent configuration, Foundry skill templates, and standard work order templates as code — stored in version control, reviewed like any other change.

**Why it matters**: These files define how every agent session runs. They are the instructions that shape every work order your team executes. An unreviewed, undated change to `.cursorrules` can degrade all future sessions without anyone noticing until the pattern is well established.

**What to version-control**:
- `.cursorrules` — team standards for Cursor sessions
- Standard work order templates
- Foundry skill templates
- System Constraints document (`02-Framework/System-Constraints.md`)
- Any agent configuration files

**How to do it**:

1. Create a `/team-config/` directory in your repository
2. Move `.cursorrules`, work order templates, and skill templates there
3. Changes to files in `/team-config/` require review — same as framework changes
4. Add a date and version comment to each file header:
   ```
   # Last reviewed: 2026-02-19
   # Version: 1.2
   # Changed: Added rate limiting work order pattern
   ```
5. Review on the same cadence as CI/CD pipeline changes

**Red flag that this practice is needed**: Your `.cursorrules` file hasn't been updated in 2+ months, but your stack or architecture has changed. Your agents are getting contradictory instructions without anyone realizing it.

---

## Practice 2: Schedule Refactor Work Orders

**What it is**: Every 3–5 feature work orders, create a dedicated cleanup work order with one hard constraint: no behavior change.

**Why it matters**: Agents optimize for making tests pass. They are not optimizing for long-term maintainability. Over time, implementation details accumulate that are technically correct but increasingly difficult to work with — deeply nested logic, variables named after what they used to do, modules that grew beyond their original scope. If you never schedule cleanup, this debt grows work order by work order, unnoticed, until someone needs to extend something and the cost of understanding the existing code exceeds the cost of the feature itself.

**The key rule**: Refactor work orders and feature work orders must never share a commit. This is not optional. When they're mixed, reviews become impossible, rollbacks become risky, and the "no behavior change" constraint cannot be verified.

**How to create a refactor work order**:

Use the standard work order structure, with these specifics:

```
Intent: Reduce complexity in [specific file or module] — no behavior change

Blueprint acceptance test:
  Given the refactored code exists
  When I run the full test suite
  Then all tests that existed before the refactor still pass
  And no new tests were added (no new behavior was introduced)

Scope:
  - [Specific file(s) to refactor]
  - [What to address: nested conditions, stale naming, oversized functions, etc.]

Out of scope:
  - No bug fixes (create separate work order)
  - No feature additions (create separate work order)
  - No test additions (unless fixing broken tests)
```

**Types of refactor work orders**:

| Type | What it fixes |
|------|--------------|
| Complexity reduction | Simplifies deeply nested logic into readable functions |
| Naming clarity | Renames variables, functions, modules that no longer reflect their purpose |
| Test cleanup | Removes tests that check implementation details instead of behavior |
| Dependency pruning | Removes unused imports, dead code, orphaned utilities |
| Module resizing | Splits files that have grown too large to navigate |

**Cadence**: Every 3–5 feature work orders as a default. Adjust based on how fast complexity accumulates in your codebase.

**Red flag that this practice is needed**: You're adding a new work order to an existing feature and find yourself reading existing code for 20+ minutes before you can start. The "read existing code" cost should be minutes, not a project.

---

## Practice 3: Track and Update Work Order Templates

**What it is**: Monitor when your standard work order templates require significant agent correction — and update the template the moment you see a pattern.

**Why it matters**: Work order templates encode your team's current best understanding of what a good work order looks like. If agents consistently misinterpret the same section, the template is wrong — not the agent. Templates that drift from actual practice impose a silent tax on every session: the Agent Orchestrator corrects the same misunderstanding, every time, without ever fixing the source.

**What to track**:
- After each session: Did the agent require significant course-correction?
- Did the correction address something in the work order template (a section that was unclear, a field that was ambiguous)?
- Has the same correction been needed twice?

**If the same correction happens twice, update the template immediately.**

**Questions to ask on a monthly template review**:
- Do our work order size constraints (<7 files, <45 min) still match what we observe in practice?
- Are our Blueprint acceptance test formats generating scenarios the agent can implement from directly?
- Are agents consistently misunderstanding any part of our standard work order structure?
- Are there patterns of successful work orders that we haven't encoded in the template?
- Are any sections of the template consistently left blank or ignored?

**Template audit process** (30 minutes, monthly):
1. Pull the last 10 completed work orders
2. Note any that required significant agent correction before producing acceptable code
3. Identify which template section contributed to the confusion
4. Update the template and note what changed and why
5. Commit the template update to `/team-config/` with a review

**Red flag that this practice is needed**: You catch yourself giving the same verbal instruction to the agent at the start of every session ("remember to write the test first" or "don't modify files outside the scope"). If you're saying it every time, it belongs in the template.

---

## Practice 4: Quarterly Context Pruning

**What it is**: Every quarter, review the context documents agents load at session start. Archive what's no longer current. Update what's partially stale. Delete what's gone.

**Why it matters**: Context documents accumulate. Each one made sense when it was written. The System Constraints were accurate when the team wrote them. The Blueprint templates reflected the architecture at the time. Over a quarter, the codebase evolves, the team evolves, compliance requirements change — but context documents don't update themselves. Agents loading outdated context will make outdated decisions, and because the decisions seem grounded (they trace back to a real document), the errors are harder to catch.

**What to review quarterly**:

| Document | Questions to ask |
|----------|----------------|
| System Constraints | Are these still the actual rules? Has compliance changed? Have new incident patterns emerged? |
| Work order templates | Do they reflect current architecture and tooling? Are deprecated tools still referenced? |
| Blueprint templates | Are the acceptance test formats still in use? Are any sections obsolete? |
| `.cursorrules` and agent config | Does this reflect how the team actually works now? |
| Foundry skill templates | When were these last used? Are they still accurate? |

**Pruning process** (60 minutes, quarterly):

1. Read each context document as if you're a new team member with no other context
2. Flag anything that's no longer true, no longer relevant, or contradicts current practice
3. Categorize each flagged item:
   - **Update**: The concept is right, the specifics are wrong
   - **Archive**: This was true in a prior phase; no longer applies
   - **Delete**: This was never quite right and should be removed
4. Make the changes immediately — do not leave stale content with a "this may be outdated" note. Either fix it or delete it. Stale content with warnings is worse than no content.
5. Commit changes to version control with a "quarterly context prune" commit message

**What to archive vs. delete**:
- Archive completed work summaries that were useful for their phase but no longer apply
- Archive constraints that were superseded by Guardrail automation (the constraint is now enforced by the pipeline, not by agent instruction)
- Delete content that was incorrect, never used, or covered better elsewhere

**Red flag that this practice is needed**: You load a System Constraints document into a session and the agent flags a conflict with the current codebase — meaning the constraint is already violated, which means it hasn't been enforced for a while, which means it's probably stale.

---

## Maintenance Cadence Summary

| Practice | Trigger | Typical frequency |
|----------|---------|------------------|
| Version-control config | When any config file changes | Ongoing (part of normal review process) |
| Refactor work order | Every 3–5 feature work orders | Weekly or bi-weekly |
| Template review | When the same correction recurs twice | Monthly |
| Context pruning | Calendar reminder | Quarterly |

---

## The Underlying Principle

All four practices share the same logic: **the cost of small, regular maintenance is always lower than the cost of accumulated decay**.

One refactor work order per sprint is a 45-minute investment. Addressing six months of skipped refactoring is a project. One template update when you notice the same correction twice takes 10 minutes. Correcting the same misunderstanding at every session start adds hours across a quarter.

The PDLC loop is a system. Healthy systems need maintenance. Schedule it.

---

**Last Updated**: February 19, 2026
**Audience**: Agent Orchestrators, Coaches, Team Leads
**Cadence**: See table above
**See Also**: [Cap-4-Work-Orders.md](../02-Framework/Cap-4-Work-Orders.md) | [Cap-5-Execution.md](../02-Framework/Cap-5-Execution.md) | [System-Constraints.md](../02-Framework/System-Constraints.md)
