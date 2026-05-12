"""Pull-to-disk writer — fetch 8090 entities and write to local files.

Supports conflict detection, backup creation, mapping updates, and
bidirectional drift classification.
Used by pdlc-sync.py pull and sync commands.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path
from collections.abc import Sequence
from typing import Protocol, TYPE_CHECKING, runtime_checkable

if TYPE_CHECKING:
    from api_client_8090 import SoftwareFactoryClient


@dataclass
class PullResult:
    """Result of pulling a single entity to disk."""

    path: Path
    entity_type: str
    entity_id: str
    title: str
    written: bool
    conflict: bool
    local_hash: str = ""
    remote_hash: str = ""
    error: str = ""


def _raw_content_fingerprint(text: str) -> str:
    # Intentionally hashes raw text WITHOUT normalization.  Pull operations
    # write the exact API response to disk, so comparisons must be byte-exact.
    # This differs from sync_helpers.content_hash() which normalizes whitespace
    # before hashing for cross-tool drift detection.
    from hashing import content_fingerprint

    return content_fingerprint(text, normalize=False, truncate=True)


def _fetch_content(
    client: "SoftwareFactoryClient",
    entity_type: str,
    entity_id: str,
) -> tuple[str, str]:
    """Fetch markdown content and title from 8090. Returns (content, title).

    Raises ValueError for unrecognized entity types.
    """
    if entity_type == "requirement":
        resp = client.get_requirement(entity_id)
        if resp.ok:
            data = resp.json()
            return data.get("content_markdown", ""), data.get("title", "")
    elif entity_type == "blueprint":
        resp = client.get_blueprint(entity_id)
        if resp.ok:
            data = resp.json()
            return data.get("content_markdown", ""), data.get("title", "")
    else:
        raise ValueError(f"Unknown entity_type: {entity_type!r}")
    return "", ""


def pull_to_disk(
    client: "SoftwareFactoryClient",
    entity_type: str,
    entity_id: str,
    target_path: Path,
    *,
    overwrite: bool = False,
    backup: bool = True,
) -> PullResult:
    """Fetch a single entity from 8090 and write to disk."""
    try:
        content, title = _fetch_content(client, entity_type, entity_id)
    except ValueError as exc:
        return PullResult(
            path=target_path,
            entity_type=entity_type,
            entity_id=entity_id,
            title="",
            written=False,
            conflict=False,
            error=str(exc),
        )
    if not content:
        return PullResult(
            path=target_path,
            entity_type=entity_type,
            entity_id=entity_id,
            title=title,
            written=False,
            conflict=False,
            error="Failed to fetch content from 8090",
        )

    remote_hash = _raw_content_fingerprint(content)
    local_hash = ""

    if target_path.exists():
        local_content = target_path.read_text(encoding="utf-8")
        local_hash = _raw_content_fingerprint(local_content)
        if local_hash == remote_hash:
            return PullResult(
                path=target_path,
                entity_type=entity_type,
                entity_id=entity_id,
                title=title,
                written=False,
                conflict=False,
                local_hash=local_hash,
                remote_hash=remote_hash,
            )
        if not overwrite:
            return PullResult(
                path=target_path,
                entity_type=entity_type,
                entity_id=entity_id,
                title=title,
                written=False,
                conflict=True,
                local_hash=local_hash,
                remote_hash=remote_hash,
            )
        if backup:
            shutil.copy2(target_path, target_path.with_suffix(".md.bak"))

    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(content, encoding="utf-8")

    return PullResult(
        path=target_path,
        entity_type=entity_type,
        entity_id=entity_id,
        title=title,
        written=True,
        conflict=False,
        local_hash=local_hash,
        remote_hash=remote_hash,
    )


def pull_feature(
    client: "SoftwareFactoryClient",
    mappings: dict,
    feature_path: str,
    docs_root: Path,
    *,
    overwrite: bool = False,
) -> list[PullResult]:
    """Pull requirement + blueprint for a single mapped feature."""
    results = []
    entry = mappings.get(feature_path)
    if not entry:
        return results

    entity_id = entry.get("doc_id") or entry.get("blueprint_id", "")
    entity_type = entry.get("type", "requirement")
    if entity_id:
        result = pull_to_disk(
            client,
            entity_type,
            entity_id,
            docs_root / feature_path,
            overwrite=overwrite,
        )
        results.append(result)
    return results


def pull_all(
    client: "SoftwareFactoryClient",
    mappings: dict,
    docs_root: Path,
    *,
    overwrite: bool = False,
    filter_plugin: str | None = None,
) -> list[PullResult]:
    """Pull all mapped entities. Optionally filter to one plugin."""
    results = []
    for path_str, entry in mappings.items():
        if filter_plugin and f"plugins/{filter_plugin}/" not in path_str:
            continue
        entity_id = entry.get("doc_id") or entry.get("blueprint_id", "")
        entity_type = entry.get("type", "requirement")
        if not entity_id:
            continue
        target_path = docs_root / path_str
        resolved = target_path.resolve()
        if not resolved.is_relative_to(docs_root.resolve()):
            raise ValueError(
                f"Path traversal blocked: {path_str!r} resolves outside docs root"
            )
        result = pull_to_disk(
            client,
            entity_type,
            entity_id,
            target_path,
            overwrite=overwrite,
        )
        results.append(result)
    return results


@runtime_checkable
class DriftItem(Protocol):
    """Structural type for items passed to classify_drift."""

    local_path: str
    local_hash: str
    remote_hash: str
    title: str


@dataclass
class DriftClassification:
    """Result of classifying drifted items by sync direction."""

    local_only: list[DriftItem]
    remote_only: list[DriftItem]
    conflicts: list[DriftItem]


def classify_drift(
    drifted_items: Sequence[DriftItem],
    hash_cache: dict[str, dict[str, str]],
) -> DriftClassification:
    """Classify drifted items into local-only, remote-only, or conflicts.

    The hash_cache maps local_path → {"local_hash": ..., "remote_hash": ...}.
    """
    local_only: list[DriftItem] = []
    remote_only: list[DriftItem] = []
    conflicts: list[DriftItem] = []

    for item in drifted_items:
        cached = hash_cache.get(item.local_path, {})
        cached_remote = cached.get("remote_hash", "")
        cached_local = cached.get("local_hash", "")
        if (
            cached_remote
            and item.remote_hash != cached_remote
            and item.local_hash != cached_local
        ):
            conflicts.append(item)
        elif item.remote_hash == cached_remote:
            local_only.append(item)
        else:
            remote_only.append(item)

    return DriftClassification(
        local_only=local_only,
        remote_only=remote_only,
        conflicts=conflicts,
    )
