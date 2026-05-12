# Session & Auth Management

## Overview

Session & Auth Management provides the authentication, credential storage,
and session initialization capabilities required to establish and maintain
secure connections to 8090 Software Factory. Every PDLC synchronization
operation — pulling work orders, pushing artifacts, inspecting drift —
depends on a valid authenticated session, making this feature area the
prerequisite for all 8090 integration work.

The feature area covers three concerns: authenticating users against the
Cognito identity provider with interactive login and silent refresh
(cognito-authentication), managing token storage in GPG-encrypted vaults
with a secret provider abstraction (credential-management), and
bootstrapping project identity with preflight checks at the start of every
conversation (session-bootstrap). Together these create a credential
lifecycle where tokens are obtained securely, stored safely, refreshed
transparently, and validated before any API call proceeds.

## Terminology

- **Access Token**: A short-lived JWT (~1 hour) that authorizes API
  requests to 8090 Software Factory.
- **Refresh Token**: A long-lived credential (~30 days) used to obtain new
  access tokens without re-entering a password.
- **Encrypted Secret Store**: A GPG-encrypted credential vault (`pass`)
  where tokens are persisted at rest.
- **Session Bootstrap**: The initialization sequence that resolves project
  identity, validates authentication, runs preflight checks, and verifies
  API liveness before any read or write operation.
- **Preflight**: A readiness check that verifies the Cognito token is
  present, not expired, and the REST API is reachable.

## Feature Composition

This feature area comprises three child features:

| Feature | Description |
|---------|-------------|
| [Cognito Authentication](session-auth-management/cognito-authentication.md) | Interactive login, silent token refresh, status check, and MFA detection against the Cognito identity provider |
| [Credential Management](session-auth-management/credential-management.md) | Secret provider abstraction with `pass` integration for secure token storage, programmatic refresh, and manual fallback |
| [Session Bootstrap](session-auth-management/session-bootstrap.md) | Conversation-scoped project initialization with URL parsing, auth resolution, preflight verification, and changelog monitoring |

## Requirements

---

### REQ-SAMG-001: Secure Credential Lifecycle

**User Story:** As a security-conscious developer, I want authentication
credentials handled with a security-first posture throughout their
lifecycle, so that passwords and tokens are never exposed in logs, command
history, environment variables, or on-screen output.

**Acceptance Criteria:**

- **AC-SAMG-001.1:** When the user enters a password, the system shall
  suppress terminal echo and shall never persist the password to disk,
  environment variables, or the encrypted secret store.
- **AC-SAMG-001.2:** When the system obtains access or refresh tokens, it
  shall store them exclusively in the encrypted secret store and shall
  never write token values to logs, standard output, or temporary files.
- **AC-SAMG-001.3:** When the status command displays session information,
  it shall show the authenticated identity and validity period without
  including the token value itself.
- **AC-SAMG-001.4:** When an agent operates in a non-interactive
  environment, it shall never attempt interactive login and shall direct
  the user to authenticate in a separate terminal session.

---

### REQ-SAMG-002: Fail-Safe Session Initialization

**User Story:** As a developer or agent, I want every conversation to begin
with validated authentication and project identity, so that no API
operations proceed against the wrong project or with expired credentials.

**Acceptance Criteria:**

- **AC-SAMG-002.1:** When a session is initialized, the system shall
  resolve the project UUID from a URL or bare UUID, validate
  authentication, and run preflight before allowing any read or write
  operation.
- **AC-SAMG-002.2:** When authentication is expired, the system shall
  attempt silent token refresh before falling back to interactive login.
- **AC-SAMG-002.3:** When preflight fails (token expired, API unreachable),
  the bootstrap shall report `ready=false` with a diagnostic message and
  shall not proceed with API operations.
- **AC-SAMG-002.4:** When a changelog contains BREAKING entries, the system
  shall surface an alert requiring user acknowledgement before proceeding.

---

## Feature Behavior & Rules

**Authentication Before Everything.** No 8090 API operation may proceed
without a validated session. The bootstrap sequence enforces this by
gating all downstream operations on `ready=true`, which requires both
valid authentication and successful preflight.

**Refresh Before Prompt.** The login flow optimistically attempts a silent
token refresh before prompting for credentials. Users with a valid refresh
token will never be asked for a password. Interactive credential entry is
the last resort, not the first step.

**Conversation-Scoped Identity.** Project identity is conversation-scoped
with no persistent registry. Each new conversation requires
re-establishing the project UUID. This prevents stale project context from
leaking across sessions.

**Agent Safety.** Agents may execute silent token refresh and status checks
but shall never execute interactive login. This prevents agents from
hanging on terminal input they cannot provide.
