# Credential Management — Feature Blueprint

## Feature Summary

The Credential Management feature resolves and manages two authentication
tokens — Cognito JWTs (short-lived, for REST reads and writes) and API keys
(long-lived, per-project) — using the `pass` Unix password manager as the
canonical secret store, with environment variables and manual input as
fallbacks. This blueprint describes the architecture as built in
`plugins/8090-extension-ui/lib/`, grounded in the approved requirements
at `docs/pdlc/plugins/8090-extension-ui/requirements/credential-management.md`.

## Component Blueprint Composition

### @SecretProvider Protocol

The `SecretProvider` protocol (`secret_provider.py`) defines the pluggable
abstraction that all credential consumers depend on. Every module that needs
a secret accepts a `SecretProvider` — never a raw string or environment
variable lookup. This decouples credential storage from credential
consumption and enables the `StubProvider` test double.

### @PassProvider

The `PassProvider` (`pass_secrets.py`) is the production `SecretProvider`
implementation. It wraps the `pass` CLI with an in-memory TTL cache and
provides preflight health checks. All modules that need real credentials
at runtime instantiate `PassProvider(prefix="pdlc/8090")`.

### @CognitoAuth

The `cognito_auth.py` module implements AWS Cognito authentication flows
using stdlib-only HTTP calls. It produces the `access_token` consumed by
`SoftwareFactoryClient` and stores tokens back into `pass` via `PassProvider`.

### @JwtUtils

The `jwt_utils.py` module provides zero-dependency JWT decoding shared by
both `cognito_auth.py` and `api_client_8090.py` to avoid duplication of
base64 decoding logic.

## Solution Design

### Data Model

#### Secret Keys in `pass`

All secrets live under the `pdlc/8090/` prefix in the GPG-encrypted `pass`
store. The key namespace is flat:

| Pass Key | Type | Lifetime | Stored By | Consumed By |
|---|---|---|---|---|
| `pdlc/8090/cognito_token` | Cognito access JWT | ~60 min | `auth.py login`, `cognito_auth.refresh_token_from_provider` | `boot.py`, `preflight.py`, `SoftwareFactoryClient` |
| `pdlc/8090/cognito_refresh_token` | Cognito refresh token | ~30 days | `auth.py login` | `cognito_auth.refresh_token_from_provider` |
| `pdlc/8090/{project-uuid}` | Project API key | Permanent | Manual `pass insert` | External integrations |
| `pdlc/8090/validator_app_key` | Validator integration key | Permanent | Manual `pass insert` | `SoftwareFactoryClient._request_validator` |

*Requirement traceability: FR-2*

#### AuthResult Dataclass

```python
@dataclass
class AuthResult:
    access_token: str
    id_token: str
    refresh_token: str
    expires_in: int
```

Returned by both `authenticate()` and `refresh()` in `cognito_auth.py`.
The `refresh()` flow reuses the original refresh token (Cognito does not
issue a new one on refresh).

#### PassPreflightResult Dataclass

```python
@dataclass
class PassPreflightResult:
    pass_available: bool
    store_initialized: bool
    non_interactive: bool
    message: str
```

Returned by `preflight_pass()` to report `pass` CLI health before any
secret retrieval is attempted.

### API Implementation

#### Cognito Authentication Endpoints

The plugin communicates directly with AWS Cognito using stdlib
`urllib.request`, avoiding any AWS SDK dependency.

| Flow | Cognito Target | Module Function | FR |
|---|---|---|---|
| Password login | `InitiateAuth` / `USER_PASSWORD_AUTH` | `cognito_auth.authenticate()` | FR-4 |
| Token refresh | `InitiateAuth` / `REFRESH_TOKEN_AUTH` | `cognito_auth.refresh()` | FR-4 |
| Refresh via provider | Composes refresh + pass store | `cognito_auth.refresh_token_from_provider()` | FR-4 |

All requests target `https://cognito-idp.us-west-2.amazonaws.com/` with
`Content-Type: application/x-amz-json-1.1` and `X-Amz-Target:
AWSCognitoIdentityProviderService.InitiateAuth`.

**Client ID:** `3fukmv0l6hb1bqm2rekvekmkn6` (hardcoded constant — the
8090 Cognito User Pool app client).

#### REST Client Auth Headers

`SoftwareFactoryClient._request()` attaches auth headers per request type:

| Endpoint Type | Header | Source |
|---|---|---|
| Standard REST | `Authorization: Bearer {cognito_token}` | `self._token` |
| Validator feedback | `X-App-Key: {validator_app_key}` | `self._validator_app_key` |
| Org-scoped | `X-Sofa-Active-Org-Id: {org_id}` | `self._org_id` |

*Requirement traceability: FR-1, FR-6*

#### API Key Management Endpoints

`SoftwareFactoryClient` exposes REST methods for programmatic API key
lifecycle:

| Method | HTTP | Endpoint | FR |
|---|---|---|---|
| `list_api_keys()` | `GET` | `/common/external-api-keys?project_id=` | FR-3 |
| `create_api_key(name)` | `POST` | `/common/external-api-keys` | FR-3, FR-7 |
| `delete_api_key(key_id)` | `DELETE` | `/common/external-api-keys/{id}?project_id=` | — |

The `create_api_key` response returns the key **unmasked** only once. It
must be captured and stored immediately.

### Architecture

#### Module Dependency Graph

```mermaid
graph TD
    A[scripts/auth.py<br/>CLI entry point] --> B[cognito_auth.py]
    A --> C[pass_secrets.py]
    A --> D[secret_provider.py]

    B -->|token decode| E[jwt_utils.py]
    B -->|store tokens| C

    F[boot.py<br/>Session bootstrap] --> B
    F --> C
    F --> G[preflight.py]
    F --> H[api_client_8090.py]

    G -->|check token| C
    G -->|check expiry| H

    H -->|token decode| E
    H -->|from_provider factory| D

    C -.->|implements| D

    style D stroke:#f90,stroke-width:2px
    style C stroke:#09f,stroke-width:2px
```

#### Secret Resolution Flow

```mermaid
sequenceDiagram
    participant Skill as 8090-sync Skill
    participant Boot as boot.py
    participant Pass as PassProvider
    participant GPG as pass CLI / GPG
    participant Cognito as AWS Cognito
    participant Client as SoftwareFactoryClient

    Skill->>Boot: boot(url_or_uuid)
    Boot->>Pass: get("cognito_token")
    Pass->>GPG: pass show pdlc/8090/cognito_token
    GPG-->>Pass: token string
    Pass-->>Boot: cached token

    Boot->>Client: SoftwareFactoryClient(token, project_id)
    Boot->>Client: token_is_expired?
    Client->>Client: _parse_jwt_exp (via jwt_utils)
    Client-->>Boot: False

    Boot->>Boot: run_preflight()
    Boot-->>Skill: BootResult(ready=True)
```

#### Token Refresh Flow

```mermaid
sequenceDiagram
    participant CLI as auth.py login
    participant Cognito as cognito_auth
    participant Pass as PassProvider
    participant AWS as Cognito IDP

    CLI->>Cognito: refresh_token_from_provider(provider)
    Cognito->>Pass: get("cognito_refresh_token")
    Pass-->>Cognito: refresh_token
    Cognito->>AWS: REFRESH_TOKEN_AUTH
    AWS-->>Cognito: AuthResult(access_token, ...)
    Cognito->>Pass: store("cognito_token", access_token)
    Cognito-->>CLI: new access_token

    alt Refresh fails
        CLI->>CLI: getpass.getpass("Password:")
        CLI->>Cognito: authenticate(email, password)
        Cognito->>AWS: USER_PASSWORD_AUTH
        AWS-->>Cognito: AuthResult(all three tokens)
        CLI->>Pass: store("cognito_token", access_token)
        CLI->>Pass: store("cognito_refresh_token", refresh_token)
    end
```

#### Provider Strategy Pattern

The `SecretProvider` protocol enables three interchangeable implementations:

| Provider | Backing Store | Use Case | Module |
|---|---|---|---|
| `PassProvider` | `pass` CLI + GPG | Production | `pass_secrets.py` |
| `EnvVarProvider` | `os.environ` | Local dev fallback | `secret_provider.py` |
| `StubProvider` | In-memory dict | Unit tests | `secret_provider.py` |

`SoftwareFactoryClient.from_provider(provider)` is the factory method that
accepts any `SecretProvider`, fetching `cognito_token` and
`validator_app_key` with graceful fallback on missing keys.

*Requirement traceability: FR-1*

#### PassProvider TTL Cache

`PassProvider` avoids repeated `pass show` subprocess calls via an
in-memory cache keyed by secret name:

```python
self._cache: dict[str, tuple[str, float]] = {}
```

Each entry stores `(value, expiry_monotonic)`. Default TTL is 300 seconds.
`refresh(key)` evicts the cache entry and re-fetches. `store(key, value)`
also evicts to prevent stale reads after writes.

*Requirement traceability: FR-2*

#### Token Expiry Awareness

`SoftwareFactoryClient` parses the JWT `exp` claim at construction time
via `jwt_utils.token_expiry_epoch()` and exposes two properties:

```python
@property
def token_remaining_seconds(self) -> float | None:
    if self._token_expires_at is None:
        return None
    return self._token_expires_at - time.time()

@property
def token_is_expired(self) -> bool:
    remaining = self.token_remaining_seconds
    return remaining is not None and remaining < TOKEN_EXPIRY_BUFFER_SECONDS
```

`TOKEN_EXPIRY_BUFFER_SECONDS = 300` (5 minutes). The boot sequence
rejects expired tokens at the gate via `_check_token_expiry()`.

*Requirement traceability: FR-5*

#### JWT Decoding (Zero Dependencies)

`jwt_utils.py` provides stdlib-only JWT payload extraction:

1. Split on `.` → validate 3 segments
2. URL-safe base64 decode the payload segment (with padding fix)
3. `json.loads` the result

No signature verification is performed — the token is validated server-side.
Client-side decoding is only for `exp` claim extraction.

*Requirement traceability: FR-5*

#### Header Redaction

`_redact_headers()` in `api_client_8090.py` replaces values of
`authorization` and `x-app-key` headers with `[REDACTED]` in all debug
log output:

```python
SENSITIVE_HEADERS = frozenset({"authorization", "x-app-key"})

def _redact_headers(headers: dict[str, str]) -> dict[str, str]:
    return {
        k: "[REDACTED]" if k.lower() in SENSITIVE_HEADERS else v
        for k, v in headers.items()
    }
```

This function is called in both `_request()` and `_request_validator()`
before any `logger.debug()` call.

*Requirement traceability: FR-6*

#### Session Bootstrap Gate

`boot.py` composes all credential checks into a single initialization
gate that runs once per conversation:

1. **Parse input** — Extract `project_id` from URL or bare UUID
2. **Resolve Cognito token** — `PassProvider.get("cognito_token")`
3. **Check expiry** — `SoftwareFactoryClient.token_is_expired`
4. **Resolve org_id** — Best-effort `GET /common/projects/{id}` (not a gate)
5. **Run preflight** — Probe REST Client, Playwright, Git availability

`BootResult.ready` is `True` only when auth is `"resolved"` AND
`preflight.pull_ready` is `True`.

#### Preflight Probes

`preflight.py` runs three dependency probes in sequence:

| Probe | Check | GREEN | YELLOW | RED |
|---|---|---|---|---|
| REST Client | Cognito token in `pass` + not expired | Token available | Missing or expired | Check failed |
| Playwright | External probe (injectable) | Available | Not configured | — |
| Git | `git rev-parse --is-inside-work-tree` | Inside work tree | Timeout | Not found |

`pull_ready` requires REST Client GREEN. `push_ready` requires REST Client
GREEN + Git GREEN. `push_degraded` when push-ready but Playwright not GREEN.

## System Contracts

### Key Contracts

1. **Secret Provider Protocol** — Any object implementing `get(key) → str`
   and `refresh(key) → str` satisfies the `SecretProvider` protocol. Both
   methods raise `SecretNotFoundError` on missing keys. The protocol is
   `@runtime_checkable`. *(FR-1)*

2. **No CLI Argument Secrets** — Passwords are collected via
   `getpass.getpass()` (no echo). Tokens are stored/retrieved via `pass`
   subprocess with `capture_output=True`. No secret ever appears in
   `sys.argv`. *(FR-6)*

3. **No Logged Secrets** — Only key *names* are logged (`logger.debug("pass
   show %s", full_key)`), never values. Auth headers are redacted before
   logging. *(FR-6)*

4. **Cache Coherence** — `PassProvider.store()` evicts the cache entry for
   the written key, preventing stale reads after writes. `refresh()` also
   evicts before re-fetching. *(FR-2)*

5. **Expiry Buffer** — Token expiry checks use a 300-second (5-minute)
   buffer. A token with < 5 minutes remaining is considered expired.
   *(FR-5)*

6. **Boot Never Raises** — `boot()` captures all exceptions into the
   `BootResult` struct. Callers always get a structured response with
   `auth_status` and `auth_error` fields.

7. **MFA Deferred** — `MFAChallengeError` is raised but not handled.
   `RespondToAuthChallenge` is explicitly marked as not yet implemented.

### Integration Contracts

1. **PassProvider → pass CLI** — Invokes `pass show` and `pass insert -m -f`
   with a 5-second timeout. Key paths are namespaced under the configurable
   `prefix` (default `"pdlc"`).

2. **cognito_auth → AWS Cognito** — POST to
   `https://cognito-idp.us-west-2.amazonaws.com/` with JSON-RPC-style
   `X-Amz-Target` header. 15-second timeout. HTTP errors are parsed into
   `CognitoAuthError` with Cognito error type and message.

3. **SoftwareFactoryClient → 8090 API** — Bearer token auth on all
   standard endpoints. X-App-Key auth on Validator endpoints. Auth errors
   (401/403) include `AUTH_RECOVERY` hints in the response body. Server
   errors (500-504) are retried once after 3 seconds.

4. **boot.py → Skill Layer** — Returns `BootResult` with `ready` property.
   The skill layer must check `ready` before issuing any REST call.
   CLI mode prints JSON to stdout and exits 0 (ready) or 1 (not ready).

5. **scripts/auth.py → User** — Three commands: `login` (try refresh,
   fallback to password), `refresh` (silent renewal), `status` (show
   expiry). Exit code 0 on success, 1 on failure, 2 on usage error.

## Architecture Decision Records

### ADR-001: `pass` as Canonical Secret Store
**Context:** Secrets must not appear in environment variables (visible via
`/proc`), CLI arguments (visible via `ps`), `.env` files (risk of commit),
or any file-based cache. The plugin runs in developer workstations where
GPG-based key management is already common. *(FR-2, FR-6)*
**Decision:** Use the `pass` Unix password manager as the single source of
truth for all credentials. Keys are namespaced under `pdlc/8090/`.
**Consequences:** Requires `pass` and `gpg-agent` to be installed and
unlocked. Preflight checks (`preflight_pass()`) detect misconfiguration
early. `EnvVarProvider` exists as a development-only fallback but is not
used in production flows.

### ADR-002: Stdlib-Only Cognito Client
**Context:** The plugin needs Cognito `USER_PASSWORD_AUTH` and
`REFRESH_TOKEN_AUTH` flows. Adding `boto3` or `warrant` would introduce
heavy dependencies for two HTTP calls. *(FR-4)*
**Decision:** Implement Cognito auth with `urllib.request` and
`json`/`base64` for JWT decoding. No external dependencies.
**Consequences:** The implementation is ~80 lines and covers the two
required auth flows. MFA challenge detection is present but
`RespondToAuthChallenge` is deferred. Token signature verification is
not performed client-side (server validates on use).

### ADR-003: TTL Cache in PassProvider
**Context:** `pass show` spawns a subprocess and may prompt gpg-agent.
Multiple secret lookups in a single session (boot + preflight + client
construction) would cause redundant subprocess calls. *(FR-2)*
**Decision:** Cache `pass show` results in memory with a 300-second TTL
(matching the token expiry buffer). `store()` and `refresh()` invalidate
the cache.
**Consequences:** Reduced subprocess overhead during normal operation.
Risk of stale reads is mitigated by cache invalidation on writes and
explicit `refresh()`. Cache is process-scoped (not shared across
processes).

### ADR-004: Provider Strategy Pattern over Direct `pass` Calls
**Context:** Modules need secrets but should not be coupled to `pass`.
Tests must run without `pass` installed. *(FR-1)*
**Decision:** Define `SecretProvider` as a `typing.Protocol` with
`get()` and `refresh()` methods. `PassProvider`, `EnvVarProvider`, and
`StubProvider` implement it. `SoftwareFactoryClient.from_provider()`
accepts any provider.
**Consequences:** Test code uses `StubProvider` with `set()` for
injection. Production code uses `PassProvider`. The protocol is
`@runtime_checkable` for defensive assertions. No abstract base class
or registration is needed.

### ADR-005: Boot Gate Pattern
**Context:** Multiple checks must pass before REST operations are safe:
token present, token not expired, `pass` healthy, git available. Failing
mid-operation is worse than failing at startup. *(FR-4, FR-5)*
**Decision:** `boot.py` runs all checks sequentially and returns a
`BootResult` struct. The `ready` property is `True` only when Cognito
auth is resolved AND `preflight.pull_ready` is `True`. Boot never raises.
**Consequences:** The skill layer has a single gate to check. Failed
checks produce actionable error messages (e.g., "run auth.py login").
Org ID discovery is best-effort enrichment, not a gate.

### ADR-006: Playwright API Key Creation Deferred
**Context:** FR-7 specifies Playwright-based automated API key creation
when `pass` has no key for a project. The REST endpoint
`create_api_key(name)` exists in `SoftwareFactoryClient`, but no
Playwright automation has been implemented. *(FR-3, FR-7)*
**Decision:** Defer Playwright key creation. The REST `create_api_key()`
method is available for programmatic use, and manual `pass insert` is
the current workflow.
**Consequences:** API key provisioning requires either manual creation
via the 8090 UI + `pass insert`, or programmatic creation via a script
that calls `create_api_key()` and stores the result. Playwright
automation remains a future enhancement.
