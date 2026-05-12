"""Tests for scripts/_shared.py — shared constants and utilities."""

from __future__ import annotations

import sys
from unittest.mock import MagicMock, patch, PropertyMock

import pytest

import _shared


# -- Constants -------------------------------------------------------------


class TestConstants:
    def test_pass_prefix(self):
        assert _shared.PASS_PREFIX == "pdlc/8090"

    def test_dirs_resolve(self):
        assert _shared.SCRIPTS_DIR.is_dir()
        assert _shared.PLUGIN_DIR.is_dir()
        assert _shared.LIB_DIR.is_dir()

    def test_lib_dir_relative_to_plugin(self):
        assert _shared.LIB_DIR.name == "lib"
        assert _shared.LIB_DIR.parent == _shared.PLUGIN_DIR


# -- ensure_lib_on_path ----------------------------------------------------


class TestEnsureLibOnPath:
    def test_adds_lib_to_path(self, monkeypatch):
        lib = str(_shared.LIB_DIR)
        fake_path = [p for p in sys.path if p != lib]
        monkeypatch.setattr(sys, "path", fake_path)
        _shared.ensure_lib_on_path()
        assert lib in sys.path

    def test_idempotent(self):
        lib = str(_shared.LIB_DIR)
        _shared.ensure_lib_on_path()
        count_before = sys.path.count(lib)
        _shared.ensure_lib_on_path()
        count_after = sys.path.count(lib)
        assert count_after == count_before


# -- ClientSetupError ------------------------------------------------------


class TestClientSetupError:
    def test_is_exception(self):
        assert issubclass(_shared.ClientSetupError, Exception)

    def test_message(self):
        err = _shared.ClientSetupError("bad token")
        assert str(err) == "bad token"


# -- get_client ------------------------------------------------------------


class TestGetClient:
    @patch("pass_secrets.PassProvider")
    @patch("api_client_8090.SoftwareFactoryClient")
    def test_success_no_project(self, MockClient, MockPass):
        provider = MockPass.return_value
        provider.get.return_value = "valid-token"
        client = MockClient.return_value
        type(client).token_is_expired = PropertyMock(return_value=False)
        type(client).token_remaining_seconds = PropertyMock(return_value=3000)

        result = _shared.get_client()

        MockPass.assert_called_once_with(prefix="pdlc/8090")
        provider.get.assert_called_once_with("cognito_token")
        MockClient.assert_called_once_with("valid-token", "")
        assert result is client

    @patch("pass_secrets.PassProvider")
    @patch("api_client_8090.SoftwareFactoryClient")
    def test_success_with_project(self, MockClient, MockPass):
        provider = MockPass.return_value
        provider.get.return_value = "tok"
        client = MockClient.return_value
        type(client).token_is_expired = PropertyMock(return_value=False)
        type(client).token_remaining_seconds = PropertyMock(return_value=3000)
        client.get_project.return_value = MagicMock(
            ok=True, json=lambda: {"organization_id": "org-123"}
        )

        result = _shared.get_client("proj-1")

        MockClient.assert_called_once_with("tok", "proj-1")
        assert result.org_id == "org-123"

    @patch("pass_secrets.PassProvider")
    def test_missing_token_raises(self, MockPass):
        from secret_provider import SecretNotFoundError

        provider = MockPass.return_value
        provider.get.side_effect = SecretNotFoundError("not found")

        with pytest.raises(_shared.ClientSetupError, match="No Cognito token"):
            _shared.get_client()

    @patch("pass_secrets.PassProvider")
    @patch("api_client_8090.SoftwareFactoryClient")
    def test_expired_token_raises(self, MockClient, MockPass):
        provider = MockPass.return_value
        provider.get.return_value = "expired-tok"
        client = MockClient.return_value
        type(client).token_is_expired = PropertyMock(return_value=True)

        with pytest.raises(_shared.ClientSetupError, match="expired"):
            _shared.get_client()

    @patch("pass_secrets.PassProvider")
    @patch("api_client_8090.SoftwareFactoryClient")
    def test_low_ttl_warns(self, MockClient, MockPass, capsys):
        provider = MockPass.return_value
        provider.get.return_value = "tok"
        client = MockClient.return_value
        type(client).token_is_expired = PropertyMock(return_value=False)
        type(client).token_remaining_seconds = PropertyMock(return_value=120)

        _shared.get_client()

        err = capsys.readouterr().err
        assert "Warning" in err
        assert "minutes" in err

    @patch("pass_secrets.PassProvider")
    @patch("api_client_8090.SoftwareFactoryClient")
    def test_project_fetch_failure_no_crash(self, MockClient, MockPass):
        provider = MockPass.return_value
        provider.get.return_value = "tok"
        client = MockClient.return_value
        type(client).token_is_expired = PropertyMock(return_value=False)
        type(client).token_remaining_seconds = PropertyMock(return_value=3000)
        client.get_project.return_value = MagicMock(ok=False)

        result = _shared.get_client("proj-1")
        assert result is client

    @patch("pass_secrets.PassProvider")
    @patch("api_client_8090.SoftwareFactoryClient")
    def test_project_no_org_id(self, MockClient, MockPass):
        provider = MockPass.return_value
        provider.get.return_value = "tok"
        client = MockClient.return_value
        type(client).token_is_expired = PropertyMock(return_value=False)
        type(client).token_remaining_seconds = PropertyMock(return_value=3000)
        client.get_project.return_value = MagicMock(ok=True, json=lambda: {})

        result = _shared.get_client("proj-1")
        assert result is client
