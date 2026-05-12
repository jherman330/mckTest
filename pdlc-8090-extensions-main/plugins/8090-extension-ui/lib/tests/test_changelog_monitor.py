#!/usr/bin/env python3
"""Tests for changelog_monitor module."""

from pathlib import Path

import pytest

from changelog_monitor import (
    ChangelogEntry,
    ChangelogState,
    Severity,
    check_changelog,
    classify_entry,
    compute_content_hash,
    format_alert,
)


@pytest.fixture
def sample_changelog_content() -> str:
    return """\
Version 2.0.0
- Deprecated /v2/project endpoint in favor of /blueprints/projects.

Version 1.9.0
- UI improvement for dashboard loading.
"""


def test_compute_content_hash_deterministic():
    content = "same content"
    assert compute_content_hash(content) == compute_content_hash(content)


def test_compute_content_hash_prefix():
    content_hash = compute_content_hash("abc")
    assert content_hash.startswith("sha256:")


def test_compute_content_hash_different_input():
    assert compute_content_hash("input-a") != compute_content_hash("input-b")


def test_classify_entry_breaking_endpoint():
    entry = "Updated /v2/project payload schema for write operations."
    assert classify_entry(entry) == Severity.BREAKING


def test_classify_entry_breaking_auth():
    entry = "Cognito token handling was updated for bearer auth."
    assert classify_entry(entry) == Severity.BREAKING


def test_classify_entry_breaking_format():
    entry = "ProseMirror document structure for markdown changed in v2."
    assert classify_entry(entry) == Severity.BREAKING


def test_classify_entry_breaking_signal():
    entry = "The old endpoint is deprecated and replaced by a new route."
    assert classify_entry(entry) == Severity.BREAKING


def test_classify_entry_possible():
    entry = "Backend infrastructure update for agent runtime capacity."
    assert classify_entry(entry) == Severity.POSSIBLE


def test_classify_entry_informational():
    entry = "UI improvement for navigation responsiveness."
    assert classify_entry(entry) == Severity.INFORMATIONAL


def test_classify_entry_dependency_keywords():
    entry = "Work orders now support dependency chains and blocked_by relationships."
    assert classify_entry(entry) == Severity.BREAKING


def test_classify_entry_parent_child_keywords():
    entry = "Added parent_id field to work order creation endpoint."
    assert classify_entry(entry) == Severity.BREAKING


def test_classify_entry_pr_link_keywords():
    entry = "Work orders can now be linked to pull_request URLs."
    assert classify_entry(entry) == Severity.BREAKING


def test_classify_entry_versioning_keywords():
    entry = "Work order versioning allows viewing and restoring previous versions."
    assert classify_entry(entry) == Severity.BREAKING


def test_classify_entry_roadmap_possible():
    entry = "New roadmap view added to Planner module."
    assert classify_entry(entry) == Severity.POSSIBLE


def test_changelog_state_roundtrip(tmp_path: Path):
    state = ChangelogState(
        last_checked_timestamp="2026-03-15T12:00:00+00:00",
        last_seen_version="2.0.0",
        content_hash="sha256:abc123",
    )
    state_path = tmp_path / "changelog-state.json"

    state.to_file(state_path)
    loaded = ChangelogState.from_file(state_path)

    assert loaded == state


def test_changelog_state_missing_file(tmp_path: Path):
    missing = tmp_path / "missing.json"
    assert ChangelogState.from_file(missing) is None


def test_check_changelog_no_prior_state(sample_changelog_content: str):
    entries, new_state = check_changelog(sample_changelog_content)

    assert len(entries) == 2
    assert entries[0].version == "2.0.0"
    assert entries[0].severity == Severity.BREAKING
    assert entries[1].severity == Severity.INFORMATIONAL
    assert new_state.last_seen_version == "2.0.0"
    assert new_state.content_hash == compute_content_hash(sample_changelog_content)
    assert new_state.last_checked_timestamp


def test_check_changelog_unchanged(sample_changelog_content: str):
    _, prior_state = check_changelog(sample_changelog_content)

    entries, new_state = check_changelog(sample_changelog_content, prior_state)

    assert entries == []
    assert new_state.last_seen_version == prior_state.last_seen_version
    assert new_state.content_hash == prior_state.content_hash
    assert new_state.last_checked_timestamp


def test_format_alert_breaking():
    entries = [
        ChangelogEntry(
            version="2.0.0",
            text="Deprecated endpoint removed.",
            severity=Severity.BREAKING,
        )
    ]

    alert = format_alert(entries)

    assert "API CONTRACT ALERT" in alert
    assert "1 potentially breaking change(s)" in alert
