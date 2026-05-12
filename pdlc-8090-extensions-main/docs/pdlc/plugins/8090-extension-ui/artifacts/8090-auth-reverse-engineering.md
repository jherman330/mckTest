# 8090 Software Factory — Authentication Reverse Engineering

## Identity Provider

| Property | Value |
|---|---|
| **Provider** | AWS Cognito User Pools (via AWS Amplify SDK v6) |
| **Region** | `us-west-2` |
| **User Pool ID** | `us-west-2_DkjvFswsI` |
| **Client ID** | `3fukmv0l6hb1bqm2rekvekmkn6` (public client, no secret) |
| **Identity Pool ID** | `us-west-2:262d5e0a-d1e8-47e4-a51a-9b473e27705d` |
| **Cognito Domain** | `sf-platform-prod-c8535b.auth.us-west-2.amazoncognito.com` |
| **Config Endpoint** | `https://factory.8090.ai/config.json` |

## API Authentication

| Property | Value |
|---|---|
| **API Base URL** | `https://api.factory.8090.dev` |
| **Auth Method** | `Authorization: Bearer {accessToken}` |
| **Token Type** | Cognito **accessToken** (NOT idToken) |
| **Token Lifetime** | 3600 seconds (1 hour) |
| **Token Algorithm** | RS256 |
| **Post-Login Init** | `POST /common/initialize-user` with body `{}` |

### Verified Auth Behavior

| Header | Result |
|---|---|
| `Bearer {accessToken}` | **200 OK** |
| `Bearer {idToken}` | 401 Unauthorized |
| `{idToken}` (no Bearer) | 401 Unauthorized |
| No header | 401 Unauthorized |

## Supported Auth Flows

### 1. USER_PASSWORD_AUTH (Recommended for CLI)

The simplest flow. Password is sent in plaintext over TLS. **Confirmed enabled.**

```
POST https://cognito-idp.us-west-2.amazonaws.com/
Content-Type: application/x-amz-json-1.1
X-Amz-Target: AWSCognitoIdentityProviderService.InitiateAuth

{
  "AuthFlow": "USER_PASSWORD_AUTH",
  "ClientId": "3fukmv0l6hb1bqm2rekvekmkn6",
  "AuthParameters": {
    "USERNAME": "<email>",
    "PASSWORD": "<password>"
  }
}
```

**Success Response:**
```json
{
  "AuthenticationResult": {
    "AccessToken": "eyJ...",
    "IdToken": "eyJ...",
    "RefreshToken": "eyJ...",
    "ExpiresIn": 3600,
    "TokenType": "Bearer"
  }
}
```

**Error Response (bad creds):**
```json
{
  "__type": "NotAuthorizedException",
  "message": "Incorrect username or password."
}
```

### 2. USER_SRP_AUTH (What the Web App Uses)

Secure Remote Password protocol — password never leaves the client.
More complex to implement, requires SRP math. The web app uses this via
Amplify SDK internally.

Not recommended for CLI unless password-over-TLS is a concern.

### 3. REFRESH_TOKEN_AUTH (For Token Renewal)

Use a stored refresh token to get fresh access/id tokens without
re-entering credentials. **Confirmed working.**

```
POST https://cognito-idp.us-west-2.amazonaws.com/
Content-Type: application/x-amz-json-1.1
X-Amz-Target: AWSCognitoIdentityProviderService.InitiateAuth

{
  "AuthFlow": "REFRESH_TOKEN_AUTH",
  "ClientId": "3fukmv0l6hb1bqm2rekvekmkn6",
  "AuthParameters": {
    "REFRESH_TOKEN": "<refresh_token>"
  }
}
```

**Success Response:**
```json
{
  "AuthenticationResult": {
    "AccessToken": "eyJ...(new)...",
    "IdToken": "eyJ...(new)...",
    "ExpiresIn": 3600,
    "TokenType": "Bearer"
  }
}
```

Note: Refresh does NOT return a new RefreshToken — the original one is
reused until it expires (Cognito default: 30 days, configurable 1–3650).

## Token Storage (Web App)

The web app stores tokens in `localStorage` under these keys:

```
CognitoIdentityServiceProvider.{clientId}.LastAuthUser → userId
CognitoIdentityServiceProvider.{clientId}.{userId}.accessToken → JWT
CognitoIdentityServiceProvider.{clientId}.{userId}.idToken → JWT
CognitoIdentityServiceProvider.{clientId}.{userId}.refreshToken → encrypted JWT
CognitoIdentityServiceProvider.{clientId}.{userId}.clockDrift → number
CognitoIdentityServiceProvider.{clientId}.{userId}.signInDetails → JSON
```

No auth cookies are used — authentication is entirely token-based via
localStorage.

## JWT Token Structure

### accessToken Claims

| Claim | Example |
|---|---|
| `sub` | `a8d1f390-8001-7065-34a4-059c13e7b2d3` |
| `iss` | `https://cognito-idp.us-west-2.amazonaws.com/us-west-2_DkjvFswsI` |
| `client_id` | `3fukmv0l6hb1bqm2rekvekmkn6` |
| `token_use` | `access` |
| `scope` | `aws.cognito.signin.user.admin` |
| `exp` | Unix timestamp (iat + 3600) |
| `username` | Same as `sub` |

### idToken Claims (NOT used for API auth)

| Claim | Example |
|---|---|
| `sub` | `a8d1f390-8001-7065-34a4-059c13e7b2d3` |
| `email` | `iz.evans@ey.com` |
| `name` | `Iz Evans` |
| `given_name` | `Iz` |
| `family_name` | `Evans` |
| `email_verified` | `true` |
| `aud` | `3fukmv0l6hb1bqm2rekvekmkn6` |
| `token_use` | `id` |

## Recommended CLI Implementation

### Architecture

```
┌──────────────────────────────────────────────────┐
│              CLI: `8090 auth login`              │
│                                                  │
│  1. Check pass for refresh_token                 │
│     ├─ Found → REFRESH_TOKEN_AUTH → accessToken  │
│     │         └─ Store in pass/cognito_token     │
│     └─ Not found ↓                               │
│  2. Prompt for email + password (stdin)          │
│     └─ USER_PASSWORD_AUTH → all 3 tokens         │
│         ├─ Store refresh_token in pass           │
│         └─ Store accessToken in pass             │
└──────────────────────────────────────────────────┘
```

### Pass Key Layout

| Key | Contents | Lifetime |
|---|---|---|
| `pdlc/8090/cognito_token` | accessToken JWT | 1 hour |
| `pdlc/8090/cognito_refresh_token` | refreshToken | ~30 days |

### Flow: `8090 auth login`

1. Try `pass show pdlc/8090/cognito_refresh_token`
2. If found → `REFRESH_TOKEN_AUTH` → get new accessToken
3. If refresh fails (expired) → prompt for credentials
4. If no refresh token → prompt for email and password
5. `USER_PASSWORD_AUTH` → get accessToken + refreshToken
6. Store both in `pass`
7. Print: "Authenticated as {email}, token expires in {N} minutes"

### Flow: `8090 auth status`

1. `pass show pdlc/8090/cognito_token`
2. Decode JWT, check `exp`
3. Print: "Token for {email} — expires in {N} minutes" or "EXPIRED"

### Flow: `8090 auth refresh`

1. Use stored refresh token to get new accessToken
2. Store new accessToken in `pass`
3. Print: "Token refreshed, expires in 60 minutes"

### Implementation (Python, stdlib only)

The entire auth flow can be implemented with `urllib.request` — no AWS SDK
or Amplify dependency needed. The Cognito User Pools API is just HTTPS
POSTs with JSON bodies to `cognito-idp.{region}.amazonaws.com`.

Required: `getpass.getpass()` for password input (never echoed).

### MFA Consideration

If the user pool has MFA enabled, `USER_PASSWORD_AUTH` returns a challenge
instead of tokens:

```json
{
  "ChallengeName": "SMS_MFA",
  "Session": "...",
  "ChallengeParameters": { ... }
}
```

Handle by prompting for the MFA code and calling `RespondToAuthChallenge`.
Currently no MFA challenge was observed during testing.

## Google OAuth (Alternative Path)

The login page also offers "Continue with Google" which would use the
Cognito Hosted UI OAuth flow:

```
https://sf-platform-prod-c8535b.auth.us-west-2.amazoncognito.com/oauth2/authorize?
  client_id=3fukmv0l6hb1bqm2rekvekmkn6
  &response_type=code
  &scope=openid+email+profile
  &redirect_uri=https://factory.8090.ai/auth
```

This is harder to automate from CLI (requires browser) and not recommended
for the primary flow, but could be supported via a local HTTP callback
server if needed.
