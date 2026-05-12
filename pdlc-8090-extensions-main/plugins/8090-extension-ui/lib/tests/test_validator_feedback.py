#!/usr/bin/env python3
"""Tests for SoftwareFactoryClient.submit_feedback (Validator integration)."""

import http.client
from unittest.mock import patch, MagicMock

import pytest

from api_client_8090 import (
    SoftwareFactoryClient,
    VALIDATOR_ENDPOINT,
    VALID_FEEDBACK_TYPES,
    VALID_PRIORITIES,
)

TEST_APP_KEY = "test-app-key-for-unit-tests"


@pytest.fixture
def client():
    return SoftwareFactoryClient(
        access_token="unused",
        project_id="unused",
        validator_app_key=TEST_APP_KEY,
    )


class TestSubmitFeedbackValidation:
    def test_empty_description_raises(self, client):
        with pytest.raises(ValueError, match="description is required"):
            client.submit_feedback(description="")

    def test_whitespace_description_raises(self, client):
        with pytest.raises(ValueError, match="description is required"):
            client.submit_feedback(description="   ")

    def test_invalid_feedback_type_raises(self, client):
        with pytest.raises(ValueError, match="Invalid feedback_type"):
            client.submit_feedback(description="test", feedback_type="invalid")

    def test_invalid_priority_raises(self, client):
        with pytest.raises(ValueError, match="Invalid priority"):
            client.submit_feedback(description="test", priority="critical")

    @pytest.mark.parametrize("feedback_type", sorted(VALID_FEEDBACK_TYPES))
    def test_all_valid_feedback_types_accepted(self, client, feedback_type):
        with patch.object(client, "_request_validator") as mock:
            mock.return_value = MagicMock(ok=True)
            client.submit_feedback(description="test", feedback_type=feedback_type)
            mock.assert_called_once()

    @pytest.mark.parametrize("priority", sorted(VALID_PRIORITIES))
    def test_all_valid_priorities_accepted(self, client, priority):
        with patch.object(client, "_request_validator") as mock:
            mock.return_value = MagicMock(ok=True)
            client.submit_feedback(description="test", priority=priority)
            mock.assert_called_once()


class TestSubmitFeedbackPayload:
    def test_default_payload(self, client):
        with patch.object(client, "_request_validator") as mock:
            mock.return_value = MagicMock(ok=True)
            client.submit_feedback(description="Login broken")
            mock.assert_called_once_with(
                "POST",
                VALIDATOR_ENDPOINT,
                {
                    "description": "Login broken",
                    "feedback_type": "bug",
                    "priority": "medium",
                    "user_email": None,
                },
            )

    def test_full_payload(self, client):
        with patch.object(client, "_request_validator") as mock:
            mock.return_value = MagicMock(ok=True)
            client.submit_feedback(
                description="Add dark mode",
                feedback_type="feature_request",
                priority="low",
                user_email="user@example.com",
            )
            mock.assert_called_once_with(
                "POST",
                VALIDATOR_ENDPOINT,
                {
                    "description": "Add dark mode",
                    "feedback_type": "feature_request",
                    "priority": "low",
                    "user_email": "user@example.com",
                },
            )

    def test_uses_validator_auth_not_bearer(self, client):
        """Verify submit_feedback calls _request_validator, not _request."""
        with (
            patch.object(client, "_request_validator") as mock_val,
            patch.object(client, "_request") as mock_bearer,
        ):
            mock_val.return_value = MagicMock(ok=True)
            client.submit_feedback(description="test")
            mock_val.assert_called_once()
            mock_bearer.assert_not_called()


class TestRequestValidatorMethod:
    def test_sets_app_key_header(self, client):
        body = {"description": "test"}
        with patch("api_client_8090.urllib.request.urlopen") as mock_urlopen:
            mock_resp = MagicMock()
            mock_resp.status = 200
            mock_resp.read.return_value = b'{"success": true}'
            mock_resp.__enter__ = lambda s: s
            mock_resp.__exit__ = MagicMock(return_value=False)
            mock_urlopen.return_value = mock_resp

            client._request_validator("POST", VALIDATOR_ENDPOINT, body)

            req = mock_urlopen.call_args[0][0]
            assert req.get_header("X-app-key") == TEST_APP_KEY
            assert req.get_header("Content-type") == "application/json"
            assert req.get_header("Authorization") is None

    def test_handles_http_error(self, client):
        import urllib.error

        with patch("api_client_8090.urllib.request.urlopen") as mock_urlopen:
            error = urllib.error.HTTPError(
                VALIDATOR_ENDPOINT,
                429,
                "Too Many Requests",
                http.client.HTTPMessage(),
                MagicMock(read=lambda: b'{"error": "rate limited"}'),
            )
            mock_urlopen.side_effect = error

            resp = client._request_validator(
                "POST", VALIDATOR_ENDPOINT, {"description": "test"}
            )
            assert resp.status == 429
            assert not resp.ok


class TestConstants:
    def test_validator_endpoint(self):
        assert (
            VALIDATOR_ENDPOINT
            == "https://api.factory.8090.dev/v1/integration/validator/feedback"
        )

    def test_valid_feedback_types(self):
        assert VALID_FEEDBACK_TYPES == {
            "bug",
            "feature_request",
            "performance",
            "other",
        }

    def test_valid_priorities(self):
        assert VALID_PRIORITIES == {"low", "medium", "high"}


class TestForFeedbackClassmethod:
    def test_creates_client_with_key(self):
        client = SoftwareFactoryClient.for_feedback(app_key="my-key")
        assert client._validator_app_key == "my-key"
        assert client._token == ""

    def test_creates_client_without_key(self):
        client = SoftwareFactoryClient.for_feedback()
        assert client._validator_app_key == ""
