"""Snapshot utilities for pre-push rollback safety."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from state_tracker import DEFAULT_WORK_DIR


@dataclass
class SnapshotRecord:
    """Metadata for a captured artifact snapshot.

    Args:
        artifact_type: Artifact type (requirement, blueprint, or work_order).
        artifact_id: UUID of the artifact.
        title: Human-readable artifact title.
        timestamp: Snapshot timestamp in ``YYYYMMDD-HHMM`` UTC format.
        file_path: Path to the snapshot file.
        content_hash: SHA-256 hex digest of the artifact content.
    """

    artifact_type: str
    artifact_id: str
    title: str
    timestamp: str
    file_path: Path
    content_hash: str


def _sanitize_title(title: str) -> str:
    """Convert a title into a safe file-name segment.

    Args:
        title: Raw title to sanitize.

    Returns:
        Sanitized, lowercase, hyphenated title with max length 50.
        Returns ``"untitled"`` if sanitization yields an empty value.
    """
    sanitized = re.sub(r"[^a-zA-Z0-9-]", "-", title.lower())
    sanitized = re.sub(r"-{2,}", "-", sanitized)
    sanitized = sanitized.strip("-")
    sanitized = sanitized[:50]
    return sanitized or "untitled"


def take_snapshot(
    artifact_type: str,
    artifact_id: str,
    title: str,
    content: str,
    output_dir: Path | None = None,
) -> SnapshotRecord:
    """Persist a snapshot file for an artifact prior to mutation.

    Args:
        artifact_type: Artifact type (requirement, blueprint, or work_order).
        artifact_id: UUID of the artifact being snapshotted.
        title: Human-readable artifact title.
        content: Current artifact markdown content.
        output_dir: Snapshot directory. Defaults to ``.agents/work``.

    Returns:
        Snapshot metadata record for the file that was written.
    """
    snapshot_dir = output_dir if output_dir is not None else DEFAULT_WORK_DIR
    snapshot_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M")
    sanitized_title = _sanitize_title(title)
    id_suffix = artifact_id[:8] if artifact_id else "unknown"
    filename = f"{timestamp}-snapshot-{artifact_type}-{sanitized_title}-{id_suffix}.md"
    file_path = snapshot_dir / filename

    snapshot_content = (
        f"<!-- Snapshot: {artifact_type} | {artifact_id} | {timestamp} -->\n{content}"
    )
    file_path.write_text(snapshot_content, encoding="utf-8")

    from hashing import content_fingerprint

    c_hash = content_fingerprint(content, normalize=False, truncate=False)
    return SnapshotRecord(
        artifact_type=artifact_type,
        artifact_id=artifact_id,
        title=title,
        timestamp=timestamp,
        file_path=file_path,
        content_hash=c_hash,
    )


def generate_rollback_instructions(snapshots: list[SnapshotRecord]) -> str:
    """Build rollback guidance text for a list of snapshots.

    Args:
        snapshots: Snapshot records captured before writes.

    Returns:
        Markdown rollback instructions, or an empty string if no snapshots exist.
    """
    if not snapshots:
        return ""

    lines = [
        "## Rollback Instructions",
        "The following artifacts were modified. Original content",
        "is available in the snapshot files:",
    ]
    lines.extend(
        f'- {snapshot.artifact_type} "{snapshot.title}": `{snapshot.file_path}`'
        for snapshot in snapshots
    )
    lines.extend(
        [
            "",
            "To restore, use the snapshot content with the Push Artifacts protocol",
            "or paste directly into 8090 Refinery/Foundry.",
        ]
    )

    return "\n".join(lines)
