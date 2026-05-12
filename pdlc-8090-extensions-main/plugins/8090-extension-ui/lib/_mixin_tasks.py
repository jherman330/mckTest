"""Project-scoped task polling — ``/common/tasks/status``.

The ``/common/tasks/status`` endpoint is **not** a "poll-by-task-id"
surface as the v0.31 gap analysis speculated. The verified v0.35.3
contract is "list recent task statuses since {timestamp}", paginated
and sortable.

Use cases observed in live traffic (2026-05-08 capture):

- Dashboard: poll for recent ``software_factory.common.codebase_indexing``
  task progress.
- Other long-running tasks (blueprint init, requirements ingestion,
  etc.) surface here too. Validator theme analysis has its own
  dedicated status endpoint
  (``/validator/{pid}/theme-analysis-status``); do NOT poll
  ``/common/tasks/status`` for theme analysis.
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING, Literal

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


TaskSortBy = Literal["updated_at", "created_at"]
TaskSortOrder = Literal["asc", "desc"]
TaskState = Literal["PENDING", "RUNNING", "SUCCESS", "FAILED"]
TERMINAL_TASK_STATES: tuple[str, ...] = ("SUCCESS", "FAILED")


def _to_iso8601_z(dt: datetime) -> str:
    """Format a datetime as an ISO-8601 UTC string with millisecond
    precision, matching the live UI's wire format
    (``2026-05-08T15:35:23.136Z``)."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.") + f"{dt.microsecond // 1000:03d}Z"


class TasksMixin(_MixinBase):
    def list_recent_task_statuses(
        self,
        *,
        updated_from: datetime,
        sort_by: TaskSortBy = "updated_at",
        sort_order: TaskSortOrder = "desc",
        page: int = 1,
        page_size: int = 200,
    ) -> ApiResponse:
        """List recent task statuses for this project (since-timestamp).

        Args:
            updated_from: Lower bound on the task's ``updated_at``
                timestamp. ``datetime`` is rendered as ISO-8601 UTC
                with millisecond precision, e.g.
                ``2026-05-08T15:35:23.136Z``. Required — the server
                rejects calls without an ``updated_from`` filter.
            sort_by: ``updated_at`` (default) or ``created_at``.
            sort_order: ``desc`` (default) or ``asc``.
            page: 1-based page number.
            page_size: Page size; server default is 200.

        Returns:
            ``{organization_id, statuses: [{id, name, status,
            progress_percentage, progress_metadata, progress_message,
            parameters, result, project_id, created_at, updated_at,
            organization_id}], total_count, page, page_size}``.

        Note:
            ``status`` is one of ``PENDING``, ``RUNNING``, ``SUCCESS``,
            ``FAILED`` — see :data:`TERMINAL_TASK_STATES` for the two
            terminal values.
        """
        body = {
            "sort_by": sort_by,
            "sort_order": sort_order,
            "page": page,
            "page_size": page_size,
            "filters": {
                "project_id": self._project_id,
                "updated_from": _to_iso8601_z(updated_from),
            },
        }
        url = f"{API_BASE}/common/tasks/status"
        return self._request("POST", url, body)

    def wait_for_task(
        self,
        task_id: str,
        *,
        since: datetime,
        timeout_s: float = 300.0,
        poll_interval_s: float = 2.0,
    ) -> ApiResponse:
        """Poll ``/common/tasks/status`` until a specific task reaches
        a terminal state, or until *timeout_s* elapses.

        The endpoint is "list since timestamp", not "fetch by id"; this
        helper implements the client-side filter loop documented in
        the verified API capture.

        Strategy:

        1. Call :meth:`list_recent_task_statuses` with ``since``.
        2. Filter the returned ``statuses`` array for the matching
           ``task_id``.
        3. If found and ``status in TERMINAL_TASK_STATES``, return a
           synthetic :class:`ApiResponse` carrying that single status
           dict as the body (preserving headers from the last poll).
        4. Otherwise, advance ``since`` to the most recent
           ``updated_at`` we observed (or the original ``since`` when
           the page was empty), sleep ``poll_interval_s``, and retry.

        Args:
            task_id: UUID of the task to wait on.
            since: Initial lower bound. Should typically be a
                timestamp captured *before* the task was triggered to
                avoid missing the first status emission.
            timeout_s: Maximum total wait time in seconds. Returns 408
                with a recovery hint when exceeded.
            poll_interval_s: Sleep between polls. The server has no
                rate limit on this endpoint but the UI polls every
                2 s; do not go below 1 s.

        Returns:
            On terminal state: 200 with the matched status dict in
            ``body``. On timeout: 408 with the last seen status (if
            any) plus a recovery hint. Upstream errors are surfaced
            verbatim from :meth:`list_recent_task_statuses`.
        """
        if poll_interval_s < 1.0:
            raise ValueError(
                "poll_interval_s must be >= 1 second to avoid hammering /common/tasks/status"
            )
        deadline = time.monotonic() + timeout_s
        cursor = since
        last_seen: dict | None = None
        while True:
            resp = self.list_recent_task_statuses(updated_from=cursor)
            if not resp.ok:
                return resp
            data = resp.json()
            statuses = data.get("statuses", [])
            for status in statuses:
                if status.get("id") == task_id:
                    last_seen = status
                    if status.get("status") in TERMINAL_TASK_STATES:
                        return self._make_response(
                            200, json.dumps(status), headers=resp.headers
                        )
            if statuses:
                newest = max(s.get("updated_at", "") for s in statuses)
                if newest:
                    try:
                        # The server's ``updated_from`` filter is
                        # inclusive (verified against v0.35.3): a
                        # request with ``updated_from = T`` returns
                        # rows whose ``updated_at == T``. If we set
                        # the next cursor to ``newest`` directly, we
                        # re-fetch the boundary row on every poll
                        # until it disappears, which (a) wastes
                        # bandwidth, (b) re-spams ``last_seen`` with
                        # the same intermediate state, and (c) can
                        # mask a stuck task by giving the appearance
                        # of activity. Advancing by one millisecond
                        # past the newest observed timestamp aligns
                        # with the server's ms-precision wire format
                        # (see _to_iso8601_z) and guarantees we make
                        # forward progress without skipping any
                        # neighbor that updated within the same ms
                        # — neighbors with the same ms will already
                        # have been returned in this page.
                        cursor = datetime.fromisoformat(
                            newest.replace("Z", "+00:00")
                        ) + timedelta(milliseconds=1)
                    except ValueError:
                        pass
            if time.monotonic() >= deadline:
                payload = {
                    "task_id": task_id,
                    "timed_out_after_s": timeout_s,
                    "last_seen": last_seen,
                }
                return self._make_response(
                    408,
                    json.dumps(payload),
                    recovery_hint=(
                        f"wait_for_task timed out waiting for {task_id} "
                        f"to reach a terminal state ({', '.join(TERMINAL_TASK_STATES)}). "
                        f"Re-run with a longer timeout_s or inspect the task "
                        f"directly via list_recent_task_statuses."
                    ),
                )
            time.sleep(poll_interval_s)
