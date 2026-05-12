"""Shared content hashing utilities.

Provides a single hashing contract to prevent drift between modules
that compute content fingerprints.
"""

import hashlib


def content_fingerprint(
    text: str,
    *,
    normalize: bool = False,
    truncate: bool = True,
) -> str:
    """Compute a SHA-256 fingerprint of text content.

    Args:
        text: Content to hash.
        normalize: If True, strip and collapse whitespace before hashing.
        truncate: If True, return first 16 hex chars. If False, return full 64-char hex.

    Returns:
        Hex digest string.
    """
    if normalize:
        text = " ".join(text.split())
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return digest[:16] if truncate else digest
