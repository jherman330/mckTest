"""Tests for disk_writer module."""

import json
from dataclasses import dataclass
from unittest.mock import MagicMock

import pytest

from api_client_8090 import ApiResponse
from disk_writer import pull_to_disk, pull_all, classify_drift


@pytest.fixture
def mock_client():
    client = MagicMock()
    client.get_requirement.return_value = ApiResponse(
        status=200,
        body=json.dumps(
            {
                "content_markdown": "# Test Requirement\n\nContent here.",
                "title": "Test Feature",
            }
        ),
    )
    client.get_blueprint.return_value = ApiResponse(
        status=200,
        body=json.dumps(
            {
                "markdown_text": "# Test Blueprint\n\nBlueprint content.",
                "title": "Test Feature",
            }
        ),
    )
    return client


class TestPullToDisk:
    def test_creates_new_file(self, mock_client, tmp_path):
        target = tmp_path / "requirement.md"
        result = pull_to_disk(mock_client, "requirement", "doc-123", target)
        assert result.written
        assert not result.conflict
        assert target.exists()
        assert "Test Requirement" in target.read_text()

    def test_identical_file_no_write(self, mock_client, tmp_path):
        target = tmp_path / "requirement.md"
        target.write_text("# Test Requirement\n\nContent here.")
        result = pull_to_disk(mock_client, "requirement", "doc-123", target)
        assert not result.written
        assert not result.conflict

    def test_conflict_without_overwrite(self, mock_client, tmp_path):
        target = tmp_path / "requirement.md"
        target.write_text("# Different content")
        result = pull_to_disk(mock_client, "requirement", "doc-123", target)
        assert not result.written
        assert result.conflict

    def test_overwrite_with_backup(self, mock_client, tmp_path):
        target = tmp_path / "requirement.md"
        target.write_text("# Old content")
        result = pull_to_disk(
            mock_client, "requirement", "doc-123", target, overwrite=True
        )
        assert result.written
        assert not result.conflict
        assert target.with_suffix(".md.bak").exists()
        assert "Old content" in target.with_suffix(".md.bak").read_text()

    def test_failed_fetch(self, tmp_path):
        client = MagicMock()
        client.get_requirement.return_value = ApiResponse(status=400, body="{}")
        target = tmp_path / "requirement.md"
        result = pull_to_disk(client, "requirement", "doc-123", target)
        assert not result.written
        assert result.error

    def test_unknown_entity_type(self, mock_client, tmp_path):
        target = tmp_path / "unknown.md"
        result = pull_to_disk(mock_client, "widget", "id-1", target)
        assert not result.written
        assert "Unknown entity_type" in result.error


class TestPullAll:
    def test_pulls_mapped_entries(self, mock_client, tmp_path):
        mappings = {
            "plugins/test/requirements/feat.md": {
                "type": "requirement",
                "doc_id": "doc-1",
                "title": "Feat",
            },
        }
        results = pull_all(mock_client, mappings, tmp_path)
        assert len(results) == 1
        assert results[0].written

    def test_filter_by_plugin(self, mock_client, tmp_path):
        mappings = {
            "plugins/alpha/requirements/a.md": {"type": "requirement", "doc_id": "1"},
            "plugins/beta/requirements/b.md": {"type": "requirement", "doc_id": "2"},
        }
        results = pull_all(mock_client, mappings, tmp_path, filter_plugin="alpha")
        assert len(results) == 1

    def test_path_traversal_blocked(self, mock_client, tmp_path):
        mappings = {
            "../../etc/passwd": {"type": "requirement", "doc_id": "evil-1"},
        }
        with pytest.raises(ValueError, match="Path traversal blocked"):
            pull_all(mock_client, mappings, tmp_path)


@dataclass
class FakeDriftItem:
    local_path: str
    local_hash: str
    remote_hash: str
    title: str = ""


class TestClassifyDrift:
    def test_local_only_when_remote_unchanged(self):
        """Remote hash matches cache → only local changed → safe to push."""
        items = [
            FakeDriftItem("a.md", local_hash="local-new", remote_hash="remote-old")
        ]
        cache = {"a.md": {"local_hash": "local-old", "remote_hash": "remote-old"}}
        result = classify_drift(items, cache)
        assert len(result.local_only) == 1
        assert len(result.remote_only) == 0
        assert len(result.conflicts) == 0

    def test_remote_only_when_remote_changed(self):
        """Remote hash differs from cache, no local hash in cache → remote changed."""
        items = [
            FakeDriftItem("b.md", local_hash="local-same", remote_hash="remote-new")
        ]
        cache = {"b.md": {"local_hash": "local-same", "remote_hash": "remote-old"}}
        result = classify_drift(items, cache)
        assert len(result.remote_only) == 1
        assert len(result.local_only) == 0
        assert len(result.conflicts) == 0

    def test_conflict_when_both_changed(self):
        """Both local and remote hashes differ from cache → conflict."""
        items = [
            FakeDriftItem("c.md", local_hash="local-new", remote_hash="remote-new")
        ]
        cache = {"c.md": {"local_hash": "local-old", "remote_hash": "remote-old"}}
        result = classify_drift(items, cache)
        assert len(result.conflicts) == 1
        assert len(result.local_only) == 0
        assert len(result.remote_only) == 0

    def test_no_cache_entry_treated_as_remote(self):
        """Item not in cache → classified as remote drift (conservative)."""
        items = [FakeDriftItem("d.md", local_hash="abc", remote_hash="def")]
        result = classify_drift(items, {})
        assert len(result.remote_only) == 1

    def test_empty_input(self):
        result = classify_drift([], {})
        assert result.local_only == []
        assert result.remote_only == []
        assert result.conflicts == []

    def test_mixed_classification(self):
        """Multiple items classified into different buckets."""
        items = [
            FakeDriftItem("local.md", local_hash="new", remote_hash="cached-r"),
            FakeDriftItem("remote.md", local_hash="cached-l", remote_hash="new-r"),
            FakeDriftItem("conflict.md", local_hash="new-l", remote_hash="new-r"),
        ]
        cache = {
            "local.md": {"local_hash": "old", "remote_hash": "cached-r"},
            "remote.md": {"local_hash": "cached-l", "remote_hash": "old-r"},
            "conflict.md": {"local_hash": "old-l", "remote_hash": "old-r"},
        }
        result = classify_drift(items, cache)
        assert len(result.local_only) == 1
        assert result.local_only[0].local_path == "local.md"
        assert len(result.remote_only) == 1
        assert result.remote_only[0].local_path == "remote.md"
        assert len(result.conflicts) == 1
        assert result.conflicts[0].local_path == "conflict.md"
