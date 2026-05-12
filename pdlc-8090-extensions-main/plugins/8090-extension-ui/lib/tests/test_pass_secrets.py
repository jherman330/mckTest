#!/usr/bin/env python3
"""Tests for PassProvider and pass-related helper functions."""

from __future__ import annotations

import subprocess
from unittest.mock import patch

import pytest

from pass_secrets import (
    GPGTimeoutError,
    PassProvider,
    ensure_secret,
    preflight_pass,
    preflight_secrets,
)
from secret_provider import SecretNotFoundError


# -- Helpers --------------------------------------------------------------


def _mock_run_success(stdout: str = "my-secret\n", **kwargs):
    """Return a ``subprocess.CompletedProcess`` simulating success."""
    return subprocess.CompletedProcess(
        args=["pass", "show", "pdlc/token"],
        returncode=0,
        stdout=stdout,
        stderr="",
    )


def _mock_run_failure(**kwargs):
    """Return a ``subprocess.CompletedProcess`` simulating failure."""
    return subprocess.CompletedProcess(
        args=["pass", "show", "pdlc/token"],
        returncode=1,
        stdout="",
        stderr="Error: token is not in the password store.",
    )


# -- PassProvider ---------------------------------------------------------


class TestPassProviderGet:
    @patch(
        "pass_secrets.subprocess.run", side_effect=lambda *a, **kw: _mock_run_success()
    )
    def test_get_happy_path(self, mock_run):
        provider = PassProvider(prefix="pdlc")
        assert provider.get("token") == "my-secret"
        # 1 call for GPG probe + 1 call for actual get
        assert mock_run.call_count == 2

    @patch(
        "pass_secrets.subprocess.run", side_effect=lambda *a, **kw: _mock_run_success()
    )
    def test_get_cache_hit(self, mock_run):
        provider = PassProvider(prefix="pdlc", ttl=300)
        provider.get("token")
        provider.get("token")
        # 1 probe + 1 get; second get is a cache hit
        assert mock_run.call_count == 2

    @patch(
        "pass_secrets.subprocess.run", side_effect=lambda *a, **kw: _mock_run_success()
    )
    def test_get_cache_expiry(self, mock_run):
        provider = PassProvider(prefix="pdlc", ttl=0)
        provider.get("token")
        provider.get("token")
        # 1 probe + 2 gets (cache expired between calls)
        assert mock_run.call_count == 3

    @patch(
        "pass_secrets.subprocess.run", side_effect=lambda *a, **kw: _mock_run_failure()
    )
    def test_get_not_found(self, mock_run):
        provider = PassProvider(prefix="pdlc")
        with pytest.raises(SecretNotFoundError, match="not found"):
            provider.get("token")


class TestGPGTimeoutError:
    def test_is_subprocess_timeout(self):
        err = GPGTimeoutError(key="test_key", timeout=5)
        assert isinstance(err, subprocess.TimeoutExpired)

    def test_str_contains_actionable_guidance(self):
        err = GPGTimeoutError(key="test_key", timeout=5)
        msg = str(err)
        assert "gpg-agent" in msg
        assert "gpg-connect-agent" in msg
        assert "test_key" in msg

    def test_key_attribute(self):
        err = GPGTimeoutError(key="test_key", timeout=5)
        assert err.key == "test_key"
        assert err.timeout == 5


class TestPassProviderGPGProbe:
    @patch("pass_secrets.subprocess.run")
    def test_gpg_probe_passes_when_pass_responds(self, mock_run):
        mock_run.return_value = subprocess.CompletedProcess(
            args=["pass", "show", "__pdlc_gpg_probe__"],
            returncode=1,
            stdout="",
            stderr="not in the password store",
        )
        provider = PassProvider(prefix="pdlc")
        provider._ensure_gpg_ready()
        assert provider._gpg_verified is True

    @patch("pass_secrets.subprocess.run")
    def test_gpg_probe_raises_on_timeout(self, mock_run):
        mock_run.side_effect = subprocess.TimeoutExpired(
            cmd=["pass", "show", "__pdlc_gpg_probe__"], timeout=5
        )
        provider = PassProvider(prefix="pdlc")
        with pytest.raises(GPGTimeoutError) as exc_info:
            provider._ensure_gpg_ready()
        assert "gpg-agent" in str(exc_info.value)
        assert provider._gpg_verified is False

    @patch("pass_secrets.subprocess.run")
    def test_gpg_probe_skipped_after_first_success(self, mock_run):
        mock_run.return_value = subprocess.CompletedProcess(
            args=[], returncode=1, stdout="", stderr=""
        )
        provider = PassProvider(prefix="pdlc")
        provider._ensure_gpg_ready()
        provider._ensure_gpg_ready()
        # Only one subprocess call for the probe, not two
        assert mock_run.call_count == 1

    @patch("pass_secrets.subprocess.run")
    def test_get_raises_gpg_timeout_before_real_call(self, mock_run):
        mock_run.side_effect = subprocess.TimeoutExpired(
            cmd=["pass", "show", "__pdlc_gpg_probe__"], timeout=5
        )
        provider = PassProvider(prefix="pdlc")
        with pytest.raises(GPGTimeoutError):
            provider.get("cognito_token")
        # Only the probe call was made, not the real `pass show pdlc/cognito_token`
        assert mock_run.call_count == 1

    @patch("pass_secrets.subprocess.run")
    def test_get_skips_probe_on_cache_hit(self, mock_run):
        provider = PassProvider(prefix="pdlc", ttl=300)
        provider._cache["token"] = ("cached-value", float("inf"))
        result = provider.get("token")
        assert result == "cached-value"
        mock_run.assert_not_called()


class TestPassProviderClear:
    @patch(
        "pass_secrets.subprocess.run", side_effect=lambda *a, **kw: _mock_run_success()
    )
    def test_clear_empties_cache(self, mock_run):
        provider = PassProvider(prefix="pdlc", ttl=300)
        provider.get("token")
        # 1 probe + 1 get
        assert mock_run.call_count == 2

        provider.clear()

        provider.get("token")
        # gpg_verified survives clear(), so no re-probe; +1 get
        assert mock_run.call_count == 3

    @patch(
        "pass_secrets.subprocess.run", side_effect=lambda *a, **kw: _mock_run_success()
    )
    def test_clear_on_empty_cache_is_noop(self, mock_run):
        provider = PassProvider(prefix="pdlc")
        provider.clear()
        assert provider._cache == {}


class TestPassProviderRefresh:
    @patch(
        "pass_secrets.subprocess.run", side_effect=lambda *a, **kw: _mock_run_success()
    )
    def test_refresh_bypasses_cache(self, mock_run):
        provider = PassProvider(prefix="pdlc", ttl=300)
        provider.get("token")
        # 1 probe + 1 get
        assert mock_run.call_count == 2

        provider.refresh("token")
        # +1 get (probe already verified, cache invalidated by refresh)
        assert mock_run.call_count == 3


class TestPassProviderStore:
    @patch(
        "pass_secrets.subprocess.run",
        return_value=subprocess.CompletedProcess(
            args=[],
            returncode=0,
            stdout="",
            stderr="",
        ),
    )
    def test_store_happy_path(self, mock_run):
        provider = PassProvider(prefix="pdlc")
        provider.store("token", "new-secret")

        mock_run.assert_called_once()
        call_args = mock_run.call_args
        assert call_args[0][0] == ["pass", "insert", "-m", "-f", "pdlc/token"]
        assert call_args[1]["input"] == "new-secret"

    @patch("pass_secrets.subprocess.run")
    def test_store_subprocess_failure_propagates(self, mock_run):
        """CalledProcessError from subprocess.run(check=True) propagates."""
        mock_run.side_effect = subprocess.CalledProcessError(
            returncode=1,
            cmd=["pass", "insert", "-m", "-f", "pdlc/token"],
            stderr="gpg: encryption failed",
        )
        provider = PassProvider(prefix="pdlc")
        with pytest.raises(subprocess.CalledProcessError) as exc_info:
            provider.store("token", "secret-value")
        assert exc_info.value.returncode == 1

    @patch("pass_secrets.subprocess.run")
    def test_store_seeds_cache(self, mock_run):
        mock_run.return_value = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="", stderr=""
        )
        provider = PassProvider(prefix="pdlc", ttl=300)
        provider.store("token", "new-secret")
        assert mock_run.call_count == 1

        # Next get returns cached value without subprocess call
        # (need to set _gpg_verified to skip the probe)
        provider._gpg_verified = True
        result = provider.get("token")
        assert mock_run.call_count == 1
        assert result == "new-secret"

    @patch("pass_secrets.subprocess.run")
    def test_store_overwrites_stale_cache(self, mock_run):
        mock_run.return_value = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="", stderr=""
        )
        provider = PassProvider(prefix="pdlc", ttl=300)
        provider._cache["token"] = ("old-secret", float("inf"))
        provider.store("token", "new-secret")

        provider._gpg_verified = True
        result = provider.get("token")
        assert result == "new-secret"
        # Only the store call, no extra get call
        assert mock_run.call_count == 1


# -- preflight_pass -------------------------------------------------------


class TestPreflightPass:
    @patch("pass_secrets.subprocess.run")
    @patch("pass_secrets.shutil.which", return_value="/usr/bin/pass")
    def test_preflight_pass_available(self, mock_which, mock_run):
        # Both `pass ls` and `pass show` succeed
        mock_run.return_value = subprocess.CompletedProcess(
            args=[],
            returncode=0,
            stdout="Password Store\n",
            stderr="",
        )
        result = preflight_pass()

        assert result.pass_available is True
        assert result.store_initialized is True
        assert result.non_interactive is True
        assert "ready" in result.message

    @patch("pass_secrets.shutil.which", return_value=None)
    def test_preflight_pass_missing(self, mock_which):
        result = preflight_pass()

        assert result.pass_available is False
        assert result.store_initialized is False
        assert result.non_interactive is False
        assert "not found" in result.message

    @patch("pass_secrets.subprocess.run")
    @patch("pass_secrets.shutil.which", return_value="/usr/bin/pass")
    def test_preflight_store_not_initialized(self, mock_which, mock_run):
        mock_run.return_value = subprocess.CompletedProcess(
            args=[],
            returncode=1,
            stdout="",
            stderr="Error",
        )
        result = preflight_pass()

        assert result.pass_available is True
        assert result.store_initialized is False
        assert "not initialised" in result.message

    @patch("pass_secrets.subprocess.run")
    @patch("pass_secrets.shutil.which", return_value="/usr/bin/pass")
    def test_preflight_non_interactive_fails(self, mock_which, mock_run):
        def side_effect(*args, **kwargs):
            cmd = args[0]
            if cmd == ["pass", "ls"]:
                return subprocess.CompletedProcess(
                    args=cmd,
                    returncode=0,
                    stdout="store\n",
                    stderr="",
                )
            # pass show canary — times out (gpg-agent blocks)
            raise subprocess.TimeoutExpired(cmd=cmd, timeout=5)

        mock_run.side_effect = side_effect
        result = preflight_pass()

        assert result.pass_available is True
        assert result.store_initialized is True
        assert result.non_interactive is False
        assert "gpg-agent" in result.message


# -- ensure_secret --------------------------------------------------------


class TestEnsureSecret:
    @patch(
        "pass_secrets.subprocess.run", side_effect=lambda *a, **kw: _mock_run_success()
    )
    def test_ensure_secret_found(self, mock_run):
        provider = PassProvider(prefix="pdlc")
        assert ensure_secret(provider, "token", "Cognito token") == "my-secret"

    @patch(
        "pass_secrets.subprocess.run", side_effect=lambda *a, **kw: _mock_run_failure()
    )
    def test_ensure_secret_not_found(self, mock_run):
        provider = PassProvider(prefix="pdlc")
        with pytest.raises(SecretNotFoundError, match="pass insert pdlc/token"):
            ensure_secret(provider, "token", "Cognito token")


# -- preflight_secrets ----------------------------------------------------


class TestPreflightSecrets:
    @patch("pass_secrets.subprocess.run")
    def test_preflight_secrets_mixed(self, mock_run):
        call_count = 0

        def side_effect(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            cmd = args[0]
            key = cmd[-1]  # e.g. "pdlc/found_key"
            if "found_key" in key:
                return subprocess.CompletedProcess(
                    args=cmd,
                    returncode=0,
                    stdout="val\n",
                    stderr="",
                )
            return subprocess.CompletedProcess(
                args=cmd,
                returncode=1,
                stdout="",
                stderr="not found",
            )

        mock_run.side_effect = side_effect
        provider = PassProvider(prefix="pdlc", ttl=0)
        result = preflight_secrets(provider, ["found_key", "missing_key"])

        assert result == {"found_key": True, "missing_key": False}
