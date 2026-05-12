#!/usr/bin/env python3
"""Tests for rename operations on SoftwareFactoryClient and ArtifactWriter."""

import json
from unittest.mock import MagicMock, patch

import pytest

from api_client_8090 import ApiResponse, SoftwareFactoryClient
from artifact_writer import ArtifactWriter


# ── rename_artifact ──────────────────────────────────────────────────
#
# v0.32.0: the 8090 API does not support renaming artifacts (PATCH/PUT
# on /common/artifacts/{id} return 405). The client now raises
# NotImplementedError; ArtifactWriter.rename("artifact", ...) catches
# it and returns SaveResult(status_code=405).


class TestRenameArtifactRemoved:
    def test_raises_not_implemented(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(NotImplementedError, match="does not support renaming"):
            client.rename_artifact("art-1", "new.md")

    def test_move_also_not_implemented(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(NotImplementedError, match="does not support moving"):
            client.move_artifact("art-1", "folder-2")


# ── rename_feature ───────────────────────────────────────────────────


class TestRenameFeature:
    def test_request_shape(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.rename_feature("node-1", "New Name")
            assert mock_req.call_args[0][0] == "PATCH"
            url = mock_req.call_args[0][1]
            assert "/requirements/feature-node/node-1/rename" in url
            body = mock_req.call_args[0][2]
            assert body == {"title": "New Name"}

    def test_url_includes_project_id(self):
        client = SoftwareFactoryClient("tok", "my-project")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.rename_feature("node-1", "Title")
            url = mock_req.call_args[0][1]
            assert "/v2/project/my-project/" in url

    def test_response_parsing(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        resp_body = json.dumps({"id": "node-1", "title": "Updated"})
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, resp_body),
        ):
            resp = client.rename_feature("node-1", "Updated")
            assert resp.ok
            assert resp.status == 200
            assert resp.json()["title"] == "Updated"

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.rename_feature("bad-node", "Title")
            assert not resp.ok
            assert resp.status == 404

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
            resp = client.rename_feature("node-1", "Title")
            assert not resp.ok
            assert resp.status == 403


# ── CAPABILITIES dict ────────────────────────────────────────────────


class TestRenameCapabilities:
    def test_artifact_rename_capability_removed(self):
        """``("write", "artifact_rename")`` was removed from the
        registry in v0.35.3 alignment because ``rename_artifact``
        always raises ``NotImplementedError`` (server has no rename
        endpoint). Registry-driven callers were silently surfacing
        a method that could never run; per-method discovery is the
        only sound entry point now."""
        result = SoftwareFactoryClient.check_capability(
            "write", "artifact_rename"
        )
        assert result["exists"] is False

    def test_feature_rename_registered(self):
        result = SoftwareFactoryClient.check_capability("write", "feature_rename")
        assert result["exists"] is True
        assert result["method"] == "rename_feature"


# ── ArtifactWriter.rename ────────────────────────────────────────────


class TestArtifactWriterRename:
    @pytest.fixture
    def mock_client(self):
        return MagicMock(spec=SoftwareFactoryClient)

    def test_rename_artifact_returns_405_failure(self, mock_client):
        """v0.32.0: rename_artifact raises NotImplementedError; the
        writer catches it and returns a structured failure with
        status_code=405 instead of letting the exception propagate."""
        mock_client.rename_artifact.side_effect = NotImplementedError(
            "rename_artifact: the 8090 API does not support renaming "
            "artifacts (PATCH/PUT on /common/artifacts/{id} return 405). "
            "Delete and re-create the artifact with the new name."
        )
        writer = ArtifactWriter(mock_client)
        result = writer.rename("artifact", artifact_id="art-1", name="new.md")
        mock_client.rename_artifact.assert_called_once_with(
            artifact_id="art-1",
            name="new.md",
        )
        assert result.success is False
        assert result.artifact_type == "artifact_rename"
        assert result.artifact_id == "art-1"
        assert result.status_code == 405
        assert "does not support renaming" in result.detail

    def test_rename_routes_feature(self, mock_client):
        mock_client.rename_feature.return_value = ApiResponse(
            200,
            json.dumps({"id": "node-1", "title": "New"}),
        )
        writer = ArtifactWriter(mock_client)
        result = writer.rename("feature", node_id="node-1", title="New")
        mock_client.rename_feature.assert_called_once_with(
            node_id="node-1",
            title="New",
        )
        assert result.success is True
        assert result.artifact_type == "feature_rename"
        assert result.artifact_id == "node-1"
        assert result.status_code == 200

    def test_rename_rejects_unknown_entity(self, mock_client):
        writer = ArtifactWriter(mock_client)
        with pytest.raises(ValueError, match="Unsupported rename entity"):
            writer.rename("unknown", id="x")

    def test_rename_artifact_unexpected_response_propagates(self, mock_client):
        """If the underlying client somehow returns an ApiResponse
        rather than raising, the writer still surfaces the failure
        cleanly."""
        mock_client.rename_artifact.side_effect = None
        mock_client.rename_artifact.return_value = ApiResponse(
            404,
            '{"error": "not found"}',
        )
        writer = ArtifactWriter(mock_client)
        result = writer.rename("artifact", artifact_id="bad", name="x.md")
        assert result.success is False
        assert result.status_code == 404
        assert "not found" in result.detail

    def test_rename_feature_failure(self, mock_client):
        mock_client.rename_feature.return_value = ApiResponse(
            403,
            '{"error": "forbidden"}',
        )
        writer = ArtifactWriter(mock_client)
        result = writer.rename("feature", node_id="bad", title="X")
        assert result.success is False
        assert result.status_code == 403
        assert "forbidden" in result.detail
