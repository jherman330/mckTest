# Feature: Credential Management

## Summary

Resolve and manage Cognito JWT authentication tokens using `pass` as the
canonical secret store, with programmatic login/refresh and manual input
as fallbacks.

> **Migration note (2026-03):** API keys have been removed. All
> authentication now uses Cognito tokens via `pass`. FR-3 and FR-7
> (API key resolution and Playwright key creation) are deprecated.

## Problem

The plugin requires Cognito JWT authentication for all REST operations.
Tokens expire (~1 hour access, ~30 day refresh), and must never appear
in CLI arguments, environment variables, or version control.

## Functional Requirements

### FR-1: Secret Provider Abstraction

`lib/secret_provider.py` shall define a `SecretProvider` interface with:

- `get(key) → str` — retrieve a secret by name
- `refresh(key) → str` — re-fetch a secret, bypassing any cache
- `EnvVarProvider` — resolve from environment variables (default)
- `StubProvider` — in-memory provider for testing (returns pre-loaded values)
- `SecretNotFoundError` — raised when a key is not found

### FR-2: Pass Integration

`lib/pass_secrets.py` shall resolve credentials from the `pass` Unix
password manager under the `pdlc/8090` prefix:

| Key | Description |
|-----|-------------|
| `pdlc/8090/{project-uuid}` | Project API key |
| `pdlc/8090/cognito_token` | Cognito JWT |
| `pdlc/8090/validator_app_key` | Validator integration key |

### FR-3: ~~API Key Resolution Chain~~ *(Deprecated)*

> Deprecated: API keys have been removed. All auth uses Cognito tokens.
> See FR-4 for the current credential resolution chain.

### FR-4: Cognito JWT Resolution Chain

1. `pass show pdlc/8090/cognito_token` → check expiry
2. Programmatic refresh via `cognito_auth.refresh_token_from_provider()`
   using `pass`-stored refresh token
3. Programmatic login via `cognito_auth.authenticate()` if credentials
   available
4. Manual prompt (last resort) → user copies from browser DevTools

### FR-5: Token Expiry Awareness

`SoftwareFactoryClient` shall:

- Parse JWT `exp` claim without external dependencies
- Expose `token_remaining_seconds` and `token_is_expired` properties
- Use a 300-second buffer (5 minutes) for expiry checks
- Re-extract tokens when remaining time < estimated push duration

### FR-6: Token Security

- Tokens shall NEVER be passed as CLI arguments (visible in `ps`)
- Tokens shall NEVER be echoed or logged
- Auth headers in error logs shall be redacted (`[REDACTED]`)
- No `.env` files or file-based caches

### FR-7: ~~Playwright API Key Creation~~ *(Deprecated)*

> Deprecated: API keys have been removed. Cognito tokens are obtained
> via programmatic login (`cognito_auth.py`) or manual paste.

## Acceptance Criteria

- [x] Cognito token resolves from `pass` via `cognito_auth.py`
- [ ] Cognito JWT expiry is checked before every REST write
- [ ] Token is re-extracted between artifacts if < 5 minutes remaining
- [x] Auth headers are redacted in all log output
- [x] No secrets in CLI arguments, environment, or version control
