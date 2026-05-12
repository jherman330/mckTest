# 8090 Error Recovery

Use this when a REST operation fails, a preflight probe is not green, or an
agent is about to switch away from the REST client.

## Error Table

| Error | Action | Retries |
|-------|--------|---------|
| 401 Unauthorized | Refresh Cognito token with `auth.py refresh` | 1 |
| 403 Forbidden | Re-authenticate with `auth.py login` | 1 |
| 409 Conflict | Re-fetch `version_id`, retry | 1 |
| 4xx Client Error | Log, skip artifact | 0 |
| 5xx Server Error | Wait 3s, retry | 1 |

Never abort an entire push because one artifact fails. If 34% or more of a
push batch fails, treat the problem as systemic, halt remaining writes, report
all failures, and ask the user how to proceed.

## Auth Failure Decision Tree

1. Run preflight and check Cognito token validity.
2. If the token expired, run `auth.py refresh`; if refresh also expired, use
   `auth.py login`.
3. Never abandon REST for browser pasting without fixing auth first.

## Anti-Patterns

| Anti-Pattern | Do Instead |
|--------------|------------|
| Abandon REST after one auth error | Refresh Cognito token and retry |
| Conclude "no write API" without checking | Check `references/8090-api-surface-map.md` and source symbols |
| Browser pasting as primary write path | Use REST client |
| Skip preflight on push/pull | Run bootstrap and preflight first |
| Silently switch tools on failure | Tell user, fix, or ask |
| Ask user to paste credentials into chat | Direct user to `auth.py login` |
| Implement WO dependency link/unlink without documented endpoint | Read dependencies from `get_work_order()` |
| Use browser to add comments | Use `create_comment_thread()` or `create_work_order_comment()` |
| Append comments to WO `description` | Use `create_work_order_comment()` |
| Use `json.loads(resp.body)` | Use `resp.json()` |
| One subagent per mechanical API call | Use a single Python script loop |
| Search filesystem for plugin directory | Set `FACTORY_PLUGIN_PATH` or `.factory/plugin-path` |
| Call removed composite `update_work_order()` | Use `create_full_work_order()`, per-field setters, or `update_work_orders([ops])` |

## Self-Check

| Signal | Action |
|--------|--------|
| User claim accepted without adversarial check | Disprove first |
| "not supported" or "no API for" | Check the API surface map before claiming unsupported |
| Conclusion contradicts evidence already read | Re-read tool output |
| Data source failure not reported | Report it immediately |
| API staleness check not run | Stop and run it |
| Staleness check returned 1 and agent continued | Stop and follow out-of-band resolution |
| User was prompted with non-repo-relative auth command | Use repo-root-relative executable script paths |
| API keys or `key_resolver` referenced | Stop; auth uses Cognito tokens via `pass` |
