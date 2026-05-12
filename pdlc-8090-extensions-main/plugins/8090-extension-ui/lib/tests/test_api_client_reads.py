#!/usr/bin/env python3
"""Tests for read/list methods on SoftwareFactoryClient."""

import json
from unittest.mock import MagicMock, patch

import pytest


from api_client_8090 import (
    ApiResponse,
    GroupedWorkOrderResponse,
    SoftwareFactoryClient,
    WorkOrderGroup,
)


# ── list_work_orders_grouped ─────────────────────────────────────────


class TestListWorkOrdersGrouped:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_work_orders_grouped()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/list/grouped" in url
            assert "view=table" in url
            assert "groupBy=phase" in url
            assert "loadingMode=exhaust" in url
            assert "groupLimit=50" in url
            assert "globalOffset=0" in url

    def test_status_filter(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_work_orders_grouped(status="backlog")
            url = mock_req.call_args[0][1]
            assert "&status=backlog" in url

    def test_no_status_filter(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_work_orders_grouped()
            url = mock_req.call_args[0][1]
            assert "status=" not in url

    def test_custom_group_limit_and_offset(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_work_orders_grouped(group_limit=10, global_offset=25)
            url = mock_req.call_args[0][1]
            assert "groupLimit=10" in url
            assert "globalOffset=25" in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.list_work_orders_grouped()
            assert not resp.ok
            assert resp.status == 404


# ── parse_grouped_work_orders ────────────────────────────────────────


class TestParseGroupedWorkOrders:
    def test_parses_groups(self):
        body = json.dumps(
            {
                "groups": [
                    {
                        "group_key": "phase-1",
                        "group_label": "Phase 1",
                        "items": [{"id": "wo-1", "title": "First"}],
                        "total_count": 1,
                        "has_more": False,
                        "offset": 0,
                    },
                    {
                        "group_key": "phase-2",
                        "group_label": "Phase 2",
                        "items": [{"id": "wo-2"}, {"id": "wo-3"}],
                        "total_count": 2,
                        "has_more": True,
                        "offset": 0,
                    },
                ],
                "total_count": 3,
                "group_by": "phase",
            }
        )
        resp = ApiResponse(200, body)
        parsed = SoftwareFactoryClient.parse_grouped_work_orders(resp)
        assert isinstance(parsed, GroupedWorkOrderResponse)
        assert len(parsed.groups) == 2
        assert parsed.total_count == 3
        assert parsed.group_by == "phase"

    def test_group_dataclass_fields(self):
        body = json.dumps(
            {
                "groups": [
                    {
                        "group_key": "k",
                        "group_label": "Label",
                        "items": [{"id": "x"}],
                        "total_count": 1,
                        "has_more": True,
                        "offset": 5,
                    }
                ],
                "total_count": 1,
            }
        )
        parsed = SoftwareFactoryClient.parse_grouped_work_orders(ApiResponse(200, body))
        g = parsed.groups[0]
        assert isinstance(g, WorkOrderGroup)
        assert g.group_key == "k"
        assert g.group_label == "Label"
        assert g.total_count == 1
        assert g.has_more is True
        assert g.offset == 5

    def test_flatten(self):
        body = json.dumps(
            {
                "groups": [
                    {
                        "group_key": "a",
                        "group_label": "A",
                        "items": [{"id": "1"}],
                        "total_count": 1,
                        "has_more": False,
                    },
                    {
                        "group_key": "b",
                        "group_label": "B",
                        "items": [{"id": "2"}, {"id": "3"}],
                        "total_count": 2,
                        "has_more": False,
                    },
                ],
                "total_count": 3,
            }
        )
        parsed = SoftwareFactoryClient.parse_grouped_work_orders(ApiResponse(200, body))
        flat = parsed.flatten()
        assert len(flat) == 3
        assert flat[0]["id"] == "1"
        assert flat[2]["id"] == "3"

    def test_empty_groups(self):
        body = json.dumps({"groups": [], "total_count": 0})
        parsed = SoftwareFactoryClient.parse_grouped_work_orders(ApiResponse(200, body))
        assert parsed.groups == []
        assert parsed.flatten() == []


# ── get_work_order ───────────────────────────────────────────────────


class TestGetWorkOrder:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, '{"id": "wo-1"}'),
        ) as mock_req:
            client.get_work_order("wo-abc")
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/planner/proj-1/work-orders/wo-abc" in url

    def test_response_parsing(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, '{"id": "wo-1", "title": "My WO"}'),
        ):
            resp = client.get_work_order("wo-1")
            assert resp.ok
            assert resp.json()["title"] == "My WO"

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_work_order("bad-id")
            assert not resp.ok
            assert resp.status == 404


# ── (removed: update_work_order composite — see Sweep B) ─────────────


class TestUpdateWorkOrderRemoved:
    """The composite ``update_work_order`` was removed during the
    v0.35.3 alignment pass (Sweep B, 2026-05-08). Callers must use
    per-field setters (set_status, set_phase, set_assignee,
    update_title, set_type, set_parent, link_blueprints) or the
    batch envelope :meth:`update_work_orders` directly. Description
    PATCHes go through :meth:`update_work_order_description` which
    is verified separately in TestUpdateWorkOrderDescription.

    The helpers ``_resolve_phase_id`` and ``_resolve_assignee_id``
    were removed in the same pass; phase/assignee identifiers must
    now be UUIDs resolved on the caller side.
    """

    def test_update_work_order_method_is_gone(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        assert not hasattr(client, "update_work_order"), (
            "update_work_order was removed in v0.35.3 alignment. "
            "Callers must migrate to per-field setters or "
            "update_work_orders([...])."
        )

    def test_resolver_helpers_are_gone(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        assert not hasattr(client, "_resolve_phase_id")
        assert not hasattr(client, "_resolve_assignee_id")


# ── get_phase_configuration ──────────────────────────────────────────


class TestGetPhaseConfiguration:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_phase_configuration()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/phases/configuration" in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_phase_configuration()
            assert not resp.ok
            assert resp.status == 404


# ── get_assignee_options ─────────────────────────────────────────────


class TestGetAssigneeOptions:
    def test_url_construction_defaults(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.get_assignee_options()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/attribute-options/assignees" in url
            assert "offset=0" in url
            assert "limit=25" in url

    def test_custom_offset_and_limit(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.get_assignee_options(offset=10, limit=50)
            url = mock_req.call_args[0][1]
            assert "offset=10" in url
            assert "limit=50" in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_assignee_options()
            assert not resp.ok
            assert resp.status == 404


# ── get_phase_options ────────────────────────────────────────────────


class TestGetPhaseOptions:
    def test_url_construction_defaults(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.get_phase_options()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/attribute-options/phases" in url
            assert "offset=0" in url
            assert "limit=25" in url

    def test_custom_offset_and_limit(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.get_phase_options(offset=5, limit=10)
            url = mock_req.call_args[0][1]
            assert "offset=5" in url
            assert "limit=10" in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_phase_options()
            assert not resp.ok


# ── get_blueprint_sync_status ────────────────────────────────────────


class TestGetBlueprintSyncStatus:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.get_blueprint_sync_status()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/document/needs-sync" in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_blueprint_sync_status()
            assert not resp.ok
            assert resp.status == 404


# ── get_blueprint_init_status ────────────────────────────────────────


class TestGetBlueprintInitStatus:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_blueprint_init_status()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/blueprintv2_init/status" in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_blueprint_init_status()
            assert not resp.ok
            assert resp.status == 404


# ── get_blueprint_comment_threads ────────────────────────────────────


class TestGetBlueprintCommentThreads:
    def test_url_construction_uses_v2_module_aware_path(self):
        """v0.35.3+ uses /v2/project/{pid}/blueprints/{doc}/comments/threads.
        The legacy /foundry-old/{doc}/comments/threads path returns 404.
        """
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, '{"threads": []}'),
        ) as mock_req:
            client.get_blueprint_comment_threads("bp-abc")
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/bp-abc/comments/threads" in url
            assert "/foundry-old/" not in url

    def test_project_id_now_required_in_url(self):
        """The v2 path embeds project_id; old assertion that project_id
        was absent reflected the dead /foundry-old/ shape."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, '{"threads": []}'),
        ) as mock_req:
            client.get_blueprint_comment_threads("bp-abc")
            url = mock_req.call_args[0][1]
            assert "proj-1" in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_blueprint_comment_threads("bad-id")
            assert not resp.ok
            assert resp.status == 404


# ── get_refinery_versions ────────────────────────────────────────────


class TestGetRefineryVersions:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_refinery_versions()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/refinery/versions" in url
            assert "project_id=proj-1" in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_refinery_versions()
            assert not resp.ok
            assert resp.status == 404


# ── list_artifacts ───────────────────────────────────────────────────


class TestListArtifacts:
    def test_url_construction_defaults(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.list_artifacts()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/common/artifacts" in url
            assert "project_id=proj-1" in url
            assert "page=1" in url
            assert "page_size=10" in url

    def test_name_filter_url_encoded(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.list_artifacts(name="my file.txt")
            url = mock_req.call_args[0][1]
            assert "name=my+file.txt" in url or "name=my%20file.txt" in url

    def test_no_name_filter(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.list_artifacts()
            url = mock_req.call_args[0][1]
            assert "name=" not in url

    def test_custom_pagination(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.list_artifacts(page=3, page_size=25)
            url = mock_req.call_args[0][1]
            assert "page=3" in url
            assert "page_size=25" in url

    def test_parent_folder_id_uuid(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.list_artifacts(parent_folder_id="folder-uuid-123")
            url = mock_req.call_args[0][1]
            assert "parent_folder_id=folder-uuid-123" in url

    def test_parent_folder_id_root_marker(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.list_artifacts(parent_folder_id="null")
            url = mock_req.call_args[0][1]
            assert "parent_folder_id=null" in url

    def test_no_parent_folder_id_when_unset(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.list_artifacts()
            url = mock_req.call_args[0][1]
            assert "parent_folder_id" not in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.list_artifacts()
            assert not resp.ok
            assert resp.status == 404


# ── get_artifact ─────────────────────────────────────────────────────


class TestGetArtifact:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_artifact("art-123")
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/common/artifacts/art-123" in url

    def test_no_project_id_in_url(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_artifact("art-123")
            url = mock_req.call_args[0][1]
            assert "project_id" not in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_artifact("bad-id")
            assert not resp.ok
            assert resp.status == 404


# ── download_artifact ────────────────────────────────────────────────


class TestDownloadArtifact:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "content"),
        ) as mock_req:
            client.download_artifact("art-123")
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/common/artifacts/art-123/download" in url

    def test_timeout_60(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "content"),
        ) as mock_req:
            client.download_artifact("art-123")
            assert mock_req.call_args[1]["timeout"] == 60

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.download_artifact("bad-id")
            assert not resp.ok
            assert resp.status == 404


# ── read_artifact_lines ──────────────────────────────────────────────


class TestReadArtifactLines:
    def test_full_content_no_range(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        content = "line1\nline2\nline3"
        with patch.object(
            client,
            "download_artifact",
            return_value=ApiResponse(200, content),
        ):
            resp = client.read_artifact_lines("art-1")
            assert resp.ok
            assert resp.body == content

    def test_start_and_end_slice(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        content = "line1\nline2\nline3\nline4\nline5"
        with patch.object(
            client,
            "download_artifact",
            return_value=ApiResponse(200, content),
        ):
            resp = client.read_artifact_lines("art-1", start_line=2, end_line=4)
            assert resp.body == "line2\nline3\nline4"

    def test_start_only(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        content = "line1\nline2\nline3"
        with patch.object(
            client,
            "download_artifact",
            return_value=ApiResponse(200, content),
        ):
            resp = client.read_artifact_lines("art-1", start_line=2)
            assert resp.body == "line2\nline3"

    def test_end_only(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        content = "line1\nline2\nline3"
        with patch.object(
            client,
            "download_artifact",
            return_value=ApiResponse(200, content),
        ):
            resp = client.read_artifact_lines("art-1", end_line=2)
            assert resp.body == "line1\nline2"

    def test_preserves_headers(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        headers = {"x-trace-id": "abc-123"}
        with patch.object(
            client,
            "download_artifact",
            return_value=ApiResponse(200, "a\nb\nc", headers=headers),
        ):
            resp = client.read_artifact_lines("art-1", start_line=1, end_line=2)
            assert resp.headers["x-trace-id"] == "abc-123"

    def test_error_propagation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "download_artifact",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.read_artifact_lines("bad-id", start_line=1, end_line=5)
            assert not resp.ok
            assert resp.status == 404


# ── list_projects ────────────────────────────────────────────────────


class TestListProjects:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.list_projects()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert url.endswith("/common/projects")

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.list_projects()
            assert not resp.ok
            assert resp.status == 404


# ── get_project_dashboard ────────────────────────────────────────────


class TestGetProjectDashboard:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_project_dashboard()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert url.endswith("/common/projects/proj-1/dashboard")

    def test_project_id_in_url(self):
        client = SoftwareFactoryClient("tok", "my-proj-uuid")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_project_dashboard()
            url = mock_req.call_args[0][1]
            assert "/common/projects/my-proj-uuid/dashboard" in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_project_dashboard()
            assert not resp.ok
            assert resp.status == 404


# ── get_project_quick_start ──────────────────────────────────────────


class TestGetProjectQuickStart:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_project_quick_start()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert url.endswith("/common/projects/proj-1/quick-start")

    def test_project_id_in_url(self):
        client = SoftwareFactoryClient("tok", "another-proj")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_project_quick_start()
            url = mock_req.call_args[0][1]
            assert "/common/projects/another-proj/quick-start" in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_project_quick_start()
            assert not resp.ok
            assert resp.status == 404


# ── knowledge_search ─────────────────────────────────────────────────


class TestKnowledgeSearch:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.knowledge_search("hello")
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert url.endswith("/common/knowledge-search")

    def test_default_body_includes_all_six_entity_types(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.knowledge_search("hello")
            body = mock_req.call_args[0][2]
            filters = body["filters"]
            assert filters["project_id"] == "proj-1"
            assert filters["search_text"] == "hello"
            assert filters["limit"] == 15
            entity_types = [c["entity_type"] for c in filters["entity_configs"]]
            assert set(entity_types) == {
                "requirements_document",
                "blueprint_document",
                "work_order",
                "feedback_item",
                "feedback_theme",
                "artifact",
            }

    def test_custom_entity_types(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.knowledge_search(
                "find this",
                entity_types=["blueprint_document", "work_order"],
            )
            body = mock_req.call_args[0][2]
            entity_types = [
                c["entity_type"] for c in body["filters"]["entity_configs"]
            ]
            assert entity_types == ["blueprint_document", "work_order"]

    def test_custom_limit(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.knowledge_search("anything", limit=50)
            body = mock_req.call_args[0][2]
            assert body["filters"]["limit"] == 50

    def test_invalid_entity_type_raises_before_request(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(client, "_request") as mock_req:
            try:
                client.knowledge_search("x", entity_types=["work_orders"])
            except ValueError as exc:
                assert "Unknown knowledge-search entity_type" in str(exc)
                assert "work_orders" in str(exc)
            else:
                raise AssertionError("Expected ValueError for typo entity_type")
            assert mock_req.call_count == 0, (
                "Should not hit the network when entity_type is invalid"
            )

    def test_error_propagation_500(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(500, '{"error": "kaboom"}'),
        ):
            resp = client.knowledge_search("x")
            assert not resp.ok
            assert resp.status == 500


# ── initialize_user ──────────────────────────────────────────────────


class TestInitializeUser:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.initialize_user()
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert url.endswith("/common/initialize-user")

    def test_empty_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.initialize_user()
            body = mock_req.call_args[0][2]
            assert body == {}

    def test_error_propagation_403(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                403,
                '{"error": "forbidden"}',
                recovery_hint="AUTH_RECOVERY: HTTP 403",
            ),
        ):
            resp = client.initialize_user()
            assert not resp.ok
            assert resp.status == 403


# ── get_document_ws_url ──────────────────────────────────────────────


class TestGetDocumentWsUrl:
    def test_url_with_org_id(self):
        client = SoftwareFactoryClient("tok", "proj-1", org_id="org-99")
        url = client.get_document_ws_url("requirements_document", "doc-1")
        assert url == (
            "wss://api.factory.8090.dev/ws/project/proj-1"
            "/requirements_document/doc-1?organization_id=org-99"
        )

    def test_url_without_org_id(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        url = client.get_document_ws_url("foundry_document", "doc-2")
        assert url == (
            "wss://api.factory.8090.dev/ws/project/proj-1/foundry_document/doc-2"
        )

    def test_explicit_org_id_overrides_client(self):
        client = SoftwareFactoryClient("tok", "proj-1", org_id="org-default")
        url = client.get_document_ws_url(
            "requirements_document", "doc-1", org_id="org-override"
        )
        assert "organization_id=org-override" in url

    def test_explicit_org_id_when_client_has_none(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        url = client.get_document_ws_url(
            "foundry_document", "doc-1", org_id="org-explicit"
        )
        assert "organization_id=org-explicit" in url


# ── ApiResponse cross-cutting ────────────────────────────────────────


class TestApiResponseTraceId:
    def test_trace_id_present(self):
        resp = ApiResponse(200, "{}", headers={"x-trace-id": "trace-abc"})
        assert resp.trace_id == "trace-abc"

    def test_trace_id_missing(self):
        resp = ApiResponse(200, "{}", headers={"content-type": "application/json"})
        assert resp.trace_id == ""

    def test_trace_id_empty_headers(self):
        resp = ApiResponse(200, "{}")
        assert resp.trace_id == ""


class TestApiResponseHeadersDefault:
    def test_default_empty_dict(self):
        resp = ApiResponse(200, "{}")
        assert resp.headers == {}

    def test_headers_field_set(self):
        resp = ApiResponse(200, "{}", headers={"x-custom": "val"})
        assert resp.headers["x-custom"] == "val"


# ── X-Sofa-Active-Org-Id header ──────────────────────────────────────


class TestOrgIdHeader:
    def test_org_id_sent_in_request(self):
        client = SoftwareFactoryClient("tok", "proj-1", org_id="org-42")
        ok_resp = MagicMock()
        ok_resp.status = 200
        ok_resp.read.return_value = b'{"ok": true}'
        ok_resp.headers = MagicMock()
        ok_resp.headers.items.return_value = []
        ok_resp.__enter__ = lambda s: s
        ok_resp.__exit__ = MagicMock(return_value=False)
        with patch(
            "api_client_8090.urllib.request.urlopen", return_value=ok_resp
        ) as mock_open:
            client._request("GET", "http://test.example.com/api")
            req = mock_open.call_args[0][0]
            assert req.get_header("X-sofa-active-org-id") == "org-42"

    def test_no_org_id_header_when_unset(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        ok_resp = MagicMock()
        ok_resp.status = 200
        ok_resp.read.return_value = b'{"ok": true}'
        ok_resp.headers = MagicMock()
        ok_resp.headers.items.return_value = []
        ok_resp.__enter__ = lambda s: s
        ok_resp.__exit__ = MagicMock(return_value=False)
        with patch(
            "api_client_8090.urllib.request.urlopen", return_value=ok_resp
        ) as mock_open:
            client._request("GET", "http://test.example.com/api")
            req = mock_open.call_args[0][0]
            assert req.get_header("X-sofa-active-org-id") is None


# ── Capabilities ─────────────────────────────────────────────────────


class TestReadCapabilities:
    def test_read_work_orders(self):
        result = SoftwareFactoryClient.check_capability("read", "work_orders")
        assert result["exists"] is True
        assert result["method"] == "get_work_order"

    def test_list_work_orders(self):
        result = SoftwareFactoryClient.check_capability("list", "work_orders")
        assert result["exists"] is True
        assert result["method"] == "list_work_orders_grouped"

    def test_write_work_order_update_capability_removed(self):
        """The ``("write", "work_order_update")`` capability key was
        removed in the v0.35.3 alignment pass (Sweep B, 2026-05-08)
        because the underlying ``update_work_order`` composite is
        gone. Callers should use per-field setters or the
        ``("write", "work_order_operations") → update_work_orders``
        batch entry instead."""
        result = SoftwareFactoryClient.check_capability(
            "write", "work_order_update"
        )
        assert result["exists"] is False

    def test_list_artifacts(self):
        result = SoftwareFactoryClient.check_capability("list", "artifacts")
        assert result["exists"] is True
        assert result["method"] == "list_artifacts"

    def test_read_user(self):
        result = SoftwareFactoryClient.check_capability("read", "user")
        assert result["exists"] is True
        assert result["method"] == "initialize_user"

    def test_list_projects(self):
        result = SoftwareFactoryClient.check_capability("list", "projects")
        assert result["exists"] is True
        assert result["method"] == "list_projects"

    def test_read_artifacts(self):
        result = SoftwareFactoryClient.check_capability("read", "artifacts")
        assert result["exists"] is True
        assert result["method"] == "get_artifact"

    def test_read_artifact_content(self):
        result = SoftwareFactoryClient.check_capability("read", "artifact_content")
        assert result["exists"] is True
        assert result["method"] == "download_artifact"

    def test_read_phase_config(self):
        result = SoftwareFactoryClient.check_capability("read", "phase_config")
        assert result["exists"] is True
        assert result["method"] == "get_phase_configuration"

    def test_list_assignees(self):
        result = SoftwareFactoryClient.check_capability("list", "assignees")
        assert result["exists"] is True
        assert result["method"] == "get_assignee_options"

    def test_list_phases(self):
        result = SoftwareFactoryClient.check_capability("list", "phases")
        assert result["exists"] is True
        assert result["method"] == "get_phase_options"

    def test_read_blueprint_sync(self):
        result = SoftwareFactoryClient.check_capability("read", "blueprint_sync")
        assert result["exists"] is True
        assert result["method"] == "get_blueprint_sync_status"

    def test_read_blueprint_init(self):
        result = SoftwareFactoryClient.check_capability("read", "blueprint_init")
        assert result["exists"] is True
        assert result["method"] == "get_blueprint_init_status"

    def test_read_blueprint_comments(self):
        result = SoftwareFactoryClient.check_capability("read", "blueprint_comments")
        assert result["exists"] is True
        assert result["method"] == "get_blueprint_comment_threads"

    def test_read_refinery_versions(self):
        result = SoftwareFactoryClient.check_capability("read", "refinery_versions")
        assert result["exists"] is True
        assert result["method"] == "get_refinery_versions"

    def test_read_projects(self):
        result = SoftwareFactoryClient.check_capability("read", "projects")
        assert result["exists"] is True
        assert result["method"] == "get_project"

    def test_read_project_dashboard(self):
        result = SoftwareFactoryClient.check_capability("read", "project_dashboard")
        assert result["exists"] is True
        assert result["method"] == "get_project_dashboard"

    def test_read_project_quick_start(self):
        result = SoftwareFactoryClient.check_capability(
            "read", "project_quick_start"
        )
        assert result["exists"] is True
        assert result["method"] == "get_project_quick_start"

    def test_read_knowledge_search(self):
        result = SoftwareFactoryClient.check_capability("read", "knowledge_search")
        assert result["exists"] is True
        assert result["method"] == "knowledge_search"

    def test_list_work_order_labels(self):
        result = SoftwareFactoryClient.check_capability("list", "work_order_labels")
        assert result["exists"] is True
        assert result["method"] == "list_labels"

    def test_write_work_order_labels(self):
        result = SoftwareFactoryClient.check_capability("write", "work_order_labels")
        assert result["exists"] is True
        assert result["method"] == "create_label"

    def test_delete_work_order_labels(self):
        result = SoftwareFactoryClient.check_capability("delete", "work_order_labels")
        assert result["exists"] is True
        assert result["method"] == "delete_label"

    def test_list_blueprint_versions(self):
        result = SoftwareFactoryClient.check_capability("list", "blueprint_versions")
        assert result["exists"] is True
        assert result["method"] == "list_blueprint_versions"

    def test_write_blueprint_version_rename(self):
        result = SoftwareFactoryClient.check_capability(
            "write", "blueprint_version_rename"
        )
        assert result["exists"] is True
        assert result["method"] == "rename_blueprint_version"

    def test_list_requirement_versions(self):
        result = SoftwareFactoryClient.check_capability("list", "requirement_versions")
        assert result["exists"] is True
        assert result["method"] == "list_requirement_versions"

    def test_write_requirement_version_rename(self):
        result = SoftwareFactoryClient.check_capability(
            "write", "requirement_version_rename"
        )
        assert result["exists"] is True
        assert result["method"] == "rename_requirement_version"

    def test_list_phases_full(self):
        result = SoftwareFactoryClient.check_capability("list", "phases_full")
        assert result["exists"] is True
        assert result["method"] == "list_phases"

    def test_write_phases(self):
        result = SoftwareFactoryClient.check_capability("write", "phases")
        assert result["exists"] is True
        assert result["method"] == "create_phase"


# ── list_labels ──────────────────────────────────────────────────────


class TestListLabels:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_labels()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/labels" in url

    def test_no_query_string_when_no_filters(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_labels()
            url = mock_req.call_args[0][1]
            assert "?" not in url

    def test_archived_true(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_labels(archived=True)
            url = mock_req.call_args[0][1]
            assert "archived=true" in url

    def test_archived_false(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_labels(archived=False)
            url = mock_req.call_args[0][1]
            assert "archived=false" in url

    def test_search_filter(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_labels(search="bug fix")
            url = mock_req.call_args[0][1]
            assert "search=bug+fix" in url or "search=bug%20fix" in url

    def test_offset_and_limit(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_labels(offset=20, limit=5)
            url = mock_req.call_args[0][1]
            assert "offset=20" in url
            assert "limit=5" in url


class TestCreateLabel:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(201, "{}"),
        ) as mock_req:
            client.create_label("Bug", "red")
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/labels" in url
            body = mock_req.call_args[0][2]
            assert body == {"title": "Bug", "color": "red"}


class TestDeleteLabel:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(204, ""),
        ) as mock_req:
            client.delete_label("lbl-1")
            assert mock_req.call_args[0][0] == "DELETE"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/labels/lbl-1" in url


# ── list_blueprint_versions ──────────────────────────────────────────


class TestListBlueprintVersions:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_blueprint_versions("bp-abc")
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/document/bp-abc/versions" in url


class TestRenameBlueprintVersion:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.rename_blueprint_version("bp-abc", 3, "v3-final")
            assert mock_req.call_args[0][0] == "PATCH"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/document/bp-abc/versions/3" in url
            body = mock_req.call_args[0][2]
            assert body == {"version_name": "v3-final"}

    def test_version_number_is_int_in_url(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.rename_blueprint_version("bp-1", 42, "name")
            url = mock_req.call_args[0][1]
            assert "/versions/42" in url


# ── list_requirement_versions ────────────────────────────────────────


class TestListRequirementVersions:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.list_requirement_versions("req-abc")
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/requirements/document/req-abc/versions" in url


class TestRenameRequirementVersion:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.rename_requirement_version("req-abc", 5, "approved")
            assert mock_req.call_args[0][0] == "PATCH"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/requirements/document/req-abc/versions/5" in url
            body = mock_req.call_args[0][2]
            assert body == {"version_name": "approved"}


# ── list_phases ──────────────────────────────────────────────────────


class TestListPhases:
    def test_url_construction(self):
        """v0.32.0: list_phases routes to /v2/.../work-orders/phases/configuration
        (live UI v0.35.3 surface), replacing the legacy
        /planner/{pid}/phases path."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.list_phases()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert (
                "/v2/project/proj-1/work-orders/phases/configuration"
                in url
            )


class TestCreatePhase:
    def test_empty_body_default(self):
        """v0.32.0: create_phase with no args sends an empty body —
        server computes all defaults."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(201, "{}"),
        ) as mock_req:
            client.create_phase()
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/phases" in url
            assert "configuration" not in url
            body = mock_req.call_args[0][2]
            assert body == {}

    def test_with_dates_and_number(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(201, "{}"),
        ) as mock_req:
            client.create_phase(
                start_date="2026-05-01",
                end_date="2026-06-01",
                number=7,
            )
            body = mock_req.call_args[0][2]
            assert body["start_date"] == "2026-05-01"
            assert body["end_date"] == "2026-06-01"
            assert body["number"] == 7
            assert "name" not in body

    def test_omits_none_dates(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(201, "{}"),
        ) as mock_req:
            client.create_phase()
            body = mock_req.call_args[0][2]
            assert "start_date" not in body
            assert "end_date" not in body
            assert "name" not in body

    def test_legacy_name_arg_warns(self):
        """v0.32.0: passing name= emits DeprecationWarning AND drops
        the field from the body (server ignores it anyway)."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(201, "{}"),
        ) as mock_req:
            with pytest.warns(DeprecationWarning, match="name"):
                client.create_phase("Phase 4")
            body = mock_req.call_args[0][2]
            assert "name" not in body


class TestDeletePhase:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(204, ""),
        ) as mock_req:
            client.delete_phase("phase-uuid-99")
            assert mock_req.call_args[0][0] == "DELETE"
            url = mock_req.call_args[0][1]
            assert (
                "/v2/project/proj-1/work-orders/phases/phase-uuid-99"
                in url
            )
