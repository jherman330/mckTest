"""Shared constants and utilities for 8090 CLI scripts."""

from __future__ import annotations

import sys
from pathlib import Path

PASS_PREFIX = "pdlc/8090"

SCRIPTS_DIR = Path(__file__).resolve().parent
PLUGIN_DIR = SCRIPTS_DIR.parent
LIB_DIR = PLUGIN_DIR / "lib"


def ensure_lib_on_path() -> None:
    """Add the plugin's lib/ directory to sys.path if not already present."""
    lib = str(LIB_DIR)
    if lib not in sys.path:
        sys.path.insert(0, lib)


class ClientSetupError(Exception):
    """Raised when the authenticated client cannot be constructed."""


def get_client(project_id: str = ""):
    """Build an authenticated SoftwareFactoryClient using Cognito token from pass.

    Raises:
        ClientSetupError: If token is missing or expired.
    """
    ensure_lib_on_path()
    from api_client_8090 import SoftwareFactoryClient
    from pass_secrets import PassProvider
    from secret_provider import SecretNotFoundError

    provider = PassProvider(prefix=PASS_PREFIX)
    try:
        token = provider.get("cognito_token")
    except SecretNotFoundError:
        raise ClientSetupError(
            "No Cognito token in pass. Run: python3 scripts/auth.py login"
        )

    client = SoftwareFactoryClient(token, project_id)
    if client.token_is_expired:
        raise ClientSetupError(
            "Cognito token expired. Run: python3 scripts/auth.py refresh  (or login)"
        )

    remaining = client.token_remaining_seconds
    if remaining is not None and remaining < 300:
        print(
            f"Warning: token expires in {remaining / 60:.0f} minutes.",
            file=sys.stderr,
        )

    if project_id:
        resp = client.get_project()
        if resp.ok:
            org_id = resp.json().get("organization_id", "")
            if org_id:
                client.org_id = org_id

    return client
