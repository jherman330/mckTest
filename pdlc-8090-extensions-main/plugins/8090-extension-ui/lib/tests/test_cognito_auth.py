#!/usr/bin/env python3
"""Tests for Cognito authentication module."""

from __future__ import annotations

import time
from unittest.mock import MagicMock, patch

import pytest

from cognito_auth import (
    AuthResult,
    CLIENT_ID,
    CognitoAuthError,
    MFAChallengeError,
    authenticate,
    refresh,
    refresh_token_from_provider,
    token_status,
)
from jwt_utils import token_expiry_epoch
from conftest import make_jwt
from secret_provider import StubProvider


def _cognito_success_response() -> dict:
    return {
        "AuthenticationResult": {
            "AccessToken": "access-tok-123",
            "IdToken": "id-tok-456",
            "RefreshToken": "refresh-tok-789",
            "ExpiresIn": 3600,
        }
    }


def _cognito_refresh_response() -> dict:
    return {
        "AuthenticationResult": {
            "AccessToken": "new-access-tok",
            "IdToken": "new-id-tok",
            "ExpiresIn": 3600,
        }
    }


class TestAuthenticate:
    @patch("cognito_auth._cognito_request")
    def test_success(self, mock_req):
        mock_req.return_value = _cognito_success_response()
        result = authenticate("user@test.com", "pass123")

        assert isinstance(result, AuthResult)
        assert result.access_token == "access-tok-123"
        assert result.id_token == "id-tok-456"
        assert result.refresh_token == "refresh-tok-789"
        assert result.expires_in == 3600

        call_body = mock_req.call_args[0][0]
        assert call_body["AuthFlow"] == "USER_PASSWORD_AUTH"
        assert call_body["ClientId"] == CLIENT_ID
        assert call_body["AuthParameters"]["USERNAME"] == "user@test.com"
        assert call_body["AuthParameters"]["PASSWORD"] == "pass123"

    @patch("cognito_auth._cognito_request")
    def test_bad_creds_raises(self, mock_req):
        mock_req.side_effect = CognitoAuthError(
            "NotAuthorizedException: Incorrect username or password."
        )
        with pytest.raises(CognitoAuthError, match="NotAuthorizedException"):
            authenticate("user@test.com", "wrong")

    @patch("cognito_auth._cognito_request")
    def test_mfa_challenge(self, mock_req):
        mock_req.return_value = {
            "ChallengeName": "SMS_MFA",
            "Session": "session-abc",
        }
        with pytest.raises(MFAChallengeError) as exc_info:
            authenticate("user@test.com", "pass123")
        assert exc_info.value.challenge_name == "SMS_MFA"
        assert exc_info.value.session == "session-abc"


class TestRefresh:
    @patch("cognito_auth._cognito_request")
    def test_success(self, mock_req):
        mock_req.return_value = _cognito_refresh_response()
        result = refresh("my-refresh-token")

        assert result.access_token == "new-access-tok"
        assert result.refresh_token == "my-refresh-token"
        assert result.expires_in == 3600

        call_body = mock_req.call_args[0][0]
        assert call_body["AuthFlow"] == "REFRESH_TOKEN_AUTH"
        assert call_body["AuthParameters"]["REFRESH_TOKEN"] == "my-refresh-token"

    @patch("cognito_auth._cognito_request")
    def test_expired_refresh_token(self, mock_req):
        mock_req.side_effect = CognitoAuthError(
            "NotAuthorizedException: Invalid Refresh Token."
        )
        with pytest.raises(CognitoAuthError, match="Invalid Refresh Token"):
            refresh("expired-token")


class TestRefreshTokenFromProvider:
    @patch("cognito_auth.refresh")
    def test_success(self, mock_refresh):
        mock_refresh.return_value = AuthResult(
            access_token="new-access",
            id_token="new-id",
            refresh_token="rt",
            expires_in=3600,
        )
        provider = StubProvider({"cognito_refresh_token": "rt"})
        provider.store = MagicMock()

        result = refresh_token_from_provider(provider)

        assert result == "new-access"
        provider.store.assert_called_once_with("cognito_token", "new-access")
        mock_refresh.assert_called_once_with("rt")

    def test_no_refresh_token_raises(self):
        provider = StubProvider({})
        with pytest.raises(CognitoAuthError, match="No refresh token"):
            refresh_token_from_provider(provider)

    @patch("cognito_auth.refresh")
    def test_tokens_stored_in_pass(self, mock_refresh):
        mock_refresh.return_value = AuthResult(
            access_token="stored-tok",
            id_token="id",
            refresh_token="rt",
            expires_in=3600,
        )
        provider = StubProvider({"cognito_refresh_token": "rt"})
        provider.store = MagicMock()

        refresh_token_from_provider(provider)

        provider.store.assert_called_once_with("cognito_token", "stored-tok")


class TestTokenExpiryEpoch:
    def test_valid_jwt(self):
        future = time.time() + 3600
        token = make_jwt({"exp": future})
        exp = token_expiry_epoch(token)
        assert exp == pytest.approx(future, abs=1)

    def test_empty_token(self):
        assert token_expiry_epoch("") is None

    def test_garbage_token(self):
        assert token_expiry_epoch("not.a.jwt") is None

    def test_missing_exp_claim(self):
        token = make_jwt({"sub": "user"})
        assert token_expiry_epoch(token) is None


class TestTokenStatus:
    def test_valid_token(self):
        future = time.time() + 1800
        token = make_jwt({"exp": future, "sub": "user@test.com"})
        status = token_status(token)
        assert status["valid"] is True
        assert status["sub"] == "user@test.com"
        remaining = status["remaining_minutes"]
        assert isinstance(remaining, (int, float))
        assert remaining > 0

    def test_expired_token(self):
        past = time.time() - 100
        token = make_jwt({"exp": past, "sub": "user@test.com"})
        status = token_status(token)
        assert status["valid"] is False
        assert status["remaining_minutes"] == 0

    def test_empty_token(self):
        status = token_status("")
        assert status["valid"] is False
        assert status["sub"] == ""

    def test_garbage_token(self):
        status = token_status("garbage")
        assert status["valid"] is False


class TestPasswordNeverLogged:
    @patch("cognito_auth._cognito_request")
    def test_password_not_in_log_output(self, mock_req, caplog):
        mock_req.return_value = _cognito_success_response()
        password = "my-super-secret-password"
        with caplog.at_level("DEBUG", logger="cognito_auth"):
            authenticate("user@test.com", password)
        assert password not in caplog.text
