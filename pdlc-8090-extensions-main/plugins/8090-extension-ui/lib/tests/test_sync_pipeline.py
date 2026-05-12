#!/usr/bin/env python3
"""Tests for the guardrail sync pipeline."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest

from api_client_8090 import ApiResponse
from sync_pipeline import (
    BreakingChangeError,
    PipelineResult,
    PipelineSyncItem,
    PipelineSyncPlan,
    SyncPipeline,
    SyncResult,
)


def _make_plan(*items: PipelineSyncItem) -> PipelineSyncPlan:
    return PipelineSyncPlan(items=list(items))


def _req_item(title: str = "Test Req", action: str = "CREATE") -> PipelineSyncItem:
    return PipelineSyncItem(
        title=title,
        entity_type="requirement",
        entity_id="req-1" if action == "UPDATE" else "",
        action=action,
        content="# Overview\n\n## Requirements\n\nREQ-TST-001: Test",
    )


def _bp_item(title: str = "Test BP", action: str = "CREATE") -> PipelineSyncItem:
    return PipelineSyncItem(
        title=title,
        entity_type="blueprint",
        entity_id="bp-1" if action == "UPDATE" else "",
        action=action,
        content="# Solution Design\n\nArchitecture notes.",
    )


class TestPipelineSyncPlan:
    def test_summary(self):
        plan = _make_plan(
            _req_item(action="CREATE"),
            _req_item(title="Req2", action="UPDATE"),
            _bp_item(action="CREATE"),
        )
        assert plan.summary() == "3 items, 2 create, 1 update"

    def test_summary_includes_skips(self):
        skip = PipelineSyncItem(
            title="Same",
            entity_type="requirement",
            entity_id="req-1",
            action="SKIP_IDENTICAL",
            content="# Same",
        )
        plan = _make_plan(_req_item(action="CREATE"), skip)
        assert plan.summary() == "2 items, 1 create, 1 skip (identical)"
        assert len(plan.skips) == 1

    def test_creates_and_updates(self):
        plan = _make_plan(
            _req_item(action="CREATE"),
            _req_item(title="Req2", action="UPDATE"),
        )
        assert len(plan.creates) == 1
        assert len(plan.updates) == 1


class TestPipelineSyncItem:
    def test_content_hash_computed(self):
        item = _req_item()
        assert len(item.content_hash) == 64  # SHA-256 hex

    def test_empty_content_no_hash(self):
        item = PipelineSyncItem(
            title="Empty",
            entity_type="requirement",
            entity_id="",
            action="CREATE",
            content="",
        )
        assert item.content_hash == ""


class TestPipelineRunsAllGuardrailsInOrder:
    @patch("sync_pipeline.SyncPipeline._record_receipts")
    @patch("sync_pipeline.SyncPipeline._execute")
    @patch("sync_pipeline.SyncPipeline._snapshot_targets")
    @patch("sync_pipeline.SyncPipeline._prompt")
    @patch("sync_pipeline.SyncPipeline._validate_content")
    @patch("sync_pipeline.SyncPipeline._check_changelog")
    def test_all_stages_called_in_order(
        self,
        mock_cl,
        mock_val,
        mock_prompt,
        mock_snap,
        mock_exec,
        mock_rec,
    ):
        mock_prompt.return_value = [_req_item()]
        mock_exec.return_value = []
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        plan = _make_plan(_req_item())

        pipeline.run(plan)

        mock_cl.assert_called_once()
        mock_val.assert_called_once_with(plan)
        mock_prompt.assert_called_once()
        mock_snap.assert_called_once()
        mock_exec.assert_called_once()
        mock_rec.assert_called_once()


class TestBreakingChangelogAborts:
    def test_breaking_changelog_raises(self):
        changelog = "Version 2.0.0\nRemoved /v2/project endpoint deprecated"
        client = MagicMock()
        pipeline = SyncPipeline(
            client,
            "proj-1",
            changelog_content=changelog,
        )
        plan = _make_plan(_req_item())

        with pytest.raises(BreakingChangeError, match="breaking change"):
            pipeline.run(plan)


class TestValidation:
    def test_validation_warnings_pass_through(self):
        client = MagicMock()
        pipeline = SyncPipeline(
            client,
            "proj-1",
            dry_run=True,
            interactive=False,
        )
        item = PipelineSyncItem(
            title="Bad Req",
            entity_type="requirement",
            entity_id="",
            action="CREATE",
            content="Just plain text without any structure.",
        )
        plan = _make_plan(item)
        result = pipeline.run(plan)
        assert result.dry_run is True


class TestSnapshotsForUpdateNotCreate:
    @patch("snapshot.take_snapshot")
    def test_snapshot_taken_for_update(self, mock_snap):
        client = MagicMock()
        client.get_requirement.return_value = ApiResponse(
            200,
            json.dumps({"content_markdown": "old content"}),
        )
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        item = _req_item(action="UPDATE")
        plan = PipelineSyncPlan(items=[item])
        pipeline._snapshot_targets(plan)
        mock_snap.assert_called_once()

    @patch("snapshot.take_snapshot")
    def test_snapshot_not_taken_for_create(self, mock_snap):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        item = _req_item(action="CREATE")
        plan = PipelineSyncPlan(items=[item])
        pipeline._snapshot_targets(plan)
        mock_snap.assert_not_called()


class TestReceipts:
    def test_receipts_file_created(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1")
        results = [
            SyncResult(
                success=True,
                entity_type="requirement",
                entity_id="req-1",
                title="Test",
                content="# Content",
                method="create",
            ),
        ]
        pipeline._record_receipts(results)
        receipts = json.loads(
            (tmp_path / ".agents" / "work" / "8090-push-receipts.json").read_text()
        )
        assert len(receipts) == 1
        assert receipts[0]["artifact_type"] == "requirement"
        assert receipts[0]["status"] == "success"
        assert "changeset_hash" in receipts[0]

    def test_failed_results_not_recorded(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1")
        results = [
            SyncResult(
                success=False,
                entity_type="requirement",
                entity_id="req-1",
                title="Failed",
                content="# Content",
                method="create",
                error="HTTP 500",
            ),
        ]
        pipeline._record_receipts(results)
        receipts = json.loads(
            (tmp_path / ".agents" / "work" / "8090-push-receipts.json").read_text()
        )
        assert len(receipts) == 0


class TestDryRun:
    def test_dry_run_skips_execute(self):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", dry_run=True)
        plan = _make_plan(_req_item())
        result = pipeline.run(plan)

        assert result.dry_run is True
        assert len(result.results) == 0


class TestExecuteSkipIdentical:
    @patch("artifact_writer.ArtifactWriter")
    def test_skip_does_not_call_save(self, mock_writer_cls):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        item = PipelineSyncItem(
            title="Same",
            entity_type="requirement",
            entity_id="req-1",
            action="SKIP_IDENTICAL",
            content="# Same body",
        )
        plan = _make_plan(item)
        results = pipeline._execute(plan)
        mock_writer_cls.return_value.save.assert_not_called()
        assert len(results) == 1
        assert results[0].success is True
        assert results[0].method == "skip"


class TestExecuteArtifactUploads:
    @patch("artifact_writer.ArtifactWriter")
    def test_artifact_item_saves_with_source_path(self, mock_writer_cls, tmp_path):
        source = tmp_path / "diagram.png"
        source.write_bytes(b"\x89PNG")
        mock_writer_cls.return_value.save.return_value = MagicMock(
            success=True,
            artifact_id="art-1",
            detail="",
        )
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        item = PipelineSyncItem(
            title="diagram.png",
            entity_type="artifact",
            entity_id="",
            action="CREATE",
            content="",
            source_path=source,
            content_hash="hash",
        )

        results = pipeline._execute(_make_plan(item))

        mock_writer_cls.return_value.save.assert_called_once_with(
            "artifact",
            "",
            "",
            title="diagram.png",
            file_path=str(source),
            name="diagram.png",
        )
        assert results[0].success is True
        assert results[0].entity_id == "art-1"

    @patch("artifact_writer.ArtifactWriter")
    def test_artifact_item_resolves_declared_folder(self, mock_writer_cls, tmp_path):
        source = tmp_path / "diagram.png"
        source.write_bytes(b"\x89PNG")
        mock_writer_cls.return_value.save.return_value = MagicMock(
            success=True,
            artifact_id="art-1",
            detail="",
        )
        client = MagicMock()
        client.list_artifacts.return_value = ApiResponse(
            200,
            json.dumps(
                {
                    "items": [
                        {
                            "id": "folder-1",
                            "name": "PDLC References",
                            "artifact_type": "folder",
                        }
                    ]
                }
            ),
        )
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        item = PipelineSyncItem(
            title="diagram.png",
            entity_type="artifact",
            entity_id="",
            action="CREATE",
            content="",
            source_path=source,
            content_hash="hash",
            artifact_folder="PDLC References",
        )

        results = pipeline._execute(_make_plan(item))

        client.create_artifact_folder.assert_not_called()
        mock_writer_cls.return_value.save.assert_called_once_with(
            "artifact",
            "",
            "",
            title="diagram.png",
            file_path=str(source),
            name="diagram.png",
            parent_folder_id="folder-1",
        )
        assert results[0].success is True

    @patch("artifact_writer.ArtifactWriter")
    def test_artifact_folder_creation_failure_skips_save(self, mock_writer_cls, tmp_path):
        source = tmp_path / "diagram.png"
        source.write_bytes(b"\x89PNG")
        client = MagicMock()
        client.list_artifacts.return_value = ApiResponse(200, "[]")
        client.create_artifact_folder.return_value = ApiResponse(500, "boom")
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        item = PipelineSyncItem(
            title="diagram.png",
            entity_type="artifact",
            entity_id="",
            action="CREATE",
            content="",
            source_path=source,
            content_hash="hash",
            artifact_folder="PDLC References",
        )

        results = pipeline._execute(_make_plan(item))

        mock_writer_cls.return_value.save.assert_not_called()
        assert len(results) == 1
        assert results[0].success is False
        assert "PDLC References" in results[0].error


class TestInteractiveSkip:
    @patch("builtins.input", return_value="s")
    def test_skip_excludes_item(self, mock_input):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=True)
        plan = _make_plan(_req_item())
        accepted = pipeline._prompt(plan)
        assert len(accepted) == 0

    @patch("builtins.input", return_value="y")
    def test_accept_includes_item(self, mock_input):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=True)
        plan = _make_plan(_req_item())
        accepted = pipeline._prompt(plan)
        assert len(accepted) == 1

    def test_non_interactive_accepts_all(self):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        plan = _make_plan(_req_item(), _bp_item())
        accepted = pipeline._prompt(plan)
        assert len(accepted) == 2

    @patch("builtins.input", return_value="y")
    def test_skip_identical_auto_accepted_no_prompt(self, mock_input):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=True)
        identical = PipelineSyncItem(
            title="Unchanged",
            entity_type="requirement",
            entity_id="req-1",
            action="SKIP_IDENTICAL",
            content="# Same",
        )
        plan = _make_plan(identical, _req_item(title="Other"))
        accepted = pipeline._prompt(plan)
        assert len(accepted) == 2
        mock_input.assert_called_once()


class TestPipelineResultProperties:
    def test_success_and_failure_counts(self):
        pr = PipelineResult(plan=_make_plan())
        pr.results = [
            SyncResult(True, "requirement", "r1", "A", "", "create"),
            SyncResult(True, "blueprint", "b1", "B", "", "create"),
            SyncResult(False, "requirement", "r2", "C", "", "create", error="HTTP 500"),
        ]
        assert pr.success_count == 2
        assert pr.failure_count == 1

    def test_empty_results(self):
        pr = PipelineResult(plan=_make_plan())
        assert pr.success_count == 0
        assert pr.failure_count == 0


class TestExecuteExceptionPath:
    @patch("artifact_writer.ArtifactWriter")
    def test_exception_during_save_captured(self, mock_writer_cls):
        mock_writer_cls.return_value.save.side_effect = RuntimeError("connection reset")
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        plan = _make_plan(_req_item(action="CREATE"))
        results = pipeline._execute(plan)
        assert len(results) == 1
        assert results[0].success is False
        assert "connection reset" in results[0].error
        assert results[0].method == "create"

    @patch("artifact_writer.ArtifactWriter")
    def test_update_method_label(self, mock_writer_cls):
        mock_writer_cls.return_value.save.side_effect = RuntimeError("timeout")
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        plan = _make_plan(_req_item(action="UPDATE"))
        results = pipeline._execute(plan)
        assert results[0].method == "update"


class TestFetchCurrent:
    def test_fetch_requirement(self):
        client = MagicMock()
        client.get_requirement.return_value = ApiResponse(
            200,
            json.dumps({"content_markdown": "# Existing requirement"}),
        )
        pipeline = SyncPipeline(client, "proj-1")
        item = _req_item(action="UPDATE")
        content = pipeline._fetch_current(item)
        assert content == "# Existing requirement"
        client.get_requirement.assert_called_once_with("req-1")

    def test_fetch_blueprint(self):
        client = MagicMock()
        client.get_blueprint.return_value = ApiResponse(
            200,
            json.dumps({"content_markdown": "# Existing blueprint"}),
        )
        pipeline = SyncPipeline(client, "proj-1")
        item = _bp_item(action="UPDATE")
        content = pipeline._fetch_current(item)
        assert content == "# Existing blueprint"
        client.get_blueprint.assert_called_once_with("bp-1")

    def test_fetch_unknown_entity_type(self):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1")
        item = PipelineSyncItem(
            title="X",
            entity_type="artifact",
            entity_id="art-1",
            action="UPDATE",
            content="text",
        )
        content = pipeline._fetch_current(item)
        assert content == ""

    def test_fetch_non_ok_response(self):
        client = MagicMock()
        client.get_requirement.return_value = ApiResponse(404, '{"error":"not found"}')
        pipeline = SyncPipeline(client, "proj-1")
        item = _req_item(action="UPDATE")
        content = pipeline._fetch_current(item)
        assert content == ""

    def test_fetch_uses_markdown_text_fallback(self):
        client = MagicMock()
        client.get_blueprint.return_value = ApiResponse(
            200,
            json.dumps({"markdown_text": "# Fallback field"}),
        )
        pipeline = SyncPipeline(client, "proj-1")
        item = _bp_item(action="UPDATE")
        content = pipeline._fetch_current(item)
        assert content == "# Fallback field"


class TestSnapshotErrorHandling:
    @patch("snapshot.take_snapshot", side_effect=OSError("disk full"))
    def test_snapshot_failure_logged_not_raised(self, mock_snap):
        client = MagicMock()
        client.get_requirement.return_value = ApiResponse(
            200,
            json.dumps({"content_markdown": "old"}),
        )
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        plan = _make_plan(_req_item(action="UPDATE"))
        pipeline._snapshot_targets(plan)
        mock_snap.assert_called_once()

    @patch("snapshot.take_snapshot")
    def test_snapshot_skips_artifact_type(self, mock_snap):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        item = PipelineSyncItem(
            title="File",
            entity_type="artifact",
            entity_id="art-1",
            action="UPDATE",
            content="text",
        )
        plan = _make_plan(item)
        pipeline._snapshot_targets(plan)
        mock_snap.assert_not_called()

    @patch("snapshot.take_snapshot")
    def test_snapshot_skips_no_entity_id(self, mock_snap):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=False)
        item = PipelineSyncItem(
            title="NoId",
            entity_type="requirement",
            entity_id="",
            action="UPDATE",
            content="text",
        )
        plan = _make_plan(item)
        pipeline._snapshot_targets(plan)
        mock_snap.assert_not_called()


class TestReceiptsEdgeCases:
    def test_appends_to_existing_receipts(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        receipt_dir = tmp_path / ".agents" / "work"
        receipt_dir.mkdir(parents=True)
        existing = [{"artifact_type": "blueprint", "title": "Old"}]
        (receipt_dir / "8090-push-receipts.json").write_text(
            json.dumps(existing),
            encoding="utf-8",
        )

        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1")
        results = [
            SyncResult(True, "requirement", "req-1", "New", "# C", "create"),
        ]
        pipeline._record_receipts(results)

        receipts = json.loads((receipt_dir / "8090-push-receipts.json").read_text())
        assert len(receipts) == 2
        assert receipts[0]["title"] == "Old"
        assert receipts[1]["title"] == "New"

    def test_corrupted_receipts_file_resets(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        receipt_dir = tmp_path / ".agents" / "work"
        receipt_dir.mkdir(parents=True)
        (receipt_dir / "8090-push-receipts.json").write_text(
            "not valid json{{",
            encoding="utf-8",
        )

        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1")
        results = [
            SyncResult(True, "requirement", "req-1", "T", "# C", "create"),
        ]
        pipeline._record_receipts(results)

        receipts = json.loads((receipt_dir / "8090-push-receipts.json").read_text())
        assert len(receipts) == 1

    def test_receipt_contains_expected_fields(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1")
        results = [
            SyncResult(True, "blueprint", "bp-42", "My BP", "# Content", "update"),
        ]
        pipeline._record_receipts(results)

        receipts = json.loads(
            (tmp_path / ".agents" / "work" / "8090-push-receipts.json").read_text()
        )
        r = receipts[0]
        assert r["artifact_type"] == "blueprint"
        assert r["artifact_id"] == "bp-42"
        assert r["title"] == "My BP"
        assert r["push_method"] == "update"
        assert r["status"] == "success"
        assert len(r["changeset_hash"]) == 64


class TestChangelogStatePersistence:
    def test_changelog_state_written(self, tmp_path):
        state_path = tmp_path / "changelog-state.json"
        changelog = "## 1.0.0\n\n- Added feature X"
        client = MagicMock()
        pipeline = SyncPipeline(
            client,
            "proj-1",
            changelog_content=changelog,
            changelog_state_path=state_path,
            interactive=False,
        )
        _make_plan(_req_item())
        pipeline._check_changelog()
        assert state_path.exists()


class TestValidationSkipsArtifacts:
    def test_artifact_type_skipped(self):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", dry_run=True)
        item = PipelineSyncItem(
            title="report.txt",
            entity_type="artifact",
            entity_id="art-1",
            action="CREATE",
            content="Just raw text, no markdown structure.",
        )
        plan = _make_plan(item)
        result = pipeline.run(plan)
        assert len(result.warnings) == 0


class TestInteractiveAbort:
    @patch("builtins.input", side_effect=EOFError)
    def test_eof_treated_as_accept(self, mock_input):
        client = MagicMock()
        pipeline = SyncPipeline(client, "proj-1", interactive=True)
        plan = _make_plan(_req_item())
        accepted = pipeline._prompt(plan)
        assert len(accepted) == 1
