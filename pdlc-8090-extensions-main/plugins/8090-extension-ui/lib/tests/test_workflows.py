#!/usr/bin/env python3
"""Tests for workflows.py composition layer."""

import json
from unittest.mock import MagicMock

import pytest

from api_client_8090 import ApiResponse, SoftwareFactoryClient
from workflows import (
    ArtifactPayload,
    PushConfig,
    PushResult,
    pull_work_order_context,
    push_artifacts,
    run_preflight_check,
)


@pytest.fixture
def mock_client():
    return MagicMock(spec=SoftwareFactoryClient)


def _clean_blueprint_md() -> str:
    return (
        "## Solution Design\n\nArchitecture.\n\n"
        "### Data Model\n\n#### `User` Table\n\n"
        "| Column | Type |\n|--------|------|\n| id | UUID |\n\n"
        "### API Implementation\n\n"
        "#### `GET /api/users`\n\nReturns users.\n"
    )


def _api(body: dict | list | str, status: int = 200) -> ApiResponse:
    if isinstance(body, str):
        return ApiResponse(status, body)
    return ApiResponse(status, json.dumps(body))


def _grouped_wos(items: list[dict]) -> ApiResponse:
    return _api({"groups": [{"group_key": "backlog", "items": items}]})


def _wo_item(work_order_id: str = "wo-1", number: int = 42, title: str = "Fix login"):
    return {
        "id": work_order_id,
        "work_order_number": number,
        "title": title,
        "status": "backlog",
    }


class TestPullWorkOrderContext:
    def test_work_order_url_with_uuid_resolves_by_uuid(self, mock_client):
        work_order_id = "123e4567-e89b-12d3-a456-426614174000"
        mock_client.get_work_order.return_value = _api(
            {"id": work_order_id, "work_order_number": 42, "title": "Fix login"}
        )
        mock_client.get_work_order_detail.return_value = _api(
            {
                "id": work_order_id,
                "work_order_number": 42,
                "title": "Fix login",
                "linked_contexts": [],
            }
        )

        result = pull_work_order_context(
            mock_client,
            f"https://factory.8090.ai/project/proj/planner/work-orders/{work_order_id}",
        )

        assert result.work_order["id"] == work_order_id
        mock_client.get_work_order.assert_called_once_with(work_order_id)
        mock_client.list_work_orders_grouped.assert_not_called()

    def test_exact_work_order_number_loads_requirements_before_blueprints(
        self, mock_client
    ):
        mock_client.list_work_orders_grouped.return_value = _grouped_wos([_wo_item()])
        mock_client.get_work_order_detail.return_value = _api(
            {
                "id": "wo-1",
                "work_order_number": 42,
                "title": "Fix login",
                "status": "backlog",
                "description_markdown": "Implement the login fix.",
                "linked_contexts": [
                    {
                        "context_type": "requirement",
                        "context_entity_id": "req-1",
                        "context_entity_title": "Login requirement",
                    },
                    {
                        "context_type": "blueprint",
                        "context_entity_id": "bp-1",
                        "context_entity_title": "Login blueprint",
                    },
                ],
            }
        )
        mock_client.get_requirement.return_value = _api(
            {
                "id": "req-1",
                "title": "Login requirement",
                "content_markdown": "Line 1\nLine 2\nLine 3\nLine 4\nLine 5\nLine 6\nLine 7\nLine 8\nLine 9\nLine 10",
            }
        )
        mock_client.get_blueprint.return_value = _api(
            {
                "id": "bp-1",
                "title": "Login blueprint",
                "content_markdown": "## Design\n\nUse existing auth flow.\n\n### Contract\n\nInput.\n\n### Traceability\n\nREQ-1.",
            }
        )

        result = pull_work_order_context(mock_client, "WO-42")

        assert result.work_order["id"] == "wo-1"
        assert [source.source_type for source in result.sources] == [
            "requirement",
            "blueprint",
            "work_order",
        ]
        method_names = [call[0] for call in mock_client.method_calls]
        assert method_names.index("get_requirement") < method_names.index(
            "get_blueprint"
        )
        mock_client.get_work_order_detail.assert_called_once_with("wo-1")

    def test_ambiguous_description_match_raises(self, mock_client):
        mock_client.list_work_orders_grouped.return_value = _grouped_wos(
            [
                _wo_item("wo-1", 41, "Fix login button"),
                _wo_item("wo-2", 42, "Fix login redirect"),
            ]
        )

        with pytest.raises(ValueError, match="Ambiguous Work Order reference"):
            pull_work_order_context(mock_client, "login")

    def test_failed_requirement_read_is_blocking_gap(self, mock_client):
        mock_client.list_work_orders_grouped.return_value = _grouped_wos([_wo_item()])
        mock_client.get_work_order_detail.return_value = _api(
            {
                "id": "wo-1",
                "work_order_number": 42,
                "title": "Fix login",
                "linked_contexts": [
                    {
                        "context_type": "requirement",
                        "context_entity_id": "req-missing",
                        "context_entity_title": "Missing requirement",
                    }
                ],
            }
        )
        mock_client.get_requirement.return_value = _api({"error": "missing"}, status=404)

        result = pull_work_order_context(mock_client, "WO-42")

        assert any(
            "Failed to read requirement req-missing" in gap
            for gap in result.blocking_gaps
        )

    def test_missing_linked_context_ids_are_blocking_without_api_reads(
        self, mock_client
    ):
        mock_client.list_work_orders_grouped.return_value = _grouped_wos([_wo_item()])
        mock_client.get_work_order_detail.return_value = _api(
            {
                "id": "wo-1",
                "work_order_number": 42,
                "title": "Fix login",
                "linked_contexts": [
                    {
                        "context_type": "requirement",
                        "context_entity_title": "Missing requirement id",
                    },
                    {
                        "context_type": "blueprint",
                        "context_entity_title": "Missing blueprint id",
                    },
                    {
                        "context_type": "artifact",
                        "context_entity_title": "Missing artifact id",
                    },
                ],
            }
        )

        result = pull_work_order_context(mock_client, "WO-42")

        assert [(source.source_type, source.quality) for source in result.sources] == [
            ("requirement", "missing"),
            ("blueprint", "missing"),
            ("work_order", "missing"),
            ("artifact", "missing"),
        ]
        assert any("Missing requirement linked context id" in gap for gap in result.blocking_gaps)
        assert any("Missing blueprint linked context id" in gap for gap in result.blocking_gaps)
        assert any("Missing artifact linked context id" in gap for gap in result.blocking_gaps)
        mock_client.get_requirement.assert_not_called()
        mock_client.get_blueprint.assert_not_called()
        mock_client.get_artifact.assert_not_called()
        mock_client.download_artifact.assert_not_called()

    def test_text_artifact_is_loaded_after_work_order(self, mock_client):
        mock_client.list_work_orders_grouped.return_value = _grouped_wos([_wo_item()])
        mock_client.get_work_order_detail.return_value = _api(
            {
                "id": "wo-1",
                "work_order_number": 42,
                "title": "Fix login",
                "description_markdown": "Implement the login fix.",
                "linked_contexts": [
                    {
                        "context_type": "artifact",
                        "context_entity_id": "art-1",
                        "context_entity_title": "Trace notes",
                        "file_type": "text/markdown",
                        "supported_by_agent": True,
                    }
                ],
            }
        )
        mock_client.get_artifact.return_value = _api(
            {"id": "art-1", "name": "Trace notes", "file_type": "text/markdown"}
        )
        mock_client.download_artifact.return_value = _api("# Trace\n\nDetails.")

        result = pull_work_order_context(mock_client, "WO-42")

        assert [source.source_type for source in result.sources] == [
            "work_order",
            "artifact",
        ]
        assert result.sources[-1].source_id == "art-1"

    def test_unreadable_artifact_is_reported_without_download(self, mock_client):
        mock_client.list_work_orders_grouped.return_value = _grouped_wos([_wo_item()])
        mock_client.get_work_order_detail.return_value = _api(
            {
                "id": "wo-1",
                "work_order_number": 42,
                "title": "Fix login",
                "linked_contexts": [
                    {
                        "context_type": "artifact",
                        "context_entity_id": "art-pdf",
                        "context_entity_title": "Design PDF",
                        "file_type": "application/pdf",
                        "supported_by_agent": False,
                    }
                ],
            }
        )
        mock_client.get_artifact.return_value = _api(
            {
                "id": "art-pdf",
                "name": "Design PDF",
                "file_type": "application/pdf",
                "supported_by_agent": False,
            }
        )

        result = pull_work_order_context(mock_client, "WO-42")

        assert result.sources[-1].source_type == "artifact"
        assert result.sources[-1].quality == "unreadable"
        assert result.sources[-1].blocking_gaps == []
        mock_client.download_artifact.assert_not_called()

    def test_scaffolded_requirement_blocks_implementation(self, mock_client):
        mock_client.list_work_orders_grouped.return_value = _grouped_wos([_wo_item()])
        mock_client.get_work_order_detail.return_value = _api(
            {
                "id": "wo-1",
                "work_order_number": 42,
                "title": "Fix login",
                "linked_contexts": [
                    {
                        "context_type": "requirement",
                        "context_entity_id": "req-1",
                        "context_entity_title": "Login requirement",
                    }
                ],
            }
        )
        mock_client.get_requirement.return_value = _api(
            {
                "id": "req-1",
                "title": "Login requirement",
                "content_markdown": "REQ-XXX-001\n[role]\n[perform action]",
            }
        )

        result = pull_work_order_context(mock_client, "WO-42")

        assert result.sources[0].quality == "scaffolded"
        assert any("Requirement req-1 is scaffolded" in gap for gap in result.blocking_gaps)

    def test_unresolved_blueprint_mention_is_blocking_gap(self, mock_client):
        mock_client.list_work_orders_grouped.return_value = _grouped_wos([_wo_item()])
        mock_client.get_work_order_detail.return_value = _api(
            {
                "id": "wo-1",
                "work_order_number": 42,
                "title": "Fix login",
                "linked_contexts": [
                    {
                        "context_type": "blueprint",
                        "context_entity_id": "bp-1",
                        "context_entity_title": "Login blueprint",
                    }
                ],
            }
        )
        mock_client.get_blueprint.return_value = _api(
            {
                "id": "bp-1",
                "title": "Login blueprint",
                "content_markdown": "## Design\n\nUse @SharedAuth for token flow.\n\n### Contract\n\nInput.",
            }
        )
        mock_client.list_blueprints.return_value = _api({"items": []})

        result = pull_work_order_context(mock_client, "WO-42")

        assert any(
            "Unresolved Blueprint mention @SharedAuth" in gap
            for gap in result.blocking_gaps
        )


class TestPushArtifacts:
    def test_successful_push(self, mock_client, tmp_path):
        mock_client.save_blueprint.return_value = ApiResponse(200, "{}")
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=True,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="Test BP",
                markdown="# Blueprint",
                current_content="# Old Blueprint",
            ),
        ]

        result = push_artifacts(config, artifacts)

        assert result.success is True
        assert len(result.save_results) == 1
        assert result.save_results[0].success is True
        assert len(result.snapshots) == 1
        assert not result.blocked_by_validation

    def test_validation_blocks_push(self, mock_client, tmp_path):
        config = PushConfig(
            client=mock_client,
            validate=True,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="requirement",
                artifact_id="req-1",
                title="Bad Req",
                markdown="Just a paragraph with no structure.",
            ),
        ]

        result = push_artifacts(config, artifacts)

        assert result.success is False
        assert result.blocked_by_validation is True
        assert len(result.save_results) == 0
        assert "req-1" in result.validation_results
        mock_client.save_requirement.assert_not_called()

    def test_validation_allows_clean_content(self, mock_client, tmp_path):
        mock_client.save_blueprint.return_value = ApiResponse(200, "{}")
        config = PushConfig(
            client=mock_client,
            validate=True,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="Clean BP",
                markdown=_clean_blueprint_md(),
            ),
        ]

        result = push_artifacts(config, artifacts)

        assert result.success is True
        assert not result.blocked_by_validation

    def test_snapshot_captures_current_content(self, mock_client, tmp_path):
        mock_client.save_blueprint.return_value = ApiResponse(200, "{}")
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=True,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="Snap BP",
                markdown="# New content",
                current_content="# Original content",
            ),
        ]

        result = push_artifacts(config, artifacts)

        assert len(result.snapshots) == 1
        snapshot_text = result.snapshots[0].file_path.read_text()
        assert "Original content" in snapshot_text

    def test_snapshot_fetches_blueprint_content_markdown(self, mock_client, tmp_path):
        """When current_content is empty, fetch blueprint via GET and read content_markdown (v0.31.0)."""
        mock_client.save_blueprint.return_value = ApiResponse(200, "{}")
        mock_client.get_blueprint.return_value = ApiResponse(
            200, '{"content_markdown": "# Fetched from API"}'
        )
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=True,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="Snap BP",
                markdown="# New content",
                current_content="",
            ),
        ]

        result = push_artifacts(config, artifacts)

        assert len(result.snapshots) == 1
        snapshot_text = result.snapshots[0].file_path.read_text()
        assert "Fetched from API" in snapshot_text

    def test_snapshot_falls_back_to_legacy_markdown_text(self, mock_client, tmp_path):
        """If GET returns only legacy markdown_text, snapshot should still capture it."""
        mock_client.save_blueprint.return_value = ApiResponse(200, "{}")
        mock_client.get_blueprint.return_value = ApiResponse(
            200, '{"markdown_text": "# Legacy field"}'
        )
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=True,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="Snap BP",
                markdown="# New content",
                current_content="",
            ),
        ]

        result = push_artifacts(config, artifacts)

        assert len(result.snapshots) == 1
        snapshot_text = result.snapshots[0].file_path.read_text()
        assert "Legacy field" in snapshot_text

    def test_partial_failure(self, mock_client, tmp_path):
        mock_client.save_blueprint.return_value = ApiResponse(200, "{}")
        mock_client.save_requirement.return_value = ApiResponse(422, '{"error": "bad"}')
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="Good BP",
                markdown="# BP",
            ),
            ArtifactPayload(
                artifact_type="requirement",
                artifact_id="req-1",
                title="Bad Req",
                markdown="# Req",
            ),
        ]

        result = push_artifacts(config, artifacts)

        assert result.success is False
        assert result.save_results[0].success is True
        assert result.save_results[1].success is False
        assert result.error is None  # error is on state machine, not result

    def test_work_order_number_tracked(self, mock_client, tmp_path):
        mock_client.save_blueprint.return_value = ApiResponse(200, "{}")
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="BP",
                markdown="# BP",
            ),
        ]

        result = push_artifacts(config, artifacts, work_order_number=42)

        assert result.success is True

    def test_rollback_instructions(self, mock_client, tmp_path):
        mock_client.save_blueprint.return_value = ApiResponse(200, "{}")
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=True,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="My Blueprint",
                markdown="# New",
                current_content="# Old",
            ),
        ]

        result = push_artifacts(config, artifacts)

        instructions = result.rollback_instructions
        assert "Rollback Instructions" in instructions
        assert "My Blueprint" in instructions

    def test_no_artifacts_succeeds(self, mock_client, tmp_path):
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=False,
            state_dir=tmp_path,
        )

        result = push_artifacts(config, [])

        assert result.success is True
        assert len(result.save_results) == 0


class TestValidateFlagPassthrough:
    def test_validate_flag_forwarded_to_artifact_writer(self, mock_client, tmp_path):
        """PushConfig.validate must be passed to ArtifactWriter so ProseMirror
        fidelity validation runs during the push phase, not just pre-validation."""
        from unittest.mock import patch

        config = PushConfig(
            client=mock_client,
            validate=True,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="Clean BP",
                markdown=_clean_blueprint_md(),
            ),
        ]

        with (
            patch("workflows.ArtifactWriter") as MockWriter,
            patch("workflows.OperationStateTracker"),
        ):
            mock_writer_instance = MagicMock()
            mock_writer_instance.save.return_value = MagicMock(success=True)
            MockWriter.return_value = mock_writer_instance

            push_artifacts(config, artifacts)

            MockWriter.assert_called_once_with(mock_client, validate=True)

    def test_validate_false_forwarded_to_artifact_writer(self, mock_client, tmp_path):
        from unittest.mock import patch

        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="BP",
                markdown="# BP",
            ),
        ]

        with (
            patch("workflows.ArtifactWriter") as MockWriter,
            patch("workflows.OperationStateTracker"),
        ):
            mock_writer_instance = MagicMock()
            mock_writer_instance.save.return_value = MagicMock(success=True)
            MockWriter.return_value = mock_writer_instance

            push_artifacts(config, artifacts)

            MockWriter.assert_called_once_with(mock_client, validate=False)


class TestPushFeatureAndArtifact:
    def test_feature_payload_no_validation_error(self, mock_client, tmp_path):
        mock_client.create_feature.return_value = ApiResponse(201, '{"id": "f-1"}')
        config = PushConfig(
            client=mock_client,
            validate=True,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="feature",
                artifact_id="",
                title="New Feature",
                markdown="# Feature",
            ),
        ]
        result = push_artifacts(config, artifacts)
        assert not result.blocked_by_validation
        assert len(result.save_results) == 1

    def test_artifact_payload_no_validation_error(self, mock_client, tmp_path):
        mock_client.upload_text_artifact.return_value = ApiResponse(
            200,
            '{"artifact_id": "art-1"}',
        )
        config = PushConfig(
            client=mock_client,
            validate=True,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="artifact",
                artifact_id="",
                title="report.txt",
                markdown="Report content",
            ),
        ]
        result = push_artifacts(config, artifacts)
        assert not result.blocked_by_validation
        assert len(result.save_results) == 1


class TestPushComment:
    def test_push_comment_posted_on_success(self, mock_client, tmp_path):
        mock_client.update_work_order_description.return_value = ApiResponse(
            200, "{}"
        )
        mock_client.create_work_order_comment.return_value = ApiResponse(201, "{}")
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="work_order",
                artifact_id="wo-1",
                title="Fix login",
                markdown="# Fix",
                push_comment="Pushed implementation changes.",
            ),
        ]

        result = push_artifacts(config, artifacts)

        assert result.success is True
        mock_client.create_work_order_comment.assert_called_once_with(
            "wo-1",
            "Pushed implementation changes.",
        )

    def test_push_comment_not_posted_on_failure(self, mock_client, tmp_path):
        mock_client.update_work_order_description.return_value = ApiResponse(
            500, '{"error":"fail"}'
        )
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="work_order",
                artifact_id="wo-1",
                title="Fix login",
                markdown="# Fix",
                push_comment="Should not be posted.",
            ),
        ]

        push_artifacts(config, artifacts)

        mock_client.create_work_order_comment.assert_not_called()

    def test_push_comment_failure_does_not_raise(self, mock_client, tmp_path):
        mock_client.update_work_order_description.return_value = ApiResponse(
            200, "{}"
        )
        mock_client.create_work_order_comment.side_effect = RuntimeError(
            "network error"
        )
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="work_order",
                artifact_id="wo-1",
                title="Fix login",
                markdown="# Fix",
                push_comment="Will fail but should not crash.",
            ),
        ]

        result = push_artifacts(config, artifacts)

        assert result.success is True

    def test_push_comment_skipped_for_non_work_order(self, mock_client, tmp_path):
        mock_client.save_blueprint.return_value = ApiResponse(200, "{}")
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="BP",
                markdown="# BP",
                push_comment="Should be ignored for blueprints.",
            ),
        ]

        push_artifacts(config, artifacts)

        mock_client.create_work_order_comment.assert_not_called()


class TestValidateArtifactDispatch:
    def test_work_order_validation_path(self):
        from workflows import _validate_artifact

        payload = ArtifactPayload(
            artifact_type="work_order",
            artifact_id="wo-1",
            title="Add login and also fix auth",
            markdown="Just a paragraph.",
        )
        result = _validate_artifact(payload)
        assert result is not None
        rules = {w.rule for w in result.warnings}
        assert "SINGLE_RESPONSIBILITY_TITLE" in rules

    def test_unknown_type_returns_none(self):
        from workflows import _validate_artifact

        payload = ArtifactPayload(
            artifact_type="custom_thing",
            artifact_id="x-1",
            title="X",
            markdown="# X",
        )
        assert _validate_artifact(payload) is None

    def test_feature_type_returns_none(self):
        from workflows import _validate_artifact

        payload = ArtifactPayload(
            artifact_type="feature",
            artifact_id="",
            title="Feature",
            markdown="# Feature",
        )
        assert _validate_artifact(payload) is None


class TestPushResultProperties:
    def test_error_field_marks_failure(self, mock_client, tmp_path):
        result = PushResult(error="Something went wrong")
        assert result.success is False

    def test_blocked_by_validation_marks_failure(self):
        result = PushResult(blocked_by_validation=True)
        assert result.success is False

    def test_empty_push_is_success(self):
        result = PushResult()
        assert result.success is True


class TestStateTrackerLifecycle:
    def test_success_creates_and_cleans_state_file(self, mock_client, tmp_path):
        mock_client.save_blueprint.return_value = ApiResponse(200, "{}")
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="blueprint",
                artifact_id="bp-1",
                title="BP",
                markdown="# BP",
            ),
        ]

        result = push_artifacts(config, artifacts)

        assert result.success is True
        state_file = tmp_path / "8090-operation-state.json"
        assert not state_file.exists(), "State file should be cleaned up on success"
        audit_files = list(tmp_path.glob("*-push-completed.json"))
        assert len(audit_files) == 1

    def test_failure_creates_failed_audit(self, mock_client, tmp_path):
        mock_client.save_requirement.return_value = ApiResponse(500, '{"error":"fail"}')
        config = PushConfig(
            client=mock_client,
            validate=False,
            snapshot=False,
            state_dir=tmp_path,
        )
        artifacts = [
            ArtifactPayload(
                artifact_type="requirement",
                artifact_id="req-1",
                title="Bad Req",
                markdown="# Req",
            ),
        ]

        result = push_artifacts(config, artifacts)

        assert result.success is False
        audit_files = list(tmp_path.glob("*-push-failed.json"))
        assert len(audit_files) == 1


class TestRunPreflightCheck:
    def test_delegates_to_preflight(self):
        from preflight import ProbeResult, ProbeStatus

        result = run_preflight_check(
            {
                "rest_client": lambda: ProbeResult(
                    "REST Client", ProbeStatus.GREEN, "OK"
                ),
                "playwright": lambda: ProbeResult(
                    "Playwright", ProbeStatus.GREEN, "OK"
                ),
                "git": lambda: ProbeResult("Git", ProbeStatus.GREEN, "v2.50"),
            }
        )

        assert result.pull_ready is True
        assert result.push_ready is True

    def test_default_probes(self):
        result = run_preflight_check()
        assert len(result.probes) == 3
