"""Tests for sync_executor — push orchestration, circuit breaker, cache updates."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from sync_helpers import SyncItem, SyncPlan


# ── Lightweight stand-ins for external types ──


@dataclass
class _SaveResult:
    success: bool
    detail: str = ""


def _ok_response(body: dict | list | None = None, status: int = 200):
    r = MagicMock()
    r.ok = True
    r.status = status
    r.json.return_value = body or {}
    return r


def _err_response(status: int = 500):
    r = MagicMock()
    r.ok = False
    r.status = status
    r.json.return_value = {}
    return r


# ── Helpers ──


def _make_plan(drifted=None, new_features=None, artifacts=None, adrs=None):
    return SyncPlan(
        project_id="proj-1",
        timestamp="2026-01-01T00:00:00Z",
        drifted=drifted or [],
        new_features=new_features or [],
        artifacts=artifacts or [],
        adrs=adrs or [],
    )


def _drifted_item(
    title="Feature A",
    entity_type="requirement",
    remote_id="doc-1",
    local_path="/tmp/a.md",
):
    return SyncItem(
        local_path=local_path,
        entity_type=entity_type,
        title=title,
        remote_id=remote_id,
        status="local_drift",
        local_hash="aaa",
    )


# ── Circuit breaker ──


class TestCircuitBreaker:
    """The circuit breaker in _push_drifted_items halts when failure rate ≥ threshold
    AND total_writes ≥ 3."""

    @patch("sync_executor.Path")
    def test_halts_after_threshold_exceeded(self, mock_path_cls):
        from sync_executor import _push_drifted_items

        mock_path_cls.return_value.read_text.return_value = "# content"

        items = [
            _drifted_item(title=f"Item {i}", local_path=f"/tmp/{i}.md")
            for i in range(6)
        ]
        plan = _make_plan(drifted=items)

        writer = MagicMock()
        writer.save.return_value = _SaveResult(success=False, detail="Server Error")

        results: dict = {"success": [], "failed": [], "skipped": []}
        total_writes, total_fails, _ = _push_drifted_items(
            plan, writer, results, failure_rate_threshold=0.34
        )

        assert total_writes >= 3
        assert total_fails / total_writes >= 0.34
        assert len(results["failed"]) < len(items), (
            "breaker should stop before processing all items"
        )

    @patch("sync_executor.Path")
    def test_no_halt_below_minimum_sample(self, mock_path_cls):
        from sync_executor import _push_drifted_items

        mock_path_cls.return_value.read_text.return_value = "# content"

        items = [
            _drifted_item(title=f"Item {i}", local_path=f"/tmp/{i}.md")
            for i in range(2)
        ]
        plan = _make_plan(drifted=items)

        writer = MagicMock()
        writer.save.return_value = _SaveResult(success=False, detail="Server Error")

        results: dict = {"success": [], "failed": [], "skipped": []}
        total_writes, total_fails, _ = _push_drifted_items(
            plan, writer, results, failure_rate_threshold=0.34
        )

        assert total_writes == 2
        assert total_fails == 2
        assert len(results["failed"]) == 2

    @patch("sync_executor.Path")
    def test_no_halt_when_rate_below_threshold(self, mock_path_cls):
        from sync_executor import _push_drifted_items

        mock_path_cls.return_value.read_text.return_value = "# content"

        items = [
            _drifted_item(title=f"Item {i}", local_path=f"/tmp/{i}.md")
            for i in range(5)
        ]
        plan = _make_plan(drifted=items)

        call_count = 0

        def _mixed_save(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 2:
                return _SaveResult(success=False, detail="One Error")
            return _SaveResult(success=True)

        writer = MagicMock()
        writer.save.side_effect = _mixed_save

        results: dict = {"success": [], "failed": [], "skipped": []}
        total_writes, total_fails, _ = _push_drifted_items(
            plan, writer, results, failure_rate_threshold=0.34
        )

        assert total_writes == 5
        assert total_fails == 1
        assert len(results["success"]) == 4


# ── Push drifted items: success and failure paths ──


class TestPushDriftedItems:
    @patch("sync_executor.Path")
    def test_successful_push(self, mock_path_cls):
        from sync_executor import _push_drifted_items

        mock_path_cls.return_value.read_text.return_value = "# Updated doc"

        plan = _make_plan(drifted=[_drifted_item()])
        writer = MagicMock()
        writer.save.return_value = _SaveResult(success=True)

        results: dict = {"success": [], "failed": [], "skipped": []}
        total_writes, total_fails, validation_fails = _push_drifted_items(
            plan, writer, results
        )

        assert total_writes == 1
        assert total_fails == 0
        assert validation_fails == 0
        assert len(results["success"]) == 1
        assert results["success"][0]["title"] == "Feature A"

    @patch("sync_executor.Path")
    def test_validation_failure_counted_separately(self, mock_path_cls):
        from sync_executor import _push_drifted_items

        mock_path_cls.return_value.read_text.return_value = "# doc"

        plan = _make_plan(drifted=[_drifted_item()])
        writer = MagicMock()
        writer.save.return_value = _SaveResult(
            success=False, detail="Validation blocked: missing fields"
        )

        results: dict = {"success": [], "failed": [], "skipped": []}
        _, total_fails, validation_fails = _push_drifted_items(plan, writer, results)

        assert total_fails == 0
        assert validation_fails == 1
        assert len(results["failed"]) == 1

    @patch("sync_executor.Path")
    def test_requirements_overview_path_uses_relaxed_validation(self, mock_path_cls):
        from sync_executor import _push_drifted_items

        mock_path_cls.return_value.read_text.return_value = "# Business Problem"

        item = _drifted_item(
            local_path="docs/pdlc/requirements/overview/business-problem.md"
        )
        plan = _make_plan(drifted=[item])
        writer = MagicMock()
        writer.save.return_value = _SaveResult(success=True)

        results: dict = {"success": [], "failed": [], "skipped": []}
        _push_drifted_items(plan, writer, results)

        writer.save.assert_called_once_with(
            "requirement",
            "doc-1",
            "# Business Problem",
            validation_type="overview",
        )

    @patch("sync_executor.Path")
    def test_exception_during_save(self, mock_path_cls):
        from sync_executor import _push_drifted_items

        mock_path_cls.return_value.read_text.return_value = "# doc"

        plan = _make_plan(drifted=[_drifted_item()])
        writer = MagicMock()
        writer.save.side_effect = RuntimeError("connection reset")

        results: dict = {"success": [], "failed": [], "skipped": []}
        _, total_fails, _ = _push_drifted_items(plan, writer, results)

        assert total_fails == 1
        assert "connection reset" in results["failed"][0]["error"]

    @patch("sync_executor.Path")
    def test_dry_run_skips_writes(self, mock_path_cls):
        from sync_executor import _push_drifted_items

        mock_path_cls.return_value.read_text.return_value = "# doc"

        plan = _make_plan(drifted=[_drifted_item()])
        writer = MagicMock()

        results: dict = {"success": [], "failed": [], "skipped": []}
        total_writes, _, _ = _push_drifted_items(plan, writer, results, dry_run=True)

        assert total_writes == 0
        writer.save.assert_not_called()
        assert len(results["skipped"]) == 1

    @patch("sync_executor.Path")
    def test_blueprint_routed_correctly(self, mock_path_cls):
        from sync_executor import _push_drifted_items

        mock_path_cls.return_value.read_text.return_value = "# blueprint"

        item = _drifted_item(entity_type="blueprint", remote_id="bp-1")
        plan = _make_plan(drifted=[item])
        writer = MagicMock()
        writer.save.return_value = _SaveResult(success=True)

        results: dict = {"success": [], "failed": [], "skipped": []}
        _push_drifted_items(plan, writer, results)

        writer.save.assert_called_once_with("blueprint", "bp-1", "# blueprint")


# ── Create new features ──


class TestCreateNewFeatures:
    def test_ok_response_appends_success(self):
        from sync_executor import _create_new_features

        plan = _make_plan(new_features=[{"title": "New Thing", "path": "/tmp/new.md"}])
        client = MagicMock()
        client.create_feature.return_value = _ok_response()
        client.list_requirements_tree.return_value = _ok_response(
            {"overview_documents": [], "feature_requirements": []}
        )
        client.list_blueprints.return_value = _ok_response(
            {
                "feature_blueprints": [],
                "foundation_blueprints": [],
                "system_diagram_blueprints": [],
                "system_diagrams": [],
            }
        )

        writer = MagicMock()
        results: dict = {"success": [], "failed": [], "skipped": []}
        mappings: dict = {}
        fails = _create_new_features(plan, client, writer, mappings, results)

        assert fails == 0
        assert len(results["success"]) == 1

    def test_non_ok_create_raises_fails(self):
        from sync_executor import _create_new_features

        plan = _make_plan(new_features=[{"title": "Bad", "path": "/tmp/bad.md"}])
        client = MagicMock()
        client.create_feature.return_value = _err_response(500)
        client.list_requirements_tree.return_value = _ok_response(
            {"overview_documents": [], "feature_requirements": []}
        )
        client.list_blueprints.return_value = _ok_response(
            {
                "feature_blueprints": [],
                "foundation_blueprints": [],
                "system_diagram_blueprints": [],
                "system_diagrams": [],
            }
        )

        writer = MagicMock()
        results: dict = {"success": [], "failed": [], "skipped": []}
        fails = _create_new_features(plan, client, writer, {}, results)

        assert fails == 1
        assert results["failed"][0]["error"] == "HTTP 500"

    def test_tree_fetch_error_raises_sync_execution_error(self):
        from sync_executor import SyncExecutionError, _create_new_features

        plan = _make_plan(new_features=[{"title": "X"}])
        client = MagicMock()
        client.create_feature.return_value = _ok_response()
        client.list_requirements_tree.return_value = _err_response(503)

        writer = MagicMock()
        results: dict = {"success": [], "failed": [], "skipped": []}
        with pytest.raises(SyncExecutionError, match="requirements tree"):
            _create_new_features(plan, client, writer, {}, results)

    def test_blueprint_fetch_error_raises_sync_execution_error(self):
        from sync_executor import SyncExecutionError, _create_new_features

        plan = _make_plan(new_features=[{"title": "X"}])
        client = MagicMock()
        client.create_feature.return_value = _ok_response()
        client.list_requirements_tree.return_value = _ok_response(
            {"overview_documents": [], "feature_requirements": []}
        )
        client.list_blueprints.return_value = _err_response(503)

        writer = MagicMock()
        results: dict = {"success": [], "failed": [], "skipped": []}
        with pytest.raises(SyncExecutionError, match="blueprints"):
            _create_new_features(plan, client, writer, {}, results)

    def test_dry_run_skips_creation(self):
        from sync_executor import _create_new_features

        plan = _make_plan(new_features=[{"title": "DryFeat"}])
        client = MagicMock()
        writer = MagicMock()
        results: dict = {"success": [], "failed": [], "skipped": []}
        fails = _create_new_features(plan, client, writer, {}, results, dry_run=True)

        assert fails == 0
        client.create_feature.assert_not_called()


# ── Upload artifacts ──


class TestUploadArtifacts:
    @patch("sync_executor.Path")
    def test_successful_upload(self, mock_path_cls):
        from sync_executor import _upload_artifacts

        mock_path_cls.return_value.name = "notes.md"

        plan = _make_plan(artifacts=["/tmp/notes.md"])
        client = MagicMock()
        client.list_artifacts.return_value = _ok_response([])
        client.create_artifact_folder.return_value = _ok_response({"id": "folder-1"})
        client.upload_artifact.return_value = _ok_response()

        results: dict = {"success": [], "failed": [], "skipped": []}
        fails = _upload_artifacts(plan, client, results)

        assert fails == 0
        assert len(results["success"]) == 1
        client.upload_text_artifact.assert_not_called()
        client.upload_artifact.assert_called_once()

    @patch("sync_executor.Path")
    def test_upload_failure(self, mock_path_cls):
        from sync_executor import _upload_artifacts

        mock_path_cls.return_value.name = "notes.md"

        plan = _make_plan(artifacts=["/tmp/notes.md"])
        client = MagicMock()
        client.list_artifacts.return_value = _ok_response([])
        client.create_artifact_folder.return_value = _ok_response({"id": "f-1"})
        client.upload_artifact.return_value = _err_response(413)

        results: dict = {"success": [], "failed": [], "skipped": []}
        fails = _upload_artifacts(plan, client, results)

        assert fails == 1
        client.upload_text_artifact.assert_not_called()

    def test_project_artifact_upload_preserves_folder_hierarchy(self, tmp_path):
        from sync_executor import _upload_artifacts

        artifact = (
            tmp_path
            / "docs"
            / "pdlc"
            / "artifacts"
            / "discovery"
            / "research"
            / "probe-report.md"
        )
        artifact.parent.mkdir(parents=True)
        artifact.write_text("probe report")

        plan = _make_plan(artifacts=[str(artifact)])
        client = MagicMock()
        client.list_artifacts.return_value = _ok_response([])
        client.create_artifact_folder.side_effect = [
            _ok_response({"id": "root-id"}),
            _ok_response({"id": "discovery-id"}),
            _ok_response({"id": "research-id"}),
        ]
        client.upload_artifact.return_value = _ok_response()

        results: dict = {"success": [], "failed": [], "skipped": []}
        fails = _upload_artifacts(plan, client, results)

        assert fails == 0
        assert client.create_artifact_folder.call_args_list[0].args == (
            "PDLC References",
        )
        assert client.create_artifact_folder.call_args_list[0].kwargs == {
            "parent_folder_id": None
        }
        assert client.create_artifact_folder.call_args_list[1].args == ("discovery",)
        assert client.create_artifact_folder.call_args_list[1].kwargs == {
            "parent_folder_id": "root-id"
        }
        assert client.create_artifact_folder.call_args_list[2].args == ("research",)
        assert client.create_artifact_folder.call_args_list[2].kwargs == {
            "parent_folder_id": "discovery-id"
        }
        assert client.upload_artifact.call_args.kwargs["parent_folder_id"] == (
            "research-id"
        )
        assert client.upload_text_artifact.call_count == 0

    def test_binary_artifact_upload_uses_path_based_upload(self, tmp_path):
        from sync_executor import _upload_artifacts

        artifact = tmp_path / "docs" / "pdlc" / "artifacts" / "fdd" / "diagram.png"
        artifact.parent.mkdir(parents=True)
        artifact.write_bytes(b"\x89PNG")

        plan = _make_plan(artifacts=[str(artifact)])
        client = MagicMock()
        client.list_artifacts.return_value = _ok_response([])
        client.create_artifact_folder.side_effect = [
            _ok_response({"id": "root-id"}),
            _ok_response({"id": "fdd-id"}),
        ]
        client.upload_artifact.return_value = _ok_response({"artifact_id": "art-1"})

        results: dict = {"success": [], "failed": [], "skipped": []}
        fails = _upload_artifacts(plan, client, results)

        assert fails == 0
        client.upload_text_artifact.assert_not_called()
        kwargs = client.upload_artifact.call_args.kwargs
        assert kwargs["file_path"] == artifact
        assert kwargs["name"] == "diagram.png"
        assert kwargs["parent_folder_id"] == "fdd-id"

    def test_successful_artifact_upload_records_mapping(self, tmp_path):
        from sync_executor import _upload_artifacts

        artifact = tmp_path / "docs" / "pdlc" / "artifacts" / "notes.md"
        artifact.parent.mkdir(parents=True)
        artifact.write_text("notes")

        plan = _make_plan(artifacts=[str(artifact)])
        client = MagicMock()
        client.list_artifacts.return_value = _ok_response([])
        client.create_artifact_folder.return_value = _ok_response({"id": "root-id"})
        client.upload_artifact.return_value = _ok_response({"artifact_id": "art-1"})

        mappings: dict = {}
        results: dict = {"success": [], "failed": [], "skipped": []}
        fails = _upload_artifacts(plan, client, results, mappings=mappings)

        assert fails == 0
        assert mappings[str(artifact)] == {
            "type": "artifact",
            "title": "notes.md",
            "artifact_id": "art-1",
            "folder_segments": [],
        }

    def test_nested_folder_failure_skips_upload_and_records_failure(self, tmp_path):
        from sync_executor import _upload_artifacts

        artifact = tmp_path / "docs" / "pdlc" / "artifacts" / "fdd" / "diagram.png"
        artifact.parent.mkdir(parents=True)
        artifact.write_bytes(b"\x89PNG")

        plan = _make_plan(artifacts=[str(artifact)])
        client = MagicMock()
        client.list_artifacts.return_value = _ok_response([])
        client.create_artifact_folder.side_effect = [
            _ok_response({"id": "root-id"}),
            _err_response(500),
        ]
        client.upload_artifact.return_value = _ok_response({"artifact_id": "art-1"})

        results: dict = {"success": [], "failed": [], "skipped": []}
        fails = _upload_artifacts(plan, client, results)

        assert fails == 1
        client.upload_artifact.assert_not_called()
        assert len(results["failed"]) == 1
        assert results["failed"][0]["type"] == "reference"
        assert "folder" in results["failed"][0]["error"].lower()

    def test_adr_upload_failure_records_failed_result(self, tmp_path):
        from sync_executor import _upload_artifacts

        adr = tmp_path / "docs" / "pdlc" / "artifacts" / "foundation" / "adr.md"
        adr.parent.mkdir(parents=True)
        adr.write_text("# ADR", encoding="utf-8")

        plan = _make_plan(adrs=[str(adr)])
        client = MagicMock()
        client.list_artifacts.return_value = _ok_response([])
        client.create_artifact_folder.return_value = _ok_response({"id": "adr-folder"})
        client.upload_text_artifact.return_value = _err_response(500)

        results: dict = {"success": [], "failed": [], "skipped": []}
        fails = _upload_artifacts(plan, client, results)

        assert fails == 1
        assert len(results["failed"]) == 1
        assert results["failed"][0] == {
            "title": "adr.md",
            "type": "adr",
            "error": "HTTP 500",
        }

    def test_adr_upload_exception_records_failed_result(self, tmp_path):
        from sync_executor import _upload_artifacts

        adr = tmp_path / "docs" / "pdlc" / "artifacts" / "foundation" / "adr.md"
        adr.parent.mkdir(parents=True)
        adr.write_text("# ADR", encoding="utf-8")

        plan = _make_plan(adrs=[str(adr)])
        client = MagicMock()
        client.list_artifacts.return_value = _ok_response([])
        client.create_artifact_folder.return_value = _ok_response({"id": "adr-folder"})
        client.upload_text_artifact.side_effect = RuntimeError("connection reset")

        results: dict = {"success": [], "failed": [], "skipped": []}
        fails = _upload_artifacts(plan, client, results)

        assert fails == 1
        assert len(results["failed"]) == 1
        assert results["failed"][0]["title"] == "adr.md"
        assert results["failed"][0]["type"] == "adr"
        assert "connection reset" in results["failed"][0]["error"]


# ── execute_plan orchestration ──


class TestExecutePlan:
    @patch("sync_executor.save_mapping")
    @patch("sync_executor.save_hash_cache")
    @patch("sync_executor.load_hash_cache", return_value={})
    @patch("sync_executor.content_hash", return_value="hash-abc")
    @patch("sync_executor.Path")
    @patch("sync_executor.WORK_DIR")
    def test_cache_updated_for_successful_push(
        self,
        mock_work_dir,
        mock_path_cls,
        mock_content_hash,
        mock_load_cache,
        mock_save_cache,
        mock_save_mapping,
    ):
        from sync_executor import execute_plan

        mock_path_cls.return_value.read_text.return_value = "# doc"
        mock_work_dir.__truediv__ = MagicMock(return_value=MagicMock())
        mock_work_dir.mkdir = MagicMock()

        item = _drifted_item(title="Feature A", local_path="/tmp/a.md")
        plan = _make_plan(drifted=[item])
        writer = MagicMock()
        writer.save.return_value = _SaveResult(success=True)
        client = MagicMock()

        results = execute_plan(plan, client, writer, {}, Path("/tmp/map.json"))

        assert len(results["success"]) == 1
        mock_save_cache.assert_called_once()
        saved_cache = mock_save_cache.call_args[0][0]
        assert "/tmp/a.md" in saved_cache
        assert saved_cache["/tmp/a.md"]["status"] == "in_sync"

    @patch("sync_executor.save_mapping")
    @patch("sync_executor.save_hash_cache")
    @patch("sync_executor.load_hash_cache", return_value={})
    @patch("sync_executor.Path")
    @patch("sync_executor.WORK_DIR")
    def test_failed_push_not_cached(
        self,
        mock_work_dir,
        mock_path_cls,
        mock_load_cache,
        mock_save_cache,
        mock_save_mapping,
    ):
        from sync_executor import execute_plan

        mock_path_cls.return_value.read_text.return_value = "# doc"
        mock_work_dir.__truediv__ = MagicMock(return_value=MagicMock())
        mock_work_dir.mkdir = MagicMock()

        item = _drifted_item(title="Feature B", local_path="/tmp/b.md")
        plan = _make_plan(drifted=[item])
        writer = MagicMock()
        writer.save.return_value = _SaveResult(success=False, detail="Boom")
        client = MagicMock()

        results = execute_plan(plan, client, writer, {}, Path("/tmp/map.json"))

        assert len(results["failed"]) == 1
        saved_cache = mock_save_cache.call_args[0][0]
        assert "/tmp/b.md" not in saved_cache
