"""Tests for the shared content hashing utility."""

from __future__ import annotations

import hashlib

from hashing import content_fingerprint


class TestContentFingerprint:
    def test_deterministic(self):
        assert content_fingerprint("hello") == content_fingerprint("hello")

    def test_different_inputs_differ(self):
        assert content_fingerprint("hello") != content_fingerprint("world")

    def test_truncate_true_returns_16_chars(self):
        result = content_fingerprint("test", truncate=True)
        assert len(result) == 16
        assert all(c in "0123456789abcdef" for c in result)

    def test_truncate_false_returns_64_chars(self):
        result = content_fingerprint("test", truncate=False)
        assert len(result) == 64
        assert all(c in "0123456789abcdef" for c in result)

    def test_truncate_false_matches_raw_sha256(self):
        text = "some content"
        expected = hashlib.sha256(text.encode("utf-8")).hexdigest()
        assert content_fingerprint(text, truncate=False) == expected

    def test_truncate_true_is_prefix_of_full(self):
        text = "some content"
        full = content_fingerprint(text, truncate=False)
        short = content_fingerprint(text, truncate=True)
        assert full.startswith(short)

    def test_normalize_collapses_whitespace(self):
        raw = content_fingerprint("hello   world", normalize=False)
        normalized = content_fingerprint("hello   world", normalize=True)
        collapsed = content_fingerprint("hello world", normalize=False)
        assert normalized == collapsed
        assert raw != normalized

    def test_normalize_strips_leading_trailing(self):
        a = content_fingerprint("  hello  ", normalize=True)
        b = content_fingerprint("hello", normalize=True)
        assert a == b

    def test_normalize_false_preserves_whitespace(self):
        a = content_fingerprint("hello   world", normalize=False)
        b = content_fingerprint("hello world", normalize=False)
        assert a != b

    def test_both_false(self):
        text = "  hello   world  "
        expected = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        assert content_fingerprint(text, normalize=False, truncate=True) == expected

    def test_both_true(self):
        text = "  hello   world  "
        normalized = " ".join(text.split())
        expected = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]
        assert content_fingerprint(text, normalize=True, truncate=True) == expected

    def test_empty_string(self):
        result = content_fingerprint("")
        assert len(result) == 16

    def test_unicode_content(self):
        result = content_fingerprint("café résumé 日本語")
        assert len(result) == 16
