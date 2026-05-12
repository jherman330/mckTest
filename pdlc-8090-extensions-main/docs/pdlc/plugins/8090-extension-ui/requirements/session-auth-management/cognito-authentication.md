# Cognito Authentication

## Overview

Cognito Authentication enables users and agents to establish and maintain
authenticated sessions with the 8090 Software Factory API. Without
authentication, no PDLC synchronization operations (pulling work orders,
pushing artifacts, inspecting drift) can proceed.

The feature provides three user-facing operations — login, refresh, and
status — that together form a credential lifecycle. Login is an interactive
ceremony requiring the user's email and password. Refresh silently extends
a session without re-prompting. Status lets users and agents verify whether
a valid session exists before attempting API calls. All credentials and
tokens are handled with a security-first posture: passwords are never
stored or displayed, and tokens reside exclusively in GPG-encrypted storage.

## Terminology

- **Access Token**: A short-lived credential that authorizes API requests
  to 8090 Software Factory. Expires approximately one hour after issuance.
- **Refresh Token**: A long-lived credential used to obtain a new access
  token without re-entering a password. Expires approximately 30 days
  after issuance.
- **Token Refresh**: The process of exchanging a valid refresh token for a
  new access token, extending the session without user interaction.
- **Encrypted Secret Store**: A GPG-encrypted credential vault where tokens
  are persisted at rest. The only permitted storage location for tokens.
- **MFA Challenge**: A multi-factor authentication prompt that the identity
  provider may require during login (e.g., SMS code, authenticator app).

## Requirements

### REQ-CAUTH-001: Interactive Login

**User Story:** As a developer, I want to log in with my email and
password, so that I can obtain an authenticated session for 8090 Software
Factory.

**Acceptance Criteria:**

- **AC-CAUTH-001.1:** When the user initiates login and a valid refresh
  token exists, the system shall attempt a silent token refresh before
  prompting for credentials.
- **AC-CAUTH-001.2:** When silent refresh succeeds during login, the
  system shall report success and display the token's remaining validity
  period without prompting for a password.
- **AC-CAUTH-001.3:** When no valid refresh token exists (or silent
  refresh fails), the system shall prompt the user for their email address
  and password.
- **AC-CAUTH-001.4:** When the user provides valid credentials, the
  system shall obtain both an access token and a refresh token and persist
  them to the encrypted secret store.
- **AC-CAUTH-001.5:** When login succeeds, the system shall display the
  authenticated identity and the token's validity period.
- **AC-CAUTH-001.6:** When the user submits an empty email or an empty
  password, the system shall reject the attempt with a descriptive error
  and shall not contact the identity provider.
- **AC-CAUTH-001.7:** When the identity provider rejects the credentials,
  the system shall display a clear authentication-failure message and
  return a non-zero exit status.

### REQ-CAUTH-002: Silent Token Refresh

**User Story:** As a developer or agent, I want to renew my session
without re-entering credentials, so that long-running workflows are not
interrupted by expired tokens.

**Acceptance Criteria:**

- **AC-CAUTH-002.1:** When refresh is invoked and a valid refresh token
  exists in the encrypted secret store, the system shall exchange it for a
  new access token and persist the new access token.
- **AC-CAUTH-002.2:** When refresh succeeds, the system shall display the
  new token's remaining validity period.
- **AC-CAUTH-002.3:** When no refresh token is found in the encrypted
  secret store, the system shall report a clear error directing the user
  to log in.
- **AC-CAUTH-002.4:** When the refresh token has expired or been revoked,
  the system shall report an authentication error and return a non-zero
  exit status.

### REQ-CAUTH-003: Authentication Status

**User Story:** As a developer or agent, I want to check whether my
current session is valid and when it expires, so that I can decide whether
to refresh or re-authenticate before making API calls.

**Acceptance Criteria:**

- **AC-CAUTH-003.1:** When a valid access token exists, the system shall
  display the authenticated user's identity and the remaining validity
  period in minutes.
- **AC-CAUTH-003.2:** When the access token has expired, the system shall
  display the authenticated user's identity and indicate that the token is
  expired.
- **AC-CAUTH-003.3:** When no access token is found, the system shall
  report that no token exists and return a non-zero exit status.
- **AC-CAUTH-003.4:** The status display shall indicate whether a refresh
  token is present in the encrypted secret store.
- **AC-CAUTH-003.5:** The status output shall never include the token
  value itself or any portion of the token.

### REQ-CAUTH-004: Credential Security

**User Story:** As a security-conscious user, I want my password to be
handled safely during login, so that it is never exposed in logs,
command history, or on-screen.

**Acceptance Criteria:**

- **AC-CAUTH-004.1:** When the user enters their password, the system
  shall suppress terminal echo so the password is never visible on screen.
- **AC-CAUTH-004.2:** The system shall never persist the user's password
  to disk, environment variables, or the encrypted secret store.
- **AC-CAUTH-004.3:** The system shall never accept the password as a
  command-line argument.
- **AC-CAUTH-004.4:** The system shall never write the password to logs
  at any log level.

### REQ-CAUTH-005: Token Storage Security

**User Story:** As a security-conscious user, I want my tokens stored in
a GPG-encrypted vault, so that they are protected at rest and inaccessible
to unauthorized processes.

**Acceptance Criteria:**

- **AC-CAUTH-005.1:** When the system obtains an access token, it shall
  store it exclusively in the encrypted secret store under a well-known
  key path.
- **AC-CAUTH-005.2:** When the system obtains a refresh token, it shall
  store it exclusively in the encrypted secret store under a well-known
  key path.
- **AC-CAUTH-005.3:** The system shall never write token values to log
  output, standard output, standard error, or temporary files.

### REQ-CAUTH-006: Token Lifecycle

**User Story:** As a developer, I want to understand token expiration
windows, so that I can plan refresh cadence and avoid authentication
interruptions.

**Acceptance Criteria:**

- **AC-CAUTH-006.1:** Access tokens shall have an approximate validity
  period of one hour from issuance.
- **AC-CAUTH-006.2:** Refresh tokens shall have an approximate validity
  period of 30 days from issuance.
- **AC-CAUTH-006.3:** When an access token expires, it shall be renewable
  via silent refresh without user interaction, provided the refresh token
  remains valid.
- **AC-CAUTH-006.4:** When a refresh token expires, the user shall be
  required to perform a full interactive login to re-establish the session.

### REQ-CAUTH-007: MFA Challenge Detection

**User Story:** As a user whose account requires multi-factor
authentication, I want the system to clearly inform me when an MFA
challenge is required, so that I understand why login did not complete.

**Acceptance Criteria:**

- **AC-CAUTH-007.1:** When the identity provider returns an MFA challenge
  during login, the system shall report the challenge type to the user.
- **AC-CAUTH-007.2:** When an MFA challenge is detected, the system shall
  not store any tokens and shall return a non-zero exit status.
- **AC-CAUTH-007.3:** The MFA detection error message should indicate
  that MFA response handling is not yet supported.

### REQ-CAUTH-008: Agent Safety Constraints

**User Story:** As an agent operating in a non-interactive environment, I
want to be prevented from attempting interactive login, so that I do not
hang waiting for user input that cannot be provided.

**Acceptance Criteria:**

- **AC-CAUTH-008.1:** An agent shall never execute the interactive login
  operation, as it requires terminal input that agents cannot supply.
- **AC-CAUTH-008.2:** When an agent determines that authentication is
  needed, it shall direct the human user to perform login in a separate
  terminal session.
- **AC-CAUTH-008.3:** An agent may execute silent token refresh and
  status-check operations, as these do not require interactive input.

## Feature Behavior & Rules

**Login-before-refresh shortcut.** The login operation optimistically
attempts a silent refresh before prompting for credentials. This means
users who run "login" when they already have a valid refresh token will
never be asked for a password. The system falls through to interactive
credential entry only when refresh is unavailable or fails.

**Refresh token reuse.** A silent refresh produces a new access token but
does not replace the refresh token. The original refresh token remains
valid until its natural expiry. Only a full login issues a new refresh
token.

**Exit status semantics.** All operations return a zero exit status on
success and a non-zero exit status on failure. Callers (including agents
and shell scripts) may rely on this convention to determine whether
authentication state is healthy.

**Status output is read-only and safe.** The status operation performs no
mutation — it only reads and decodes. Its output is safe to capture in
logs or display to users because token values are never included.

**MFA is detect-only.** The system detects MFA challenges and reports them
but does not currently support completing the MFA response flow. Users
whose accounts require MFA will be unable to authenticate through this
feature until MFA response handling is added.

**No offline mode.** Both login and refresh require network connectivity
to the identity provider. Status can operate offline because it decodes
locally stored token metadata.
