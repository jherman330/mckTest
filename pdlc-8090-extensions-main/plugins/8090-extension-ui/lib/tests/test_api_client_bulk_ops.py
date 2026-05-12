"""Tests for bulk work-order operations and two-step delete flow.

Covers:
- bulk_update_work_order_status
- bulk_assign_work_orders
- bulk_update_work_order_phase
- bulk_delete_work_orders
- delete_work_order_preflight / delete_work_order_execute / restore_work_order
"""

import json
import warnings
from unittest.mock import patch

import pytest

from api_client_8090 import ApiResponse, SoftwareFactoryClient, WOOperationType


# == Bulk status ===========================================================


class TestBulkUpdateWorkOrderStatus:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            resp = client.bulk_update_work_order_status(["wo-1", "wo-2"], "in_progress")
            assert resp.ok
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/planner/proj-1/work-orders/bulk/status" in url
            body = mock_req.call_args[0][2]
            assert body["work_order_ids"] == ["wo-1", "wo-2"]
            assert body["status"] == "in_progress"

    def test_empty_ids_raises_value_error(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="work_order_ids is required"):
            client.bulk_update_work_order_status([], "backlog")

    def test_single_id(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.bulk_update_work_order_status(["wo-only"], "done")
            body = mock_req.call_args[0][2]
            assert body["work_order_ids"] == ["wo-only"]


# == Bulk assign ===========================================================


class TestBulkAssignWorkOrders:
    def test_with_assignee(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            resp = client.bulk_assign_work_orders(
                ["wo-1", "wo-2"], assignee_user_id="user-abc"
            )
            assert resp.ok
            url = mock_req.call_args[0][1]
            assert "/planner/proj-1/work-orders/bulk/assign" in url
            body = mock_req.call_args[0][2]
            assert body["work_order_ids"] == ["wo-1", "wo-2"]
            assert body["assignee_user_id"] == "user-abc"

    def test_without_assignee_omits_key(self):
        """Omitting assignee_user_id clears assignments."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.bulk_assign_work_orders(["wo-1"])
            body = mock_req.call_args[0][2]
            assert "assignee_user_id" not in body

    def test_none_assignee_omits_key(self):
        """Explicit None also clears assignments."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.bulk_assign_work_orders(["wo-1"], assignee_user_id=None)
            body = mock_req.call_args[0][2]
            assert "assignee_user_id" not in body

    def test_empty_ids_raises_value_error(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="work_order_ids is required"):
            client.bulk_assign_work_orders([])


# == Bulk phase ============================================================


class TestBulkUpdateWorkOrderPhase:
    def test_with_phase_id(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            resp = client.bulk_update_work_order_phase(["wo-1"], phase_id="phase-abc")
            assert resp.ok
            url = mock_req.call_args[0][1]
            assert "/planner/proj-1/work-orders/bulk/phase" in url
            body = mock_req.call_args[0][2]
            assert body["phase_id"] == "phase-abc"

    def test_without_phase_id_omits_key(self):
        """Omitting phase_id clears phase."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.bulk_update_work_order_phase(["wo-1"])
            body = mock_req.call_args[0][2]
            assert "phase_id" not in body

    def test_none_phase_id_omits_key(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.bulk_update_work_order_phase(["wo-1"], phase_id=None)
            body = mock_req.call_args[0][2]
            assert "phase_id" not in body

    def test_empty_ids_raises_value_error(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="work_order_ids is required"):
            client.bulk_update_work_order_phase([])


# == Bulk delete ===========================================================


class TestBulkDeleteWorkOrders:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            resp = client.bulk_delete_work_orders(["wo-1", "wo-2"])
            assert resp.ok
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/planner/proj-1/work-orders/bulk/delete" in url
            body = mock_req.call_args[0][2]
            assert body["work_order_ids"] == ["wo-1", "wo-2"]

    def test_empty_ids_raises_value_error(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="work_order_ids is required"):
            client.bulk_delete_work_orders([])

    def test_with_actor_id(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.bulk_delete_work_orders(
                ["wo-1"], actor_id="user-1", request_id="req-1"
            )
            body = mock_req.call_args[0][2]
            assert body["actor"]["actor_type"] == "User"
            assert body["actor"]["actor_id"] == "user-1"
            assert body["request_id"] == "req-1"

    def test_without_actor_omits_actor_key(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.bulk_delete_work_orders(["wo-1"])
            body = mock_req.call_args[0][2]
            assert "actor" not in body


# == Two-step delete flow ==================================================


class TestDeleteWorkOrderPreflight:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, '{"confirmation_token": "ct-1"}'),
        ) as mock_req:
            resp = client.delete_work_order_preflight("wo-1", actor_id="user-1")
            assert resp.ok
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/wo-1/delete-preflight" in url
            body = mock_req.call_args[0][2]
            assert "request_id" in body
            assert body["actor"]["actor_type"] == "User"
            assert body["actor"]["actor_id"] == "user-1"

    def test_with_actor_dict(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.delete_work_order_preflight(
                "wo-1", actor={"actor_type": "Agent", "actor_id": "a-1"}
            )
            body = mock_req.call_args[0][2]
            assert body["actor"]["actor_type"] == "Agent"
            assert body["actor"]["actor_id"] == "a-1"


class TestDeleteWorkOrderExecute:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            resp = client.delete_work_order_execute(
                "wo-1", "ct-token-abc", actor_id="user-1"
            )
            assert resp.ok
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/wo-1/delete-execute" in url
            body = mock_req.call_args[0][2]
            assert body["confirmation_token"] == "ct-token-abc"
            assert "request_id" in body
            assert body["actor"]["actor_id"] == "user-1"

    def test_custom_request_id(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.delete_work_order_execute(
                "wo-1", "ct-1", actor_id="u-1", request_id="my-req-id"
            )
            body = mock_req.call_args[0][2]
            assert body["request_id"] == "my-req-id"


class TestRestoreWorkOrder:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            resp = client.restore_work_order("wo-1", actor_id="user-1")
            assert resp.ok
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/wo-1/restore" in url
            body = mock_req.call_args[0][2]
            assert body["actor"]["actor_id"] == "user-1"
            assert "request_id" in body

    def test_with_actor_dict_hybrid_shape(self):
        """Hybrid shape {actor_type, id} supported by _build_work_order_actor."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.restore_work_order("wo-1", actor={"actor_type": "User", "id": "u-2"})
            body = mock_req.call_args[0][2]
            assert body["actor"]["actor_type"] == "User"
            assert body["actor"]["actor_id"] == "u-2"


class TestTwoStepDeleteIntegration:
    """End-to-end flow: preflight -> execute -> restore."""

    def test_preflight_then_execute(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        preflight_resp = ApiResponse(
            200, '{"confirmation_token": "ct-abc", "affected_items": 1}'
        )
        execute_resp = ApiResponse(200, '{"deleted": true}')
        with patch.object(
            client, "_request", side_effect=[preflight_resp, execute_resp]
        ):
            pf = client.delete_work_order_preflight("wo-1", actor_id="u-1")
            assert pf.ok
            token = pf.json()["confirmation_token"]
            ex = client.delete_work_order_execute("wo-1", token, actor_id="u-1")
            assert ex.ok
            assert ex.json()["deleted"] is True

    def test_preflight_failure_skips_execute(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(404, '{"error": "not found"}')
        ):
            pf = client.delete_work_order_preflight("wo-bad", actor_id="u-1")
            assert not pf.ok

    def test_restore_after_delete(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"restored": true}')
        ):
            resp = client.restore_work_order("wo-1", actor_id="u-1")
            assert resp.ok
            assert resp.json()["restored"] is True


# == WOOperationType enum ==================================================


class TestWOOperationType:
    def test_has_23_values(self):
        """``ALL`` was 24 prior to the v0.35.3 alignment pass, which
        dropped ``CLEAR_TYPE`` (server rejects at runtime per the
        ``wo-update-ops-catalog`` fixture). The constant is retained
        for defensive parsing but excluded from the ``ALL`` tuple so
        callers can't accidentally batch it."""
        assert len(WOOperationType.ALL) == 23

    def test_create_value(self):
        assert WOOperationType.CREATE == "CreateWorkOrder"

    def test_add_blocked_by_value(self):
        assert WOOperationType.ADD_BLOCKED_BY == "AddBlockedBy"

    def test_link_labels_value(self):
        assert WOOperationType.LINK_LABELS == "LinkLabels"

    def test_update_priority_value(self):
        assert WOOperationType.UPDATE_PRIORITY == "UpdatePriority"

    def test_all_are_strings(self):
        for val in WOOperationType.ALL:
            assert isinstance(val, str)

    def test_clear_type_excluded_from_all(self):
        """Regression: server rejects ``ClearType`` at runtime
        (verified via wo-update-ops-catalog fixture). The constant
        is kept on the class for defensive parsing of server echoes
        but must NOT appear in the ``ALL`` tuple — that tuple is the
        canonical "safe to batch" set used by callers building
        envelope op lists."""
        assert WOOperationType.CLEAR_TYPE == "ClearType"
        assert "ClearType" not in WOOperationType.ALL
        assert WOOperationType.CLEAR_TYPE not in WOOperationType.ALL


# == Convenience operation methods =========================================


class TestAddDependency:
    """v0.35.3 server contract: AddBlockedBy patch is
    ``{"blocker_work_order_id": <singular uuid>}``. The previous
    plugin shape (``blocked_by_work_order_ids: [...]`` plural array)
    was rejected with 422 by the live API — silent bug fixed in
    Batch C P0-01a."""

    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.add_dependency("wo-1", "wo-blocker", actor_id="u-1")
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/update" in url
            body = mock_req.call_args[0][2]
            assert len(body["operations"]) == 1
            op = body["operations"][0]
            assert op["operation_type"] == "AddBlockedBy"
            assert op["target"]["work_order_id"] == "wo-1"
            assert op["patch"] == {"blocker_work_order_id": "wo-blocker"}
            assert "blocked_by_work_order_ids" not in op["patch"]

    def test_accepts_list_of_ids_as_separate_ops(self):
        """The server takes one blocker per op, so a list call must
        emit N ops within a single envelope (single round-trip,
        N AddBlockedBy entries)."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.add_dependency("wo-1", ["wo-a", "wo-b", "wo-c"], actor_id="u-1")
            assert mock_req.call_count == 1, "should still be a single envelope POST"
            body = mock_req.call_args[0][2]
            assert len(body["operations"]) == 3
            for i, blocker in enumerate(["wo-a", "wo-b", "wo-c"]):
                op = body["operations"][i]
                assert op["operation_type"] == "AddBlockedBy"
                assert op["target"]["work_order_id"] == "wo-1"
                assert op["patch"] == {"blocker_work_order_id": blocker}

    def test_rejects_empty_list(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="blocked_by cannot be empty"):
            client.add_dependency("wo-1", [], actor_id="u-1")


class TestRemoveDependency:
    """v0.35.3 server contract: RemoveBlockedBy patch carries
    ``blocker_work_order_id`` in the **patch**, not the target. Old
    plugin shape with the id in target was a silent bug."""

    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.remove_dependency("wo-1", "wo-blocker", actor_id="u-1")
            body = mock_req.call_args[0][2]
            op = body["operations"][0]
            assert op["operation_type"] == "RemoveBlockedBy"
            assert op["target"] == {"work_order_id": "wo-1"}
            assert op["patch"] == {"blocker_work_order_id": "wo-blocker"}


class TestReplaceDependencies:
    """ReplaceBlockedBy — replaces the full blocker set."""

    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.replace_dependencies(
                "wo-1", ["wo-a", "wo-b"], actor_id="u-1"
            )
            body = mock_req.call_args[0][2]
            op = body["operations"][0]
            assert op["operation_type"] == "ReplaceBlockedBy"
            assert op["target"] == {"work_order_id": "wo-1"}
            assert op["patch"] == {"blocker_work_order_ids": ["wo-a", "wo-b"]}

    def test_empty_list_clears_blockers(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.replace_dependencies("wo-1", [], actor_id="u-1")
            body = mock_req.call_args[0][2]
            assert body["operations"][0]["patch"] == {
                "blocker_work_order_ids": []
            }


class TestLinkBlueprints:
    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.link_blueprints("wo-1", ["bp-1", "bp-2"], actor_id="u-1")
            body = mock_req.call_args[0][2]
            op = body["operations"][0]
            assert op["operation_type"] == "LinkBlueprints"
            assert op["patch"]["blueprint_ids"] == ["bp-1", "bp-2"]


class TestUnlinkBlueprint:
    """v0.35.3 contract: UnlinkBlueprint puts ``blueprint_id`` in
    the **patch**, not the target. The previous plugin shape was a
    silent bug (422 from the live API)."""

    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.unlink_blueprint("wo-1", "bp-1", actor_id="u-1")
            body = mock_req.call_args[0][2]
            op = body["operations"][0]
            assert op["operation_type"] == "UnlinkBlueprint"
            assert op["target"] == {"work_order_id": "wo-1"}
            assert op["patch"] == {"blueprint_id": "bp-1"}


class TestLinkArtifacts:
    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.link_artifacts("wo-1", ["art-1"], actor_id="u-1")
            body = mock_req.call_args[0][2]
            op = body["operations"][0]
            assert op["operation_type"] == "LinkArtifacts"
            assert op["patch"]["artifact_ids"] == ["art-1"]


class TestUnlinkArtifact:
    """v0.35.3 contract: id in patch, not target (silent bug fixed)."""

    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.unlink_artifact("wo-1", "art-1", actor_id="u-1")
            body = mock_req.call_args[0][2]
            op = body["operations"][0]
            assert op["operation_type"] == "UnlinkArtifact"
            assert op["target"] == {"work_order_id": "wo-1"}
            assert op["patch"] == {"artifact_id": "art-1"}


class TestLinkRequirements:
    """v0.35.3 catalog: patch field is ``requirements_document_ids``
    (plural array). Earlier plugin code used ``requirements_ids``
    based on a stale probe; that field name is rejected by the
    v0.35.3 envelope."""

    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.link_requirements("wo-1", ["req-1"], actor_id="u-1")
            body = mock_req.call_args[0][2]
            op = body["operations"][0]
            assert op["operation_type"] == "LinkRequirements"
            assert op["patch"] == {"requirements_document_ids": ["req-1"]}
            assert "requirements_ids" not in op["patch"]


class TestUnlinkRequirement:
    """v0.35.3 contract: ``requirements_document_id`` (singular) in
    the patch, not the target."""

    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.unlink_requirement("wo-1", "req-1", actor_id="u-1")
            body = mock_req.call_args[0][2]
            op = body["operations"][0]
            assert op["operation_type"] == "UnlinkRequirement"
            assert op["target"] == {"work_order_id": "wo-1"}
            assert op["patch"] == {"requirements_document_id": "req-1"}


class TestLinkLabels:
    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.link_labels("wo-1", ["lbl-1", "lbl-2"], actor_id="u-1")
            body = mock_req.call_args[0][2]
            op = body["operations"][0]
            assert op["operation_type"] == "LinkLabels"
            assert op["patch"]["label_ids"] == ["lbl-1", "lbl-2"]


class TestUnlinkLabel:
    """v0.35.3 contract corroborated by direct probe 2026-05-08:
    ``label_id`` belongs in the patch, not the target."""

    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.unlink_label("wo-1", "lbl-1", actor_id="u-1")
            body = mock_req.call_args[0][2]
            op = body["operations"][0]
            assert op["operation_type"] == "UnlinkLabel"
            assert op["target"] == {"work_order_id": "wo-1"}
            assert op["patch"] == {"label_id": "lbl-1"}


class TestUpdatePriority:
    """v0.35.3 priority enum: urgent | high | medium | low | no_priority.
    The previous plugin Literal accepted ``critical`` which was a
    silent bug — the live API rejects it with 422."""

    def test_url_and_operation(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.update_priority("wo-1", "high", actor_id="u-1")
            body = mock_req.call_args[0][2]
            op = body["operations"][0]
            assert op["operation_type"] == "UpdatePriority"
            assert op["patch"]["priority"] == "high"

    def test_actor_in_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.update_priority("wo-1", "low", actor_id="u-1")
            body = mock_req.call_args[0][2]
            assert body["actor"]["actor_id"] == "u-1"

    @pytest.mark.parametrize(
        "priority", ["urgent", "high", "medium", "low", "no_priority"]
    )
    def test_accepts_all_v035_enum_values(self, priority):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.update_priority("wo-1", priority, actor_id="u-1")
            body = mock_req.call_args[0][2]
            assert body["operations"][0]["patch"]["priority"] == priority

    def test_rejects_critical_with_migration_hint(self):
        """``critical`` was silently broken in earlier plugin versions
        because the live API rejects it. The client-side guard now
        surfaces the migration hint instead of round-tripping a 422."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(client, "_request") as mock_req:
            with pytest.raises(ValueError, match="urgent"):
                client.update_priority("wo-1", "critical", actor_id="u-1")
            mock_req.assert_not_called()

    def test_rejects_unknown_priority(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="must be one of"):
            client.update_priority("wo-1", "bogus", actor_id="u-1")


class TestEnvelopeSetters:
    """Per-field setter helpers added in Batch C P0-01b. All route
    through ``_single_wo_operation`` and emit one v2 envelope op."""

    def test_update_title(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.update_title("wo-1", "New title", actor_id="u-1")
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "UpdateTitle"
            assert op["patch"] == {"title": "New title"}

    def test_update_title_rejects_empty(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="non-empty"):
            client.update_title("wo-1", "   ", actor_id="u-1")

    @pytest.mark.parametrize(
        "status",
        [
            "backlog",
            "ready",
            "in_progress",
            "in_review",
            "blocked",
            "completed",
        ],
    )
    def test_set_status_accepts_all_v035_values(self, status):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.set_status("wo-1", status, actor_id="u-1")
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "UpdateStatus"
            assert op["patch"] == {"status": status}

    def test_set_status_rejects_unknown(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="must be one of"):
            client.set_status("wo-1", "DONE", actor_id="u-1")

    @pytest.mark.parametrize(
        "wo_type",
        ["build", "fix", "requirements", "blueprint", "artifact", "other"],
    )
    def test_set_type_accepts_all_v035_values(self, wo_type):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.set_type("wo-1", wo_type, actor_id="u-1")
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "SetType"
            assert op["patch"] == {"type": wo_type}

    def test_set_type_rejects_unknown(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="must be one of"):
            client.set_type("wo-1", "task", actor_id="u-1")

    def test_set_phase(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.set_phase("wo-1", "phase-uuid", actor_id="u-1")
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "SetPhase"
            assert op["patch"] == {"phase_id": "phase-uuid"}

    def test_clear_phase(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.clear_phase("wo-1", actor_id="u-1")
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "ClearPhase"
            assert op["patch"] == {}

    def test_set_assignee(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.set_assignee("wo-1", "user-uuid", actor_id="u-1")
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "SetAssignee"
            assert op["patch"] == {"user_id": "user-uuid"}

    def test_clear_assignee(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.clear_assignee("wo-1", actor_id="u-1")
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "ClearAssignee"
            assert op["patch"] == {}

    def test_set_parent(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.set_parent("wo-child", "wo-parent", actor_id="u-1")
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "SetParent"
            assert op["patch"] == {"parent_id": "wo-parent"}

    def test_clear_parent(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.clear_parent("wo-1", actor_id="u-1")
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "ClearParent"

    def test_set_sort_order_with_after_only(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.set_sort_order("wo-1", after_id="wo-prev", actor_id="u-1")
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "UpdateSortOrder"
            assert op["patch"] == {"after_id": "wo-prev", "before_id": None}

    def test_set_sort_order_with_both(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.set_sort_order(
                "wo-1", after_id="wo-prev", before_id="wo-next", actor_id="u-1"
            )
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["patch"] == {
                "after_id": "wo-prev",
                "before_id": "wo-next",
            }

    def test_set_sort_order_rejects_neither(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="at least one of after_id"):
            client.set_sort_order("wo-1", actor_id="u-1")


class TestLegacyShimsRouteThroughV2:
    """The deprecated planner-path methods now route through the v2
    envelope and emit DeprecationWarning. Asserts both: (1) the
    warning fires, (2) the underlying call hits the v2 endpoint.

    The legacy method signatures don't accept ``actor_id``; the v2
    envelope requires an actor. The shims rely on the existing
    ``_actor_id_from_bearer_token`` JWT-sub fallback in
    ``_single_wo_operation``. Tests mock that fallback to avoid
    requiring a real JWT-bearing token."""

    def test_update_work_order_status_routes_through_envelope(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with (
            patch.object(
                client, "_actor_id_from_bearer_token", return_value="jwt-user"
            ),
            patch.object(
                client, "_request", return_value=ApiResponse(200, "{}")
            ) as mock_req,
            warnings.catch_warnings(record=True) as caught,
        ):
            warnings.simplefilter("always")
            client.update_work_order_status("wo-1", "ready")
            assert any(
                issubclass(w.category, DeprecationWarning) for w in caught
            )
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/update" in url
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "UpdateStatus"
            assert op["patch"] == {"status": "ready"}

    def test_assign_work_order_routes_through_envelope(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with (
            patch.object(
                client, "_actor_id_from_bearer_token", return_value="jwt-user"
            ),
            patch.object(
                client, "_request", return_value=ApiResponse(200, "{}")
            ) as mock_req,
            warnings.catch_warnings(record=True) as caught,
        ):
            warnings.simplefilter("always")
            client.assign_work_order("wo-1", "user-uuid")
            assert any(
                issubclass(w.category, DeprecationWarning) for w in caught
            )
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "SetAssignee"
            assert op["patch"] == {"user_id": "user-uuid"}

    def test_unassign_work_order_routes_through_envelope(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with (
            patch.object(
                client, "_actor_id_from_bearer_token", return_value="jwt-user"
            ),
            patch.object(
                client, "_request", return_value=ApiResponse(200, "{}")
            ) as mock_req,
            warnings.catch_warnings(record=True) as caught,
        ):
            warnings.simplefilter("always")
            client.unassign_work_order("wo-1")
            assert any(
                issubclass(w.category, DeprecationWarning) for w in caught
            )
            op = mock_req.call_args[0][2]["operations"][0]
            assert op["operation_type"] == "ClearAssignee"

    def test_update_work_order_phase_resolves_phase_id_then_routes(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        list_resp = ApiResponse(
            200, json.dumps({"phases": [
                {"id": "phase-1", "number": 1},
                {"id": "phase-2", "number": 2},
            ]}),
        )
        envelope_resp = ApiResponse(200, "{}")
        with (
            patch.object(
                client, "_actor_id_from_bearer_token", return_value="jwt-user"
            ),
            patch.object(
                client, "_request", side_effect=[list_resp, envelope_resp]
            ) as mock_req,
            warnings.catch_warnings(record=True) as caught,
        ):
            warnings.simplefilter("always")
            client.update_work_order_phase("wo-1", 2)
            assert any(
                issubclass(w.category, DeprecationWarning) for w in caught
            )
            assert mock_req.call_count == 2
            envelope_call = mock_req.call_args_list[1]
            op = envelope_call[0][2]["operations"][0]
            assert op["operation_type"] == "SetPhase"
            assert op["patch"] == {"phase_id": "phase-2"}

    def test_update_work_order_phase_404_when_phase_number_missing(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        list_resp = ApiResponse(
            200, json.dumps({"phases": [{"id": "phase-1", "number": 1}]}),
        )
        with patch.object(client, "_request", return_value=list_resp):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", DeprecationWarning)
                resp = client.update_work_order_phase("wo-1", 99)
                assert resp.status == 404
                assert "phase_number 99 not found" in resp.body
                assert resp.recovery_hint is not None

    def test_update_work_order_sequence_raises_not_implemented(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(NotImplementedError, match="set_sort_order"):
            client.update_work_order_sequence("wo-1", "phase-1", 5)


class TestPRLinkageRemoved:
    """Per P1-08: link/unlink PR helpers raise NotImplementedError —
    PR linkage on v0.35.3 is read-only via list_linked_pull_requests
    and the GitHub-webhook PR-description-mention flow."""

    def test_link_pull_request_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(NotImplementedError, match="webhook"):
            client.link_pull_request("wo-1", 42, "owner/repo")

    def test_unlink_pull_request_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(NotImplementedError, match="webhook"):
            client.unlink_pull_request("wo-1", 42, "owner/repo")


class TestJwtActorIdFallback:
    """Covers _single_wo_operation's implicit JWT-based actor lookup.

    All convenience methods route through _single_wo_operation, so one
    test here covers the fallback for every v2 operation method.
    """

    def test_jwt_sub_used_when_no_actor_id_provided(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with (
            patch.object(
                client, "_actor_id_from_bearer_token", return_value="jwt-user-id"
            ),
            patch.object(
                client, "_request", return_value=ApiResponse(200, "{}")
            ) as mock_req,
        ):
            client.update_priority("wo-1", "high")
            body = mock_req.call_args[0][2]
            assert body["actor"]["actor_id"] == "jwt-user-id"
            assert body["actor"]["actor_type"] == "User"

    def test_explicit_actor_id_overrides_jwt_lookup(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with (
            patch.object(
                client, "_actor_id_from_bearer_token", return_value="jwt-user-id"
            ) as mock_jwt,
            patch.object(
                client, "_request", return_value=ApiResponse(200, "{}")
            ) as mock_req,
        ):
            client.update_priority("wo-1", "high", actor_id="explicit-user")
            body = mock_req.call_args[0][2]
            assert body["actor"]["actor_id"] == "explicit-user"
            mock_jwt.assert_not_called()

    def test_raises_when_jwt_lookup_returns_none(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with (
            patch.object(client, "_actor_id_from_bearer_token", return_value=None),
            patch.object(client, "_request", return_value=ApiResponse(200, "{}")),
        ):
            with pytest.raises(ValueError, match="No actor identity"):
                client.update_priority("wo-1", "high")


class TestActorIdFromBearerToken:
    """``_actor_id_from_bearer_token`` is a best-effort fallback used
    by ``create_full_work_order`` and the v2 op wrappers when the
    caller didn't pass ``actor_id`` or ``actor`` explicitly. It must
    return ``None`` (not raise) on every failure path so the upstream
    code can decide whether to ask the caller for an explicit identity
    or proceed with one of the other actor sources."""

    def test_missing_token_returns_none(self):
        client = SoftwareFactoryClient("", "proj-1")
        assert client._actor_id_from_bearer_token() is None

    def test_decode_failure_logs_debug_and_returns_none(self, caplog):
        """A non-JWT token (e.g. an X-App-Key value) raises ValueError
        in the decoder. The fallback must swallow it but emit a DEBUG
        log so operators can tell, when they enable debug logging,
        whether the missing actor identity is "no token" or "token
        present but unparseable"."""
        client = SoftwareFactoryClient("not-a-jwt", "proj-1")
        with patch(
            "jwt_utils.decode_jwt_payload",
            side_effect=ValueError("malformed token"),
        ):
            with caplog.at_level("DEBUG", logger="_mixin_work_orders"):
                result = client._actor_id_from_bearer_token()
        assert result is None
        # Decode failure surfaces in the DEBUG log so operators have a
        # breadcrumb without it polluting WARNING/ERROR streams in
        # benign cases (e.g. X-App-Key auth).
        assert any(
            "decode bearer token" in rec.getMessage()
            and "malformed token" in rec.getMessage()
            for rec in caplog.records
        )

    def test_payload_without_sub_returns_none(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch(
            "jwt_utils.decode_jwt_payload", return_value={"iss": "cognito"}
        ):
            assert client._actor_id_from_bearer_token() is None

    def test_payload_with_sub_returns_it(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch(
            "jwt_utils.decode_jwt_payload",
            return_value={"sub": "user-uuid-123"},
        ):
            assert client._actor_id_from_bearer_token() == "user-uuid-123"


class TestUpdateWorkOrdersDirectJwtFallback:
    """Direct callers of ``update_work_orders`` (i.e. callers that
    don't go through ``_single_wo_operation`` or another wrapper) must
    get the JWT 'sub' fallback for free now that
    ``_build_work_order_actor`` is the single resolution point. Before
    the centralization fix, the wrapper layer pre-resolved the actor
    and direct ``update_work_orders`` callers had to thread the lookup
    themselves — an asymmetry that caused 'No actor identity provided'
    failures on perfectly valid Cognito-token clients."""

    def test_jwt_fallback_used_when_called_directly(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        op = client._build_work_order_operation(
            "UpdateStatus", {"status": "in_progress"}, {"work_order_id": "wo-1"}
        )
        with (
            patch.object(
                client, "_actor_id_from_bearer_token", return_value="jwt-user"
            ) as mock_jwt,
            patch.object(
                client, "_request", return_value=ApiResponse(200, "{}")
            ) as mock_req,
        ):
            client.update_work_orders([op])
            body = mock_req.call_args[0][2]
            assert body["actor"]["actor_id"] == "jwt-user"
            assert body["actor"]["actor_type"] == "User"
            mock_jwt.assert_called_once()

    def test_explicit_actor_id_skips_jwt_lookup(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        op = client._build_work_order_operation(
            "UpdateStatus", {"status": "in_progress"}, {"work_order_id": "wo-1"}
        )
        with (
            patch.object(
                client, "_actor_id_from_bearer_token", return_value="jwt-user"
            ) as mock_jwt,
            patch.object(
                client, "_request", return_value=ApiResponse(200, "{}")
            ) as mock_req,
        ):
            client.update_work_orders([op], actor_id="explicit")
            body = mock_req.call_args[0][2]
            assert body["actor"]["actor_id"] == "explicit"
            mock_jwt.assert_not_called()

    def test_no_identity_anywhere_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        op = client._build_work_order_operation(
            "UpdateStatus", {"status": "in_progress"}, {"work_order_id": "wo-1"}
        )
        with patch.object(
            client, "_actor_id_from_bearer_token", return_value=None
        ):
            with pytest.raises(ValueError) as excinfo:
                client.update_work_orders([op])
        msg = str(excinfo.value)
        # Same message contract as create_full_work_order — names all
        # three actor sources so operators can target the right fix.
        assert "actor_id" in msg
        assert "JWT 'sub'" in msg or "JWT \"sub\"" in msg
        assert "DEBUG" in msg


class TestCreateFullWorkOrderActorErrorMessage:
    def test_error_names_all_three_actor_sources(self):
        """When no actor identity can be resolved,
        ``create_full_work_order`` must raise a ValueError that names
        each of the three legitimate actor sources (actor_id, actor,
        Cognito JWT 'sub') and points at the DEBUG log for the decode
        failure path. A vague "requires actor_id" error sent users
        chasing the wrong fix."""
        client = SoftwareFactoryClient("", "proj-1")
        with pytest.raises(ValueError) as excinfo:
            client.create_full_work_order("Title", "# Body")
        msg = str(excinfo.value)
        assert "actor_id" in msg
        assert "actor" in msg
        assert "JWT 'sub'" in msg or "JWT \"sub\"" in msg
        assert "DEBUG" in msg
