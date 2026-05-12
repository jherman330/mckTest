"""Secret provider protocol and implementations.

Defines a pluggable interface for secret retrieval used across the
8090 plugin.  Implementations:

- ``EnvVarProvider``: reads from ``os.environ`` (local dev fallback)
- ``StubProvider``: in-memory dict for testing
- ``PassProvider`` (in ``pass_secrets``): ``pass``-backed provider
  with TTL cache — see ``pass_secrets.py`` for details
"""

from __future__ import annotations

import logging
import os
from typing import Protocol, runtime_checkable

logger = logging.getLogger(__name__)


class SecretNotFoundError(Exception):
    """Raised when a requested secret key cannot be resolved."""


@runtime_checkable
class SecretProvider(Protocol):
    """Protocol for retrieving secrets by key."""

    def get(self, key: str) -> str:
        """Return the secret value for *key*.

        Raises:
            SecretNotFoundError: If the key is not found.
        """
        ...

    def refresh(self, key: str) -> str:
        """Invalidate any cached value for *key* and re-fetch.

        Returns:
            The freshly fetched secret value.

        Raises:
            SecretNotFoundError: If the key is not found after refresh.
        """
        ...


class EnvVarProvider:
    """Reads secrets from ``os.environ``.

    Suitable for local development where secrets are set via shell
    environment or ``.env`` files.  ``refresh()`` re-reads from
    ``os.environ`` and returns the current value.
    """

    def get(self, key: str) -> str:
        val = os.environ.get(key)
        if val is None:
            raise SecretNotFoundError(f"Environment variable '{key}' not set")
        return val

    def refresh(self, key: str) -> str:
        """Re-read *key* from ``os.environ`` and return the value."""
        logger.debug("secret.refreshed key=%s", key)
        return self.get(key)


class StubProvider:
    """In-memory dict-backed provider for unit tests.

    Supports ``set()`` to inject secrets during test setup.
    """

    def __init__(self, secrets: dict[str, str] | None = None) -> None:
        self._secrets: dict[str, str] = dict(secrets or {})

    def get(self, key: str) -> str:
        if key not in self._secrets:
            raise SecretNotFoundError(f"Test secret '{key}' not configured")
        return self._secrets[key]

    def refresh(self, key: str) -> str:
        """Re-read *key* from the internal dict and return the value."""
        logger.debug("secret.refreshed key=%s", key)
        return self.get(key)

    def set(self, key: str, value: str) -> None:
        """Inject a secret for test use."""
        self._secrets[key] = value


# Backward-compatible alias (renamed to avoid pytest collection warnings)
TestStubProvider = StubProvider
