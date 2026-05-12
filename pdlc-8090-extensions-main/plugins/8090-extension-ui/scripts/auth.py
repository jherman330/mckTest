#!/usr/bin/env python3
"""Cognito authentication CLI for 8090 Software Factory.

Usage:
    python3 scripts/auth.py login     # prompt for email + password
    python3 scripts/auth.py refresh   # use stored refresh token
    python3 scripts/auth.py status    # show token expiry

Tokens are stored exclusively in ``pass`` (pdlc/8090/).
Passwords are never stored, logged, or passed as CLI arguments.
"""

from __future__ import annotations

import getpass
import subprocess
import sys
from _shared import PASS_PREFIX, ensure_lib_on_path

ensure_lib_on_path()

from cognito_auth import (
    CognitoAuthError,
    MFAChallengeError,
    authenticate,
    refresh_token_from_provider,
    token_status,
)
from pass_secrets import PassProvider
from secret_provider import SecretNotFoundError


def cmd_login() -> int:
    """Login flow: try refresh first, fall back to password auth."""
    provider = PassProvider(prefix=PASS_PREFIX)

    # Try refresh first
    try:
        token = refresh_token_from_provider(provider)
        status = token_status(token)
        print(
            f"Token refreshed (no password needed). "
            f"Expires in {status['remaining_minutes']} minutes."
        )
        return 0
    except (CognitoAuthError, SecretNotFoundError, subprocess.TimeoutExpired):
        pass

    # Fall back to password auth
    email = input("Email: ").strip()
    if not email:
        print("Error: email is required.", file=sys.stderr)
        return 1

    password = getpass.getpass("Password: ")
    if not password:
        print("Error: password is required.", file=sys.stderr)
        return 1

    try:
        result = authenticate(email, password)
    except MFAChallengeError as exc:
        print(
            f"MFA challenge required: {exc.challenge_name}. "
            f"RespondToAuthChallenge is not yet implemented.",
            file=sys.stderr,
        )
        return 1
    except CognitoAuthError as exc:
        print(f"Authentication failed: {exc}", file=sys.stderr)
        return 1

    provider.store("cognito_token", result.access_token)
    provider.store("cognito_refresh_token", result.refresh_token)

    print(
        f"Authenticated as {email}. Token expires in {result.expires_in // 60} minutes."
    )
    return 0


def cmd_refresh() -> int:
    """Silent token renewal using stored refresh token."""
    provider = PassProvider(prefix=PASS_PREFIX)
    try:
        token = refresh_token_from_provider(provider)
        status = token_status(token)
        print(f"Token refreshed. Expires in {status['remaining_minutes']} minutes.")
        return 0
    except subprocess.TimeoutExpired:
        print(
            "Refresh failed: gpg-agent timed out waiting for passphrase. "
            "Unlock GPG first: gpg-connect-agent reloadagent /bye",
            file=sys.stderr,
        )
        return 1
    except CognitoAuthError as exc:
        print(f"Refresh failed: {exc}", file=sys.stderr)
        return 1


def cmd_status() -> int:
    """Show current token status."""
    provider = PassProvider(prefix=PASS_PREFIX)

    try:
        token = provider.get("cognito_token")
    except SecretNotFoundError:
        print("No Cognito token found in pass.")
        return 1
    except subprocess.TimeoutExpired:
        print(
            "Cannot read token: gpg-agent timed out waiting for passphrase. "
            "Unlock GPG first: gpg-connect-agent reloadagent /bye"
        )
        return 1

    status = token_status(token)
    if status["valid"]:
        print(
            f"Token for {status['sub']} — "
            f"expires in {status['remaining_minutes']} minutes"
        )
    else:
        print(f"Token for {status['sub']} — EXPIRED")

    try:
        provider.get("cognito_refresh_token")
        print("Refresh token: present")
    except SecretNotFoundError:
        print("Refresh token: MISSING")
    except subprocess.TimeoutExpired:
        print("Refresh token: TIMEOUT (gpg-agent locked)")

    return 0 if status["valid"] else 1


def main() -> int:
    if len(sys.argv) < 2:
        print(
            "Usage: python3 scripts/auth.py {login|refresh|status}",
            file=sys.stderr,
        )
        return 2

    command = sys.argv[1].lower()
    commands = {
        "login": cmd_login,
        "refresh": cmd_refresh,
        "status": cmd_status,
    }

    handler = commands.get(command)
    if handler is None:
        print(
            f"Unknown command: {command}. Use one of: {', '.join(commands)}",
            file=sys.stderr,
        )
        return 2

    return handler()


if __name__ == "__main__":
    sys.exit(main())
