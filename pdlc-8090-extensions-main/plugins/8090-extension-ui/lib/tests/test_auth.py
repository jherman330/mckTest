"""Tests for scripts/auth.py — Cognito authentication CLI."""

from __future__ import annotations

import subprocess
import sys
from unittest.mock import MagicMock, patch

import pytest

import auth


# -- Helpers ---------------------------------------------------------------


@pytest.fixture()
def mock_provider():
    provider = MagicMock()
    return provider


@pytest.fixture()
def patch_pass_provider(mock_provider):
    with patch.object(auth, "PassProvider", return_value=mock_provider) as cls:
        cls._instance = mock_provider
        yield mock_provider


# -- cmd_login -------------------------------------------------------------


class TestCmdLogin:
    @patch.object(auth, "token_status", return_value={"remaining_minutes": 55})
    @patch.object(auth, "refresh_token_from_provider", return_value="tok-refreshed")
    def test_login_refresh_succeeds(
        self, mock_refresh, mock_status, patch_pass_provider, capsys
    ):
        rc = auth.cmd_login()
        assert rc == 0
        out = capsys.readouterr().out
        assert "refreshed" in out.lower()
        assert "55" in out

    @patch.object(auth, "authenticate")
    @patch("builtins.input", return_value="user@test.com")
    @patch.object(auth, "getpass")
    @patch.object(
        auth, "refresh_token_from_provider", side_effect=auth.CognitoAuthError("no rt")
    )
    def test_login_fallback_to_password(
        self,
        mock_refresh,
        mock_getpass,
        mock_input,
        mock_auth,
        patch_pass_provider,
        capsys,
    ):
        mock_getpass.getpass.return_value = "secret"
        mock_auth.return_value = MagicMock(
            access_token="at", refresh_token="rt", expires_in=3600
        )
        rc = auth.cmd_login()
        assert rc == 0
        out = capsys.readouterr().out
        assert "Authenticated" in out
        patch_pass_provider.store.assert_any_call("cognito_token", "at")
        patch_pass_provider.store.assert_any_call("cognito_refresh_token", "rt")

    @patch("builtins.input", return_value="")
    @patch.object(
        auth, "refresh_token_from_provider", side_effect=auth.CognitoAuthError("no rt")
    )
    def test_login_empty_email_returns_1(
        self, mock_refresh, mock_input, patch_pass_provider, capsys
    ):
        rc = auth.cmd_login()
        assert rc == 1
        assert "email is required" in capsys.readouterr().err

    @patch.object(auth, "getpass")
    @patch("builtins.input", return_value="user@test.com")
    @patch.object(
        auth, "refresh_token_from_provider", side_effect=auth.CognitoAuthError("no rt")
    )
    def test_login_empty_password_returns_1(
        self, mock_refresh, mock_input, mock_getpass, patch_pass_provider, capsys
    ):
        mock_getpass.getpass.return_value = ""
        rc = auth.cmd_login()
        assert rc == 1
        assert "password is required" in capsys.readouterr().err

    @patch.object(
        auth, "authenticate", side_effect=auth.MFAChallengeError("SMS_MFA", "sess")
    )
    @patch.object(auth, "getpass")
    @patch("builtins.input", return_value="user@test.com")
    @patch.object(
        auth, "refresh_token_from_provider", side_effect=auth.CognitoAuthError("no")
    )
    def test_login_mfa_challenge(
        self,
        mock_refresh,
        mock_input,
        mock_getpass,
        mock_auth,
        patch_pass_provider,
        capsys,
    ):
        mock_getpass.getpass.return_value = "pass"
        rc = auth.cmd_login()
        assert rc == 1
        assert "MFA" in capsys.readouterr().err

    @patch.object(auth, "authenticate", side_effect=auth.CognitoAuthError("bad creds"))
    @patch.object(auth, "getpass")
    @patch("builtins.input", return_value="user@test.com")
    @patch.object(
        auth, "refresh_token_from_provider", side_effect=auth.CognitoAuthError("no")
    )
    def test_login_auth_failure(
        self,
        mock_refresh,
        mock_input,
        mock_getpass,
        mock_auth,
        patch_pass_provider,
        capsys,
    ):
        mock_getpass.getpass.return_value = "wrong"
        rc = auth.cmd_login()
        assert rc == 1
        assert "Authentication failed" in capsys.readouterr().err

    @patch.object(auth, "authenticate")
    @patch("builtins.input", return_value="user@test.com")
    @patch.object(auth, "getpass")
    @patch.object(
        auth,
        "refresh_token_from_provider",
        side_effect=subprocess.TimeoutExpired(
            cmd=["pass", "show", "pdlc/8090/cognito_refresh_token"], timeout=30
        ),
    )
    def test_login_gpg_timeout_falls_through_to_password(
        self,
        mock_refresh,
        mock_getpass,
        mock_input,
        mock_auth,
        patch_pass_provider,
        capsys,
    ):
        mock_getpass.getpass.return_value = "secret"
        mock_auth.return_value = MagicMock(
            access_token="at", refresh_token="rt", expires_in=3600
        )
        rc = auth.cmd_login()
        assert rc == 0
        out = capsys.readouterr().out
        assert "Authenticated" in out


# -- cmd_refresh -----------------------------------------------------------


class TestCmdRefresh:
    @patch.object(auth, "token_status", return_value={"remaining_minutes": 30})
    @patch.object(auth, "refresh_token_from_provider", return_value="new-tok")
    def test_refresh_success(
        self, mock_refresh, mock_status, patch_pass_provider, capsys
    ):
        rc = auth.cmd_refresh()
        assert rc == 0
        assert "30" in capsys.readouterr().out

    @patch.object(
        auth,
        "refresh_token_from_provider",
        side_effect=auth.CognitoAuthError("expired"),
    )
    def test_refresh_failure(self, mock_refresh, patch_pass_provider, capsys):
        rc = auth.cmd_refresh()
        assert rc == 1
        assert "Refresh failed" in capsys.readouterr().err

    @patch.object(
        auth,
        "refresh_token_from_provider",
        side_effect=subprocess.TimeoutExpired(
            cmd=["pass", "show", "pdlc/8090/cognito_refresh_token"], timeout=30
        ),
    )
    def test_refresh_gpg_timeout(self, mock_refresh, patch_pass_provider, capsys):
        rc = auth.cmd_refresh()
        assert rc == 1
        err = capsys.readouterr().err
        assert "gpg-agent" in err
        assert "timed out" in err


# -- cmd_status ------------------------------------------------------------


class TestCmdStatus:
    def test_status_valid_token(self, patch_pass_provider, capsys):
        patch_pass_provider.get.side_effect = lambda key: {
            "cognito_token": "tok",
            "cognito_refresh_token": "rt",
        }[key]
        with patch.object(
            auth,
            "token_status",
            return_value={
                "valid": True,
                "sub": "user@test.com",
                "remaining_minutes": 42,
            },
        ):
            rc = auth.cmd_status()
        assert rc == 0
        out = capsys.readouterr().out
        assert "user@test.com" in out
        assert "42" in out
        assert "present" in out.lower()

    def test_status_expired_token(self, patch_pass_provider, capsys):
        patch_pass_provider.get.side_effect = lambda key: {
            "cognito_token": "tok",
            "cognito_refresh_token": "rt",
        }[key]
        with patch.object(
            auth,
            "token_status",
            return_value={
                "valid": False,
                "sub": "user@test.com",
                "remaining_minutes": 0,
            },
        ):
            rc = auth.cmd_status()
        assert rc == 1
        out = capsys.readouterr().out
        assert "EXPIRED" in out

    def test_status_no_token(self, patch_pass_provider, capsys):
        patch_pass_provider.get.side_effect = auth.SecretNotFoundError("not found")
        rc = auth.cmd_status()
        assert rc == 1
        assert "No Cognito token" in capsys.readouterr().out

    def test_status_gpg_timeout(self, patch_pass_provider, capsys):
        patch_pass_provider.get.side_effect = subprocess.TimeoutExpired(
            cmd=["pass", "show", "pdlc/8090/cognito_token"], timeout=5
        )
        rc = auth.cmd_status()
        assert rc == 1
        out = capsys.readouterr().out
        assert "gpg-agent" in out
        assert "timed out" in out

    def test_status_refresh_token_gpg_timeout(self, patch_pass_provider, capsys):
        def _get(key):
            if key == "cognito_token":
                return "tok"
            raise subprocess.TimeoutExpired(
                cmd=["pass", "show", "pdlc/8090/cognito_refresh_token"], timeout=5
            )

        patch_pass_provider.get.side_effect = _get
        with patch.object(
            auth,
            "token_status",
            return_value={"valid": True, "sub": "u", "remaining_minutes": 10},
        ):
            rc = auth.cmd_status()
        assert rc == 0
        out = capsys.readouterr().out
        assert "TIMEOUT" in out

    def test_status_missing_refresh_token(self, patch_pass_provider, capsys):
        def _get(key):
            if key == "cognito_token":
                return "tok"
            raise auth.SecretNotFoundError("not found")

        patch_pass_provider.get.side_effect = _get
        with patch.object(
            auth,
            "token_status",
            return_value={"valid": True, "sub": "u", "remaining_minutes": 10},
        ):
            rc = auth.cmd_status()
        assert rc == 0
        out = capsys.readouterr().out
        assert "MISSING" in out


# -- main dispatch ---------------------------------------------------------


class TestMainDispatch:
    def test_no_args(self, capsys):
        with patch.object(sys, "argv", ["auth.py"]):
            rc = auth.main()
        assert rc == 2
        assert "Usage" in capsys.readouterr().err

    def test_unknown_command(self, capsys):
        with patch.object(sys, "argv", ["auth.py", "nope"]):
            rc = auth.main()
        assert rc == 2
        assert "Unknown command" in capsys.readouterr().err

    @patch.object(auth, "cmd_login", return_value=0)
    def test_dispatches_login(self, mock_login):
        with patch.object(sys, "argv", ["auth.py", "login"]):
            rc = auth.main()
        assert rc == 0
        mock_login.assert_called_once()

    @patch.object(auth, "cmd_refresh", return_value=0)
    def test_dispatches_refresh(self, mock_refresh):
        with patch.object(sys, "argv", ["auth.py", "refresh"]):
            rc = auth.main()
        assert rc == 0
        mock_refresh.assert_called_once()

    @patch.object(auth, "cmd_status", return_value=0)
    def test_dispatches_status(self, mock_status):
        with patch.object(sys, "argv", ["auth.py", "status"]):
            rc = auth.main()
        assert rc == 0
        mock_status.assert_called_once()

    @patch.object(auth, "cmd_login", return_value=0)
    def test_case_insensitive(self, mock_login):
        with patch.object(sys, "argv", ["auth.py", "LOGIN"]):
            rc = auth.main()
        assert rc == 0
        mock_login.assert_called_once()
