"""Tests for jwt_utils — JWT payload decoding and expiry checking."""

from __future__ import annotations

import time

import pytest
from conftest import make_jwt

from jwt_utils import decode_jwt_payload, is_token_expired, token_expiry_epoch


class TestDecodeJwtPayload:
    def test_valid_token(self):
        token = make_jwt(claims={"sub": "user-1", "iss": "test"})
        payload = decode_jwt_payload(token)
        assert payload["sub"] == "user-1"
        assert payload["iss"] == "test"

    def test_token_with_exp(self):
        token = make_jwt(exp=1700000000.0)
        payload = decode_jwt_payload(token)
        assert payload["exp"] == 1700000000.0

    def test_empty_claims(self):
        token = make_jwt()
        payload = decode_jwt_payload(token)
        assert isinstance(payload, dict)

    def test_no_dots_raises(self):
        with pytest.raises(ValueError, match="3 dot-separated"):
            decode_jwt_payload("not-a-jwt")

    def test_one_dot_raises(self):
        with pytest.raises(ValueError, match="3 dot-separated"):
            decode_jwt_payload("header.payload")

    def test_empty_string_raises(self):
        with pytest.raises(ValueError, match="3 dot-separated"):
            decode_jwt_payload("")

    def test_malformed_base64_raises(self):
        with pytest.raises(ValueError, match="Failed to decode"):
            decode_jwt_payload("a.!!!invalid!!!.c")


class TestTokenExpiryEpoch:
    def test_returns_exp_as_float(self):
        token = make_jwt(exp=1700000000.0)
        assert token_expiry_epoch(token) == 1700000000.0

    def test_missing_exp_returns_none(self):
        token = make_jwt()
        assert token_expiry_epoch(token) is None

    def test_malformed_token_returns_none(self):
        assert token_expiry_epoch("not.a.jwt") is None

    def test_integer_exp(self):
        token = make_jwt(claims={"exp": 1700000000})
        assert token_expiry_epoch(token) == 1700000000.0


class TestIsTokenExpired:
    def test_future_token_not_expired(self):
        token = make_jwt(exp=time.time() + 3600)
        assert is_token_expired(token) is False

    def test_past_token_expired(self):
        token = make_jwt(exp=time.time() - 60)
        assert is_token_expired(token) is True

    def test_within_buffer_is_expired(self):
        token = make_jwt(exp=time.time() + 10)
        assert is_token_expired(token, buffer_seconds=30) is True

    def test_outside_buffer_not_expired(self):
        token = make_jwt(exp=time.time() + 60)
        assert is_token_expired(token, buffer_seconds=30) is False

    def test_no_exp_treated_as_expired(self):
        token = make_jwt()
        assert is_token_expired(token) is True

    def test_malformed_token_treated_as_expired(self):
        assert is_token_expired("bad.token.here") is True

    def test_zero_buffer(self):
        token = make_jwt(exp=time.time() + 5)
        assert is_token_expired(token, buffer_seconds=0) is False

    def test_exact_boundary(self):
        now = time.time()
        token = make_jwt(exp=now + 30)
        assert is_token_expired(token, buffer_seconds=30) is True
