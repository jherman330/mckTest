# Session & Auth Management — Feature Blueprint

## Feature Summary

Session & Auth Management establishes and maintains authenticated sessions between AI coding agents and the 8090 Software Factory API. The feature group handles the full boot sequence — from AWS Cognito authentication through credential resolution to session readiness — ensuring that every REST operation has a valid token, every secret is GPG-encrypted at rest, and agents never perform interactive authentication. It serves the `8090-extension-ui` plugin and addresses requirements for Cognito authentication (REQ-CAUTH), credential management (FR-1 through FR-7), and session bootstrap.

## Component Blueprint Composition

- **@Cognito Authentication** — Implements `USER_PASSWORD_AUTH` and `REFRESH_TOKEN_AUTH` flows against AWS Cognito using stdlib-only HTTP (no boto3), with refresh-first login shortcut, MFA challenge detection, and JWT token status introspection.
- **@Credential Management** — Resolves two credential types (Cognito JWTs and per-project API keys) through the `SecretProvider` protocol backed by `PassProvider` (GPG-encrypted `pass` store), with TTL-cached lookups, environment variable fallback for development, and `StubProvider` for testing.
- **@Session Bootstrap** — Orchestrates the boot gate: parses project UUID from 8090 URLs, resolves the API key via `pass`, checks Cognito token expiry with a 5-minute buffer, runs preflight probes (REST client, Playwright, Git), and returns a structured `BootResult` that the skill layer gates on before any API call.

## Cross-Cutting Concerns

**Boot sequence ordering:** Cognito Auth → Credential Resolution → Session Bootstrap. Authentication produces tokens, credential management stores and resolves them, and session bootstrap validates the full chain before declaring readiness. All three must succeed for `BootResult.ready` to be `true`.

**Token lifecycle spans all three children:** Cognito Auth issues and refreshes tokens. Credential Management stores them in `pass` under well-known key paths (`pdlc/8090/cognito_token`, `pdlc/8090/cognito_refresh_token`) with cache coherence on writes. Session Bootstrap checks expiry at the gate using a 300-second (5-minute) buffer via JWT `exp` claim parsing.

**`pass` as shared secret store:** All three children depend on the `pass` Unix password manager for credential storage. `PassProvider` wraps the CLI with preflight health checks (`preflight_pass()`), an in-memory TTL cache, and cache invalidation on writes. The `SecretProvider` protocol decouples all consumers from the storage backend.

**`SoftwareFactoryClient` as downstream consumer:** The REST client constructed during bootstrap consumes the Cognito access token (Bearer auth), optional validator app key (X-App-Key), and org ID (X-Sofa-Active-Org-Id). All auth headers are redacted in debug logs via `_redact_headers()`.

**Agent safety boundary:** `auth.py login` requires terminal stdin and must never be invoked by an agent. Agents use only `refresh` (silent) and `status` (read-only) subcommands. When authentication is missing or expired, the agent directs the user to authenticate in a separate terminal.

## System Contracts

### Key Contracts

- Passwords are never persisted — they exist only in memory during `authenticate()` and are collected via `getpass` (no echo, no CLI argument, no log output).
- Tokens reside exclusively in `pass` (GPG-encrypted). No file, environment variable, or in-memory cache outside the call stack holds token values.
- `boot()` never raises — all failures are captured into the `BootResult` struct with `auth_status` and `auth_error` fields.
- Token expiry checks use a 300-second buffer; a token with fewer than 5 minutes remaining is treated as expired.
- Cache coherence: `PassProvider.store()` evicts the cache entry for the written key, preventing stale reads after writes.

### Integration Contracts

- `CognitoAuth` produces `AuthResult` consumed by `CredentialManager` to populate the access token in `SoftwareFactoryClient` headers.
- `SoftwareFactoryClient.from_provider(provider)` accepts any `SecretProvider` implementation, enabling `StubProvider` injection in tests and `PassProvider` in production.
- `boot.py` returns `BootResult` with a `ready` property. The `pdlc-8090-sync` skill must check `ready` before issuing any REST call. `pull_ready` requires REST client GREEN; `push_ready` additionally requires Git GREEN.
- `scripts/auth.py` exposes three subcommands (`login`, `refresh`, `status`) with exit codes 0/1/2 for success/failure/usage-error.

## Architecture Decision Records

### ADR-001: `pass` as Canonical Secret Store Across All Children

**Context:** Secrets must not appear in environment variables, CLI arguments, `.env` files, or any unencrypted cache. The three children each need credential access but must share a single security boundary.

**Decision:** All credential storage and retrieval flows through the `pass` Unix password manager with GPG encryption, accessed via the `SecretProvider` protocol and `PassProvider` implementation. Keys are namespaced under `pdlc/8090/`.

**Consequences:** Consistent security posture across all children. Requires `pass` and `gpg-agent` as onboarding prerequisites. Preflight checks detect misconfiguration early. `EnvVarProvider` exists as a development-only fallback.

### ADR-002: Stdlib-Only HTTP for AWS Cognito

**Context:** Cognito authentication could use `boto3` (AWS SDK) or stdlib `urllib`. The plugin targets environments where pip-installing heavy dependencies is friction.

**Decision:** Use stdlib-only HTTP (`urllib.request`) for the two required Cognito API calls (`USER_PASSWORD_AUTH`, `REFRESH_TOKEN_AUTH`). JWT decoding uses `base64` + `json` without signature verification (server validates on use).

**Consequences:** Zero external dependencies for the entire auth chain. Trade-off: manual JSON construction, no automatic retry or credential chain support — acceptable for two API calls.

### ADR-003: Boot Gate Pattern for Session Readiness

**Context:** Multiple checks must pass before REST operations are safe (token present, not expired, `pass` healthy, Git available). Failing mid-operation is worse than failing at startup.

**Decision:** `boot.py` runs all checks sequentially and returns a structured `BootResult`. The `ready` property is `true` only when auth is resolved AND preflight reports `pull_ready`. Boot never raises.

**Consequences:** The skill layer has a single gate to check. Failed checks produce actionable error messages. Org ID discovery is best-effort enrichment, not a gate.
