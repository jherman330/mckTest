#!/usr/bin/env python3
"""Tests for Batch E gap-closure surfaces (P0-05, P1-02..P1-11).

Validator theme analysis, feature/blueprint nodes, codebase
repository, internal feedback, agent hook setter alias, and a few
capability-registry assertions live here. Existing surfaces
(notifications, custom skills, settings) keep their dedicated test
files.
"""

from __future__ import annotations

import json
from unittest.mock import patch

import pytest

from api_client_8090 import API_BASE, ApiResponse, SoftwareFactoryClient


# ── Validator: theme analysis (P0-05) ────────────────────────────────


class TestGenerateThemeAnalysis:
    def test_default_body_and_url(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.generate_theme_analysis()
            assert mock.call_args[0][0] == "POST"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/validator/proj-1"
                f"/feedback/generate-theme-analysis"
            )
            body = mock.call_args[0][2]
            assert body["time_period_days"] == 30
            assert body["include_questions"] is True
            assert body["similarity_threshold"] == 0.8
            assert body["min_cluster_size"] == 3
            assert body["representative_feedback_count"] == 3

    def test_overrides_round_trip(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.generate_theme_analysis(
                time_period_days=7,
                include_test_filter=False,
                similarity_threshold=0.55,
                min_cluster_size=5,
                representative_feedback_count=10,
            )
            body = mock.call_args[0][2]
            assert body["time_period_days"] == 7
            assert body["include_test_filter"] is False
            assert body["similarity_threshold"] == 0.55
            assert body["min_cluster_size"] == 5
            assert body["representative_feedback_count"] == 10

    @pytest.mark.parametrize(
        "kwarg, value, match",
        [
            ("similarity_threshold", -0.1, "similarity_threshold"),
            ("similarity_threshold", 1.5, "similarity_threshold"),
            ("min_cluster_size", 0, "min_cluster_size"),
            ("representative_feedback_count", 0, "representative_feedback_count"),
            ("time_period_days", 0, "time_period_days"),
        ],
    )
    def test_invalid_param_raises(self, kwarg, value, match):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match=match):
            client.generate_theme_analysis(**{kwarg: value})


class TestGetThemeAnalysisStatus:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-7")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.get_theme_analysis_status()
            assert mock.call_args[0][0] == "GET"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/validator/proj-7"
                f"/feedback/theme-analysis-status"
            )


class TestListValidatorActionsIdentifierFilter:
    def test_identifier_appended_to_qs(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.list_validator_actions(identifier="feedback_submission")
            url = mock.call_args[0][1]
            assert "identifier=feedback_submission" in url
            assert "project_id=proj-1" in url

    def test_blank_identifier_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="non-empty"):
            client.list_validator_actions(identifier="   ")

    def test_omitted_identifier_does_not_appear(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.list_validator_actions()
            url = mock.call_args[0][1]
            assert "identifier=" not in url


# ── Feature node CRUD (P1-02) ────────────────────────────────────────


class TestMoveFeature:
    def test_parent_only(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.move_feature("node-1", parent_id="parent-9")
            assert mock.call_args[0][0] == "PATCH"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj-1"
                f"/requirements/feature-node/node-1/move"
            )
            assert mock.call_args[0][2] == {"parent_id": "parent-9"}

    def test_position_only(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.move_feature("node-1", position=3)
            assert mock.call_args[0][2] == {"position": 3}

    def test_both(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.move_feature("node-1", parent_id="p", position=0)
            assert mock.call_args[0][2] == {"parent_id": "p", "position": 0}

    def test_no_args_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="at least one"):
            client.move_feature("node-1")


class TestDeleteFeature:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.delete_feature("node-99")
            assert mock.call_args[0][0] == "DELETE"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj-1"
                f"/requirements/feature-node/node-99"
            )


# ── Blueprint node CRUD (P1-03) ──────────────────────────────────────


class TestCreateBlueprintNode:
    def test_required_fields(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock:
            client.create_blueprint_node("Auth Diagram", "cat-1")
            assert mock.call_args[0][0] == "POST"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj-1"
                f"/blueprints/blueprint-node/create"
            )
            body = mock.call_args[0][2]
            assert body == {
                "title": "Auth Diagram",
                "category_id": "cat-1",
                "parent_id": None,
            }

    def test_with_parent(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock:
            client.create_blueprint_node(
                "Sub", "cat-1", parent_id="parent-bp"
            )
            body = mock.call_args[0][2]
            assert body["parent_id"] == "parent-bp"

    def test_blank_title_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="title"):
            client.create_blueprint_node("", "cat-1")

    def test_blank_category_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="category_id"):
            client.create_blueprint_node("T", "")


class TestRenameBlueprintNode:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.rename_blueprint_node("node-1", "Renamed")
            assert mock.call_args[0][0] == "PATCH"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj-1"
                f"/blueprints/blueprint-node/node-1/rename"
            )
            assert mock.call_args[0][2] == {"title": "Renamed"}

    def test_blank_title_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="title"):
            client.rename_blueprint_node("node-1", "")


class TestDeleteBlueprintNode:
    def test_url(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.delete_blueprint_node("node-1")
            assert mock.call_args[0][0] == "DELETE"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj-1"
                f"/blueprints/blueprint-node/node-1"
            )


class TestListBlueprintCategories:
    def test_extracts_categories_dropping_items(self):
        tree = {
            "categories": [
                {
                    "category_id": "cat-1",
                    "name": "Foundation",
                    "order": 0,
                    "blueprint_class": "CUSTOM",
                    "agent_instructions": "Be terse.",
                    "items": [{"id": "x"}],  # should be dropped
                },
                {
                    "category_id": "cat-2",
                    "name": "System Diagram",
                    "order": 1,
                    "blueprint_class": "CUSTOM",
                    "agent_instructions": "Use mermaid.",
                    "items": [],
                },
            ]
        }
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, json.dumps(tree)),
        ):
            resp = client.list_blueprint_categories()
            assert resp.ok
            cats = resp.json()
            assert len(cats) == 2
            assert cats[0]["category_id"] == "cat-1"
            assert cats[0]["agent_instructions"] == "Be terse."
            assert "items" not in cats[0]

    def test_propagates_upstream_error(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(500, '{"error": "oops"}'),
        ):
            resp = client.list_blueprint_categories()
            assert not resp.ok
            assert resp.status == 500


# ── Agent hooks alias (P1-06) ────────────────────────────────────────


class TestSetAgentHookEnabled:
    def test_alias_routes_to_setter(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.set_agent_hook_enabled("blueprint_code_analysis", enabled=True)
            assert mock.call_args[0][0] == "PATCH"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj-1"
                f"/agent-hooks/blueprint_code_analysis/enabled"
            )
            assert mock.call_args[0][2] == {"enabled": True}

    def test_toggle_alias_still_works(self):
        """Legacy alias must keep working (one-release transition)."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.toggle_agent_hook("hook-9", enabled=False)
            assert mock.call_args[0][2] == {"enabled": False}


# ── Codebase repository (P1-07) ──────────────────────────────────────


class TestGetRepository:
    def test_url(self):
        client = SoftwareFactoryClient("tok", "proj-9")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.get_repository()
            assert mock.call_args[0][0] == "GET"
            url = mock.call_args[0][1]
            assert "/common/codebase/repository" in url
            assert "project_id=proj-9" in url


class TestGetSetupState:
    def test_url(self):
        client = SoftwareFactoryClient("tok", "proj-9")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.get_setup_state()
            url = mock.call_args[0][1]
            assert "/common/codebase/setup-state" in url
            assert "project_id=proj-9" in url


class TestConnectRepository:
    def test_post_body_and_query(self):
        client = SoftwareFactoryClient("tok", "proj-9")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.connect_repository("acme/widgets")
            assert mock.call_args[0][0] == "POST"
            url = mock.call_args[0][1]
            assert "/common/codebase/repository" in url
            assert "project_id=proj-9" in url
            body = mock.call_args[0][2]
            assert body == {"name": "acme/widgets", "project_id": "proj-9"}

    @pytest.mark.parametrize(
        "bad_name",
        ["", "no-slash", "/leading", "trailing/", "owner/"],
    )
    def test_bad_name_raises(self, bad_name):
        client = SoftwareFactoryClient("tok", "proj-9")
        with pytest.raises(ValueError, match="owner/repo"):
            client.connect_repository(bad_name)


class TestUpdateRepository:
    """``update_repository`` is a merge-style PUT (verified
    2026-05-08 probe against v0.35.3). Plugin enforces a closed
    allow-list of ``name`` and ``branch`` only — the previous
    ``**fields`` pass-through was removed once the schema was
    confirmed closed."""

    def test_put_with_branch(self):
        client = SoftwareFactoryClient("tok", "proj-9")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.update_repository("repo-1", branch="develop")
            assert mock.call_args[0][0] == "PUT"
            url = mock.call_args[0][1]
            assert "/common/codebase/repository/repo-1" in url
            assert "project_id=proj-9" in url
            body = mock.call_args[0][2]
            assert body == {"branch": "develop"}

    def test_put_with_name_and_branch(self):
        """Both fields → both ride on the PUT body. Server is
        merge-style, so unspecified fields are preserved."""
        client = SoftwareFactoryClient("tok", "proj-9")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.update_repository(
                "repo-1", name="owner/repo", branch="main"
            )
            body = mock.call_args[0][2]
            assert body == {"name": "owner/repo", "branch": "main"}

    def test_unrecognized_kwarg_raises_typeerror(self):
        """Closed allow-list verification — unknown kwargs raise
        ``TypeError`` rather than silently riding the PUT body. The
        previous ``**fields`` pass-through hid contract drift."""
        client = SoftwareFactoryClient("tok", "proj-9")
        with pytest.raises(TypeError):
            client.update_repository(
                "repo-1", branch="main", custom_field="foo"  # type: ignore[reportCallIssue]
            )

    def test_empty_raises(self):
        client = SoftwareFactoryClient("tok", "proj-9")
        with pytest.raises(
            ValueError, match="at least one of name= or branch="
        ):
            client.update_repository("repo-1")

    @pytest.mark.parametrize(
        "bad_name",
        ["", "no-slash", "/leading", "trailing/", "owner/", "a/b/c"],
    )
    def test_bad_name_raises(self, bad_name):
        """update_repository must reject the same set of malformed
        slugs that connect_repository rejects. Originally update only
        checked for ``"/"``, letting through ``"/repo"``, ``"owner/"``,
        and ``"a/b/c"`` — the server then rejected with a less
        actionable 422. Both entry points now share
        ``_validate_repo_name`` so the contract is symmetric."""
        client = SoftwareFactoryClient("tok", "proj-9")
        with pytest.raises(ValueError, match="owner/repo"):
            client.update_repository("repo-1", name=bad_name)


class TestReindexRepository:
    def test_post_url(self):
        client = SoftwareFactoryClient("tok", "proj-9")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.reindex_repository("repo-1")
            assert mock.call_args[0][0] == "POST"
            url = mock.call_args[0][1]
            assert "/common/codebase/repository/repo-1/reindex" in url
            assert "project_id=proj-9" in url
            assert mock.call_args[0][2] == {}


# ── Internal feedback (P1-10) ────────────────────────────────────────


class TestSubmitInternalFeedback:
    def test_minimal_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock:
            client.submit_internal_feedback(
                "Bug: clicking X breaks Y",
                end_user_email="me@example.com",
            )
            assert mock.call_args[0][0] == "POST"
            assert (
                mock.call_args[0][1] == f"{API_BASE}/common/internal-feedback"
            )
            body = mock.call_args[0][2]
            assert body == {
                "content_markdown": "Bug: clicking X breaks Y",
                "end_user_email": "me@example.com",
            }

    def test_appends_optional_tags(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock:
            client.submit_internal_feedback(
                "Bug: foo",
                end_user_email="me@example.com",
                module="planner",
                session_id="sess-9",
                posthog_replay_url="https://app.posthog.com/replay/abc",
            )
            body = mock.call_args[0][2]
            assert body["content_markdown"].startswith("Bug: foo")
            assert "[Module: planner]" in body["content_markdown"]
            assert "[Session ID: sess-9]" in body["content_markdown"]
            assert "[PostHog Replay: https://" in body["content_markdown"]

    def test_skips_omitted_tags(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock:
            client.submit_internal_feedback(
                "Bug: foo",
                end_user_email="me@example.com",
                module="planner",
            )
            body = mock.call_args[0][2]
            assert "[Module: planner]" in body["content_markdown"]
            assert "[Session ID:" not in body["content_markdown"]
            assert "[PostHog Replay:" not in body["content_markdown"]

    def test_blank_content_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="content_markdown"):
            client.submit_internal_feedback("   ", end_user_email="me@x.com")

    def test_blank_email_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="end_user_email"):
            client.submit_internal_feedback("body", end_user_email="")


# ── Artifacts: in-memory upload + access URL (P1-11) ─────────────────


class TestUploadArtifactInMemory:
    def test_bytes_upload(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        post_resp = ApiResponse(
            200,
            json.dumps(
                {
                    "artifact": {"id": "art-9"},
                    "presigned_url": "https://s3.example.com/put-here",
                    "processing_task_id": "task-1",
                }
            ),
        )
        with patch.object(
            client, "_request", return_value=post_resp
        ) as mock_req:
            from unittest.mock import MagicMock as _MM

            s3_resp = _MM()
            s3_resp.status = 200
            s3_resp.__enter__ = lambda s: s
            s3_resp.__exit__ = _MM(return_value=False)
            with patch(
                "api_client_8090.urllib.request.urlopen",
                return_value=s3_resp,
            ):
                resp = client.upload_artifact(
                    name="report.json",
                    content_bytes=b'{"k":1}',
                    file_type="application/json",
                )
            assert resp.ok
            data = resp.json()
            assert data["artifact_id"] == "art-9"
            assert data["processing_task_id"] == "task-1"
            body = mock_req.call_args[0][2]
            assert body["size"] == len(b'{"k":1}')
            assert body["file_type"] == "application/json"
            assert body["artifact_type"] == "file"

    def test_rejects_both_bytes_and_path(self, tmp_path):
        client = SoftwareFactoryClient("tok", "proj-1")
        f = tmp_path / "x.txt"
        f.write_text("hi")
        with pytest.raises(ValueError, match="not both"):
            client.upload_artifact(
                name="x", content_bytes=b"hi", file_path=str(f)
            )

    def test_requires_bytes_or_path(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="content_bytes"):
            client.upload_artifact(name="report.txt")

    def test_missing_presigned_url_recovery_hint(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        post_resp = ApiResponse(
            200,
            json.dumps({"artifact": {"id": "art-9"}}),  # no presigned_url
        )
        with patch.object(client, "_request", return_value=post_resp):
            resp = client.upload_artifact(
                name="x.txt",
                content_bytes=b"hi",
                file_type="text/plain",
            )
            assert resp.status == 500
            assert resp.recovery_hint is not None
            assert "mint_artifact_access_url" in resp.recovery_hint


class TestUploadTextArtifactDefaults:
    def test_default_file_type_text_plain(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "upload_artifact",
            return_value=ApiResponse(200, "{}"),
        ) as mock_upload:
            client.upload_text_artifact("note.md", "# hi")
            kwargs = mock_upload.call_args.kwargs
            assert kwargs["file_type"] == "text/plain"
            assert kwargs["content_bytes"] == b"# hi"


class TestMintArtifactAccessUrl:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.mint_artifact_access_url("art-1")
            assert mock.call_args[0][0] == "POST"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/common/artifacts/art-1/access-url"
            )
            assert mock.call_args[0][2] == {"api_base_url": API_BASE}


# ── Capability registry assertions (P2-02 prep) ──────────────────────


class TestBatchECapabilities:
    @pytest.mark.parametrize(
        "op, mod, expected",
        [
            ("read", "blueprint_configuration", "get_blueprint_configuration"),
            ("write", "blueprint_configuration", "update_blueprint_configuration"),
            ("write", "blueprint_category_create", "create_blueprint_category"),
            ("delete", "blueprint_category", "delete_blueprint_category"),
            ("write", "validator_theme_analysis", "generate_theme_analysis"),
            ("read", "validator_theme_analysis_status", "get_theme_analysis_status"),
            ("write", "internal_feedback", "submit_internal_feedback"),
            ("write", "feature_move", "move_feature"),
            ("delete", "features", "delete_feature"),
            ("write", "blueprint_node", "create_blueprint_node"),
            ("delete", "blueprint_node", "delete_blueprint_node"),
            ("list", "blueprint_categories", "list_blueprint_categories"),
            ("delete", "phases", "delete_phase"),
            ("write", "agent_hook_enabled", "set_agent_hook_enabled"),
            ("read", "codebase_repository", "get_repository"),
            ("read", "codebase_setup_state", "get_setup_state"),
            ("write", "codebase_repository_connect", "connect_repository"),
            ("write", "codebase_repository_update", "update_repository"),
            ("write", "codebase_repository_reindex", "reindex_repository"),
            ("write", "artifact_access_url", "mint_artifact_access_url"),
        ],
    )
    def test_capability_registered(self, op, mod, expected):
        result = SoftwareFactoryClient.check_capability(op, mod)
        assert result["exists"] is True
        assert result["method"] == expected
