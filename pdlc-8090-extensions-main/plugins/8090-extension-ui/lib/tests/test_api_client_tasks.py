"""Tests for project-scoped task polling — ``TasksMixin``.

The ``/common/tasks/status`` endpoint is "list since timestamp", not
"poll by id". These tests verify the body shape, the ISO-8601 UTC
millisecond formatting, and the client-side ``wait_for_task`` filter
loop documented in
``lib/tests/fixtures/live-2026-05-08/common-tasks-status.md``.
"""

import json
from datetime import datetime, timezone, timedelta
from unittest.mock import patch

import pytest

from api_client_8090 import ApiResponse, SoftwareFactoryClient
from _mixin_tasks import TERMINAL_TASK_STATES, _to_iso8601_z


class TestIso8601Formatting:
    """The wire format must match the live UI: ISO-8601 UTC with
    millisecond precision and a trailing ``Z``
    (e.g. ``2026-05-08T15:35:23.136Z``)."""

    def test_naive_datetime_treated_as_utc(self):
        dt = datetime(2026, 5, 8, 15, 35, 23, 136000)
        assert _to_iso8601_z(dt) == "2026-05-08T15:35:23.136Z"

    def test_aware_utc_datetime_formatted_with_z(self):
        dt = datetime(2026, 5, 8, 15, 35, 23, 136000, tzinfo=timezone.utc)
        assert _to_iso8601_z(dt) == "2026-05-08T15:35:23.136Z"

    def test_non_utc_datetime_converted_to_utc(self):
        offset = timezone(timedelta(hours=-7))
        dt = datetime(2026, 5, 8, 8, 35, 23, 136000, tzinfo=offset)
        assert _to_iso8601_z(dt) == "2026-05-08T15:35:23.136Z"

    def test_zero_microseconds_render_as_000(self):
        dt = datetime(2026, 5, 8, 15, 35, 23, 0, tzinfo=timezone.utc)
        assert _to_iso8601_z(dt) == "2026-05-08T15:35:23.000Z"

    def test_truncates_to_millisecond_precision(self):
        dt = datetime(2026, 5, 8, 15, 35, 23, 999999, tzinfo=timezone.utc)
        assert _to_iso8601_z(dt) == "2026-05-08T15:35:23.999Z"


class TestListRecentTaskStatuses:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 5, 8, 15, 35, 23, 136000, tzinfo=timezone.utc)
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.list_recent_task_statuses(updated_from=since)
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert url.endswith("/common/tasks/status")

    def test_default_body_shape(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 5, 8, 15, 35, 23, 136000, tzinfo=timezone.utc)
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.list_recent_task_statuses(updated_from=since)
            body = mock_req.call_args[0][2]
            assert body == {
                "sort_by": "updated_at",
                "sort_order": "desc",
                "page": 1,
                "page_size": 200,
                "filters": {
                    "project_id": "proj-1",
                    "updated_from": "2026-05-08T15:35:23.136Z",
                },
            }

    def test_custom_pagination_and_sort(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 1, 1, tzinfo=timezone.utc)
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.list_recent_task_statuses(
                updated_from=since,
                sort_by="created_at",
                sort_order="asc",
                page=3,
                page_size=50,
            )
            body = mock_req.call_args[0][2]
            assert body["sort_by"] == "created_at"
            assert body["sort_order"] == "asc"
            assert body["page"] == 3
            assert body["page_size"] == 50

    def test_project_id_from_client(self):
        client = SoftwareFactoryClient("tok", "my-proj")
        since = datetime(2026, 1, 1, tzinfo=timezone.utc)
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.list_recent_task_statuses(updated_from=since)
            body = mock_req.call_args[0][2]
            assert body["filters"]["project_id"] == "my-proj"

    def test_error_propagation_500(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 1, 1, tzinfo=timezone.utc)
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(500, '{"error": "server error"}'),
        ):
            resp = client.list_recent_task_statuses(updated_from=since)
            assert not resp.ok
            assert resp.status == 500


class TestWaitForTask:
    """Client-side filter loop: poll list_recent_task_statuses,
    advance ``since`` to the newest seen ``updated_at``, return when
    the matching task reaches a terminal state, or 408 on timeout."""

    def test_terminal_success_on_first_poll(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 5, 8, 15, 0, 0, tzinfo=timezone.utc)
        page = json.dumps(
            {
                "statuses": [
                    {
                        "id": "task-1",
                        "status": "SUCCESS",
                        "updated_at": "2026-05-08T15:01:00.000Z",
                        "result": {"foo": "bar"},
                    },
                ]
            }
        )
        with patch.object(
            client, "_request", return_value=ApiResponse(200, page)
        ) as mock_req:
            with patch("_mixin_tasks.time.sleep"):
                resp = client.wait_for_task(
                    "task-1", since=since, timeout_s=10, poll_interval_s=1
                )
            assert resp.status == 200
            assert resp.json()["id"] == "task-1"
            assert resp.json()["status"] == "SUCCESS"
            assert mock_req.call_count == 1, "should not poll again after terminal"

    def test_terminal_failed_returns_status_dict(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 5, 8, 15, 0, 0, tzinfo=timezone.utc)
        page = json.dumps(
            {
                "statuses": [
                    {
                        "id": "task-1",
                        "status": "FAILED",
                        "updated_at": "2026-05-08T15:01:00.000Z",
                        "progress_message": "boom",
                    },
                ]
            }
        )
        with patch.object(client, "_request", return_value=ApiResponse(200, page)):
            with patch("_mixin_tasks.time.sleep"):
                resp = client.wait_for_task(
                    "task-1", since=since, timeout_s=10, poll_interval_s=1
                )
            assert resp.status == 200
            assert resp.json()["status"] == "FAILED"

    def test_polls_until_terminal_advancing_cursor(self):
        """First poll returns RUNNING; second poll returns SUCCESS.
        The cursor on the second poll must be **strictly past** the
        first poll's newest ``updated_at`` — the server's
        ``updated_from`` filter is inclusive, so passing the boundary
        value verbatim re-fetches the boundary row on every poll. We
        advance by one millisecond (the wire-format precision) to
        avoid the redundant fetch without skipping any neighbor that
        updated within the same ms (those were already returned in
        the prior page)."""
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 5, 8, 15, 0, 0, tzinfo=timezone.utc)
        page1 = json.dumps(
            {
                "statuses": [
                    {
                        "id": "task-1",
                        "status": "RUNNING",
                        "updated_at": "2026-05-08T15:01:00.000Z",
                        "progress_percentage": 50,
                    },
                ]
            }
        )
        page2 = json.dumps(
            {
                "statuses": [
                    {
                        "id": "task-1",
                        "status": "SUCCESS",
                        "updated_at": "2026-05-08T15:02:00.000Z",
                    },
                ]
            }
        )
        with (
            patch.object(
                client,
                "_request",
                side_effect=[ApiResponse(200, page1), ApiResponse(200, page2)],
            ) as mock_req,
            patch("_mixin_tasks.time.sleep"),
            patch("_mixin_tasks.time.monotonic", side_effect=[0, 0, 1, 1]),
        ):
            resp = client.wait_for_task(
                "task-1", since=since, timeout_s=10, poll_interval_s=1
            )
            assert resp.status == 200
            assert resp.json()["status"] == "SUCCESS"
            assert mock_req.call_count == 2

            poll1_cursor = mock_req.call_args_list[0][0][2]["filters"]["updated_from"]
            poll2_cursor = mock_req.call_args_list[1][0][2]["filters"]["updated_from"]
            assert poll1_cursor == "2026-05-08T15:00:00.000Z"
            # +1 ms past the boundary so the inclusive server filter
            # doesn't return the RUNNING row again.
            assert poll2_cursor == "2026-05-08T15:01:00.001Z", (
                "cursor must advance one ms past the newest updated_at "
                "seen on the prior page (inclusive server filter)"
            )

    def test_cursor_skips_inclusive_boundary_row(self):
        """Concrete regression: a stuck task whose only updated_at
        is the boundary value must NOT be re-fetched on poll 2 — the
        cursor advances past it. We simulate two polls returning the
        same RUNNING row and verify the second poll's cursor is one
        ms past the row's updated_at, never equal to it."""
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 5, 8, 15, 0, 0, tzinfo=timezone.utc)
        running = json.dumps(
            {
                "statuses": [
                    {
                        "id": "task-1",
                        "status": "RUNNING",
                        "updated_at": "2026-05-08T15:01:00.500Z",
                    }
                ]
            }
        )
        with (
            patch.object(
                client,
                "_request",
                side_effect=[ApiResponse(200, running), ApiResponse(200, running)],
            ) as mock_req,
            patch("_mixin_tasks.time.sleep"),
            patch("_mixin_tasks.time.monotonic", side_effect=[0, 0, 100, 100]),
        ):
            resp = client.wait_for_task(
                "task-1", since=since, timeout_s=10, poll_interval_s=1
            )
            assert resp.status == 408
            poll2_cursor = mock_req.call_args_list[1][0][2]["filters"]["updated_from"]
            assert poll2_cursor == "2026-05-08T15:01:00.501Z"

    def test_ignores_other_task_ids(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 5, 8, 15, 0, 0, tzinfo=timezone.utc)
        page1 = json.dumps(
            {
                "statuses": [
                    {
                        "id": "other-task",
                        "status": "SUCCESS",
                        "updated_at": "2026-05-08T15:01:00.000Z",
                    },
                ]
            }
        )
        page2 = json.dumps(
            {
                "statuses": [
                    {
                        "id": "task-1",
                        "status": "SUCCESS",
                        "updated_at": "2026-05-08T15:02:00.000Z",
                    },
                ]
            }
        )
        with (
            patch.object(
                client,
                "_request",
                side_effect=[ApiResponse(200, page1), ApiResponse(200, page2)],
            ),
            patch("_mixin_tasks.time.sleep"),
            patch("_mixin_tasks.time.monotonic", side_effect=[0, 0, 1, 1]),
        ):
            resp = client.wait_for_task(
                "task-1", since=since, timeout_s=10, poll_interval_s=1
            )
            assert resp.json()["id"] == "task-1"

    def test_timeout_returns_408_with_last_seen(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 5, 8, 15, 0, 0, tzinfo=timezone.utc)
        running_page = json.dumps(
            {
                "statuses": [
                    {
                        "id": "task-1",
                        "status": "RUNNING",
                        "updated_at": "2026-05-08T15:01:00.000Z",
                        "progress_percentage": 50,
                    },
                ]
            }
        )
        with (
            patch.object(
                client, "_request", return_value=ApiResponse(200, running_page)
            ),
            patch("_mixin_tasks.time.sleep"),
            patch(
                "_mixin_tasks.time.monotonic",
                side_effect=[0, 100, 100],
            ),
        ):
            resp = client.wait_for_task(
                "task-1", since=since, timeout_s=10, poll_interval_s=1
            )
            assert resp.status == 408
            assert resp.recovery_hint is not None
            data = resp.json()
            assert data["task_id"] == "task-1"
            assert data["timed_out_after_s"] == 10
            assert data["last_seen"]["status"] == "RUNNING"

    def test_timeout_returns_408_when_task_never_seen(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 5, 8, 15, 0, 0, tzinfo=timezone.utc)
        empty_page = json.dumps({"statuses": []})
        with (
            patch.object(
                client, "_request", return_value=ApiResponse(200, empty_page)
            ),
            patch("_mixin_tasks.time.sleep"),
            patch("_mixin_tasks.time.monotonic", side_effect=[0, 100, 100]),
        ):
            resp = client.wait_for_task(
                "task-1", since=since, timeout_s=10, poll_interval_s=1
            )
            assert resp.status == 408
            data = resp.json()
            assert data["last_seen"] is None

    def test_upstream_error_short_circuits(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 5, 8, 15, 0, 0, tzinfo=timezone.utc)
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(500, '{"error": "boom"}'),
        ):
            resp = client.wait_for_task(
                "task-1", since=since, timeout_s=10, poll_interval_s=1
            )
            assert resp.status == 500

    def test_rejects_sub_second_poll_interval(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        since = datetime(2026, 5, 8, 15, 0, 0, tzinfo=timezone.utc)
        with pytest.raises(ValueError, match=">= 1 second"):
            client.wait_for_task(
                "task-1", since=since, timeout_s=10, poll_interval_s=0.5
            )


class TestTerminalStateConstant:
    def test_terminal_states_are_success_and_failed(self):
        assert set(TERMINAL_TASK_STATES) == {"SUCCESS", "FAILED"}


class TestTasksCapabilities:
    def test_list_task_statuses_capability(self):
        result = SoftwareFactoryClient.check_capability("list", "task_statuses")
        assert result["exists"] is True
        assert result["method"] == "list_recent_task_statuses"

    def test_wait_for_task_capability(self):
        result = SoftwareFactoryClient.check_capability("read", "task_wait")
        assert result["exists"] is True
        assert result["method"] == "wait_for_task"
