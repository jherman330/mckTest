"""Shared JWT utilities — no external dependencies.

Consolidates JWT payload decoding used across the 8090 plugin to avoid
duplication and ensure consistent use of URL-safe base64 decoding.
"""

from __future__ import annotations

import base64
import json
import time


def decode_jwt_payload(token: str) -> dict:
    """Decode and return the JWT payload dict.

    Raises:
        ValueError: On malformed tokens (wrong segment count, invalid base64,
            or non-JSON payload).
    """
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Not a valid JWT (expected 3 dot-separated segments)")
    payload_b64 = parts[1]
    payload_b64 += "=" * (-len(payload_b64) % 4)
    try:
        return json.loads(base64.urlsafe_b64decode(payload_b64))
    except Exception as exc:
        raise ValueError(f"Failed to decode JWT payload: {exc}") from exc


def token_expiry_epoch(token: str) -> float | None:
    """Return the ``exp`` claim as a Unix timestamp, or ``None`` if missing/unparseable."""
    try:
        return float(decode_jwt_payload(token)["exp"])
    except (ValueError, KeyError):
        return None


def is_token_expired(token: str, buffer_seconds: int = 30) -> bool:
    """True if the token is expired or will expire within *buffer_seconds*."""
    exp = token_expiry_epoch(token)
    if exp is None:
        return True
    return time.time() >= (exp - buffer_seconds)
