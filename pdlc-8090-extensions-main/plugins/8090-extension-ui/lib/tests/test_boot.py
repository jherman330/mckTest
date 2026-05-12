#!/usr/bin/env python3
"""Tests for the session bootstrap module."""

from __future__ import annotations

import json
import subprocess
from unittest.mock import patch

import pytest

from boot import (
    BootResult,
    boot,
    _extract_project_id,
    _result_to_json,
    main,
)
from preflight import PreflightResult, ProbeResult, ProbeStatus


SAMPLE_UUID = "10647487-1e3c-48c9-bb40-e52672205321"
SAMPLE_URL = f"https://factory.8090.ai/project/{SAMPLE_UUID}/common"


def _all_green_preflight() -> PreflightResult:
    return PreflightResult(
        probes=[
            ProbeResult("REST Client", ProbeStatus.GREEN, "OK"),
            ProbeResult("Playwright", ProbeStatus.GREEN, "OK"),
            ProbeResult("Git", ProbeStatus.GREEN, "OK"),
        ]
    )


def _rest_client_red_preflight() -> PreflightResult:
    return PreflightResult(
        probes=[
            ProbeResult("REST Client", ProbeStatus.RED, "Auth failed"),
            ProbeResult("Playwright", ProbeStatus.GREEN, "OK"),
            ProbeResult("Git", ProbeStatus.GREEN, "OK"),
        ]
    )


# == _extract_project_id =====================================================


class TestExtractProjectId:
    def test_bare_uuid(self):
        pid, url = _extract_project_id(SAMPLE_UUID)
        assert pid == SAMPLE_UUID
        assert url == ""

    def test_full_url(self):
        pid, url = _extract_project_id(SAMPLE_URL)
        assert pid == SAMPLE_UUID
        assert "factory.8090.ai" in url

    def test_invalid_url_raises(self):
        with pytest.raises(ValueError):
            _extract_project_id("https://example.com/not-8090")

    def test_whitespace_stripped(self):
        pid, _ = _extract_project_id(f"  {SAMPLE_UUID}  ")
        assert pid == SAMPLE_UUID


# == BootResult.ready =========================================================


class TestBootResultReady:
    def test_ready_when_auth_resolved_and_green(self):
        result = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="resolved",
            auth_error=None,
            org_id="",
            preflight=_all_green_preflight(),
        )
        assert result.ready is True

    def test_not_ready_when_auth_not_found(self):
        result = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="not_found",
            auth_error="No token",
            org_id="",
            preflight=_all_green_preflight(),
        )
        assert result.ready is False

    def test_not_ready_when_auth_expired(self):
        result = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="expired",
            auth_error="Token expired",
            org_id="",
            preflight=_all_green_preflight(),
        )
        assert result.ready is False

    def test_not_ready_when_rest_client_red(self):
        result = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="resolved",
            auth_error=None,
            org_id="",
            preflight=_rest_client_red_preflight(),
        )
        assert result.ready is False

    def test_not_ready_when_preflight_none(self):
        result = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="resolved",
            auth_error=None,
            org_id="",
            preflight=None,
        )
        assert result.ready is False

    def test_org_id_in_result(self):
        result = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="resolved",
            auth_error=None,
            org_id="org-uuid-123",
            preflight=_all_green_preflight(),
        )
        assert result.org_id == "org-uuid-123"
        assert result.ready is True


# == boot() ===================================================================


class TestBoot:
    @patch("boot.run_preflight")
    @patch("boot._check_token_expiry")
    @patch("boot._resolve_cognito_token", return_value="valid-token")
    def test_happy_path_cognito(self, mock_token, mock_expiry, mock_preflight):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_URL)

        assert result.project_id == SAMPLE_UUID
        assert result.auth_status == "resolved"
        assert result.auth_error is None
        assert result.ready is True
        mock_token.assert_called_once()
        mock_expiry.assert_called_once_with("valid-token", SAMPLE_UUID)

    @patch("boot.run_preflight")
    @patch(
        "boot._resolve_cognito_token", side_effect=LookupError("No Cognito token found")
    )
    def test_cognito_not_found(self, mock_token, mock_preflight):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID)

        assert result.auth_status == "not_found"
        assert result.auth_error is not None
        assert "No Cognito token" in result.auth_error
        assert result.ready is False

    @patch("boot.run_preflight")
    @patch("boot._check_token_expiry", side_effect=ValueError("token is expired"))
    @patch("boot._resolve_cognito_token", return_value="expired-token")
    def test_expired_cognito_token(self, mock_token, mock_expiry, mock_preflight):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID)

        assert result.auth_status == "expired"
        assert result.auth_error is not None
        assert "expired" in result.auth_error
        assert result.ready is False

    @patch("boot.run_preflight")
    @patch("boot._check_token_expiry")
    @patch("boot._resolve_cognito_token", return_value="valid-token")
    def test_rest_client_red_means_not_ready(
        self, mock_token, mock_expiry, mock_preflight
    ):
        mock_preflight.return_value = _rest_client_red_preflight()

        result = boot(SAMPLE_UUID)

        assert result.auth_status == "resolved"
        assert result.ready is False

    def test_invalid_url_returns_error(self):
        result = boot("https://example.com/garbage")

        assert result.project_id == ""
        assert result.auth_status == "error"
        assert result.auth_error is not None
        assert result.ready is False

    @patch("boot.run_preflight", side_effect=Exception("preflight boom"))
    @patch("boot._check_token_expiry")
    @patch("boot._resolve_cognito_token", return_value="valid-token")
    def test_preflight_failure_captured(self, mock_token, mock_expiry, mock_preflight):
        result = boot(SAMPLE_UUID)

        assert result.preflight is None
        assert result.ready is False

    @patch("boot.run_preflight")
    @patch(
        "boot._resolve_cognito_token", side_effect=LookupError("No Cognito token found")
    )
    def test_preflight_skipped_when_auth_not_found(self, mock_token, mock_preflight):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID)

        assert result.auth_status == "not_found"
        assert result.preflight is None
        mock_preflight.assert_not_called()

    @patch("boot.run_preflight")
    @patch("boot._check_token_expiry", side_effect=ValueError("token is expired"))
    @patch("boot._resolve_cognito_token", return_value="expired-token")
    def test_preflight_skipped_when_auth_expired(
        self, mock_token, mock_expiry, mock_preflight
    ):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID)

        assert result.auth_status == "expired"
        assert result.preflight is None
        mock_preflight.assert_not_called()

    @patch("boot.run_preflight")
    @patch("boot._check_token_expiry")
    @patch("boot._resolve_cognito_token", return_value="valid-token")
    def test_bare_uuid_works(self, mock_token, mock_expiry, mock_preflight):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID)

        assert result.project_id == SAMPLE_UUID
        assert result.project_url == ""
        assert result.ready is True

    @patch("boot._resolve_org_id", return_value="org-uuid-789")
    @patch("boot.run_preflight")
    @patch("boot._check_token_expiry")
    @patch("boot._resolve_cognito_token", return_value="valid-token")
    def test_org_id_resolved_during_boot(
        self, mock_token, mock_expiry, mock_preflight, mock_org
    ):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID)

        assert result.org_id == "org-uuid-789"
        mock_org.assert_called_once_with(SAMPLE_UUID, "valid-token")

    @patch("boot._resolve_org_id", return_value="")
    @patch("boot.run_preflight")
    @patch("boot._resolve_cognito_token", side_effect=LookupError("no token"))
    def test_org_id_skipped_when_auth_not_found(
        self,
        mock_token,
        mock_preflight,
        mock_org,
    ):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID)

        assert result.org_id == ""
        mock_org.assert_not_called()

    @patch("boot.run_preflight")
    @patch(
        "boot._resolve_cognito_token", side_effect=RuntimeError("pass store corrupted")
    )
    def test_unexpected_auth_error(self, mock_token, mock_preflight):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID)

        assert result.auth_status == "error"
        assert result.auth_error is not None
        assert "pass store corrupted" in result.auth_error
        assert result.ready is False


# == _result_to_json ==========================================================


class TestResultToJson:
    def test_serializes_ready_result(self):
        result = BootResult(
            project_id=SAMPLE_UUID,
            project_url=SAMPLE_URL,
            auth_status="resolved",
            auth_error=None,
            org_id="",
            preflight=_all_green_preflight(),
        )
        data = _result_to_json(result)

        assert data["ready"] is True
        assert data["project_id"] == SAMPLE_UUID
        assert data["pull_ready"] is True
        assert data["push_ready"] is True
        assert "GREEN" in data["preflight_table"]

    def test_serializes_failed_result(self):
        result = BootResult(
            project_id="",
            project_url="",
            auth_status="error",
            auth_error="bad input",
            org_id="",
            preflight=None,
        )
        data = _result_to_json(result)

        assert data["ready"] is False
        assert data["pull_ready"] is False
        assert data["preflight_table"] == ""

    def test_json_roundtrip(self):
        result = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="not_found",
            auth_error="missing",
            org_id="",
            preflight=_all_green_preflight(),
        )
        serialized = json.dumps(_result_to_json(result))
        deserialized = json.loads(serialized)
        assert deserialized["auth_status"] == "not_found"
        assert deserialized["ready"] is False

    def test_expired_status_in_json(self):
        result = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="expired",
            auth_error="Token expired",
            org_id="",
            preflight=_all_green_preflight(),
        )
        data = _result_to_json(result)
        assert data["auth_status"] == "expired"
        assert data["auth_error"] == "Token expired"
        assert data["ready"] is False

    def test_org_id_in_json(self):
        result = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="resolved",
            auth_error=None,
            org_id="org-uuid-456",
            preflight=_all_green_preflight(),
        )
        data = _result_to_json(result)
        assert data["org_id"] == "org-uuid-456"


# == auto_refresh ==============================================================


class TestAutoRefresh:
    @patch("boot.run_preflight")
    @patch("boot._attempt_auto_refresh", return_value=True)
    @patch("boot._check_token_expiry")
    @patch("boot._resolve_cognito_token", return_value="refreshed-token")
    def test_auto_refresh_recovers_expired_token(
        self,
        mock_token,
        mock_expiry,
        mock_refresh,
        mock_preflight,
    ):
        mock_expiry.side_effect = [ValueError("expired"), None]
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID, auto_refresh=True)

        assert result.auth_status == "resolved"
        assert result.ready is True
        mock_refresh.assert_called_once()

    @patch("boot.run_preflight")
    @patch("boot._attempt_auto_refresh", return_value=False)
    @patch("boot._check_token_expiry", side_effect=ValueError("expired"))
    @patch("boot._resolve_cognito_token", return_value="expired-token")
    def test_auto_refresh_fails_stays_expired(
        self,
        mock_token,
        mock_expiry,
        mock_refresh,
        mock_preflight,
    ):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID, auto_refresh=True)

        assert result.auth_status == "expired"
        assert result.ready is False
        mock_refresh.assert_called_once()

    @patch("boot.run_preflight")
    @patch("boot._attempt_auto_refresh")
    @patch("boot._check_token_expiry", side_effect=ValueError("expired"))
    @patch("boot._resolve_cognito_token", return_value="expired-token")
    def test_no_auto_refresh_without_flag(
        self,
        mock_token,
        mock_expiry,
        mock_refresh,
        mock_preflight,
    ):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID, auto_refresh=False)

        assert result.auth_status == "expired"
        mock_refresh.assert_not_called()

    @patch("boot.run_preflight")
    @patch("boot._attempt_auto_refresh")
    @patch("boot._resolve_cognito_token", side_effect=LookupError("no token"))
    def test_auto_refresh_not_attempted_when_token_missing(
        self,
        mock_token,
        mock_refresh,
        mock_preflight,
    ):
        mock_preflight.return_value = _all_green_preflight()

        result = boot(SAMPLE_UUID, auto_refresh=True)

        assert result.auth_status == "not_found"
        mock_refresh.assert_not_called()


class TestAttemptAutoRefresh:
    @patch("boot.subprocess.run")
    def test_success(self, mock_run):
        mock_run.return_value.returncode = 0
        from boot import _attempt_auto_refresh

        assert _attempt_auto_refresh() is True

    @patch("boot.subprocess.run")
    def test_failure_nonzero_exit(self, mock_run):
        mock_run.return_value.returncode = 1
        mock_run.return_value.stderr = "refresh token expired"
        from boot import _attempt_auto_refresh

        assert _attempt_auto_refresh() is False

    @patch("boot.subprocess.run", side_effect=subprocess.TimeoutExpired("auth.py", 30))
    def test_timeout(self, mock_run):
        from boot import _attempt_auto_refresh

        assert _attempt_auto_refresh() is False


# == CLI main() ===============================================================


class TestMain:
    @patch("boot.boot")
    def test_exit_0_when_ready(self, mock_boot, capsys):
        mock_boot.return_value = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="resolved",
            auth_error=None,
            org_id="",
            preflight=_all_green_preflight(),
        )
        with patch("sys.argv", ["boot.py", SAMPLE_UUID]):
            with pytest.raises(SystemExit) as exc_info:
                main()
        assert exc_info.value.code == 0
        output = json.loads(capsys.readouterr().out)
        assert output["ready"] is True

    @patch("boot.boot")
    def test_exit_1_when_not_ready(self, mock_boot, capsys):
        mock_boot.return_value = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="not_found",
            auth_error="missing",
            org_id="",
            preflight=None,
        )
        with patch("sys.argv", ["boot.py", SAMPLE_UUID]):
            with pytest.raises(SystemExit) as exc_info:
                main()
        assert exc_info.value.code == 1

    def test_exit_2_when_no_args(self, capsys):
        with patch("sys.argv", ["boot.py"]):
            with pytest.raises(SystemExit) as exc_info:
                main()
        assert exc_info.value.code == 2

    @patch("boot.boot")
    def test_auto_refresh_flag_passed(self, mock_boot, capsys):
        mock_boot.return_value = BootResult(
            project_id=SAMPLE_UUID,
            project_url="",
            auth_status="resolved",
            auth_error=None,
            org_id="",
            preflight=_all_green_preflight(),
        )
        with patch("sys.argv", ["boot.py", SAMPLE_UUID, "--auto-refresh"]):
            with pytest.raises(SystemExit) as exc_info:
                main()
        assert exc_info.value.code == 0
        mock_boot.assert_called_once_with(SAMPLE_UUID, auto_refresh=True)
