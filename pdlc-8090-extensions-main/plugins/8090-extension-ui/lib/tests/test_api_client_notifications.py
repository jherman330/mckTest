"""Tests for NotificationsMixin: list, mark read, mark unread."""

from unittest.mock import patch


from api_client_8090 import SoftwareFactoryClient, ApiResponse, API_BASE


class TestListNotifications:
    def test_url_construction_defaults(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock:
            client.list_notifications()
            url = mock.call_args[0][1]
            assert url == f"{API_BASE}/common/notifications?offset=0&limit=25"
            assert mock.call_args[0][0] == "GET"

    def test_url_with_type_filter(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock:
            client.list_notifications(notification_type="MENTION")
            url = mock.call_args[0][1]
            assert "type=MENTION" in url

    def test_url_with_read_filter_true(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock:
            client.list_notifications(is_read=True)
            url = mock.call_args[0][1]
            assert "isRead=true" in url

    def test_url_with_read_filter_false(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock:
            client.list_notifications(is_read=False)
            url = mock.call_args[0][1]
            assert "isRead=false" in url

    def test_url_with_pagination(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock:
            client.list_notifications(offset=10, limit=50)
            url = mock.call_args[0][1]
            assert "offset=10" in url
            assert "limit=50" in url

    def test_url_with_all_params(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock:
            client.list_notifications(
                notification_type="WORK_ORDER_ASSIGNED",
                is_read=False,
                offset=5,
                limit=10,
            )
            url = mock.call_args[0][1]
            assert "type=WORK_ORDER_ASSIGNED" in url
            assert "isRead=false" in url
            assert "offset=5" in url
            assert "limit=10" in url

    def test_not_project_scoped(self):
        client = SoftwareFactoryClient("tok", "proj-123")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock:
            client.list_notifications()
            url = mock.call_args[0][1]
            assert "proj-123" not in url
            assert "/common/notifications" in url


class TestMarkNotificationsRead:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.mark_notifications_read(["id-1", "id-2"])
            assert mock.call_args[0][0] == "POST"
            assert (
                mock.call_args[0][1] == f"{API_BASE}/common/notifications/read-status"
            )

    def test_body_contains_ids_and_read_true(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.mark_notifications_read(["id-1", "id-2"])
            body = mock.call_args[0][2]
            assert body["notification_ids"] == ["id-1", "id-2"]
            assert body["read"] is True
            assert "is_read" not in body

    def test_single_notification(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.mark_notifications_read(["id-1"])
            body = mock.call_args[0][2]
            assert body["notification_ids"] == ["id-1"]


class TestMarkNotificationsUnread:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.mark_notifications_unread(["id-1"])
            assert mock.call_args[0][0] == "POST"
            assert (
                mock.call_args[0][1] == f"{API_BASE}/common/notifications/read-status"
            )

    def test_body_contains_read_false(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.mark_notifications_unread(["id-1", "id-2", "id-3"])
            body = mock.call_args[0][2]
            assert body["notification_ids"] == ["id-1", "id-2", "id-3"]
            assert body["read"] is False
            assert "is_read" not in body

    def test_not_project_scoped(self):
        client = SoftwareFactoryClient("tok", "proj-abc")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.mark_notifications_unread(["id-1"])
            url = mock.call_args[0][1]
            assert "proj-abc" not in url


class TestNotificationCapabilities:
    def test_list_notifications_capability(self):
        result = SoftwareFactoryClient.check_capability("list", "notifications")
        assert result["exists"] is True
        assert result["method"] == "list_notifications"

    def test_mark_read_capability(self):
        result = SoftwareFactoryClient.check_capability("write", "notifications_read")
        assert result["exists"] is True
        assert result["method"] == "mark_notifications_read"

    def test_mark_unread_capability(self):
        result = SoftwareFactoryClient.check_capability("write", "notifications_unread")
        assert result["exists"] is True
        assert result["method"] == "mark_notifications_unread"
