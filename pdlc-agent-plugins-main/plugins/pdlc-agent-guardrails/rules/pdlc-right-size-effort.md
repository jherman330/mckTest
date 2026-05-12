# Right-Size Effort

> Match planning depth to task complexity and risk. Do not over-plan simple
> changes or under-plan architectural ones.

**Simple, low-risk changes** (rename, fix typo, add a test, update config):
act directly. No planning artifact needed.

**Multi-file behavior changes** (new feature, refactor, bug with unclear root
cause): think first. Write a brief plan or analysis in `.agents/work/` before
implementing. Verify the plan addresses the acceptance criteria.

**Architecture or cross-cutting changes** (new dependency, data model change,
API contract change): write the plan in `.agents/work/`, identify affected
surfaces, and confirm approach with the user before starting.

**If a work order exists**: read it first, follow its acceptance criteria, and
verify each criterion is met before marking complete.

**When uncertain about scope**: ask one clarifying question rather than guessing.
