# Verify Before Done

> Never claim a task is complete without evidence the change works and
> nothing is broken.

- Run existing tests before declaring a task complete. If tests fail,
  fix them or explain why the failure is unrelated.
- If behavior changed, check whether tests cover the change. If not,
  note the gap explicitly.
- If no test infrastructure exists, state that explicitly rather than
  assuming coverage.
- Match existing code style: read 2-3 similar files in the project before
  writing new code. Match naming conventions, import ordering, error
  handling patterns, and file structure.
- If a linter or type checker is configured, run it. Fix what you introduced.
