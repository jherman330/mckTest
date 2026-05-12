# Changelog Monitoring Protocol

On **first skill activation per session**, check the 8090 changelog for API-impactful
changes before proceeding to any operation.

## Step 1: Read State File

Read `.agents/work/8090-changelog-state.json` using the Read tool.
- If the file does not exist → first run. Proceed to Step 2.
- If the file exists → extract `last_seen_version` and `content_hash`.

## Step 2: Fetch Changelog

Call `FetchUrl("https://www.8090.ai/docs/resources/changelog")`.
- If the fetch fails → log warning: "Could not fetch 8090 changelog. Consider
  checking https://www.8090.ai/docs/resources/changelog manually for API changes."
  Skip remaining steps. Continue to Preflight.

## Step 3: Compare Against State

- Extract the latest version from the first "Version X.Y.Z" heading on the page.
- Compute a SHA-256 hash of the full page content (use `Execute` with
  `echo -n '<content>' | shasum -a 256`).
- If `last_seen_version` matches AND `content_hash` matches → no new entries.
  Update `last_checked_timestamp` only. Skip to Step 6.
- If state file was missing OR version/hash differ → new entries detected. Step 4.

## Step 4: Analyze New Entries

Read the API contract reference:
`skills/8090-extension-ui/references/20260306-api-contract-8090-write.md`

For each new changelog entry, classify severity:

**BREAKING** — Entry directly mentions an endpoint, auth mechanism, data format,
or API endpoint the skill uses. Watch for:
- Endpoint paths: `/v2/project`, `/foundry/projects`, `/planner`, `/requirements`,
  `/blueprintsv2`
- Auth: Cognito, token, accessToken, Bearer, login, SSO
- Data formats: ProseMirror, markdown, version_id, content_markdown
- REST client: `get_work_order`, `get_blueprint`, `get_requirement`, `update_work_order`, session user resolution
- Breaking signals: removed, deprecated, breaking, migration, renamed, replaced

**POSSIBLE** — Backend/agent/infrastructure changes that could indirectly affect APIs.

**INFORMATIONAL** — UI features, bug fixes with no apparent API surface impact.

## Step 5: Report Findings

- **BREAKING entries found**: Present prominently: "API update available:
  {count} potentially impactful change(s) detected since v{last_seen}. You
  can continue with the current plugin version or pull the latest plugin
  repo code for the updated API contract. If no update is available yet,
  contact the plugin maintainer." List each entry with impact assessment.
  Ask user to acknowledge before proceeding.
- **POSSIBLE/INFORMATIONAL only**: Brief note: "8090 changelog updated to {version}.
  No breaking API changes detected."
- **No new entries**: No output.

## Step 6: Update State File

Write `.agents/work/8090-changelog-state.json` with the Create tool:
```json
{
  "last_checked_timestamp": "<ISO 8601 now>",
  "last_seen_version": "<latest version>",
  "content_hash": "<SHA-256 hex string>"
}
```

## Related Documents

This protocol is one of three related mechanisms for API contract safety:

1. **Session bootstrap** (`requirements/session-bootstrap.md` FR-7) — triggers
   changelog check on first skill activation per conversation
2. **API staleness gate** (`requirements/api-staleness-gate.md`,
   `blueprints/api-staleness-gate.md`) — mandatory pre-operation gate comparing
   `.api-verified-at.json` against the changelog; enforced by
   `scripts/api_staleness_check.py`
3. **This protocol** — the agent-facing procedure for fetching, classifying,
   and recording changelog state

The ordering is: session bootstrap invokes this protocol on first activation;
the API staleness gate provides a code-level enforcement layer that runs
independently of the agent.
