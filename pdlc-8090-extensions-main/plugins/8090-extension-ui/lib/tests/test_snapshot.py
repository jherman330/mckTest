#!/usr/bin/env python3
"""Tests for snapshot module."""

import hashlib
from pathlib import Path

import pytest

from snapshot import (
    SnapshotRecord,
    _sanitize_title,
    generate_rollback_instructions,
    take_snapshot,
)


def test_sanitize_title_basic() -> None:
    assert _sanitize_title("My Blueprint") == "my-blueprint"


def test_sanitize_title_special_chars() -> None:
    assert _sanitize_title("Feature (v2.0)") == "feature-v2-0"


def test_sanitize_title_long() -> None:
    sanitized = _sanitize_title("a" * 80)
    assert len(sanitized) == 50
    assert sanitized == "a" * 50


def test_sanitize_title_empty() -> None:
    assert _sanitize_title("") == "untitled"


def test_take_snapshot_creates_file(tmp_path: Path) -> None:
    record = take_snapshot(
        artifact_type="requirement",
        artifact_id="123e4567-e89b-12d3-a456-426614174000",
        title="My Requirement",
        content="## Content",
        output_dir=tmp_path,
    )
    assert record.file_path.exists()


def test_take_snapshot_content_matches(tmp_path: Path) -> None:
    record = take_snapshot(
        artifact_type="blueprint",
        artifact_id="123e4567-e89b-12d3-a456-426614174001",
        title="System Design",
        content="# Blueprint Body",
        output_dir=tmp_path,
    )

    written = record.file_path.read_text(encoding="utf-8")
    header = (
        "<!-- Snapshot: blueprint | "
        "123e4567-e89b-12d3-a456-426614174001 | "
        f"{record.timestamp} -->"
    )
    assert written.startswith(header)


def test_take_snapshot_record_fields(tmp_path: Path) -> None:
    record = take_snapshot(
        artifact_type="work_order",
        artifact_id="123e4567-e89b-12d3-a456-426614174002",
        title="Implement Snapshot",
        content="Do the implementation.",
        output_dir=tmp_path,
    )

    assert record.artifact_type == "work_order"
    assert record.artifact_id == "123e4567-e89b-12d3-a456-426614174002"
    assert record.title == "Implement Snapshot"
    assert record.timestamp
    assert record.file_path.name.startswith(f"{record.timestamp}-snapshot-work_order-")
    assert record.file_path.suffix == ".md"
    assert record.content_hash


def test_take_snapshot_hash_correct(tmp_path: Path) -> None:
    content = "Hash me"
    record = take_snapshot(
        artifact_type="requirement",
        artifact_id="123e4567-e89b-12d3-a456-426614174003",
        title="Hash Test",
        content=content,
        output_dir=tmp_path,
    )

    expected_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
    assert record.content_hash == expected_hash


def test_take_snapshot_default_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    record = take_snapshot(
        artifact_type="blueprint",
        artifact_id="123e4567-e89b-12d3-a456-426614174004",
        title="Default Dir",
        content="content",
    )

    assert record.file_path.parent == Path(".agents/work")
    assert record.file_path.exists()


def test_generate_rollback_instructions_with_snapshots() -> None:
    snapshots = [
        SnapshotRecord(
            artifact_type="requirement",
            artifact_id="req-1",
            title="Login",
            timestamp="20260315-1010",
            file_path=Path(".agents/work/20260315-1010-snapshot-requirement-login.md"),
            content_hash="abc",
        ),
        SnapshotRecord(
            artifact_type="blueprint",
            artifact_id="bp-1",
            title="Architecture",
            timestamp="20260315-1011",
            file_path=Path(
                ".agents/work/20260315-1011-snapshot-blueprint-architecture.md"
            ),
            content_hash="def",
        ),
    ]

    instructions = generate_rollback_instructions(snapshots)
    assert "## Rollback Instructions" in instructions
    assert ".agents/work/20260315-1010-snapshot-requirement-login.md" in instructions
    assert (
        ".agents/work/20260315-1011-snapshot-blueprint-architecture.md" in instructions
    )


def test_generate_rollback_instructions_empty() -> None:
    assert generate_rollback_instructions([]) == ""
