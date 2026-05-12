"""Pass-backed secret provider using the ``pass`` password manager.

Implements the ``SecretProvider`` protocol via the ``pass`` CLI, with
an in-memory TTL cache to avoid repeated subprocess invocations.

Classes:
- ``PassProvider``: secret provider backed by ``pass``
- ``GPGTimeoutError``: raised when gpg-agent blocks on passphrase

Helper functions:
- ``preflight_pass``: check ``pass`` availability and store health
- ``ensure_secret``: retrieve or raise with actionable guidance
- ``preflight_secrets``: batch-check key availability
"""

from __future__ import annotations

import logging
import shutil
import subprocess
import time
from dataclasses import dataclass

from secret_provider import SecretNotFoundError

logger = logging.getLogger(__name__)


@dataclass
class PassPreflightResult:
    """Result of preflight checks for the ``pass`` password manager.

    Args:
        pass_available: Whether the ``pass`` binary is on PATH.
        store_initialized: Whether the pass store has been initialised.
        non_interactive: Whether secrets can be retrieved without a
            passphrase prompt (gpg-agent unlocked).
        message: Human-readable summary of the preflight outcome.
    """

    pass_available: bool
    store_initialized: bool
    non_interactive: bool
    message: str


class GPGTimeoutError(subprocess.TimeoutExpired):
    """Raised when ``pass`` hangs because gpg-agent needs a passphrase.

    Subclasses ``subprocess.TimeoutExpired`` so existing callers that
    already catch ``TimeoutExpired`` continue to work.
    """

    def __init__(self, key: str, timeout: int) -> None:
        super().__init__(cmd=["pass", "show", key], timeout=timeout)
        self.key = key

    def __str__(self) -> str:
        return (
            f"gpg-agent timed out reading '{self.key}' after {self.timeout}s. "
            f"The GPG passphrase is likely not cached. "
            f"Unlock it first: gpg-connect-agent reloadagent /bye"
        )


# Seconds for the fast GPG-agent readiness probe.
_GPG_PROBE_TIMEOUT = 5


class PassProvider:
    """``SecretProvider`` implementation backed by the ``pass`` CLI.

    Keys are namespaced under *prefix* (e.g. ``pdlc/8090/cognito_token``).
    Subprocess results are cached in memory with a configurable TTL.
    """

    def __init__(self, prefix: str = "pdlc", ttl: int = 300) -> None:
        self._prefix = prefix
        self._ttl = ttl
        self._cache: dict[str, tuple[str, float]] = {}
        self._gpg_verified = False

    # -- SecretProvider protocol -----------------------------------------

    def get(self, key: str) -> str:
        """Return the secret for *key* from ``pass``.

        Raises:
            SecretNotFoundError: If the key is missing or ``pass``
                returns a non-zero exit code.
            GPGTimeoutError: If gpg-agent blocks waiting for a
                passphrase (fails fast in ~5s instead of hanging 30s).
        """
        if self._is_cached(key):
            return self._cache[key][0]

        self._ensure_gpg_ready()

        full_key = f"{self._prefix}/{key}"
        logger.debug("pass show %s", full_key)
        result = subprocess.run(
            ["pass", "show", full_key],
            capture_output=True,
            text=True,
            timeout=30,
        )

        if result.returncode != 0 or not result.stdout.strip():
            raise SecretNotFoundError(
                f"pass: key '{full_key}' not found (rc={result.returncode})"
            )

        value = result.stdout.strip()
        self._cache[key] = (value, time.monotonic() + self._ttl)
        return value

    def refresh(self, key: str) -> str:
        """Invalidate the cache for *key* and return a fresh value."""
        self._cache.pop(key, None)
        return self.get(key)

    def store(self, key: str, value: str) -> None:
        """Insert or overwrite *key* in the pass store."""
        full_key = f"{self._prefix}/{key}"
        logger.debug("pass insert %s", full_key)
        subprocess.run(
            ["pass", "insert", "-m", "-f", full_key],
            input=value,
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
        self._cache[key] = (value, time.monotonic() + self._ttl)

    def clear(self) -> None:
        """Remove all cached secrets."""
        self._cache.clear()

    @property
    def prefix(self) -> str:
        return self._prefix

    # -- GPG readiness check ---------------------------------------------

    def _ensure_gpg_ready(self) -> None:
        """Fast probe to detect whether gpg-agent can decrypt without blocking.

        Runs ``pass show`` on a non-existent canary key with a short
        timeout.  If gpg-agent is locked (passphrase not cached), the
        command will hang on the pinentry prompt — we detect that as a
        timeout and raise ``GPGTimeoutError`` immediately instead of
        letting the real ``get()`` call hang for 30 seconds.

        The check is performed once per ``PassProvider`` instance and
        remembered via ``_gpg_verified``.
        """
        if self._gpg_verified:
            return
        try:
            subprocess.run(
                ["pass", "show", "__pdlc_gpg_probe__"],
                capture_output=True,
                text=True,
                timeout=_GPG_PROBE_TIMEOUT,
            )
            # rc=1 (key missing) is fine — GPG was able to respond.
        except subprocess.TimeoutExpired:
            raise GPGTimeoutError(key="__pdlc_gpg_probe__", timeout=_GPG_PROBE_TIMEOUT)
        self._gpg_verified = True

    # -- Cache helpers ---------------------------------------------------

    def _is_cached(self, key: str) -> bool:
        """Return ``True`` if *key* is cached and not expired."""
        if key not in self._cache:
            return False
        _, expiry = self._cache[key]
        if time.monotonic() >= expiry:
            del self._cache[key]
            return False
        return True


# -- Module-level helpers ------------------------------------------------


def preflight_pass() -> PassPreflightResult:
    """Check whether the ``pass`` CLI is available and functional.

    Returns a ``PassPreflightResult`` summarising binary presence,
    store initialisation, and non-interactive retrieval readiness.
    """
    pass_bin = shutil.which("pass")
    if pass_bin is None:
        return PassPreflightResult(
            pass_available=False,
            store_initialized=False,
            non_interactive=False,
            message="pass binary not found on PATH",
        )

    # Check store initialisation via ``pass ls``
    try:
        ls_result = subprocess.run(
            ["pass", "ls"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        store_ok = ls_result.returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        store_ok = False

    if not store_ok:
        return PassPreflightResult(
            pass_available=True,
            store_initialized=False,
            non_interactive=False,
            message="pass store not initialised — run 'pass init <gpg-id>'",
        )

    # Non-interactive check: attempt a canary show
    try:
        subprocess.run(
            ["pass", "show", "__pdlc_preflight_canary__"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        # returncode 1 is expected (key missing) — what matters is
        # that gpg-agent didn't block waiting for a passphrase.
        non_interactive = True
    except subprocess.TimeoutExpired:
        non_interactive = False

    if not non_interactive:
        return PassPreflightResult(
            pass_available=True,
            store_initialized=True,
            non_interactive=False,
            message=(
                "gpg-agent requires passphrase — unlock with "
                "'gpg-connect-agent reloadagent /bye' or enter passphrase"
            ),
        )

    return PassPreflightResult(
        pass_available=True,
        store_initialized=True,
        non_interactive=True,
        message="pass is ready",
    )


def ensure_secret(provider: PassProvider, key: str, prompt_text: str) -> str:
    """Return the secret for *key*, or raise with actionable guidance.

    Args:
        provider: A ``PassProvider`` instance.
        key: The key to look up (without prefix).
        prompt_text: Contextual description shown in the error message.

    Raises:
        SecretNotFoundError: If the key is not found, with a message
            explaining how to store it.
    """
    try:
        return provider.get(key)
    except SecretNotFoundError:
        raise SecretNotFoundError(
            f"{prompt_text}: secret '{key}' not found. "
            f"Store it with: pass insert {provider.prefix}/{key}"
        )


def preflight_secrets(
    provider: PassProvider,
    required_keys: list[str],
) -> dict[str, bool]:
    """Batch-check whether each key in *required_keys* is available.

    Returns a dict mapping each key name to its availability.
    Only key names are logged — never values.
    """
    results: dict[str, bool] = {}
    for key in required_keys:
        try:
            provider.get(key)
            results[key] = True
            logger.debug("preflight_secrets: key '%s' — available", key)
        except SecretNotFoundError:
            results[key] = False
            logger.debug("preflight_secrets: key '%s' — MISSING", key)
    return results
