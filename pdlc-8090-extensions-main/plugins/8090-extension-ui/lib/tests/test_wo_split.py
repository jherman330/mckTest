"""Tests for scripts/wo_split.py — work order split utility."""

from __future__ import annotations

import json
import sys
from unittest.mock import MagicMock, patch

import pytest

from api_client_8090 import ApiResponse

import wo_split


@pytest.fixture()
def mock_client():
    return MagicMock()


# -- _get_phase_id ---------------------------------------------------------


class TestGetPhaseId:
    def test_from_top_level_phase_id(self, mock_client):
        wo = {"phase_id": "phase-abc-uuid"}
        assert wo_split._get_phase_id(mock_client, wo) == "phase-abc-uuid"
        mock_client.list_work_orders_grouped.assert_not_called()

    def test_from_nested_phase_id(self, mock_client):
        wo = {"phase": {"id": "phase-nested-uuid"}}
        assert wo_split._get_phase_id(mock_client, wo) == "phase-nested-uuid"

    def test_from_nested_phase_id_alt_key(self, mock_client):
        wo = {"phase": {"phase_id": "phase-alt-uuid"}}
        assert wo_split._get_phase_id(mock_client, wo) == "phase-alt-uuid"

    def test_top_level_wins_over_nested(self, mock_client):
        wo = {
            "phase_id": "phase-top",
            "phase": {"id": "phase-nested"},
        }
        assert wo_split._get_phase_id(mock_client, wo) == "phase-top"

    def test_no_phase_info_returns_none(self, mock_client):
        wo = {}
        assert wo_split._get_phase_id(mock_client, wo) is None

    def test_phase_dict_without_id_returns_none(self, mock_client):
        wo = {"phase": {"name": "Design", "number": 2}}
        assert wo_split._get_phase_id(mock_client, wo) is None

    def test_null_phase_id_returns_none(self, mock_client):
        wo = {"phase_id": None}
        assert wo_split._get_phase_id(mock_client, wo) is None


# -- _get_blueprint_id -----------------------------------------------------


class TestGetBlueprintId:
    def test_legacy_field(self, mock_client):
        wo = {"blueprint_id": "bp-legacy"}
        assert wo_split._get_blueprint_id(mock_client, "wo-1", wo) == "bp-legacy"

    def test_from_linked_contexts(self, mock_client):
        wo = {"blueprint_id": None}
        mock_client.get_work_order_detail.return_value = ApiResponse(
            status=200,
            body=json.dumps(
                {
                    "linked_contexts": [
                        {"context_type": "blueprint", "context_entity_id": "bp-linked"},
                    ]
                }
            ),
        )
        assert wo_split._get_blueprint_id(mock_client, "wo-1", wo) == "bp-linked"

    def test_no_blueprint_returns_none(self, mock_client):
        wo = {}
        mock_client.get_work_order_detail.return_value = ApiResponse(
            status=200, body=json.dumps({"linked_contexts": []})
        )
        assert wo_split._get_blueprint_id(mock_client, "wo-1", wo) is None

    def test_api_error_returns_none(self, mock_client):
        wo = {}
        mock_client.get_work_order_detail.side_effect = RuntimeError("fail")
        assert wo_split._get_blueprint_id(mock_client, "wo-1", wo) is None

    def test_non_blueprint_context_ignored(self, mock_client):
        wo = {}
        mock_client.get_work_order_detail.return_value = ApiResponse(
            status=200,
            body=json.dumps(
                {
                    "linked_contexts": [
                        {"context_type": "requirement", "context_entity_id": "req-1"},
                    ]
                }
            ),
        )
        assert wo_split._get_blueprint_id(mock_client, "wo-1", wo) is None


# -- split_one -------------------------------------------------------------


class TestSplitOne:
    def _setup_happy_path(self, mock_client):
        mock_client.get_work_order.return_value = ApiResponse(
            status=200,
            body=json.dumps(
                {
                    "work_order_number": 42,
                    "title": "Original WO",
                    "blueprint_id": "bp-1",
                    "phase_id": "phase-2-uuid",
                }
            ),
        )
        mock_client.get_work_order_detail.return_value = ApiResponse(
            status=200, body=json.dumps({"linked_contexts": []})
        )
        mock_client.create_full_work_order.return_value = ApiResponse(
            status=201,
            body=json.dumps({"id": "new-wo-id", "work_order_number": 43}),
        )
        mock_client.create_work_order_comment.return_value = ApiResponse(
            status=200, body="{}"
        )
        mock_client.set_status.return_value = ApiResponse(status=200, body="{}")

    def test_success(self, mock_client):
        self._setup_happy_path(mock_client)
        result = wo_split.split_one(
            mock_client, "wo-1", "Done A, B", "Still need C", "Custom title"
        )
        assert result["ok"] is True
        assert result["new_wo_number"] == 43
        assert result["new_wo_id"] == "new-wo-id"
        assert result["old_wo_number"] == 42
        mock_client.create_full_work_order.assert_called_once()
        call_args = mock_client.create_full_work_order.call_args
        assert call_args[0][0] == "Custom title"
        kwargs = call_args.kwargs
        assert kwargs["status"] == "backlog"
        assert kwargs["phase_id"] == "phase-2-uuid"
        assert kwargs["blueprint_id"] == "bp-1"
        assert "phase_number" not in kwargs
        assert "assignee_name_or_email" not in kwargs

    def test_default_title(self, mock_client):
        self._setup_happy_path(mock_client)
        wo_split.split_one(mock_client, "wo-1", "done", "remaining")
        title_arg = mock_client.create_full_work_order.call_args[0][0]
        assert "remaining scope" in title_arg
        assert "WO-42" in title_arg

    def test_fetch_failure(self, mock_client):
        mock_client.get_work_order.return_value = ApiResponse(status=404, body="{}")
        result = wo_split.split_one(mock_client, "wo-bad", "x", "y")
        assert result["ok"] is False
        assert "fetch failed" in result["error"]

    def test_create_failure(self, mock_client):
        mock_client.get_work_order.return_value = ApiResponse(
            status=200, body=json.dumps({"work_order_number": 1, "title": "T"})
        )
        mock_client.get_work_order_detail.return_value = ApiResponse(
            status=200, body=json.dumps({"linked_contexts": []})
        )
        mock_client.create_full_work_order.return_value = ApiResponse(
            status=500, body="{}"
        )
        result = wo_split.split_one(mock_client, "wo-1", "x", "y")
        assert result["ok"] is False
        assert "create failed" in result["error"]

    def test_exception_caught(self, mock_client):
        mock_client.get_work_order.side_effect = RuntimeError("network error")
        result = wo_split.split_one(mock_client, "wo-1", "x", "y")
        assert result["ok"] is False
        assert "network error" in result["error"]


# -- main arg parsing -----------------------------------------------------


class TestMainArgParsing:
    @patch.object(wo_split, "get_client")
    @patch.object(wo_split, "split_one")
    def test_single_wo_mode(self, mock_split, mock_get_client, capsys):
        mock_get_client.return_value = MagicMock()
        mock_split.return_value = {
            "ok": True,
            "old_wo_id": "wo-1",
            "old_wo_number": 1,
            "new_wo_number": 2,
            "new_wo_id": "new-wo-id-1234",
        }
        with patch.object(
            sys,
            "argv",
            [
                "wo_split.py",
                "proj-uuid",
                "wo-1",
                "--completed-summary",
                "did A",
                "--remaining-scope",
                "need B",
                "--new-title",
                "Custom",
            ],
        ):
            with pytest.raises(SystemExit) as exc_info:
                wo_split.main()
            assert exc_info.value.code == 0

        mock_split.assert_called_once_with(
            mock_get_client.return_value,
            "wo-1",
            "did A",
            "need B",
            "Custom",
        )

    @patch.object(wo_split, "get_client")
    @patch.object(wo_split, "split_one")
    def test_batch_mode(self, mock_split, mock_get_client, tmp_path, capsys):
        mock_get_client.return_value = MagicMock()
        mock_split.return_value = {
            "ok": True,
            "old_wo_id": "wo-1",
            "old_wo_number": 1,
            "new_wo_number": 2,
            "new_wo_id": "new-id-abcdefgh",
        }
        batch_file = tmp_path / "batch.json"
        batch_file.write_text(
            json.dumps(
                [
                    {
                        "wo_id": "wo-1",
                        "completed_summary": "done",
                        "remaining_scope": "todo",
                    },
                    {
                        "wo_id": "wo-2",
                        "completed_summary": "done2",
                        "remaining_scope": "todo2",
                        "new_title": "T2",
                    },
                ]
            )
        )

        with patch.object(
            sys,
            "argv",
            ["wo_split.py", "proj-uuid", "--batch", str(batch_file)],
        ):
            with pytest.raises(SystemExit) as exc_info:
                wo_split.main()
            assert exc_info.value.code == 0

        assert mock_split.call_count == 2

    @patch.object(
        wo_split, "get_client", side_effect=wo_split.ClientSetupError("no token")
    )
    def test_client_setup_error(self, mock_get_client, capsys):
        with patch.object(
            sys,
            "argv",
            [
                "wo_split.py",
                "proj-uuid",
                "wo-1",
                "--completed-summary",
                "x",
                "--remaining-scope",
                "y",
            ],
        ):
            with pytest.raises(SystemExit) as exc_info:
                wo_split.main()
            assert exc_info.value.code == 1

    def test_missing_required_args(self, capsys):
        with patch.object(sys, "argv", ["wo_split.py", "proj-uuid", "wo-1"]):
            with pytest.raises(SystemExit):
                wo_split.main()

    @patch.object(wo_split, "get_client")
    @patch.object(wo_split, "split_one")
    def test_mixed_results_exit_code(
        self, mock_split, mock_get_client, tmp_path, capsys
    ):
        mock_get_client.return_value = MagicMock()
        mock_split.side_effect = [
            {
                "ok": True,
                "old_wo_id": "w1",
                "old_wo_number": 1,
                "new_wo_number": 2,
                "new_wo_id": "nw-12345678",
            },
            {"ok": False, "old_wo_id": "w2", "error": "boom"},
        ]
        batch_file = tmp_path / "batch.json"
        batch_file.write_text(
            json.dumps(
                [
                    {"wo_id": "w1", "completed_summary": "a", "remaining_scope": "b"},
                    {"wo_id": "w2", "completed_summary": "c", "remaining_scope": "d"},
                ]
            ),
            encoding="utf-8",
        )
        with patch.object(
            sys, "argv", ["wo_split.py", "proj-uuid", "--batch", str(batch_file)]
        ):
            with pytest.raises(SystemExit) as exc_info:
                wo_split.main()
            assert exc_info.value.code == 1
