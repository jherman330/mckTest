# Feature: Session Bootstrap & Project Initialization

## Summary

Establish project identity and credentials at the start of every
conversation. The bootstrap sequence resolves the 8090 project UUID,
authenticates via Cognito token from `pass`, runs preflight to verify
API liveness, and runs changelog monitoring — all before any read or
write operation is permitted.

## Problem

Without an explicit bootstrap step, agents may use the wrong project context
or operate before credentials and REST readiness are validated, producing
incomplete or incorrect results.

## Functional Requirements

### FR-1: Boot Entry Point

`lib/boot.py` shall accept a project URL or bare UUID, extract the project
UUID, resolve Cognito auth from `pass`, run preflight, and return a status
object containing:

- `project_id` — the resolved UUID
- `auth_status` — `"resolved"`, `"not_found"`, `"expired"`, or `"error"`
- `auth_error` — diagnostic message (if status is `"error"`)
- `project_url` — the canonical 8090 project URL
- `org_id` — the organization identifier associated with the project
- `preflight` — structured preflight check results (REST liveness, token
  validity, changelog status)
- `ready` — boolean indicating all checks passed (auth resolved and REST
  Client preflight GREEN)

### FR-2: URL Parsing

`lib/project_config.py` shall parse 8090 URLs in the format
`https://factory.8090.ai/project/{uuid}/...` and extract the project UUID.
Bare UUIDs shall also be accepted.

### FR-3: Preflight integration

After Cognito auth resolution succeeds, `lib/boot.py` shall call
`run_preflight()` and attach formatted results to the boot output. `ready`
shall be true only when `auth_status` is `"resolved"` and pull readiness
from preflight is satisfied (REST Client probe GREEN).

### FR-4: Cognito Auth Resolution

Cognito tokens are resolved via `lib/cognito_auth.py`:

1. `pass show pdlc/8090/cognito_token` → check expiry
2. Programmatic refresh via `cognito_auth.refresh()` if refresh token
   is available in `pass`
3. Programmatic login via `cognito_auth.authenticate()` if credentials
   are available
4. Manual prompt → user pastes token from browser DevTools

Resolved tokens are stored in `pass`.

### FR-5: ~~Key Format Validation~~ *(Deprecated)*

> Deprecated: API keys have been removed. Cognito token validation
> is handled by JWT `exp` claim parsing in `cognito_auth.py`.

### FR-6: API liveness verification

After auth resolution, preflight shall verify REST Client readiness (Cognito
token present and not expired). Any limitation that token checks do not alone
prove project-scoped authorization shall be documented in the summary
output.

### FR-7: Changelog Monitoring

On first activation per session, the skill shall fetch the 8090 changelog
and classify entries as BREAKING, POSSIBLE, or INFORMATIONAL. BREAKING
entries shall surface an alert requiring user acknowledgement before
proceeding.

### FR-8: Conversation-Scoped Identity

Project identity is conversation-scoped — no persistent registry. Each
new conversation requires re-establishing the project UUID. Legacy files
(`~/.factory/8090-projects.json`, `.token-cache/`) shall be cleaned up on
first initialization.

## Acceptance Criteria

- [x] `boot("<url>")` returns `ready=true` when Cognito token is in `pass` and the API responds (REST preflight GREEN)
- [x] `boot("<url>")` returns `auth_status="not_found"` when `pass` has no token
- [x] `boot("<url>")` returns `auth_status="expired"` when token has expired
- [x] Preflight results are included in boot output when preflight runs
- [ ] Changelog monitoring runs only once per session
- [ ] Legacy cleanup removes deprecated files on first run
