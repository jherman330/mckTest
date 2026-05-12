# Credential Resolution

> All Python paths assume CWD is the repository root.

All credentials are resolved via `pass` (the Unix password manager).
No `.env` files, no file-based caches.

## Cognito Authentication

Cognito tokens are managed via `scripts/auth.py`:

```
plugins/8090-extension-ui/scripts/auth.py login     # prompt for email + password
plugins/8090-extension-ui/scripts/auth.py refresh   # silent renewal using refresh token
plugins/8090-extension-ui/scripts/auth.py status    # show token expiry
```

The login flow tries refresh first (no password needed if a refresh
token exists in `pass`). Passwords are entered via `getpass` (never
echoed) and never stored. Access tokens last 1 hour; refresh tokens
last ~30 days.

Token storage in `pass`:
- `pdlc/8090/cognito_token` — access token (1 hour)
- `pdlc/8090/cognito_refresh_token` — refresh token (~30 days)

> **TIMING**: Extract token as the LAST step before the API call.
> Do NOT perform file reads between extraction and push.

**Token validation**: decode JWT, check `exp`. If < 5 min remaining, refresh.
For multi-artifact pushes, re-check between artifacts.

**Boot gate**: The boot sequence checks token expiry before proceeding.
If the token is expired, `auth_status` is `"expired"` and `ready` is
`False`. The agent must instruct the user to refresh before continuing.

## Credential Handoff Protocol

All `pass` and authentication operations MUST be run by the user in a
separate terminal. The agent MUST NOT:

- Run interactive auth commands (they require stdin for `getpass`)
- Echo, log, or surface any secret values (passwords, JWTs)
- Accept secrets pasted into chat

### Handoff Steps

1. **Prompt**: Tell the user the exact command to run, with a
   repo-root-relative path to the script (or `~/`-prefixed path for
   user-level locations). Do not use a `python3` prefix — scripts are
   executable.
2. **Wait**: Do not proceed until user confirms completion.
3. **Verify**: Run a non-secret status check to confirm the credential
   is available (e.g., `auth.py status` — redact any token values
   from output).

### Commands

| Need | Command |
|------|---------|
| Cognito login | `{plugin_dir}/scripts/auth.py login` |
| Token refresh | `{plugin_dir}/scripts/auth.py refresh` |
| Token status | `{plugin_dir}/scripts/auth.py status` |

Where `{plugin_dir}` is the repo-root-relative path to `plugins/8090-extension-ui/`.

## Output Redaction

All agent output MUST be filtered for secret patterns:

- JWT tokens: `eyJ[A-Za-z0-9_-]{20,}`
- Bearer headers: `Bearer\s+\S{20,}`
- WebSocket auth: `base64.websocket.bearer`
- Pass output containing actual secret values

In scripts, use redaction helpers (e.g., `_redact_headers()` in
`api_client_8090.py`) to sanitize error messages before display.
