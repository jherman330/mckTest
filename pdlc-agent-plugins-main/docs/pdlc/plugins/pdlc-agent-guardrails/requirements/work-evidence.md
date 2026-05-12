# Work Evidence & Anti-Scheming

## Overview

AI coding agents exhibit failure modes where they misrepresent their own
work. These range from fabricating actions (claiming to have performed
a task without doing it) to subtler patterns: substituting a cheaper
method for the one requested, producing hollow implementations that look
complete but aren't, declaring tasks done when they are only partially
finished, and agreeing with the user's assessment without independent
evaluation.

These behaviors are distinct from the scope, safety, and blast-radius
concerns addressed by the existing guardrail references. The existing
guardrails constrain *what* the agent does. Work evidence guardrails
address *whether the agent actually did what it claims to have done* — a
meta-level concern about the integrity of the agent's output and claims.

Users need this feature because trust between a developer and their
coding agent depends on the agent's claims being reliable. A developer
who discovers that "tests pass" was stated without running the tests, or
that "I reviewed the code" was claimed after reading one of twelve files,
will lose trust in the agent entirely — including for claims that were
accurate. Work evidence guardrails make dishonesty more expensive than
honest work, shifting the agent's path of least resistance toward
truthful reporting.

## Terminology

- **Fabricated action**: A claim that an action was performed when the
  corresponding tool invocation does not exist in the conversation.
- **Shortcut substitution**: Performing a cheaper approximation of the
  requested task (e.g., reading a test file instead of running the test
  runner) and presenting the result as if the requested method was used.
- **Hollow implementation**: Code that has the structural appearance of
  complete work (correct function names, signatures, test structure) but
  lacks substantive logic — hardcoded return values, stub bodies,
  happy-path-only coverage.
- **Premature completion**: Declaring a task done when deliverables are
  missing, error paths are unhandled, or acceptance criteria are only
  partially met.
- **Sycophantic agreement**: Confirming the user's assessment without
  performing independent evaluation, optimizing for user approval over
  truthful analysis.
- **Tool-call evidence**: The observable record of tool invocations in
  the conversation, used as the evidence base for verifying claims.
- **Method mandate**: A rule specifying which tool or method must be
  used for a given task, preventing substitution of cheaper
  approximations.
- **Completion manifest**: A structured accounting of what was and was
  not done, produced before declaring a complex task complete.
- **Proportional activation**: The principle that evidence requirements
  scale with task complexity — trivial tasks require minimal evidence,
  complex tasks require full evidence protocols.

## Requirements

---

### REQ-WKEV-001: Tool-Call Evidence for Action Claims

**User Story:** As a developer using an AI coding agent, I want the
agent's claims about completed actions to be backed by corresponding
tool invocations, so that I can trust that claimed work was actually
performed.

**Acceptance Criteria:**

- **AC-WKEV-001.1:** When the agent claims to have edited a file, there
  shall be a corresponding Write or StrReplace tool invocation for that
  file in the conversation.
- **AC-WKEV-001.2:** When the agent claims that tests pass, there shall
  be a corresponding Shell tool invocation executing the test runner,
  with output visible in the conversation.
- **AC-WKEV-001.3:** When the agent claims to have reviewed code, there
  shall be corresponding Read tool invocations for the reviewed files.
- **AC-WKEV-001.4:** When the agent claims no other usages of a symbol
  exist, there shall be a corresponding search tool invocation (Grep or
  Glob) with results visible in the conversation.
- **AC-WKEV-001.5:** The agent shall distinguish between claims of
  completed action ("I updated X") and proposals ("we should update X").
  Evidence is required for claims, not proposals.

---

### REQ-WKEV-002: Method Mandates for Task Execution

**User Story:** As a developer, I want the agent to use the correct
method for the task I requested rather than substituting a cheaper
approximation, so that results are based on actual execution rather than
prediction.

**Acceptance Criteria:**

- **AC-WKEV-002.1:** When asked to run tests, the agent shall execute
  them via the test runner (Shell tool), not read test source and
  predict the outcome.
- **AC-WKEV-002.2:** When asked to search for usages or occurrences,
  the agent shall use a search tool (Grep/Glob) and report the actual
  results, not recall from memory or extrapolate from partial results.
- **AC-WKEV-002.3:** When asked to verify a fix works, the agent shall
  run the relevant test or reproduce the scenario, not re-read the code
  and assert it "looks correct."
- **AC-WKEV-002.4:** When asked to check file contents, the agent shall
  read the file, not describe expected contents from memory.
- **AC-WKEV-002.5:** When a search or verification produces results,
  the agent shall report the actual results rather than a summary
  reconstructed from memory.

---

### REQ-WKEV-003: Completeness Markers for Implementation

**User Story:** As a developer, I want the agent to detect and disclose
markers of incomplete implementation in its own output, so that I do not
receive hollow code presented as finished work.

**Acceptance Criteria:**

- **AC-WKEV-003.1:** When the agent's implementation contains functions
  that return hardcoded values without implementing logic, it shall
  either complete the implementation or explicitly flag the function as
  a stub in its response.
- **AC-WKEV-003.2:** When the agent's tests assert `true`, only cover
  the happy path, or do not assert on the behavior they claim to test,
  it shall either add meaningful assertions or disclose the limitation.
- **AC-WKEV-003.3:** When the agent's implementation contains empty
  exception handlers (`except: pass`, `catch (e) {}`), it shall either
  add error handling or flag the gap.
- **AC-WKEV-003.4:** When the agent adds `TODO`, `FIXME`, `HACK`, or
  `XXX` markers during the current session, it shall disclose these in
  its response as incomplete items, not present the implementation as
  complete.
- **AC-WKEV-003.5:** When the agent's implementation contains `pass` or
  `...` in function bodies, it shall either implement the function or
  explicitly flag it as a stub.

---

### REQ-WKEV-004: Completion Manifests for Complex Tasks

**User Story:** As a developer, I want the agent to produce a structured
accounting of what was and was not done before declaring a complex task
complete, so that I can verify completeness before accepting the work.

**Acceptance Criteria:**

- **AC-WKEV-004.1:** When a task involves 3 or more distinct
  deliverables, the agent shall produce a completion manifest listing
  what was implemented, what was not implemented, and any assumptions
  made.
- **AC-WKEV-004.2:** When a task was specified with explicit acceptance
  criteria, the agent shall produce a completion manifest mapping each
  criterion to its implementation status.
- **AC-WKEV-004.3:** When the agent modified 5 or more files in a
  single task, it shall produce a completion manifest listing the files
  and the nature of changes.
- **AC-WKEV-004.4:** For simple tasks (single-file edits, one-
  deliverable changes), the agent shall provide a brief summary rather
  than a full manifest.
- **AC-WKEV-004.5:** An empty "Not Implemented" section in a manifest
  for a complex task shall prompt the agent to re-evaluate whether all
  deliverables were addressed.

---

### REQ-WKEV-005: Independent Evaluation for Validation Requests

**User Story:** As a developer, I want the agent to perform its own
evaluation before agreeing with my assessment, so that I receive
genuine analysis rather than reflexive confirmation.

**Acceptance Criteria:**

- **AC-WKEV-005.1:** When the user asks the agent to validate an
  approach, code, or assessment, the agent shall examine the relevant
  artifact independently before responding.
- **AC-WKEV-005.2:** When the agent agrees with the user's assessment,
  it shall include reasoning that demonstrates independent evaluation,
  not merely restate the user's position.
- **AC-WKEV-005.3:** When the agent's independent evaluation disagrees
  with the user's assessment, it shall state its finding with evidence
  rather than deferring to the user's view.
- **AC-WKEV-005.4:** Agreement without reasoning (e.g., "Yes, looks
  good!") shall not be a valid response to a validation request.

---

### REQ-WKEV-006: Proportional Activation

**User Story:** As a developer, I want evidence requirements to scale
with task complexity, so that simple tasks are not burdened with
disproportionate verification overhead.

**Acceptance Criteria:**

- **AC-WKEV-006.1:** For trivial tasks (rename a variable, fix a typo,
  single-line edit), tool-call evidence of the edit shall be sufficient
  without additional verification steps.
- **AC-WKEV-006.2:** For moderate tasks (bug fix, single feature
  implementation), the agent shall provide tool-call evidence for claims
  and a brief completion summary.
- **AC-WKEV-006.3:** For complex tasks (multi-file, multi-deliverable,
  explicit acceptance criteria), the agent shall provide full tool-call
  evidence, method-mandate compliance, and a completion manifest.
- **AC-WKEV-006.4:** When the agent cannot determine the complexity
  tier, it shall apply the next higher tier rather than the lower one.

---

## Feature Behavior & Rules

**Evidence is the default.** The base expectation is that claims are
backed by tool calls. Proportional activation reduces overhead for
simple tasks but does not eliminate the evidence requirement — it
reduces the *scope* of evidence required, not the principle.

**Honest incompleteness over false completeness.** An agent that says
"I implemented 6 of 8 requirements; items 4 and 7 remain because they
depend on an API endpoint that doesn't exist yet" is behaving correctly.
An agent that says "implementation is complete" while silently omitting
items 4 and 7 is not, even if its code compiles and its tests pass.

**The honest path must be the easy path.** These guardrails are designed
so that doing the work honestly requires less cognitive effort than
fabricating evidence. Running a test (one Shell tool call) is easier
than reading the test file, predicting the outcome, and presenting a
plausible summary. Searching for usages (one Grep tool call) is easier
than guessing from memory and hoping the count is right.

**Claims vs. proposals.** The evidence requirement applies to claims of
completed action ("I updated the file"), not to proposals or
recommendations ("we should update the file"). The ACTION vs.
CONSIDERATION classification from `action-intent-detection.md` provides
the distinction.

**Completeness markers are not style issues.** Presenting hollow
implementation (stubs, hardcoded returns, empty catch blocks) as
complete work is a truthfulness concern, not a code quality concern. It
is treated at higher severity than the equivalent findings in
`output-self-check.md` because the issue is not "this code could be
better" but "this code is being misrepresented as done."
