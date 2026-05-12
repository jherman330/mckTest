"""Tests for the collaborative editor sync wrapper (collab_sync.py)."""

from __future__ import annotations

from unittest.mock import patch

from collab_sync import sync_to_editor
from yjs_sync import _check_deps, room_name as _room_name

PM_DOC = {
    "type": "doc",
    "content": [{"type": "paragraph", "content": [{"type": "text", "text": "hello"}]}],
}


class TestRoomName:
    def test_requirement_room(self):
        assert (
            _room_name("pid", "did", "requirement")
            == "project/pid/requirements_document/did"
        )

    def test_blueprint_room(self):
        assert (
            _room_name("pid", "bid", "blueprint") == "project/pid/foundry_document/bid"
        )


class TestCheckDeps:
    def test_returns_none_or_string(self):
        result = _check_deps()
        assert result is None or isinstance(result, str)


class TestSyncToEditor:
    @patch("yjs_sync._check_deps", return_value=None)
    @patch("yjs_sync.push_content_sync")
    def test_success(self, mock_push, _deps):
        mock_push.return_value = {"success": True, "nodes": 5, "detail": "ok"}
        result = sync_to_editor("pid", "did", "requirement", PM_DOC, "token123")
        assert result.success is True
        assert result.duration_seconds >= 0
        mock_push.assert_called_once()

    @patch("yjs_sync._check_deps", return_value=None)
    @patch("yjs_sync.push_content_sync")
    def test_failure(self, mock_push, _deps):
        mock_push.return_value = {"success": False, "detail": "Connection timeout"}
        result = sync_to_editor("pid", "did", "requirement", PM_DOC, "tok")
        assert result.success is False
        assert "Connection timeout" in result.detail

    @patch("yjs_sync._check_deps", return_value=None)
    @patch("yjs_sync.push_content_sync")
    def test_exception_captured(self, mock_push, _deps):
        mock_push.side_effect = RuntimeError("boom")
        result = sync_to_editor("pid", "did", "requirement", PM_DOC, "tok")
        assert result.success is False
        assert "boom" in result.detail

    @patch("yjs_sync.push_content_sync")
    def test_no_deps(self, mock_push):
        mock_push.return_value = {
            "success": False,
            "detail": "pycrdt not installed (pip install pycrdt)",
        }
        result = sync_to_editor("pid", "did", "requirement", PM_DOC, "tok")
        assert result.success is False
        assert "pycrdt" in result.detail

    @patch("yjs_sync._check_deps", return_value=None)
    @patch("yjs_sync.push_content_sync")
    def test_org_id_passed(self, mock_push, _deps):
        mock_push.return_value = {"success": True, "nodes": 1}
        sync_to_editor("pid", "did", "requirement", PM_DOC, "tok", org_id="org-1")
        call_kwargs = mock_push.call_args[1]
        assert call_kwargs["org_id"] == "org-1"

    @patch("yjs_sync._check_deps", return_value=None)
    @patch("yjs_sync.push_content_sync")
    def test_timeout_converted_to_seconds(self, mock_push, _deps):
        mock_push.return_value = {"success": True, "nodes": 1}
        sync_to_editor("pid", "did", "requirement", PM_DOC, "tok", timeout_ms=30_000)
        call_kwargs = mock_push.call_args[1]
        assert call_kwargs["timeout"] == 30.0

    @patch("yjs_sync._check_deps", return_value=None)
    @patch("yjs_sync.push_content_sync")
    def test_doc_type_passed(self, mock_push, _deps):
        mock_push.return_value = {"success": True, "nodes": 1}
        sync_to_editor("pid", "did", "blueprint", PM_DOC, "tok")
        call_kwargs = mock_push.call_args[1]
        assert call_kwargs["doc_type"] == "blueprint"
