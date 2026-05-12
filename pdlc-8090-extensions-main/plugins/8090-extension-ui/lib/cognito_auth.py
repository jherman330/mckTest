"""Cognito authentication for 8090 Software Factory.

Stdlib-only implementation of AWS Cognito USER_PASSWORD_AUTH and
REFRESH_TOKEN_AUTH flows.  No AWS SDK dependency.

Token storage uses ``pass`` via :class:`PassProvider`.  Passwords
are never stored, logged, or passed as CLI arguments.

See also:
    references/8090-auth-reverse-engineering.md
"""

from __future__ import annotations

import json
import logging
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

from ssl_context import SSL_CONTEXT

logger = logging.getLogger(__name__)

COGNITO_ENDPOINT = os.environ.get(
    "COGNITO_ENDPOINT", "https://cognito-idp.us-west-2.amazonaws.com/"
)
CLIENT_ID = os.environ.get("COGNITO_CLIENT_ID", "3fukmv0l6hb1bqm2rekvekmkn6")

PASS_KEY_ACCESS = "cognito_token"
PASS_KEY_REFRESH = "cognito_refresh_token"


class CognitoAuthError(Exception):
    """Raised on authentication failure (bad creds, expired token, etc.)."""


class MFAChallengeError(Exception):
    """Raised when Cognito returns an MFA challenge.

    The caller must handle the challenge via ``RespondToAuthChallenge``
    (not yet implemented -- deferred to a follow-up).

    Attributes:
        challenge_name: The Cognito challenge type (e.g. ``SMS_MFA``).
        session: The Cognito session token for continuing the flow.
    """

    def __init__(self, challenge_name: str, session: str) -> None:
        self.challenge_name = challenge_name
        self.session = session
        super().__init__(
            f"MFA challenge required: {challenge_name}. "
            f"RespondToAuthChallenge is not yet implemented."
        )


@dataclass
class AuthResult:
    """Tokens returned from a successful Cognito auth flow."""

    access_token: str
    id_token: str
    refresh_token: str
    expires_in: int


def authenticate(username: str, password: str) -> AuthResult:
    """Perform USER_PASSWORD_AUTH and return all three tokens.

    Raises:
        CognitoAuthError: On invalid credentials or other Cognito error.
        MFAChallengeError: If Cognito requires MFA (deferred).
    """
    body = {
        "AuthFlow": "USER_PASSWORD_AUTH",
        "ClientId": CLIENT_ID,
        "AuthParameters": {
            "USERNAME": username,
            "PASSWORD": password,
        },
    }
    resp = _cognito_request(body)

    if "ChallengeName" in resp:
        raise MFAChallengeError(resp["ChallengeName"], resp.get("Session", ""))

    result = resp["AuthenticationResult"]
    return AuthResult(
        access_token=result["AccessToken"],
        id_token=result["IdToken"],
        refresh_token=result["RefreshToken"],
        expires_in=result["ExpiresIn"],
    )


def refresh(refresh_token: str) -> AuthResult:
    """Perform REFRESH_TOKEN_AUTH and return new access + id tokens.

    The original refresh token is reused (Cognito does not issue a
    new one on refresh).

    Raises:
        CognitoAuthError: On expired refresh token or other error.
    """
    body = {
        "AuthFlow": "REFRESH_TOKEN_AUTH",
        "ClientId": CLIENT_ID,
        "AuthParameters": {
            "REFRESH_TOKEN": refresh_token,
        },
    }
    resp = _cognito_request(body)
    result = resp["AuthenticationResult"]
    return AuthResult(
        access_token=result["AccessToken"],
        id_token=result.get("IdToken", ""),
        refresh_token=refresh_token,
        expires_in=result["ExpiresIn"],
    )


def refresh_token_from_provider(provider: object) -> str:
    """Try the refresh flow using tokens stored in ``pass``.

    Reads the refresh token, exchanges it for a new access token,
    stores the new access token, and returns it.

    Args:
        provider: A ``PassProvider`` instance (or anything with
            ``.get(key)`` and ``.store(key, value)``).

    Raises:
        CognitoAuthError: If the refresh token is missing or expired.
    """
    from secret_provider import SecretNotFoundError

    try:
        rt = provider.get(PASS_KEY_REFRESH)
    except SecretNotFoundError:
        raise CognitoAuthError(
            "No refresh token in pass. Run: python3 scripts/auth.py login"
        )

    result = refresh(rt)
    provider.store(PASS_KEY_ACCESS, result.access_token)
    logger.info("Cognito access token refreshed and stored in pass")
    return result.access_token


def token_status(token: str) -> dict[str, object]:
    """Return human-readable status for a Cognito access token.

    Returns dict with ``valid`` (bool), ``sub`` (str), and
    ``remaining_minutes`` (float).
    """
    if not token:
        return {"valid": False, "sub": "", "remaining_minutes": 0}
    try:
        from jwt_utils import decode_jwt_payload

        payload = decode_jwt_payload(token)
        exp = float(payload.get("exp", 0))
        remaining = exp - time.time()
        return {
            "valid": remaining > 0,
            "sub": payload.get("sub", payload.get("username", "")),
            "remaining_minutes": round(max(remaining / 60, 0), 1),
        }
    except Exception:
        return {"valid": False, "sub": "", "remaining_minutes": 0}


# -- Internal ---------------------------------------------------------------


def _cognito_request(body: dict) -> dict:
    """POST to Cognito with InitiateAuth target."""
    data = json.dumps(body).encode()
    req = urllib.request.Request(COGNITO_ENDPOINT, data=data, method="POST")
    req.add_header("Content-Type", "application/x-amz-json-1.1")
    req.add_header(
        "X-Amz-Target",
        "AWSCognitoIdentityProviderService.InitiateAuth",
    )
    try:
        with urllib.request.urlopen(req, timeout=15, context=SSL_CONTEXT) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            error_body = json.loads(raw)
            error_type = error_body.get("__type", "").rsplit(".", 1)[-1]
            error_msg = error_body.get("message", raw)
        except (json.JSONDecodeError, AttributeError):
            error_type = "UnknownError"
            error_msg = raw
        raise CognitoAuthError(f"{error_type}: {error_msg}") from e
