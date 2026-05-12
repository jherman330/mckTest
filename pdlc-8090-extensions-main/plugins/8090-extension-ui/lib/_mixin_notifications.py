from __future__ import annotations

from typing import TYPE_CHECKING

import urllib.parse

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


class NotificationsMixin(_MixinBase):
    def list_notifications(
        self,
        *,
        notification_type: str | None = None,
        is_read: bool | None = None,
        offset: int = 0,
        limit: int = 25,
    ) -> ApiResponse:
        """List notifications for the current user.

        Endpoint is not project-scoped — returns notifications across
        all projects.

        Args:
            notification_type: Filter by type (MENTION, WORK_ORDER_ASSIGNED,
                COMMENT_REPLY, FLAG). Must be uppercase.
            is_read: Filter by read status.
            offset: Pagination offset.
            limit: Max results per page.
        """
        qs: dict[str, str | int] = {"offset": offset, "limit": limit}
        if notification_type is not None:
            qs["type"] = notification_type
        if is_read is not None:
            qs["isRead"] = "true" if is_read else "false"
        url = f"{API_BASE}/common/notifications?{urllib.parse.urlencode(qs)}"
        return self._request("GET", url)

    def mark_notifications_read(
        self,
        notification_ids: list[str],
    ) -> ApiResponse:
        """Mark one or more notifications as read.

        ``POST /common/notifications/read-status`` with body
        ``{notification_ids, read: True}``.

        Args:
            notification_ids: List of notification UUIDs to mark as
                read. A single-notification dismiss is just a list
                of length 1.

        Note:
            The server uses ``read`` (boolean), NOT ``is_read``.
            Earlier versions of this plugin sent ``is_read``, which
            the server silently ignored.
        """
        if not notification_ids:
            raise ValueError("notification_ids cannot be empty")
        url = f"{API_BASE}/common/notifications/read-status"
        body = {
            "notification_ids": list(notification_ids),
            "read": True,
        }
        return self._request("POST", url, body)

    def mark_notifications_unread(
        self,
        notification_ids: list[str],
    ) -> ApiResponse:
        """Mark one or more notifications as unread.

        ``POST /common/notifications/read-status`` with body
        ``{notification_ids, read: False}``. Same endpoint as
        :meth:`mark_notifications_read` with the boolean flipped.

        Args:
            notification_ids: List of notification UUIDs to mark as
                unread.
        """
        if not notification_ids:
            raise ValueError("notification_ids cannot be empty")
        url = f"{API_BASE}/common/notifications/read-status"
        body = {
            "notification_ids": list(notification_ids),
            "read": False,
        }
        return self._request("POST", url, body)
