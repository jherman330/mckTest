"""Shared helpers for PDLC artifact file discovery and mapping."""

from __future__ import annotations

from pathlib import Path, PurePath

MARKDOWN_ARTIFACT_SUFFIXES = frozenset({".md", ".markdown"})
SUPPORTED_BINARY_ARTIFACT_SUFFIXES = frozenset(
    {".pdf", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
)
SUPPORTED_ARTIFACT_SUFFIXES = (
    MARKDOWN_ARTIFACT_SUFFIXES | SUPPORTED_BINARY_ARTIFACT_SUFFIXES
)


def is_markdown_artifact_file(path: str | Path) -> bool:
    """Return true when *path* uses a markdown suffix."""
    return Path(path).suffix.lower() in MARKDOWN_ARTIFACT_SUFFIXES


def is_supported_artifact_file(path: str | Path) -> bool:
    """Return true for uploadable artifact files.

    Discovery is intentionally allowlist-based. The sync command can mutate
    live 8090 projects, so unsupported binaries stay invisible until they have
    an explicit product use case.
    """
    p = Path(path)
    if not p.is_file():
        return False
    if p.name.startswith("."):
        return False
    return p.suffix.lower() in SUPPORTED_ARTIFACT_SUFFIXES


def artifact_folder_segments(path: str | Path) -> list[str]:
    """Derive nested 8090 artifact folders from a local PDLC artifact path."""
    parts = PurePath(path).parts
    for i in range(len(parts) - 2):
        if parts[i : i + 3] == ("docs", "pdlc", "artifacts"):
            return list(parts[i + 3 : -1])
    for i in range(len(parts) - 4):
        if (
            parts[i : i + 3] == ("docs", "pdlc", "plugins")
            and parts[i + 4] == "artifacts"
        ):
            return [parts[i + 3], *parts[i + 5 : -1]]
    return []
