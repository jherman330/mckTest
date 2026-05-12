# Review Log: WO-__WORK_ORDER_NUMBER__

**Work Order:** WO-__WORK_ORDER_NUMBER__ - __WORK_ORDER_TITLE__
**Initialized At (UTC):** __INITIALIZED_AT__

> Appended during verification. Each round increments from Round 1 and must
> address prior blocking findings.
>
> The verdict line is the machine-parseable contract. Downstream gates must
> evaluate the last `**Verdict:** ...` line in the latest completed round, not
> the contract examples or commented template text.

## Verdict Format Contract

Every round MUST end with exactly one verdict line in one of these two forms:

```text
**Verdict:** REVIEW AGENT APPROVED ✅
```

```text
**Verdict:** REVIEW AGENT REQUESTED CHANGES ❌
```

No other text on the verdict line.

## Round 1

### Linting & Type Checking

_Record findings from running the project's lint and type-check commands._

**Blocking:**

**Advisory:**

### Context Alignment

_Compare implementation to linked Requirements, Blueprints, and supporting artifacts._

**Blocking:**

**Advisory:**

### Architecture & Conventions

_Review organization, naming, and project conventions._

**Blocking:**

**Advisory:**

### Round 1 Verdict

- Total blocking:
- Total advisory:
- Files reviewed:
**Verdict:** _replace with one exact verdict from the contract above_

---

<!--
Subsequent rounds: copy the section structure below and increment the round number.
Each round MUST:
  - Reference the prior round's blocking findings under "Resolved from Round N-1" and "Carried from Round N-1"
  - Add any newly discovered findings
  - End with exactly one verdict line matching the contract above

## Round 2

### Resolved from Round 1
- (list each prior blocking finding and how it was fixed; cite commits or files)

### Carried from Round 1
- (list each prior blocking finding still open and why)

### Linting & Type Checking
### Context Alignment
### Architecture & Conventions
### Round 2 Verdict
- Total blocking:
- Total advisory:
- Files reviewed:
**Verdict:** replace with one exact verdict from the contract above
-->
