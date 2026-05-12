#!/usr/bin/env python3
"""Tests for SecretProvider protocol and implementations."""

import pytest

from secret_provider import (
    SecretProvider,
    SecretNotFoundError,
    EnvVarProvider,
    StubProvider,
)


class TestEnvVarProvider:
    def test_get_existing_key(self, monkeypatch):
        monkeypatch.setenv("TEST_SECRET_KEY", "secret-value-123")
        provider = EnvVarProvider()
        assert provider.get("TEST_SECRET_KEY") == "secret-value-123"

    def test_get_missing_key_raises(self, monkeypatch):
        monkeypatch.delenv("NONEXISTENT_KEY_XYZ", raising=False)
        provider = EnvVarProvider()
        with pytest.raises(SecretNotFoundError, match="not set"):
            provider.get("NONEXISTENT_KEY_XYZ")

    def test_refresh_returns_updated_value(self, monkeypatch):
        monkeypatch.setenv("REFRESH_KEY", "old-value")
        provider = EnvVarProvider()
        assert provider.get("REFRESH_KEY") == "old-value"
        monkeypatch.setenv("REFRESH_KEY", "new-value")
        result = provider.refresh("REFRESH_KEY")
        assert result == "new-value"

    def test_refresh_raises_when_key_removed(self, monkeypatch):
        monkeypatch.setenv("EPHEMERAL_KEY", "temp")
        provider = EnvVarProvider()
        assert provider.get("EPHEMERAL_KEY") == "temp"
        monkeypatch.delenv("EPHEMERAL_KEY")
        with pytest.raises(SecretNotFoundError, match="not set"):
            provider.refresh("EPHEMERAL_KEY")

    def test_satisfies_protocol(self):
        assert isinstance(EnvVarProvider(), SecretProvider)


class TestStubProvider:
    def test_get_injected_secret(self):
        provider = StubProvider({"db_url": "postgres://localhost"})
        assert provider.get("db_url") == "postgres://localhost"

    def test_get_missing_key_raises(self):
        provider = StubProvider()
        with pytest.raises(SecretNotFoundError, match="not configured"):
            provider.get("missing_key")

    def test_set_adds_secret(self):
        provider = StubProvider()
        provider.set("new_key", "new_value")
        assert provider.get("new_key") == "new_value"

    def test_set_overwrites_existing(self):
        provider = StubProvider({"key": "old"})
        provider.set("key", "new")
        assert provider.get("key") == "new"

    def test_refresh_returns_updated_value(self):
        provider = StubProvider({"k": "original"})
        assert provider.get("k") == "original"
        provider.set("k", "updated")
        result = provider.refresh("k")
        assert result == "updated"

    def test_refresh_raises_when_key_removed(self):
        provider = StubProvider({"temp": "value"})
        assert provider.get("temp") == "value"
        del provider._secrets["temp"]
        with pytest.raises(SecretNotFoundError, match="not configured"):
            provider.refresh("temp")

    def test_satisfies_protocol(self):
        assert isinstance(StubProvider(), SecretProvider)

    def test_empty_init(self):
        provider = StubProvider()
        with pytest.raises(SecretNotFoundError):
            provider.get("anything")
