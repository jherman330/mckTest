# Cognito Authentication — Feature Blueprint

## Feature Summary

Cognito Authentication enables users to establish and maintain
authenticated sessions with the 8090 Software Factory API via AWS
Cognito `USER_PASSWORD_AUTH` and `REFRESH_TOKEN_AUTH` flows using
stdlib-only HTTP calls (no AWS SDK). Tokens are stored exclusively in
`pass` (GPG-encrypted) and never logged or passed as CLI arguments.
The feature satisfies @Cognito Authentication Requirements
(REQ-CAUTH-001 through REQ-CAUTH-008).

## Component Blueprint Composition

### @Credential Management

`#CognitoAuth` provides the authentication primitives that
`#CredentialManager` consumes. After `authenticate()` returns an
`AuthResult`, `#CredentialManager` stores the tokens via `#PassProvider`
and wires the access token into `#SoftwareFactoryClient` headers. The
boundary is clear: `#CognitoAuth` talks to AWS Cognito;
`#CredentialManager` talks to `pass` and the REST client.

### @Session/Auth Management

`#CognitoAuth` is the entry point of the session lifecycle. Login
produces tokens → `#CredentialManager` stores them → `#SessionBootstrap`
validates them and establishes the API session. All three modules must
succeed for a usable session.

## Solution Design

### Architecture

```mermaid
sequenceDiagram
    participant User
    participant CLI as scripts/auth.py
    participant CA as cognito_auth.py
    participant Pass as pass (secrets)
    participant Cognito as AWS Cognito

    User->>CLI: auth.py login
    CLI->>CA: refresh_token_from_provider(provider)
    alt refresh succeeds
        CA->>Pass: get cognito_refresh_token
        CA->>Cognito: InitiateAuth (REFRESH_TOKEN_AUTH)
        Cognito-->>CA: {AccessToken}
        CA->>Pass: store cognito_token
        CA-->>CLI: token (no password needed)
    else refresh fails
        CLI->>User: prompt email (stdin)
        CLI->>User: prompt password (getpass)
        CLI->>CA: authenticate(email, password)
        CA->>Cognito: InitiateAuth (USER_PASSWORD_AUTH)
        Cognito-->>CA: {AccessToken, RefreshToken, IdToken}
        CA->>Pass: store cognito_token
        CA->>Pass: store cognito_refresh_token
        CA-->>CLI: AuthResult
    end
```

### Data Model

```model
name: AuthResult
store: CacheMemory
description: Tokens returned from a successful Cognito auth flow.
fields:
  - access_token: str (required)
  - id_token: str (required)
  - refresh_token: str (required)
  - expires_in: int (required; seconds until access token expiry)
```

### Token Lifecycle

| Token | Storage Key | Lifetime | Renewal |
|-------|-------------|----------|---------|
| Access | `pdlc/8090/cognito_token` | ~1 hour | Via refresh token |
| Refresh | `pdlc/8090/cognito_refresh_token` | ~30 days | Via full login |
| ID | Not stored | ~1 hour | Issued with access token |

The login command optimistically attempts a silent refresh before
prompting for credentials. Users with a valid refresh token are never
asked for a password. Only when refresh fails does the flow fall through
to interactive credential entry.

### Module API

| Function | Purpose | Raises |
|----------|---------|--------|
| `authenticate(username, password)` | `USER_PASSWORD_AUTH` flow → `AuthResult` | `CognitoAuthError`, `MFAChallengeError` |
| `refresh(refresh_token)` | `REFRESH_TOKEN_AUTH` flow → `AuthResult` | `CognitoAuthError` |
| `refresh_token_from_provider(provider)` | Load refresh token from `pass`, exchange, store new access token | `CognitoAuthError` |
| `token_status(token)` | Decode JWT, return `valid`, `sub`, `remaining_minutes` | Never raises (returns safe defaults) |
| `decode_token_expiry(token)` | Extract `exp` claim from JWT | Never raises (returns `None`) |

### CLI Commands (`scripts/auth.py`)

| Command | Interactive? | Agent-Safe? | Purpose |
|---------|-------------|-------------|---------|
| `auth.py login` | Yes (stdin) | No | Full login with refresh-first shortcut |
| `auth.py refresh` | No | Yes | Silent token renewal |
| `auth.py status` | No | Yes | Show token expiry (redacted output) |

### Security Constraints

- Passwords entered via `getpass` (never echoed to terminal)
- Passwords never stored, logged, or accepted as CLI arguments
- Tokens stored only in `pass` (GPG-encrypted at rest)
- Agent must never run `auth.py login` (requires stdin)
- Agent directs user to run auth commands in a separate terminal
- Token values never appear in log output at any level
- Status output shows identity and expiry only, never token values

### MFA Support

`MFAChallengeError` is raised when Cognito returns a challenge (e.g.,
`SMS_MFA`). The error preserves the `challenge_name` and `session` token
for future `RespondToAuthChallenge` handling. The response flow is not
yet implemented — the system detects and reports MFA but cannot complete
the ceremony.

### Error Handling

| Condition | Behavior |
|-----------|----------|
| Invalid credentials | `CognitoAuthError` with Cognito error type and message |
| Expired refresh token | `CognitoAuthError` from `refresh()` |
| No refresh token in `pass` | `CognitoAuthError` directing user to login |
| MFA challenge returned | `MFAChallengeError` with challenge type |
| Empty email or password | CLI rejects with error message, non-zero exit |
| Network failure to Cognito | `urllib.error.URLError` propagated |
| HTTP error from Cognito | Parsed into `CognitoAuthError` with error type |
| Unparseable JWT | `token_status` returns `{valid: False}`, `decode_token_expiry` returns `None` |

## System Contracts

### Key Contracts

| ID | Contract | Enforcement |
|----|----------|-------------|
| SC-CAUTH-K1 | **Passwords are never persisted.** The password exists only in memory during `authenticate()`. It is never written to disk, environment variables, logs, or command history. | `getpass` for input, no storage call for password |
| SC-CAUTH-K2 | **Tokens reside exclusively in `pass`.** Access and refresh tokens are stored only in the GPG-encrypted `pass` store at well-known key paths. No file, env var, or in-memory cache outside the call stack. | `provider.store()` calls in `cmd_login` and `refresh_token_from_provider` |
| SC-CAUTH-K3 | **Agent never runs interactive login.** The `auth.py login` command requires terminal stdin. Agents must detect missing auth and direct the user to authenticate in a separate terminal. | Documented constraint; `#CredentialManager` boot gate |
| SC-CAUTH-K4 | **Refresh does not replace the refresh token.** A `REFRESH_TOKEN_AUTH` flow reuses the original refresh token; only a full login issues a new one. | `refresh()` passes the input token through to `AuthResult` |
| SC-CAUTH-K5 | **Status output is safe to log.** `token_status()` and `cmd_status()` never include token values — only identity and expiry metadata. | Output construction in `cmd_status` |

### Integration Contracts

| ID | Contract | Consumer |
|----|----------|----------|
| SC-CAUTH-I1 | `#CognitoAuth` produces `AuthResult` consumed by `#CredentialManager` to populate the access token in `#SoftwareFactoryClient` headers. | `#CredentialManager` |
| SC-CAUTH-I2 | `#CognitoAuth.refresh_token_from_provider()` accepts any object with `.get(key)` and `.store(key, value)` — currently `#PassProvider`. | `#PassProvider` |
| SC-CAUTH-I3 | `#CognitoAuth` depends on `#JwtUtils` (`jwt_utils.py`) for token decoding. `decode_token_expiry` and `token_status` delegate to `token_expiry_epoch` and `decode_jwt_payload`. | `#JwtUtils` |
| SC-CAUTH-I4 | `#CognitoAuth` uses a shared `SSL_CONTEXT` from `ssl_context.py` for HTTPS calls to Cognito. | `ssl_context` module |

## Architecture Decision Records

### ADR-001: Stdlib HTTP Over AWS SDK (boto3)

**Context:** Cognito auth could use `boto3` (the official AWS SDK) or
raw HTTP via `urllib`.

**Decision:** stdlib-only HTTP. The plugin targets environments where
pip-installing `boto3` (and its transitive deps) is friction. The Cognito
`InitiateAuth` API is a single POST with JSON — no SDK convenience
methods are needed.

**Consequences:** Zero dependency footprint. Trade-off: manual JSON
construction, manual error parsing, no automatic retry or credential
chain support. Acceptable because only two Cognito API calls are needed
(`USER_PASSWORD_AUTH` and `REFRESH_TOKEN_AUTH`).

### ADR-002: `pass` Over macOS Keychain

**Context:** Tokens could be stored in macOS Keychain (via `security`
command), a dotfile, environment variables, or `pass`.

**Decision:** `pass` (the Unix password manager) with GPG encryption.

**Consequences:** Cross-platform (Linux + macOS). Tokens are encrypted at
rest. `pass` is scriptable via CLI. Trade-off: requires `pass` and GPG
to be installed, which is an onboarding prerequisite.

### ADR-003: Login-Before-Refresh Shortcut

**Context:** The `login` command could always prompt for credentials, or
it could try a silent refresh first.

**Decision:** `cmd_login()` attempts `refresh_token_from_provider()`
before prompting. If refresh succeeds, the user is never asked for a
password.

**Consequences:** Better UX — users who run `login` habitually won't be
asked for credentials when they already have a valid session. Trade-off:
login latency increases slightly (one refresh attempt before fallback).

### ADR-004: MFA Deferred

**Context:** Some accounts may have MFA enabled. The system could
implement `RespondToAuthChallenge` now or defer it.

**Decision:** Detect MFA challenges and raise `MFAChallengeError` with
the challenge type and session token, but do not implement the response
flow.

**Consequences:** Users with MFA-enabled accounts cannot authenticate
through this feature. The error message is clear and actionable. The
session token is preserved in the exception for future implementation.
Trade-off: MFA users are blocked until the response flow is built.

### ADR-005: Separate Login/Refresh/Status Subcommands

**Context:** The CLI could be a single command with flags or separate
subcommands.

**Decision:** Three subcommands: `login`, `refresh`, `status`. Each has
clear interactive/non-interactive semantics.

**Consequences:** Agents can safely call `refresh` and `status` (non-
interactive) but are blocked from `login` (interactive). The subcommand
model makes agent safety constraints enforceable by name.

## Requirement Traceability

| Requirement | Coverage | Implementation |
|-------------|----------|----------------|
| REQ-CAUTH-001 (Interactive login) | AC-001.1 ✓ through AC-001.7 ✓ | `cmd_login()`, `authenticate()` |
| REQ-CAUTH-002 (Silent refresh) | AC-002.1 ✓ through AC-002.4 ✓ | `cmd_refresh()`, `refresh()`, `refresh_token_from_provider()` |
| REQ-CAUTH-003 (Status) | AC-003.1 ✓ through AC-003.5 ✓ | `cmd_status()`, `token_status()` |
| REQ-CAUTH-004 (Credential security) | AC-004.1 ✓ through AC-004.4 ✓ | `getpass`, no-store design |
| REQ-CAUTH-005 (Token storage) | AC-005.1 ✓ through AC-005.3 ✓ | `PassProvider.store()` |
| REQ-CAUTH-006 (Token lifecycle) | AC-006.1 ✓ through AC-006.4 ✓ | Token lifetime table, refresh flow |
| REQ-CAUTH-007 (MFA detection) | AC-007.1 ✓ through AC-007.3 ✓ | `MFAChallengeError` |
| REQ-CAUTH-008 (Agent safety) | AC-008.1 ✓ through AC-008.3 ✓ | SC-CAUTH-K3, subcommand model |
