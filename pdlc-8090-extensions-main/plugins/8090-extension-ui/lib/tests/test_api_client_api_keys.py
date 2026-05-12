#!/usr/bin/env python3
"""Tests for API key management methods on SoftwareFactoryClient."""

import json
from unittest.mock import patch


from api_client_8090 import ApiResponse, SoftwareFactoryClient


class TestListApiKeys:
    def test_success(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        resp_body = json.dumps(
            [
                {
                    "id": "key-1",
                    "name": "agent",
                    "key": "sf-cMrk****ZZKJ",
                    "project_id": "proj-1",
                }
            ]
        )
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, resp_body),
        ) as mock_req:
            resp = client.list_api_keys()
            assert resp.ok
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/common/external-api-keys" in url
            assert "project_id=proj-1" in url

    def test_empty_project_returns_empty_list(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ):
            resp = client.list_api_keys()
            assert resp.ok
            assert resp.json() == []

    def test_auth_failure(self):
        client = SoftwareFactoryClient("bad-tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                401,
                '{"error": "unauthorized"}',
                recovery_hint="AUTH_RECOVERY: HTTP 401",
            ),
        ):
            resp = client.list_api_keys()
            assert not resp.ok
            assert resp.status == 401


class TestCreateApiKey:
    def test_success(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        resp_body = json.dumps(
            {
                "id": "key-new",
                "name": "agent",
                "key": "sf-qzp1TgDXmtE6SqAliHXEA2msNeQirvVw",
                "project_id": "proj-1",
            }
        )
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, resp_body),
        ) as mock_req:
            resp = client.create_api_key("agent")
            assert resp.ok
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/common/external-api-keys" in url
            body = mock_req.call_args[0][2]
            assert body["name"] == "agent"
            assert body["project_id"] == "proj-1"

    def test_returns_full_key(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        full_key = "sf-qzp1TgDXmtE6SqAliHXEA2msNeQirvVw"
        resp_body = json.dumps({"id": "k1", "key": full_key})
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, resp_body),
        ):
            resp = client.create_api_key("test")
            assert resp.json()["key"] == full_key
            assert "****" not in resp.json()["key"]

    def test_auth_failure(self):
        client = SoftwareFactoryClient("bad-tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                401,
                '{"error": "invalid token"}',
                recovery_hint="AUTH_RECOVERY: HTTP 401",
            ),
        ):
            resp = client.create_api_key("agent")
            assert not resp.ok
            assert resp.recovery_hint is not None
            assert "AUTH_RECOVERY" in resp.recovery_hint


class TestDeleteApiKey:
    def test_success(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        resp_body = json.dumps(
            {
                "success": True,
                "message": "External API key with ID key-1 deleted",
            }
        )
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, resp_body),
        ) as mock_req:
            resp = client.delete_api_key("key-1")
            assert resp.ok
            assert mock_req.call_args[0][0] == "DELETE"
            url = mock_req.call_args[0][1]
            assert "/common/external-api-keys/key-1" in url
            assert "project_id=proj-1" in url


class TestApiKeyCapabilities:
    def test_list_registered(self):
        result = SoftwareFactoryClient.check_capability("list", "api_keys")
        assert result["exists"] is True
        assert result["method"] == "list_api_keys"

    def test_write_registered(self):
        result = SoftwareFactoryClient.check_capability("write", "api_keys")
        assert result["exists"] is True
        assert result["method"] == "create_api_key"

    def test_delete_registered(self):
        result = SoftwareFactoryClient.check_capability("delete", "api_keys")
        assert result["exists"] is True
        assert result["method"] == "delete_api_key"
