#!/usr/bin/env python3
"""Tests for ArtifactWriter routing, validation, and format handling."""

import json
from unittest.mock import MagicMock

import pytest

from api_client_8090 import ApiResponse, SoftwareFactoryClient
from artifact_writer import ArtifactWriter


@pytest.fixture
def mock_client():
    client = MagicMock(spec=SoftwareFactoryClient)
    return client


class TestRequirementSave:
    def test_delegates_to_client(self, mock_client):
        mock_client.save_requirement.return_value = ApiResponse(200, '{"ok": true}')
        writer = ArtifactWriter(mock_client)

        result = writer.save("requirement", "doc-123", "# My Req", version_id="ver-1")

        mock_client.save_requirement.assert_called_once_with(
            "doc-123", version_id="ver-1", markdown="# My Req", verify=True
        )
        assert result.success is True
        assert result.artifact_type == "requirement"
        assert result.artifact_id == "doc-123"
        assert result.status_code == 200

    def test_auto_resolves_version_id(self, mock_client):
        mock_client.save_requirement.return_value = ApiResponse(200, "{}")
        writer = ArtifactWriter(mock_client)

        writer.save("requirement", "doc-1", "# Content", version_id=None)

        mock_client.save_requirement.assert_called_once_with(
            "doc-1", version_id=None, markdown="# Content", verify=True
        )

    def test_explicit_version_id_passthrough(self, mock_client):
        mock_client.save_requirement.return_value = ApiResponse(200, "{}")
        writer = ArtifactWriter(mock_client)

        writer.save("requirement", "doc-1", "# Content", version_id="explicit-v")

        call_kwargs = mock_client.save_requirement.call_args
        assert call_kwargs[1]["version_id"] == "explicit-v"

    def test_failure_captures_detail(self, mock_client):
        mock_client.save_requirement.return_value = ApiResponse(
            422, '{"error": "missing field"}'
        )
        writer = ArtifactWriter(mock_client)

        result = writer.save("requirement", "doc-1", "# Content")
        assert result.success is False
        assert result.status_code == 422
        assert "missing field" in result.detail


class TestBlueprintSave:
    def test_delegates_to_save_blueprint(self, mock_client):
        mock_client.save_blueprint.return_value = ApiResponse(200, '{"ok": true}')
        writer = ArtifactWriter(mock_client)

        result = writer.save("blueprint", "bp-456", "# Architecture")

        mock_client.save_blueprint.assert_called_once_with(
            "bp-456", "# Architecture", verify=True
        )
        assert result.success is True
        assert result.artifact_type == "blueprint"
        assert result.artifact_id == "bp-456"

    def test_failure_captures_detail(self, mock_client):
        mock_client.save_blueprint.return_value = ApiResponse(401, "Unauthorized")
        writer = ArtifactWriter(mock_client)

        result = writer.save("blueprint", "bp-1", "# Content")
        assert result.success is False
        assert result.status_code == 401


class TestNoOpPropagation:
    """SaveResult.noop surfaces the client's _no_op short-circuit signal.

    Without this, an executor reporting "pushed N blueprints" can't
    distinguish "wrote N" from "verified N already in sync" — the
    drift summary is honest only with the per-result noop bit.
    """

    @pytest.fixture(autouse=True)
    def _no_collab_sync(self, monkeypatch):
        """sync_to_editor is a network call; stub it for these tests."""
        from collab_sync import SyncResult

        monkeypatch.setattr(
            "artifact_writer.sync_to_editor",
            lambda **_: SyncResult(success=True, detail=""),
        )

    def test_blueprint_no_op_response_marks_result(self, mock_client):
        """When client returns ``_no_op: True``, SaveResult.noop is True."""
        mock_client.save_blueprint.return_value = ApiResponse(
            200, json.dumps({"_no_op": True, "id": "ver-1"})
        )
        mock_client.token = "tok"
        mock_client.project_id = "proj"
        mock_client.org_id = "org"
        writer = ArtifactWriter(mock_client)

        result = writer.save("blueprint", "bp-1", "# Unchanged")

        assert result.success is True
        assert result.noop is True
        assert "no-op" in result.detail.lower()

    def test_blueprint_normal_write_noop_false(self, mock_client):
        """A normal POST response without _no_op leaves noop=False."""
        mock_client.save_blueprint.return_value = ApiResponse(
            200, json.dumps({"ok": True, "id": "ver-1"})
        )
        mock_client.token = "tok"
        mock_client.project_id = "proj"
        mock_client.org_id = "org"
        writer = ArtifactWriter(mock_client)

        result = writer.save("blueprint", "bp-1", "# Changed")

        assert result.success is True
        assert result.noop is False

    def test_failed_response_noop_false(self, mock_client):
        """A non-OK response can never be a no-op."""
        mock_client.save_blueprint.return_value = ApiResponse(
            500,
            json.dumps({"_no_op": True}),  # pathological — defense in depth
        )
        writer = ArtifactWriter(mock_client)

        result = writer.save("blueprint", "bp-1", "# X")
        assert result.success is False
        assert result.noop is False

    def test_malformed_json_response_noop_false(self, mock_client):
        """Non-JSON body doesn't crash detection — defaults to not-a-noop."""
        mock_client.save_blueprint.return_value = ApiResponse(200, "not json")
        mock_client.token = "tok"
        mock_client.project_id = "proj"
        mock_client.org_id = "org"
        writer = ArtifactWriter(mock_client)

        result = writer.save("blueprint", "bp-1", "# X")
        assert result.success is True
        assert result.noop is False

    def test_collab_sync_warning_preserves_noop_detail(self, mock_client, monkeypatch):
        """A collab sync warning must not erase the no-op marker in detail.

        Regression guard: previously _sync_collab unconditionally
        overwrote ``result.detail``, which would mask the no-op signal
        whenever the editor sync layer had any hiccup.
        """
        from collab_sync import SyncResult

        monkeypatch.setattr(
            "artifact_writer.sync_to_editor",
            lambda **_: SyncResult(success=False, detail="boom"),
        )
        mock_client.save_blueprint.return_value = ApiResponse(
            200, json.dumps({"_no_op": True, "id": "ver-1"})
        )
        mock_client.token = "tok"
        mock_client.project_id = "proj"
        mock_client.org_id = "org"
        writer = ArtifactWriter(mock_client)

        result = writer.save("blueprint", "bp-1", "# Unchanged")

        assert result.noop is True
        assert "no-op" in result.detail.lower()
        assert "SYNC_WARNING" in result.detail


class TestWorkOrderSave:
    """``_save_work_order`` issues a description PATCH first, then a
    single envelope op (per non-description field) when applicable.
    The ``update_work_order`` composite was removed in v0.35.3."""

    def test_description_only_routes_to_description_patch(self, mock_client):
        """Plain markdown save with no field kwargs → single PATCH
        through ``update_work_order_description`` and no envelope op."""
        mock_client.update_work_order_description.return_value = ApiResponse(
            200, '{"id": "wo-789"}'
        )
        writer = ArtifactWriter(mock_client)

        result = writer.save("work_order", "wo-789", "# Description")

        mock_client.update_work_order_description.assert_called_once_with(
            "wo-789",
            "# Description",
            save_source="UserEdit",
            agent_name=None,
        )
        mock_client.update_work_orders.assert_not_called()
        assert result.success is True
        assert result.artifact_type == "work_order"
        assert result.status_code == 200

    def test_description_plus_status_issues_patch_then_envelope(
        self, mock_client
    ):
        """Mixed save → description PATCH first, then a single envelope
        op with one ``UpdateStatus`` operation."""
        mock_client.update_work_order_description.return_value = ApiResponse(
            200, '{"ok": true}'
        )
        mock_client.update_work_orders.return_value = ApiResponse(
            200, '{"results": []}'
        )
        # _build_work_order_operation is a real method on the spec'd
        # mock; stub it to a passthrough so we can inspect the ops.
        mock_client._build_work_order_operation.side_effect = (
            lambda op_type, patch, target: {
                "operation_type": getattr(op_type, "value", op_type),
                "patch": patch,
                "target": target,
            }
        )
        writer = ArtifactWriter(mock_client)

        result = writer.save(
            "work_order", "wo-789", "# Description", status="in_progress"
        )

        mock_client.update_work_order_description.assert_called_once()
        mock_client.update_work_orders.assert_called_once()
        ops_arg = mock_client.update_work_orders.call_args[0][0]
        assert len(ops_arg) == 1
        assert ops_arg[0]["patch"] == {"status": "in_progress"}
        assert ops_arg[0]["target"] == {"work_order_id": "wo-789"}
        assert result.success is True

    def test_save_source_and_agent_name_forwarded(self, mock_client):
        """AgentEdit / agent_name kwargs flow through to the
        description PATCH so server-side audit tagging is correct."""
        mock_client.update_work_order_description.return_value = ApiResponse(
            200, "{}"
        )
        writer = ArtifactWriter(mock_client)

        writer.save(
            "work_order",
            "wo-1",
            "# Content",
            save_source="AgentEdit",
            agent_name="cursor",
        )

        mock_client.update_work_order_description.assert_called_once_with(
            "wo-1",
            "# Content",
            save_source="AgentEdit",
            agent_name="cursor",
        )

    def test_field_only_save_skips_description_patch(self, mock_client):
        """Empty markdown + field kwargs through ``_save_work_order``
        directly → only the envelope op fires; the description
        endpoint is not called. The public ``save`` API rejects
        empty markdown for work orders, so callers needing this
        path call the private helper directly."""
        mock_client.update_work_orders.return_value = ApiResponse(200, "{}")
        mock_client._build_work_order_operation.side_effect = (
            lambda op_type, patch, target: {
                "operation_type": getattr(op_type, "value", op_type),
                "patch": patch,
                "target": target,
            }
        )
        writer = ArtifactWriter(mock_client)

        result = writer._save_work_order("wo-1", "   ", status="completed")

        mock_client.update_work_order_description.assert_not_called()
        mock_client.update_work_orders.assert_called_once()
        ops_arg = mock_client.update_work_orders.call_args[0][0]
        assert ops_arg[0]["patch"] == {"status": "completed"}
        assert result.success is True

    def test_no_description_endpoint_raises(self):
        """If the client lacks ``update_work_order_description``
        the writer refuses rather than silently dropping the write."""
        client = MagicMock()
        del client.update_work_order_description
        writer = ArtifactWriter(client)

        with pytest.raises(
            ValueError,
            match=(
                "Cannot save work orders: client has no "
                "update_work_order_description method"
            ),
        ):
            writer.save("work_order", "wo-1", "# Desc")

    def test_description_patch_error_short_circuits(self, mock_client):
        """A failed description PATCH must NOT fall through to the
        envelope ops — we never want a "fields updated, description
        silently unchanged" state on the server."""
        mock_client.update_work_order_description.return_value = ApiResponse(
            422, '{"error": "bad"}'
        )
        writer = ArtifactWriter(mock_client)

        result = writer.save(
            "work_order", "wo-1", "# Desc", status="in_progress"
        )

        mock_client.update_work_orders.assert_not_called()
        assert result.success is False
        assert result.status_code == 422

    def test_envelope_failure_after_successful_patch_surfaces(
        self, mock_client
    ):
        """Description PATCH ok but envelope ops fail → SaveResult
        flags failure with detail naming both legs."""
        mock_client.update_work_order_description.return_value = ApiResponse(
            200, "{}"
        )
        mock_client.update_work_orders.return_value = ApiResponse(
            500, '{"error": "internal"}'
        )
        mock_client._build_work_order_operation.side_effect = (
            lambda op_type, patch, target: {
                "operation_type": getattr(op_type, "value", op_type),
                "patch": patch,
                "target": target,
            }
        )
        writer = ArtifactWriter(mock_client)

        result = writer.save(
            "work_order", "wo-1", "# Desc", status="in_progress"
        )

        assert result.success is False
        assert result.status_code == 500
        assert "description PATCH succeeded" in result.detail
        assert "envelope ops failed" in result.detail

    def test_all_envelope_field_kwargs_route_correctly(self, mock_client):
        """Every kwarg in the per-field setter set turns into exactly
        one envelope op with the expected operation_type."""
        mock_client.update_work_order_description.return_value = ApiResponse(
            200, "{}"
        )
        mock_client.update_work_orders.return_value = ApiResponse(200, "{}")
        mock_client._build_work_order_operation.side_effect = (
            lambda op_type, patch, target: {
                "operation_type": getattr(op_type, "value", op_type),
                "patch": patch,
                "target": target,
            }
        )
        writer = ArtifactWriter(mock_client)

        writer.save(
            "work_order",
            "wo-1",
            "# Desc",
            title="New Title",
            status="ready",
            wo_type="build",
            parent_id="parent-uuid",
            blueprint_id="bp-uuid",
            phase_id="phase-uuid",
            assignee_id="user-uuid",
        )

        ops = mock_client.update_work_orders.call_args[0][0]
        op_types = {op["operation_type"] for op in ops}
        assert op_types == {
            "UpdateTitle",
            "UpdateStatus",
            "SetType",
            "SetParent",
            "LinkBlueprints",
            "SetPhase",
            "SetAssignee",
        }
        assert len(ops) == 7
        title_op = next(o for o in ops if o["operation_type"] == "UpdateTitle")
        assert title_op["patch"] == {"title": "New Title"}

    def test_unknown_kwargs_are_logged_and_dropped(self, mock_client, caplog):
        mock_client.update_work_order_description.return_value = ApiResponse(
            200, "{}"
        )
        writer = ArtifactWriter(mock_client)

        with caplog.at_level("WARNING"):
            writer.save(
                "work_order",
                "wo-1",
                "# Desc",
                phase_number=2,
                implementation_plan={"files": []},
                assignee_name_or_email="dev@example.com",
            )

        warnings = " ".join(r.message for r in caplog.records)
        assert "phase_number" in warnings
        assert "implementation_plan" in warnings
        assert "assignee_name_or_email" in warnings
        mock_client.update_work_orders.assert_not_called()

    def test_actor_id_and_actor_forwarded_to_envelope(self, mock_client):
        mock_client.update_work_order_description.return_value = ApiResponse(
            200, "{}"
        )
        mock_client.update_work_orders.return_value = ApiResponse(200, "{}")
        mock_client._build_work_order_operation.side_effect = (
            lambda op_type, patch, target: {
                "operation_type": getattr(op_type, "value", op_type),
                "patch": patch,
                "target": target,
            }
        )
        writer = ArtifactWriter(mock_client)

        writer.save(
            "work_order",
            "wo-1",
            "# Desc",
            status="ready",
            actor_id="actor-uuid",
            actor={"actor_type": "User", "actor_id": "actor-uuid"},
        )

        kwargs = mock_client.update_work_orders.call_args.kwargs
        assert kwargs["actor_id"] == "actor-uuid"
        assert kwargs["actor"] == {
            "actor_type": "User",
            "actor_id": "actor-uuid",
        }

    def test_empty_markdown_and_no_kwargs_returns_failure(self, mock_client):
        """Pathological caller path: empty content and no fields →
        failure with a clear detail rather than a silent 'noop'."""
        writer = ArtifactWriter(mock_client)

        # ArtifactWriter.save raises ValueError before reaching
        # _save_work_order on empty markdown for non-feature types,
        # so call _save_work_order directly to pin the inner branch.
        result = writer._save_work_order("wo-1", "")
        assert result.success is False
        assert "No write performed" in result.detail
        mock_client.update_work_order_description.assert_not_called()
        mock_client.update_work_orders.assert_not_called()


class TestFeatureSave:
    def test_delegates_to_create_feature(self, mock_client):
        mock_client.create_feature.return_value = ApiResponse(
            200,
            '{"id": "f-1", "requirements_document_id": "doc-1"}',
        )
        mock_client.save_requirement.return_value = ApiResponse(200, '{"ok": true}')
        writer = ArtifactWriter(mock_client)
        result = writer.save("feature", "", "# Feature", title="Auth System")
        mock_client.create_feature.assert_called_once_with("Auth System", None)
        assert result.success is True
        assert result.artifact_type == "feature"

    def test_passes_parent_id(self, mock_client):
        mock_client.create_feature.return_value = ApiResponse(
            200,
            '{"id": "f-2", "requirements_document_id": "doc-2"}',
        )
        mock_client.save_requirement.return_value = ApiResponse(200, '{"ok": true}')
        writer = ArtifactWriter(mock_client)
        writer.save(
            "feature",
            "",
            "# Feature",
            title="Sub-Feature",
            parent_id="parent-1",
        )
        mock_client.create_feature.assert_called_once_with("Sub-Feature", "parent-1")

    def test_failure_captures_detail(self, mock_client):
        mock_client.create_feature.return_value = ApiResponse(
            400,
            '{"error": "duplicate"}',
        )
        writer = ArtifactWriter(mock_client)
        result = writer.save("feature", "", "# F", title="Dup")
        assert result.success is False
        assert result.status_code == 400
        assert "duplicate" in result.detail

    def test_empty_markdown_allowed(self, mock_client):
        mock_client.create_feature.return_value = ApiResponse(200, '{"id": "f-3"}')
        writer = ArtifactWriter(mock_client)
        result = writer.save("feature", "", "", title="No Content Feature")
        assert result.success is True

    def test_markdown_saved_to_requirement_doc(self, mock_client):
        mock_client.create_feature.return_value = ApiResponse(
            200,
            '{"id": "f-4", "requirements_document_id": "req-doc-1"}',
        )
        mock_client.save_requirement.return_value = ApiResponse(200, '{"ok": true}')
        writer = ArtifactWriter(mock_client)
        result = writer.save("feature", "", "# Feature Content", title="With Body")
        assert result.success is True
        mock_client.save_requirement.assert_called_once_with(
            "req-doc-1",
            version_id=None,
            markdown="# Feature Content",
            verify=True,
        )

    def test_fallback_lookup_when_no_doc_id_in_response(self, mock_client):
        mock_client.create_feature.return_value = ApiResponse(200, '{"id": "f-5"}')
        mock_client.list_requirements_tree.return_value = ApiResponse(
            200,
            json.dumps(
                {
                    "feature_requirements": [
                        {
                            "title": "Lookup Feature",
                            "requirements_document_id": "req-found",
                        }
                    ],
                    "overview_documents": [],
                }
            ),
        )
        mock_client.save_requirement.return_value = ApiResponse(200, '{"ok": true}')
        writer = ArtifactWriter(mock_client)
        result = writer.save(
            "feature",
            "",
            "# Content",
            title="Lookup Feature",
        )
        assert result.success is True
        mock_client.list_requirements_tree.assert_called_once()
        mock_client.save_requirement.assert_called_once_with(
            "req-found",
            version_id=None,
            markdown="# Content",
            verify=True,
        )


class TestArtifactSave:
    def test_text_upload(self, mock_client):
        mock_client.upload_text_artifact.return_value = ApiResponse(
            200,
            '{"artifact_id": "art-1"}',
        )
        writer = ArtifactWriter(mock_client)
        result = writer.save("artifact", "", "Report content", name="report.txt")
        mock_client.upload_text_artifact.assert_called_once()
        assert result.success is True
        assert result.artifact_type == "artifact"
        assert result.artifact_id == "art-1"

    def test_file_upload(self, mock_client, tmp_path):
        test_file = tmp_path / "diagram.png"
        test_file.write_bytes(b"fake png")
        mock_client.upload_artifact.return_value = ApiResponse(
            200,
            '{"artifact_id": "art-2"}',
        )
        writer = ArtifactWriter(mock_client)
        result = writer.save(
            "artifact",
            "",
            "",
            file_path=str(test_file),
            name="arch.png",
        )
        mock_client.upload_artifact.assert_called_once()
        assert result.success is True

    def test_no_content_no_file_raises(self, mock_client):
        writer = ArtifactWriter(mock_client)
        with pytest.raises(ValueError, match="file_path or content"):
            writer.save("artifact", "", "")

    def test_uses_title_as_fallback_name(self, mock_client):
        mock_client.upload_text_artifact.return_value = ApiResponse(
            200,
            '{"artifact_id": "art-3"}',
        )
        writer = ArtifactWriter(mock_client)
        writer.save("artifact", "", "content", title="my-report.txt")
        call_args = mock_client.upload_text_artifact.call_args
        assert call_args[0][0] == "my-report.txt"

    def test_parent_folder_id_passed(self, mock_client):
        mock_client.upload_text_artifact.return_value = ApiResponse(
            200,
            '{"artifact_id": "art-4"}',
        )
        writer = ArtifactWriter(mock_client)
        writer.save(
            "artifact",
            "",
            "content",
            name="f.txt",
            parent_folder_id="fold-1",
        )
        call_args = mock_client.upload_text_artifact.call_args
        assert call_args[1]["parent_folder_id"] == "fold-1"


class TestCollabSync:
    def test_sync_reads_public_properties(self, mock_client):
        mock_client.save_requirement.return_value = ApiResponse(200, '{"ok": true}')
        mock_client.project_id = "proj-1"
        mock_client.token = "tok-1"
        mock_client.org_id = "org-1"
        writer = ArtifactWriter(mock_client)

        writer.save("requirement", "doc-1", "# Content")

        mock_client.save_requirement.assert_called_once()

    def test_sync_skipped_when_no_project_id(self, mock_client, _no_collab_sync):
        mock_client.save_requirement.return_value = ApiResponse(200, '{"ok": true}')
        mock_client.project_id = ""
        mock_client.token = "tok"
        mock_client.org_id = "org"
        writer = ArtifactWriter(mock_client)

        result = writer.save("requirement", "doc-1", "# Content")
        assert result.success is True
        _no_collab_sync.assert_not_called()

    def test_sync_skipped_when_no_token(self, mock_client, _no_collab_sync):
        mock_client.save_requirement.return_value = ApiResponse(200, '{"ok": true}')
        mock_client.project_id = "proj"
        mock_client.token = ""
        mock_client.org_id = "org"
        writer = ArtifactWriter(mock_client)

        result = writer.save("requirement", "doc-1", "# Content")
        assert result.success is True
        _no_collab_sync.assert_not_called()

    def test_sync_collab_public_method_success(self, mock_client, _no_collab_sync):
        mock_client.project_id = "proj-1"
        mock_client.token = "tok-1"
        mock_client.org_id = "org-1"
        writer = ArtifactWriter(mock_client)

        warning = writer.sync_collab("doc-1", "# Content", "requirement")
        assert warning == ""

    def test_sync_collab_public_method_no_token(self, mock_client, _no_collab_sync):
        mock_client.project_id = "proj-1"
        mock_client.token = ""
        mock_client.org_id = "org-1"
        writer = ArtifactWriter(mock_client)

        warning = writer.sync_collab("doc-1", "# Content", "requirement")
        assert "no token" in warning
        _no_collab_sync.assert_not_called()


class TestValidation:
    def test_empty_markdown_raises(self, mock_client):
        writer = ArtifactWriter(mock_client)
        with pytest.raises(ValueError, match="Empty markdown"):
            writer.save("requirement", "doc-1", "")

    def test_whitespace_markdown_raises(self, mock_client):
        writer = ArtifactWriter(mock_client)
        with pytest.raises(ValueError, match="Empty markdown"):
            writer.save("blueprint", "bp-1", "   \n  ")

    def test_unknown_type_raises(self, mock_client):
        writer = ArtifactWriter(mock_client)
        with pytest.raises(ValueError, match="Unknown artifact type"):
            writer.save("imaginary", "f-1", "# Content")


class TestValidationIntegration:
    def test_validate_false_skips_validation(self, mock_client):
        mock_client.save_requirement.return_value = ApiResponse(200, "{}")
        writer = ArtifactWriter(mock_client, validate=False)
        result = writer.save("requirement", "doc-1", "Just a paragraph.")
        assert result.success is True
        assert result.validation is None

    def test_validate_true_blocks_on_warnings(self, mock_client):
        writer = ArtifactWriter(mock_client, validate=True)
        result = writer.save("requirement", "doc-1", "Just a paragraph.")
        assert result.success is False
        assert result.validation is not None
        assert result.validation.has_warnings
        assert "Validation blocked" in result.detail
        mock_client.save_requirement.assert_not_called()

    def test_validate_true_allows_clean_content(self, mock_client):
        mock_client.save_blueprint.return_value = ApiResponse(200, "{}")
        clean_bp = (
            "## Solution Design\n\nArchitecture overview.\n\n"
            "### Data Model\n\n#### `User` Table\n\n"
            "| Column | Type |\n|--------|------|\n| id | UUID |\n\n"
            "### API Implementation\n\n"
            "#### `GET /api/users`\n\nReturns users.\n"
        )
        writer = ArtifactWriter(mock_client, validate=True)
        result = writer.save("blueprint", "bp-1", clean_bp)
        assert result.success is True
        mock_client.save_blueprint.assert_called_once()

    def test_validate_true_work_order_with_title(self, mock_client):
        writer = ArtifactWriter(mock_client, validate=True)
        result = writer.save(
            "work_order",
            "wo-1",
            "## Summary\n\nDo X.\n\n## In Scope\n\n- A\n\n"
            "## Out of Scope\n\n- B\n\n## Objective\n\nDo X.\n\n"
            "## Scope\n\nFiles.\n\n## Acceptance Criteria\n\n- Done.\n\n"
            "## Dependencies\n\n- None.\n\n## Requirements\n\n"
            "REQ-A-001: X\n\n## Blueprints\n\n- Blueprint A\n",
            title="Add email validation and password checking",
        )
        assert result.success is False
        assert result.validation is not None
        rules = {w.rule for w in result.validation.warnings}
        assert "SINGLE_RESPONSIBILITY_TITLE" in rules

    def test_validate_result_attached_on_success(self, mock_client):
        mock_client.save_requirement.return_value = ApiResponse(200, "{}")
        writer = ArtifactWriter(mock_client, validate=False)
        result = writer.save("requirement", "doc-1", "# Content")
        assert result.validation is None


class TestSystemDiagramSave:
    def test_create_only(self, mock_client):
        mock_client.create_system_diagram.return_value = ApiResponse(
            200,
            '{"blueprint_id": "bp-1", "title": "Arch"}',
        )
        writer = ArtifactWriter(mock_client)
        result = writer.save(
            "system_diagram",
            "",
            "",
            title="Arch",
            diagram_skeleton="```mermaid\ngraph LR\n    A --> B\n```",
        )
        mock_client.create_system_diagram.assert_called_once_with(
            "Arch",
            "```mermaid\ngraph LR\n    A --> B\n```",
            "",
        )
        assert result.success is True
        assert result.artifact_id == "bp-1"

    def test_create_then_populate(self, mock_client):
        mock_client.create_system_diagram.return_value = ApiResponse(
            200,
            '{"blueprint_id": "bp-1", "title": "Arch"}',
        )
        mock_client.save_blueprint.return_value = ApiResponse(200, '{"ok": true}')
        mock_client.project_id = ""
        mock_client.token = ""
        writer = ArtifactWriter(mock_client)
        result = writer.save(
            "system_diagram",
            "",
            "# Full Content\n\nDetails here.",
            title="Arch",
            diagram_skeleton="```mermaid\ngraph LR\n```",
        )
        mock_client.create_system_diagram.assert_called_once()
        mock_client.save_blueprint.assert_called_once_with(
            "bp-1", "# Full Content\n\nDetails here.", verify=True
        )
        assert result.success is True

    def test_missing_title_raises(self, mock_client):
        writer = ArtifactWriter(mock_client)
        with pytest.raises(ValueError, match="title"):
            writer.save(
                "system_diagram",
                "",
                "",
                diagram_skeleton="```mermaid\ngraph LR\n```",
            )

    def test_missing_skeleton_raises(self, mock_client):
        writer = ArtifactWriter(mock_client)
        with pytest.raises(ValueError, match="diagram_skeleton"):
            writer.save("system_diagram", "", "", title="Arch")

    def test_create_failure_returns_error(self, mock_client):
        mock_client.create_system_diagram.return_value = ApiResponse(
            400,
            '{"error": "bad request"}',
        )
        writer = ArtifactWriter(mock_client)
        result = writer.save(
            "system_diagram",
            "",
            "",
            title="Bad",
            diagram_skeleton="```mermaid\ngraph LR\n```",
        )
        assert result.success is False
        assert result.status_code == 400


class TestBlueprintSummaryValidation:
    """WI-7: validate=True with validation_type='blueprint_summary' uses relaxed rules."""

    def test_summary_passes_relaxed_validation(self, mock_client):
        mock_client.save_blueprint.return_value = ApiResponse(200, '{"ok": true}')
        writer = ArtifactWriter(mock_client, validate=True)

        md = (
            "# Feature Group\n\n## Overview\n\n"
            "Roll-up summary covering auth, sessions, and tokens.\n\n"
            "## Child Features\n\n- Auth\n- Session\n- Token\n"
        )
        result = writer.save(
            "blueprint",
            "bp-1",
            md,
            validation_type="blueprint_summary",
        )
        assert result.success is True

    def test_summary_blocks_on_too_short(self, mock_client):
        writer = ArtifactWriter(mock_client, validate=True)

        result = writer.save(
            "blueprint",
            "bp-1",
            "# Short\n",
            validation_type="blueprint_summary",
        )
        assert result.success is False
        assert "Validation blocked" in result.detail

    def test_full_validation_blocks_missing_solution_design(self, mock_client):
        writer = ArtifactWriter(mock_client, validate=True)

        md = (
            "# Feature Group\n\n## Overview\n\n"
            "A roll-up that has no Solution Design section.\n\n"
            "## Child Features\n\n- Auth\n- Session\n"
        )
        result = writer.save("blueprint", "bp-1", md)
        assert result.success is False
        assert "Validation blocked" in result.detail
