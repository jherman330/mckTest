"""SSL context factory with macOS / pyenv / Zscaler certificate fallbacks.

Addresses ``ssl.SSLCertVerificationError: CERTIFICATE_VERIFY_FAILED``
failures common on macOS when:

* Python is installed via pyenv and the compiled-in OpenSSL cannot
  locate the system CA certificate bundle.
* Corporate TLS-inspection proxies (Zscaler, Netskope, etc.) re-sign
  traffic with a private root CA that is trusted in the macOS Keychain
  but absent from Python's default trust store.

Certificate loading strategy:

1. Start with ``ssl.create_default_context()`` (stdlib compiled-in CAs).
2. If that yields zero CAs, probe env vars, ``certifi``, and well-known
   Homebrew / system paths.
3. On macOS, **always** supplement the context with certificates exported
   from the system Keychains via ``/usr/bin/security``.  This is the step
   that picks up corporate proxy CAs like Zscaler.

The module exposes a single cached :data:`SSL_CONTEXT` instance that
callers pass to ``urllib.request.urlopen(..., context=SSL_CONTEXT)``.
"""

from __future__ import annotations

import logging
import os
import ssl
import subprocess
import sys
import threading

logger = logging.getLogger(__name__)

_CERT_ENV_VARS = ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE")

_CANDIDATE_CERT_PATHS = (
    "/etc/ssl/cert.pem",
    "/etc/ssl/certs/ca-certificates.crt",
    "/opt/homebrew/etc/openssl@3/cert.pem",
    "/opt/homebrew/etc/openssl@1.1/cert.pem",
    "/opt/homebrew/etc/openssl/cert.pem",
    "/usr/local/etc/openssl@3/cert.pem",
    "/usr/local/etc/openssl@1.1/cert.pem",
    "/usr/local/etc/openssl/cert.pem",
)

_MACOS_KEYCHAINS = (
    "/System/Library/Keychains/SystemRootCertificates.keychain",
    "/Library/Keychains/System.keychain",
)


def _find_ca_file() -> str | None:
    """Locate a usable CA certificate bundle on the filesystem."""
    for var in _CERT_ENV_VARS:
        path = os.environ.get(var)
        if path and os.path.isfile(path):
            logger.debug("CA bundle from env %s: %s", var, path)
            return path

    try:
        import certifi  # type: ignore[import-untyped]

        path = certifi.where()
        if os.path.isfile(path):
            logger.debug("CA bundle from certifi: %s", path)
            return path
    except ImportError:
        pass

    for path in _CANDIDATE_CERT_PATHS:
        if os.path.isfile(path):
            logger.debug("CA bundle from known path: %s", path)
            return path

    return None


def _load_macos_keychain_certs(ctx: ssl.SSLContext) -> None:
    """Supplement *ctx* with CA certificates from macOS system Keychains.

    Corporate TLS-inspection proxies (Zscaler, Netskope, …) install
    their root CA into the system Keychain.  Python's OpenSSL never
    reads the Keychain directly, so we export the PEM certificates
    via ``/usr/bin/security`` and load them into the context.

    No-op on non-Darwin platforms or if the export fails.
    """
    if sys.platform != "darwin":
        return

    for keychain in _MACOS_KEYCHAINS:
        if not os.path.exists(keychain):
            continue
        try:
            result = subprocess.run(
                ["/usr/bin/security", "find-certificate", "-a", "-p", keychain],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode != 0 or not result.stdout.strip():
                continue
            ctx.load_verify_locations(cadata=result.stdout)
            logger.debug(
                "Loaded keychain certs from %s (%d CA total)",
                keychain,
                ctx.cert_store_stats().get("x509_ca", 0),
            )
        except (subprocess.TimeoutExpired, OSError, ssl.SSLError) as exc:
            logger.debug("Keychain cert export failed for %s: %s", keychain, exc)


def create_ssl_context() -> ssl.SSLContext:
    """Build an :class:`ssl.SSLContext` with CA certificates loaded.

    Tries the stdlib defaults first; if the resulting context has no
    CA certificates loaded (``cert_store_stats()["x509_ca"] == 0``),
    falls back to :func:`_find_ca_file` to locate a certificate bundle.

    On macOS, always supplements with system Keychain certificates so
    that corporate TLS-inspection proxy CAs (Zscaler, etc.) are trusted.
    """
    ctx = ssl.create_default_context()

    if ctx.cert_store_stats().get("x509_ca", 0) == 0:
        ca_file = _find_ca_file()
        if ca_file:
            ctx.load_verify_locations(ca_file)
            logger.debug(
                "Loaded %d CA certs from %s",
                ctx.cert_store_stats().get("x509_ca", 0),
                ca_file,
            )

    _load_macos_keychain_certs(ctx)

    return ctx


_SSL_CONTEXT: ssl.SSLContext | None = None
_ssl_init_lock = threading.Lock()


def get_ssl_context() -> ssl.SSLContext:
    """Return the shared SSL context, creating it lazily on first call.

    Thread-safe via double-checked locking — ``create_ssl_context()``
    shells out to ``/usr/bin/security`` on macOS so the race window is
    non-trivial.
    """
    global _SSL_CONTEXT
    if _SSL_CONTEXT is not None:
        return _SSL_CONTEXT
    with _ssl_init_lock:
        if _SSL_CONTEXT is None:
            _SSL_CONTEXT = create_ssl_context()
        return _SSL_CONTEXT


class _LazySSLContext:
    """Descriptor that defers SSL context creation until first attribute access."""

    def __getattr__(self, name: str):
        return getattr(get_ssl_context(), name)

    def __bool__(self) -> bool:
        return True


SSL_CONTEXT: ssl.SSLContext = _LazySSLContext()  # type: ignore[assignment]
