# Preflight Protocol

> **Implementation note**: The canonical implementation in
> `lib/preflight.py` uses `PassProvider` to retrieve a Cognito JWT from
> `pass` (path `pdlc/8090/cognito_token`) and checks
> `SoftwareFactoryClient.token_is_expired`, rather than calling `whoami`
> or using Playwright. The `whoami` + Playwright probes described below
> reflect the original design; they may still be used as injected probe
> callables but are not the built-in defaults.

## Probes

1. **REST Client** (8090 Software Factory): Verify a valid Cognito JWT
   is available (default: check `pass` for `cognito_token` and verify
   the token is not expired).
   - Token present and valid → GREEN
   - Token missing or expired → YELLOW (run `auth.py login` / `auth.py refresh`)
   - Check failed → YELLOW

2. **Playwright** (optional): Call `browser_snapshot`.
   - Success → GREEN (automated token extraction available)
   - Not configured → RED (default; does not block pull)
   - Error → YELLOW (pull works; push needs manual Cognito token)

3. **Git CLI**: Check `git rev-parse --is-inside-work-tree`.
   - Success → GREEN
   - Error → RED (push blocked)

## Status Report

Present as a table:

| Dependency | Status | Detail |
|------------|--------|--------|
| REST Client | GREEN/RED | Authenticated as {name} / Auth failed |
| Playwright | GREEN/YELLOW | Available / Unavailable (token extraction manual) |
| Git CLI | GREEN/RED | v{version} / Not found |

Pull: READY / BLOCKED
Push: READY / DEGRADED (manual token) / BLOCKED

## Re-Authentication Flow

If the REST client returns an auth error:
1. If Playwright GREEN → navigate to `https://factory.8090.ai/`, attempt login
2. Look for sign-in button: `button:has-text("Sign In")`
3. Wait for redirect and dashboard load
4. Verify: call `whoami` again
5. If CAPTCHA/MFA detected or Playwright unavailable → provide manual instructions:
   "Please sign in to factory.8090.ai in your browser, then retry."

## Playwright Installation (if missing)

If Playwright is unavailable, install Playwright for your environment (for example
`npx playwright install` or your harness’s documented browser-automation setup).
After installation, restart Playwright (or reload the automation session).
Verify by running `browser_snapshot` — a successful response confirms
Playwright is active.

Without Playwright, pull operations still work. For push, you'll need to provide
the Cognito token manually from browser DevTools.

## Related Documents

- **Requirements**: `requirements/preflight.md` — functional requirements and acceptance criteria
- **Blueprint**: `blueprints/preflight.md` — implementation architecture and probe contracts
- **Session bootstrap**: `requirements/session-bootstrap.md` — preflight is invoked as part of the boot sequence
