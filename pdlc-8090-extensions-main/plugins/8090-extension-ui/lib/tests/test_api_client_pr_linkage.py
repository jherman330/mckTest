"""Tests for PR linkage methods in WorkOrdersMixin.

PR linkage on v0.35.3 is **read-only** for plugin clients
(``list_linked_pull_requests``). The link/unlink writes were
removed in Batch C P1-08 because the server returns 405 — link
state is owned by the GitHub webhook integration via WO-N
mentions in the PR description."""

import json
from unittest.mock import patch

import pytest

from api_client_8090 import SoftwareFactoryClient, ApiResponse, API_BASE


class TestListLinkedPullRequests:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-123")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock:
            client.list_linked_pull_requests("wo-abc")
            assert mock.call_args[0][0] == "GET"
            expected = (
                f"{API_BASE}/v2/project/proj-123/work-orders/wo-abc/github-linkage/prs"
            )
            assert mock.call_args[0][1] == expected

    def test_uses_project_id(self):
        client = SoftwareFactoryClient("tok", "my-project")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock:
            client.list_linked_pull_requests("wo-1")
            url = mock.call_args[0][1]
            assert "my-project" in url

    def test_returns_api_response(self):
        client = SoftwareFactoryClient("tok", "proj")
        resp = ApiResponse(200, json.dumps([{"pr_number": 42}]))
        with patch.object(client, "_request", return_value=resp):
            result = client.list_linked_pull_requests("wo-1")
            assert result.ok
            assert result.json() == [{"pr_number": 42}]


class TestLinkPullRequestRemoved:
    """``link_pull_request`` and ``unlink_pull_request`` raise
    NotImplementedError pointing callers at the GitHub webhook flow."""

    def test_link_pull_request_raises_with_webhook_hint(self):
        client = SoftwareFactoryClient("tok", "proj-123")
        with pytest.raises(NotImplementedError) as exc_info:
            client.link_pull_request("wo-abc", 42, "owner/repo")
        msg = str(exc_info.value)
        assert "webhook" in msg.lower()
        assert "list_linked_pull_requests" in msg

    def test_unlink_pull_request_raises_with_webhook_hint(self):
        client = SoftwareFactoryClient("tok", "proj-123")
        with pytest.raises(NotImplementedError) as exc_info:
            client.unlink_pull_request("wo-abc", 42, "owner/repo")
        assert "webhook" in str(exc_info.value).lower()

    def test_link_methods_make_no_network_calls(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(client, "_request") as mock_req:
            with pytest.raises(NotImplementedError):
                client.link_pull_request("wo-1", 99, "org/my-repo")
            with pytest.raises(NotImplementedError):
                client.unlink_pull_request("wo-1", 99, "org/my-repo")
            mock_req.assert_not_called()


class TestPRLinkageCapabilities:
    def test_list_pull_requests_capability(self):
        result = SoftwareFactoryClient.check_capability("list", "pull_requests")
        assert result["exists"] is True
        assert result["method"] == "list_linked_pull_requests"

    def test_link_pr_capability_removed(self):
        """Write capability is intentionally absent (P1-08)."""
        result = SoftwareFactoryClient.check_capability(
            "write", "pull_request_link"
        )
        assert result["exists"] is False

    def test_unlink_pr_capability_removed(self):
        result = SoftwareFactoryClient.check_capability(
            "delete", "pull_request_link"
        )
        assert result["exists"] is False
