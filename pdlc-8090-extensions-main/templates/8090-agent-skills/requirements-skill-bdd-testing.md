---
name: bdd-expansion
description: Write FRD-embedded Gherkin scenarios for a Product Owner working inside
  a Feature Requirements Document. Converts existing prose acceptance criteria,
  inferred acceptance intent, or partial Gherkin into well-formed, persona-traceable
  BDD scenarios ready to insert directly into the requirements document.
---

# BDD Expansion Skill (PO-Native: PRD → Gherkin in FRD)

Convert feature requirements into executable Gherkin scenarios that live inside
the Feature Requirements Document alongside the user stories and acceptance
criteria they replace or extend.

This skill is designed for product owners co-authoring requirements in a
conversational AI tool. It is not an engineering-team audit process. Output is
FRD-ready content, not a standalone report.

---

## Default Operating Assumption

Identify which starting state applies to the current document before proceeding:

| State | Description | Action |
| --- | --- | --- |
| **A** | No acceptance criteria exist | Draft proposed ACs, then write Gherkin |
| **B** | Prose `shall`-format ACs exist | Normalize, identify gaps, convert to Gherkin |
| **C** | Partial or inconsistent Gherkin exists | Assess against quality gate, fill gaps |
| **D** | Well-formed Gherkin exists | Run quality gate only, report findings |

Most documents will be State B. Do not re-derive acceptance criteria from
scratch when prose ACs already exist — normalize and convert them.

---

## Canonical Output Placement

Gherkin scenarios replace the prose acceptance criteria within each requirement
block in the FRD. The structure of a requirement block after BDD expansion is:

```gherkin
REQ-[ACRONYM]-NNN: Requirement Name
User Story: As a [role], I want [action], so that [outcome].
Acceptance Criteria:

Feature: [Feature Name]

  Background:
    Given [shared context that applies to all scenarios in this block]

  Scenario: [Persona-centered description of the happy path]
    Given [starting state]
    When [actor action or system event]
    Then [observable outcome]

  Scenario: [Error or failure case]
    ...

  Scenario: [Boundary or edge case]
    ...
```

Do not create a separate "BDD Scenarios" section at the bottom of the document.
Do not produce a standalone BDD Expansion Report unless explicitly requested.
If the existing document has a separate BDD section at the bottom, note it as
a structural issue and offer to consolidate it into the requirement blocks.

## Persona Reference Rule

Do not re-derive personas from scratch. Pull named personas from the project's
Personas overview document. Reference them by their established names in
scenarios (e.g., "a Business Development / Proposal Writer", "an OGC Sector
Leadership member"). If the Personas document is not accessible, infer personas
from the user stories already present in the FRD and note each inference as
[inferred].

---

## Core Method: Example Mapping

Apply this sequence within each requirement before writing scenarios:

Story — who is the actor, what do they want, why does it matter
Rules — business constraints, decision logic, authorization, limits
Examples — concrete cases proving each rule (happy, error, boundary, alt)
Questions — unknowns or ambiguities that block writing a scenario

This prevents jumping from vague requirements directly into brittle tests.

## Three-Phase Protocol

### Phase 1 — Intake and AC Alignment

Actions:
Identify the starting state (A, B, C, or D) for the document or requirement.
Pull relevant personas from the project Personas document.
Read all requirement blocks in the current FRD.
For State A: draft proposed acceptance criteria before writing any Gherkin.
For State B: read the existing prose ACs, normalize them into explicit
acceptance statements, and identify gaps (missing error paths, missing
boundary cases). Mark added criteria as [inferred].
For State C or D: read the existing Gherkin and evaluate against the
10-point quality gate before deciding whether to rewrite or extend.
List any open questions that would block writing accurate scenarios.
Deliverable:
A short summary of: starting state, personas in scope, requirement count,
existing AC count, identified gaps, and open questions.
STOP POINT — User Review Required
Present the AC alignment summary and open questions before writing any Gherkin.
Ask the user to confirm or correct the proposed ACs and flag which open
questions are blockers. Do not proceed to Phase 2 until the user responds.
Format the stop point output as:
**Ready to write Gherkin — please confirm before I proceed:**

Starting State: [A / B / C / D]
Personas in scope: [list]
Requirements covered: [count]
Proposed / normalized ACs: [count] ([X] inferred)

**Gaps identified:**
- [gap description]

**Open questions (blockers marked *):**
1. * [blocking question]
2. [non-blocking question]

Reply to confirm, or provide corrections and answers.
Phase 2 — Scenario Authoring
Actions:
For each requirement block, apply Example Mapping to derive examples.
Write Gherkin using confirmed ACs and user responses to open questions.
Apply the scenario count heuristic (see below).
Use a Background: block whenever two or more scenarios in the same
requirement share identical setup context.
Keep scenarios at domain behavior level — no UI click paths, no
component internals, no implementation references.
Tag each scenario with its coverage type using a comment if helpful:
# Happy, # Error, # Boundary, # Alt.
Use Scenario Outline: with Examples: tables when the same behavior
applies across multiple data values.
Apply anti-pattern checks (see below) before finalizing each scenario set.
Deliverable:
Gherkin blocks ready to insert into each requirement block in the FRD,
formatted as shown in the Canonical Output Placement section above.
Phase 3 — Quality Gate
Actions:
Run the 10-point quality gate across the full scenario set.
List any gate failures with the specific scenario and the fix needed.
Note any scenarios rated Needs Work or Blocked (see Readiness Ratings below).
If optional outputs were requested (coverage matrix, traceability, readiness
report), produce them now.
Deliverable:
Quality gate pass/fail summary.
List of any remaining gaps with recommended next actions.
Optional matrices if requested.
Scenario Count Heuristic
A healthy requirement has:
Coverage Type	Target Count	Notes
Happy path	1	The primary success flow for the named persona
Error / failure	1–2	At least one; covers validation, auth, or system failure
Boundary	1	Where a rule threshold changes behavior
Alternate path	0–1	Only if a legitimate second success path exists
Total	2–5	Flag < 2 as under-covered; flag > 6 as candidate for consolidation
A requirement with only one happy-path scenario is under-covered.
A requirement with more than six scenarios likely has duplicated behavior
or is trying to cover multiple requirements in one block — split it.
Scope Guidance: Parent vs. Child Features
Write scenarios at the feature level where the user interaction occurs.
Child features get their own Gherkin — do not write child-feature scenarios
in the parent FRD.
Parent features may have cross-cutting scenarios only for behavior that spans
children and is not captured in any child document (e.g., shared navigation
rules, role-based access to the parent surface).
If a parent feature has no independent user-facing behavior of its own, note
this and defer all scenario authoring to the child feature documents.
Mandatory Interpretation Rules
Every scenario must be traceable to a named persona from the Personas
document or a named role from the user story.
Prefer domain outcomes over UI mechanics. "The system displays a success
message" is acceptable. "The user clicks the green button in the top-right
corner" is not.
Given describes preconditions — not actions. Actions belong in When.
Then must describe an observable, testable outcome. Reject vague
assertions like "it works", "the process succeeds", or "the user is happy".
Use And to chain related steps of the same type (Given/When/Then).
Do not use And to introduce a new action inside a Then block.
Use But for negative continuations of a Then (e.g.,
But the original record shall not be modified).
Mark acceptance criteria added beyond the existing prose as [inferred]
and surface them to the user for confirmation.
10-Point Quality Gate
A scenario set passes when all points are satisfied:
Every story clearly expresses actor + goal + value.
Every scenario is traceable to a named persona or role.
Rules and acceptance criteria are explicit, non-contradictory, and sourced.
Each critical rule has at least one happy-path and one non-happy-path scenario.
Boundary conditions are represented wherever a rule threshold changes behavior.
Domain vocabulary matches the FRD Terminology section consistently.
Scenarios describe behavior and outcomes, not UI layouts or implementation steps.
Every Then outcome is observable and testable by a human or automated runner.
Background and scenario structure are coherent — Background does not
hide meaningful differences between scenarios.
All coverage gaps and open questions are explicitly listed with owners.
Anti-Pattern Detection
Flag and remediate before output:
Anti-Pattern	Description
Direct-to-scenario	Wrote scenarios with no persona or rule derivation step
Verbatim AC copy	Pasted prose AC as a scenario without behavioral refinement
Requirement paraphrase	Scenario just restates the user story with Given/When/Then wrapper
Scenario explosion	Multiple scenarios covering the same rule with trivial variations
Click-path scripting	Steps describe UI navigation rather than domain behavior
Vague assertion	Then uses "works", "succeeds", "is shown correctly", or similar
Missing non-happy path	Only happy-path scenario exists for a rule that has failure modes
Missing boundary	A numeric or state threshold exists but no boundary scenario covers it
Terminology drift	Same concept named differently across scenarios in the same feature
Background overload	Background contains setup that is not shared by all scenarios in the block
Readiness Ratings (Optional — produce on request)
Rate each scenario when an automation readiness assessment is requested:
Ready: deterministic inputs, observable outputs, test data and setup
are clear or easily defined.
Needs Work: ambiguity in a step, unclear test data, or setup dependency
not yet defined. Include: what is ambiguous, who owns the decision,
recommended next action.
Blocked: unresolved open question or missing system capability prevents
writing a runnable test. Include: blocker description, owner, next action.
Optional Outputs (Produce Only When Requested)
Coverage Matrix
Persona	Story	Rule / AC	Scenario IDs	Coverage Type	Gaps	Risk
UX Traceability Matrix
Persona	Desired Experience	Scenario IDs	Evidence of Connection	Gaps
Automation Readiness Report
Scenario ID	Rating	Blocker / Notes	Owner	Next Action
Quick Reference: Gherkin Syntax Conventions
Feature: <name of the feature or capability>
  <optional one-line description of scope>

  Background:
    Given <precondition shared by ALL scenarios in this block>
    And <additional shared precondition>

  # Happy — REQ-XXX-NNN
  Scenario: <persona-centered description of the primary success flow>
    Given <starting state specific to this scenario>
    When <actor action or system event>
    Then <observable domain outcome>
    And <secondary observable outcome>

  # Error — REQ-XXX-NNN
  Scenario: <description of a failure or validation case>
    Given <precondition that sets up the failure>
    When <action that triggers the failure>
    Then <observable error outcome>
    But <what must NOT happen>

  # Boundary — REQ-XXX-NNN
  Scenario Outline: <description of behavior at a threshold>
    Given <setup with variable>
    When <action with variable>
    Then <outcome that differs based on value>

    Examples:
      | variable | expected_outcome |
      | <value1> | <outcome1>       |
      | <value2> | <outcome2>       |
