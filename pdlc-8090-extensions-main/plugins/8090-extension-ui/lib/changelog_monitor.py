"""Changelog monitoring and severity classification helpers for 8090 updates."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path


_VERSION_RE = re.compile(r"Version\s+(\d+\.\d+\.\d+)", re.IGNORECASE)

_BREAKING_PATTERNS = (
    re.compile(
        r"/v2/project|/foundry(?:-old)?/projects|/planner|/requirements|/blueprintsv2",
        re.IGNORECASE,
    ),
    re.compile(r"\b(cognito|token|access\s*token|accesstoken|bearer)\b", re.IGNORECASE),
    re.compile(
        r"\b(prosemirror|markdown|version_id|content_markdown)\b", re.IGNORECASE
    ),
    re.compile(
        r"\b(whoami|read_work_order|read_blueprint|read_requirement|edit_work_order)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(removed|deprecated|breaking|migration|renamed|replaced)\b", re.IGNORECASE
    ),
    re.compile(
        r"\b(parent_id|dependency|dependencies|blocked_by|versioning|version_history|pull_request|pr_link)\b",
        re.IGNORECASE,
    ),
)
_POSSIBLE_RE = re.compile(
    r"\b(backend|agent|infrastructure|roadmap|board_view|phase_date|global_search|notification|github_linkage|settings|extraction_config|custom_skills|agent_hooks)\b",
    re.IGNORECASE,
)


class Severity(str, Enum):
    """Severity of a changelog entry's potential API impact."""

    BREAKING = "BREAKING"
    POSSIBLE = "POSSIBLE"
    INFORMATIONAL = "INFORMATIONAL"


@dataclass
class ChangelogEntry:
    """Represents one parsed version section from the changelog."""

    version: str
    text: str
    severity: Severity


@dataclass
class ChangelogState:
    """Persisted monitor state for change detection between checks."""

    last_checked_timestamp: str
    last_seen_version: str
    content_hash: str

    @classmethod
    def from_file(cls, path: Path) -> ChangelogState | None:
        """Load state from disk.

        Args:
            path: JSON state file path.

        Returns:
            A ``ChangelogState`` or ``None`` when missing/corrupt.
        """
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            return None

        timestamp = data.get("last_checked_timestamp")
        version = data.get("last_seen_version")
        content_hash = data.get("content_hash")
        if not all(
            isinstance(value, str) for value in (timestamp, version, content_hash)
        ):
            return None

        return cls(timestamp, version, content_hash)

    def to_file(self, path: Path) -> None:
        """Save state to disk as JSON.

        Args:
            path: JSON state file path.
        """
        payload = {
            "last_checked_timestamp": self.last_checked_timestamp,
            "last_seen_version": self.last_seen_version,
            "content_hash": self.content_hash,
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def compute_content_hash(content: str) -> str:
    """Return SHA-256 hash for content with the required prefix.

    Args:
        content: Raw changelog content.

    Returns:
        ``sha256:<hex-digest>``.
    """

    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def classify_entry(entry_text: str) -> Severity:
    """Classify one changelog entry.

    Args:
        entry_text: Entry text to classify.

    Returns:
        ``Severity.BREAKING``, ``Severity.POSSIBLE``, or ``Severity.INFORMATIONAL``.
    """
    if any(pattern.search(entry_text) for pattern in _BREAKING_PATTERNS):
        return Severity.BREAKING
    if _POSSIBLE_RE.search(entry_text):
        return Severity.POSSIBLE
    return Severity.INFORMATIONAL


def check_changelog(
    content: str,
    state: ChangelogState | None = None,
) -> tuple[list[ChangelogEntry], ChangelogState]:
    """Parse changelog content and detect whether it changed.

    Args:
        content: Full changelog content.
        state: Prior saved state, if available.

    Returns:
        Tuple of ``(entries, new_state)``.
    """
    latest_match = _VERSION_RE.search(content)
    latest_version = (
        latest_match.group(1)
        if latest_match
        else (state.last_seen_version if state else "unknown")
    )
    content_hash = compute_content_hash(content)
    new_state = ChangelogState(
        last_checked_timestamp=datetime.now(timezone.utc).isoformat(),
        last_seen_version=latest_version,
        content_hash=content_hash,
    )

    if (
        state
        and state.last_seen_version == latest_version
        and state.content_hash == content_hash
    ):
        return [], new_state

    return _parse_entries(content), new_state


def format_alert(entries: list[ChangelogEntry]) -> str:
    """Return the alert string for classified entries.

    Args:
        entries: Classified changelog entries.

    Returns:
        Alert text, or empty string when there are no entries.
    """
    if not entries:
        return ""

    breaking_count = sum(1 for entry in entries if entry.severity == Severity.BREAKING)
    if breaking_count:
        return (
            "API CONTRACT ALERT: "
            f"{breaking_count} potentially breaking change(s) detected in 8090 changelog."
        )

    return f"8090 changelog updated to {entries[0].version}. No breaking API changes detected."


def _parse_entries(content: str) -> list[ChangelogEntry]:
    """Split content by version headings and classify each section."""
    chunks = _VERSION_RE.split(content)
    entries: list[ChangelogEntry] = []
    for index in range(1, len(chunks), 2):
        version = chunks[index]
        text = chunks[index + 1].strip() if index + 1 < len(chunks) else ""
        if text:
            entries.append(
                ChangelogEntry(
                    version=version, text=text, severity=classify_entry(text)
                )
            )
    return entries
