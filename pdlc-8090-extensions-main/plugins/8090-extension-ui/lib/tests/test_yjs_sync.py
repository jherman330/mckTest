"""Tests for lib/yjs_sync.py -- Yjs WebSocket push to 8090 collab layer."""

from __future__ import annotations

import base64
import json
import time
from unittest.mock import patch

import pytest

pycrdt = pytest.importorskip("pycrdt", reason="pycrdt not installed")

from conftest import make_jwt
from yjs_sync import (
    MSG_SYNC,
    SYNC_STEP1,
    SYNC_UPDATE,
    _append_text_node,
    _build_sync_step1,
    _build_sync_update,
    _check_deps,
    _check_token_expiry,
    _decode_varuint,
    _encode_varuint,
    prosemirror_to_yjs,
    push_content_sync,
    room_name,
)


# ── Varuint encoding ──────────────────────────────────────────────────


class TestVarintEncoding:
    @pytest.mark.parametrize(
        "value,expected",
        [
            (0, b"\x00"),
            (1, b"\x01"),
            (127, b"\x7f"),
            (128, b"\x80\x01"),
            (300, b"\xac\x02"),
            (16384, b"\x80\x80\x01"),
        ],
    )
    def test_encode(self, value, expected):
        assert _encode_varuint(value) == expected

    @pytest.mark.parametrize("value", [0, 1, 127, 128, 300, 16384, 30914])
    def test_roundtrip(self, value):
        encoded = _encode_varuint(value)
        decoded, offset = _decode_varuint(encoded)
        assert decoded == value
        assert offset == len(encoded)

    def test_decode_with_offset(self):
        data = b"\xff" + _encode_varuint(42) + b"\xff"
        val, off = _decode_varuint(data, 1)
        assert val == 42

    def test_truncated_varuint_raises(self):
        with pytest.raises(ValueError, match="truncated varuint"):
            _decode_varuint(b"\x80")

    def test_truncated_varuint_empty_raises(self):
        with pytest.raises(ValueError, match="truncated varuint"):
            _decode_varuint(b"")

    def test_varuint_overflow_raises(self):
        data = b"\x80\x80\x80\x80\x80\x80\x01"
        with pytest.raises(ValueError, match="varuint overflow"):
            _decode_varuint(data)


# ── Sync message builders ─────────────────────────────────────────────


class TestSyncMessages:
    def test_sync_step1_layout(self):
        sv = b"\x01\x02\x03"
        msg = _build_sync_step1(sv)
        assert msg[0] == MSG_SYNC
        assert msg[1] == SYNC_STEP1
        assert msg[-3:] == sv

    def test_sync_update_layout(self):
        update = b"\xaa\xbb\xcc\xdd"
        msg = _build_sync_update(update)
        assert msg[0] == MSG_SYNC
        assert msg[1] == SYNC_UPDATE
        assert msg[-4:] == update

    def test_sync_update_length_prefix(self):
        update = bytes(300)
        msg = _build_sync_update(update)
        length, offset = _decode_varuint(msg, 2)
        assert length == 300
        assert msg[offset:] == update


# ── Room name ─────────────────────────────────────────────────────────


class TestRoomName:
    def test_requirement(self):
        assert (
            room_name("pid", "did", "requirement")
            == "project/pid/requirements_document/did"
        )

    def test_blueprint(self):
        assert (
            room_name("pid", "bid", "blueprint") == "project/pid/foundry_document/bid"
        )

    def test_unknown_defaults_to_requirement(self):
        assert "requirements_document" in room_name("pid", "did", "other")


# ── Token check ───────────────────────────────────────────────────────


class TestTokenCheck:
    def _make_jwt(self, exp: float) -> str:
        header = base64.b64encode(b'{"alg":"RS256"}').decode().rstrip("=")
        payload = (
            base64.b64encode(json.dumps({"exp": exp}).encode()).decode().rstrip("=")
        )
        return f"{header}.{payload}.signature"

    def test_valid_token(self):
        token = self._make_jwt(time.time() + 600)
        assert _check_token_expiry(token) is None

    def test_expired_token(self):
        token = self._make_jwt(time.time() + 5)
        err = _check_token_expiry(token)
        assert err is not None
        assert "expires" in err

    def test_garbage_token(self):
        assert _check_token_expiry("not-a-jwt") is None


# ── Dependency check ──────────────────────────────────────────────────


class TestDepsCheck:
    def test_all_installed(self):
        assert _check_deps() is None

    def test_missing_pycrdt(self):
        with patch.dict("sys.modules", {"pycrdt": None}):
            with patch("builtins.__import__", side_effect=ImportError("no pycrdt")):
                result = _check_deps()
                assert result is not None
                assert "pycrdt" in result


# ── ProseMirror → Yjs conversion ─────────────────────────────────────


class TestProsemirrorToYjs:
    def test_paragraph(self):
        doc = pycrdt.Doc()
        pm = {
            "type": "doc",
            "content": [
                {"type": "paragraph", "content": [{"type": "text", "text": "hello"}]}
            ],
        }
        prosemirror_to_yjs(pm, doc)
        frag = doc.get("default", type=pycrdt.XmlFragment)
        assert len(frag.children) == 1
        assert frag.children[0].tag == "paragraph"

    def test_heading(self):
        doc = pycrdt.Doc()
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [{"type": "text", "text": "Title"}],
                }
            ],
        }
        prosemirror_to_yjs(pm, doc)
        frag = doc.get("default", type=pycrdt.XmlFragment)
        h = frag.children[0]
        assert h.tag == "heading"
        assert h.attributes["level"] == "2"

    def test_table(self):
        doc = pycrdt.Doc()
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "table",
                    "content": [
                        {
                            "type": "tableRow",
                            "content": [
                                {
                                    "type": "tableHeader",
                                    "content": [
                                        {
                                            "type": "paragraph",
                                            "content": [{"type": "text", "text": "A"}],
                                        }
                                    ],
                                },
                            ],
                        },
                        {
                            "type": "tableRow",
                            "content": [
                                {
                                    "type": "tableCell",
                                    "content": [
                                        {
                                            "type": "paragraph",
                                            "content": [{"type": "text", "text": "1"}],
                                        }
                                    ],
                                },
                            ],
                        },
                    ],
                }
            ],
        }
        prosemirror_to_yjs(pm, doc)
        frag = doc.get("default", type=pycrdt.XmlFragment)
        assert frag.children[0].tag == "table"

    def test_bullet_list(self):
        doc = pycrdt.Doc()
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "bulletList",
                    "content": [
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [{"type": "text", "text": "item"}],
                                }
                            ],
                        }
                    ],
                }
            ],
        }
        prosemirror_to_yjs(pm, doc)
        frag = doc.get("default", type=pycrdt.XmlFragment)
        assert frag.children[0].tag == "bulletList"

    def test_horizontal_rule(self):
        doc = pycrdt.Doc()
        pm = {"type": "doc", "content": [{"type": "horizontalRule"}]}
        prosemirror_to_yjs(pm, doc)
        frag = doc.get("default", type=pycrdt.XmlFragment)
        assert frag.children[0].tag == "horizontalRule"

    def test_image(self):
        doc = pycrdt.Doc()
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "image",
                            "attrs": {"src": "http://x.png", "alt": "pic"},
                        }
                    ],
                }
            ],
        }
        prosemirror_to_yjs(pm, doc)
        frag = doc.get("default", type=pycrdt.XmlFragment)
        para = frag.children[0]
        img = para.children[0]
        assert img.tag == "image"
        assert img.attributes["src"] == "http://x.png"

    def test_code_block(self):
        doc = pycrdt.Doc()
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "codeBlock",
                    "attrs": {"language": "python"},
                    "content": [{"type": "text", "text": "x = 1"}],
                }
            ],
        }
        prosemirror_to_yjs(pm, doc)
        frag = doc.get("default", type=pycrdt.XmlFragment)
        cb = frag.children[0]
        assert cb.tag == "codeBlock"
        assert cb.attributes["language"] == "python"

    def test_replaces_existing_content(self):
        doc = pycrdt.Doc()
        frag = doc.get("default", type=pycrdt.XmlFragment)
        with doc.transaction():
            elem = pycrdt.XmlElement("paragraph")
            frag.children.append(elem)
            t = pycrdt.XmlText("old")
            elem.children.append(t)
        assert len(frag.children) == 1

        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "heading",
                    "attrs": {"level": 1},
                    "content": [{"type": "text", "text": "new"}],
                }
            ],
        }
        prosemirror_to_yjs(pm, doc)
        assert len(frag.children) == 1
        assert frag.children[0].tag == "heading"


class TestTextMarks:
    def _make_doc_with_text(self, node: dict) -> "pycrdt.Doc":  # type: ignore[reportInvalidTypeForm]
        doc = pycrdt.Doc()
        frag = doc.get("default", type=pycrdt.XmlFragment)
        with doc.transaction():
            para = pycrdt.XmlElement("paragraph")
            frag.children.append(para)
            _append_text_node(para, node)
        return doc

    def test_bold(self):
        doc = self._make_doc_with_text(
            {
                "type": "text",
                "text": "bold",
                "marks": [{"type": "bold"}],
            }
        )
        frag = doc.get("default", type=pycrdt.XmlFragment)
        text = frag.children[0].children[0]
        diff = text.diff()
        assert diff[0][1] == {"bold": True}

    def test_italic(self):
        doc = self._make_doc_with_text(
            {
                "type": "text",
                "text": "em",
                "marks": [{"type": "italic"}],
            }
        )
        frag = doc.get("default", type=pycrdt.XmlFragment)
        text = frag.children[0].children[0]
        assert text.diff()[0][1] == {"italic": True}

    def test_code(self):
        doc = self._make_doc_with_text(
            {
                "type": "text",
                "text": "fn()",
                "marks": [{"type": "code"}],
            }
        )
        frag = doc.get("default", type=pycrdt.XmlFragment)
        text = frag.children[0].children[0]
        assert text.diff()[0][1] == {"code": True}

    def test_link(self):
        doc = self._make_doc_with_text(
            {
                "type": "text",
                "text": "click",
                "marks": [{"type": "link", "attrs": {"href": "https://x.com"}}],
            }
        )
        frag = doc.get("default", type=pycrdt.XmlFragment)
        text = frag.children[0].children[0]
        attrs = text.diff()[0][1]
        assert "link" in attrs
        assert attrs["link"] == "https://x.com"

    def test_empty_text_skipped(self):
        doc = pycrdt.Doc()
        frag = doc.get("default", type=pycrdt.XmlFragment)
        with doc.transaction():
            para = pycrdt.XmlElement("paragraph")
            frag.children.append(para)
            _append_text_node(para, {"type": "text", "text": ""})
        assert len(frag.children[0].children) == 0


# ── push_content_sync with mocked WS ─────────────────────────────────


class TestPushContentSync:
    def test_missing_deps_returns_failure(self):
        with patch("yjs_sync._check_deps", return_value="pycrdt not installed"):
            result = push_content_sync(
                "p", "d", "o", "t", {"type": "doc", "content": []}
            )
        assert result["success"] is False
        assert "pycrdt" in result["detail"]

    def test_expired_token_returns_failure(self):
        expired_jwt = make_jwt(exp=time.time() - 100)
        with patch("yjs_sync._check_deps", return_value=None):
            result = push_content_sync(
                "p", "d", "o", expired_jwt, {"type": "doc", "content": []}
            )
        assert result["success"] is False
        assert "expires" in result["detail"]
