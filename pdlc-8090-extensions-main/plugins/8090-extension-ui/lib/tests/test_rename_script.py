"""Tests for scripts/rename.py — artifact/feature rename CLI wrapper."""

from __future__ import annotations

import json
import sys
from unittest.mock import MagicMock, patch

import pytest

from api_client_8090 import ApiResponse

import rename


# -- Helpers ---------------------------------------------------------------


@pytest.fixture()
def mock_client():
    client = MagicMock()
    return client


@pytest.fixture()
def patch_get_client(mock_client):
    with patch.object(rename, "get_client", return_value=mock_client):
        yield mock_client


# -- cmd_artifact ----------------------------------------------------------


class TestCmdArtifact:
    def test_success(self, patch_get_client, capsys):
        patch_get_client.rename_artifact.return_value = ApiResponse(
            status=200, body=json.dumps({"id": "art-1", "name": "new.md"})
        )
        rc = rename.cmd_artifact("art-1", "new.md")
        assert rc == 0
        out = capsys.readouterr().out
        parsed = json.loads(out)
        assert parsed["name"] == "new.md"
        patch_get_client.rename_artifact.assert_called_once_with("art-1", "new.md")

    def test_failure(self, patch_get_client, capsys):
        patch_get_client.rename_artifact.return_value = ApiResponse(
            status=404, body=json.dumps({"error": "not found"})
        )
        rc = rename.cmd_artifact("bad-id", "x.md")
        assert rc == 1
        err = capsys.readouterr().err
        assert "404" in err

    def test_unsupported_returns_2_with_guidance(self, patch_get_client, capsys):
        """8090 v0.32.0 removed artifact rename — the client raises
        ``NotImplementedError``. The CLI must surface the migration path
        and exit 2 (distinct from the exit-1 used for generic API
        failures) so operators don't mistake the refusal for a transient
        error worth retrying."""
        patch_get_client.rename_artifact.side_effect = NotImplementedError(
            "rename_artifact: the 8090 API does not support renaming "
            "artifacts (PATCH/PUT on /common/artifacts/{id} return 405). "
            "Delete and re-create the artifact with the new name."
        )
        rc = rename.cmd_artifact("art-1", "new.md")
        assert rc == 2
        err = capsys.readouterr().err
        assert "refused" in err
        assert "405" in err
        assert "upload_artifact" in err
        assert "upload_text_artifact" in err
        assert "Migration" in err


# -- cmd_feature -----------------------------------------------------------


class TestCmdFeature:
    def test_success_with_yes(self, patch_get_client, capsys):
        patch_get_client.rename_feature.return_value = ApiResponse(
            status=200, body=json.dumps({"id": "node-1", "title": "New Title"})
        )
        rc = rename.cmd_feature("proj-1", "node-1", "New Title", yes=True)
        assert rc == 0
        out = capsys.readouterr().out
        parsed = json.loads(out)
        assert parsed["title"] == "New Title"

    def test_failure_http_error(self, patch_get_client, capsys):
        patch_get_client.rename_feature.return_value = ApiResponse(
            status=500, body=json.dumps({"error": "server error"})
        )
        rc = rename.cmd_feature("proj-1", "node-1", "T", yes=True)
        assert rc == 1
        assert "500" in capsys.readouterr().err

    @patch("builtins.input", return_value="y")
    def test_user_confirms(self, mock_input, patch_get_client, capsys):
        patch_get_client.rename_feature.return_value = ApiResponse(
            status=200, body=json.dumps({"id": "n", "title": "T"})
        )
        rc = rename.cmd_feature("proj-1", "n", "T")
        assert rc == 0
        mock_input.assert_called_once()

    @patch("builtins.input", return_value="n")
    def test_user_declines(self, mock_input, patch_get_client, capsys):
        rc = rename.cmd_feature("proj-1", "n", "T")
        assert rc == 1
        assert "Aborted" in capsys.readouterr().err

    @patch("builtins.input", side_effect=EOFError)
    def test_eof_aborts(self, mock_input, patch_get_client, capsys):
        rc = rename.cmd_feature("proj-1", "n", "T")
        assert rc == 1
        assert "Aborted" in capsys.readouterr().err

    @patch("builtins.input", side_effect=KeyboardInterrupt)
    def test_keyboard_interrupt_aborts(self, mock_input, patch_get_client, capsys):
        rc = rename.cmd_feature("proj-1", "n", "T")
        assert rc == 1


# -- _get_client error path ------------------------------------------------


class TestGetClient:
    def test_client_setup_error_exits(self):
        with patch.object(
            rename, "get_client", side_effect=rename.ClientSetupError("no token")
        ):
            with pytest.raises(SystemExit) as exc_info:
                rename._get_client("proj-1")
            assert exc_info.value.code == 1


# -- main dispatch ---------------------------------------------------------


class TestMainDispatch:
    def test_no_args(self, capsys):
        with patch.object(sys, "argv", ["rename.py"]):
            rc = rename.main()
        assert rc == 2
        assert "Usage" in capsys.readouterr().err

    def test_unknown_command(self, capsys):
        with patch.object(sys, "argv", ["rename.py", "unknown"]):
            rc = rename.main()
        assert rc == 2
        assert "Unknown command" in capsys.readouterr().err

    def test_artifact_missing_args(self, capsys):
        with patch.object(sys, "argv", ["rename.py", "artifact", "only-id"]):
            rc = rename.main()
        assert rc == 2

    @patch.object(rename, "cmd_artifact", return_value=0)
    def test_artifact_dispatch(self, mock_cmd):
        with patch.object(sys, "argv", ["rename.py", "artifact", "art-1", "new.md"]):
            rc = rename.main()
        assert rc == 0
        mock_cmd.assert_called_once_with("art-1", "new.md")

    def test_feature_missing_args(self, capsys):
        with patch.object(sys, "argv", ["rename.py", "feature", "proj-1"]):
            rc = rename.main()
        assert rc == 2

    @patch.object(rename, "cmd_feature", return_value=0)
    def test_feature_dispatch(self, mock_cmd):
        with patch.object(
            sys, "argv", ["rename.py", "feature", "proj-1", "node-1", "Title"]
        ):
            rc = rename.main()
        assert rc == 0
        mock_cmd.assert_called_once_with("proj-1", "node-1", "Title", yes=False)

    @patch.object(rename, "cmd_feature", return_value=0)
    def test_feature_dispatch_with_yes(self, mock_cmd):
        with patch.object(
            sys,
            "argv",
            ["rename.py", "feature", "proj-1", "node-1", "Title", "--yes"],
        ):
            rc = rename.main()
        assert rc == 0
        mock_cmd.assert_called_once_with("proj-1", "node-1", "Title", yes=True)
