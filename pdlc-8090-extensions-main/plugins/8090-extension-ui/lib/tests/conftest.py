"""Shared test configuration for 8090 Software Factory plugin tests."""

import base64
import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

# Add lib/ to sys.path so tests can import modules directly.
# Tests live inside lib/tests/, so parent.parent is lib/ itself.
_LIB_DIR = str(Path(__file__).resolve().parent.parent)
if _LIB_DIR not in sys.path:
    sys.path.insert(0, _LIB_DIR)

# Add scripts/ to sys.path so script-level tests can import their modules.
_SCRIPTS_DIR = str(Path(__file__).resolve().parent.parent.parent / "scripts")
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)


def make_jwt(claims: dict | None = None, exp: float | None = None) -> str:
    """Build a minimal JWT for testing.

    Accepts either a full claims dict or just an exp timestamp.
    """
    payload_dict: dict = dict(claims or {})
    if exp is not None:
        payload_dict["exp"] = exp
    header = base64.urlsafe_b64encode(b'{"alg":"RS256"}').rstrip(b"=").decode()
    payload = (
        base64.urlsafe_b64encode(json.dumps(payload_dict).encode())
        .rstrip(b"=")
        .decode()
    )
    sig = base64.urlsafe_b64encode(b"sig").rstrip(b"=").decode()
    return f"{header}.{payload}.{sig}"


@pytest.fixture(autouse=True)
def _no_collab_sync():
    """Prevent collab_sync from making real WebSocket calls in all tests."""
    with patch("yjs_sync.push_content_sync") as mock_push:
        mock_push.return_value = {"success": True, "nodes": 0, "detail": "mocked"}
        yield mock_push
