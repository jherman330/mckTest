# 8090-extension-ui — Development Guardrails

Guardrails for developing and maintaining the 8090-extension-ui plugin.
For guidance on *using* the plugin, see `skills/pdlc-8090-sync/SKILL.md`.

---

## Data Source Provenance

1. NEVER silently substitute one data source for another.
2. If a requested data source is unreachable, report the failure explicitly.
3. If falling back to an alternative source, state it and explain why the data
   may not match what was requested.
4. NEVER present data with higher confidence than the source warrants.
   - **Verified** (direct access to requested resource) → present normally
   - **Fallback** (alternative source, unverified match) → present with caveat
   - **Unavailable** (no access) → say so

## Data Source Failure Reporting

When any data retrieval fails (WebFetch auth wall, API error, API timeout):

1. Report the failure to the user immediately.
2. State what was attempted and what failed.
3. If an alternative source exists, offer it explicitly — do not use it silently.
4. Never present alternative-source data as if it came from the requested source.

## API Client Is the Only Interface

All read and write operations against 8090 Software Factory MUST use the
REST API client (`lib/api_client_8090.py`) through the `pdlc-8090-sync` skill.
Do not use MCP servers, browser automation, or direct HTTP calls that
bypass the client. The client enforces authentication, staleness checks,
ProseMirror conversion, and Yjs sync that are required for data integrity.

## Authentication

All authentication uses Cognito JWT tokens resolved from `pass`. There are
no API keys. The boot sequence rejects expired tokens at the gate — if the
token is expired, `auth_status` is `"expired"` and `ready` is `False`.

## Testing

- All code changes in `lib/` must have corresponding tests in `lib/tests/`.
- Use pytest fixtures, not unittest.
- Mock external dependencies (`pass`, network) — never make real calls in tests.
- Test both success and failure paths for any validation logic.
- **All tests must pass before implementation work is considered complete.**
  This includes pre-existing failures — if the suite is red when you start,
  fix it first. Run with no exclusions:
  ```bash
  python3 -m pytest lib/tests/ -v --tb=short
  ```
- Optional-dependency tests (e.g., tests requiring `pycrdt`) must use
  `pytest.importorskip` or `pytest.mark.skipif` to degrade gracefully
  when the dependency is absent. They must never cause collection errors.

## Error Recovery

When API validation fails, stop and report the failure with remediation steps.
Do not retry silently.

## Import Convention

Library modules use bare imports (`from prosemirror import ...`) via
`pythonpath` in `pyproject.toml`. Scripts and tests must be run from the
plugin root or via `pytest`. Do not add relative import prefixes.

## Scope

- Changes to behavioral rules (SKILL.md, anti-patterns, self-checks) do not
  require code tests but should be reviewed for consistency with existing tables.
- Changes to `lib/*.py` require tests.
- Changes to `references/*.md` are documentation-only.
