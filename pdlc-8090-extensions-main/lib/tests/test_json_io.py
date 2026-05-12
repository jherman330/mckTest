"""Tests for lib/json_io.py — shared atomic JSON I/O."""

import json
from unittest.mock import patch

import pytest

import json_io

load_json = json_io.load_json
save_json = json_io.save_json


# ---------------------------------------------------------------------------
# load_json
# ---------------------------------------------------------------------------


class TestLoadJson:
    def test_existing_valid_file(self, tmp_path):
        f = tmp_path / "data.json"
        f.write_text('{"key": "value"}')
        assert load_json(f) == {"key": "value"}

    def test_missing_file_returns_empty_dict(self, tmp_path):
        assert load_json(tmp_path / "nope.json") == {}

    def test_missing_file_returns_custom_default(self, tmp_path):
        default = {"version": 1, "plugins": {}}
        result = load_json(tmp_path / "nope.json", default=default)
        assert result == {"version": 1, "plugins": {}}

    def test_corrupt_json_returns_default(self, tmp_path, capsys):
        f = tmp_path / "bad.json"
        f.write_text("{not valid json")
        result = load_json(f)
        assert result == {}
        assert "Warning" in capsys.readouterr().err

    def test_corrupt_json_returns_custom_default(self, tmp_path, capsys):
        f = tmp_path / "bad.json"
        f.write_text("{not valid json")
        default = {"version": 1, "plugins": {}}
        result = load_json(f, default=default)
        assert result == {"version": 1, "plugins": {}}
        assert "Warning" in capsys.readouterr().err

    def test_unreadable_file_returns_default(self, tmp_path, capsys):
        f = tmp_path / "secret.json"
        f.write_text('{"ok": true}')
        with patch.object(
            type(f), "read_text", side_effect=PermissionError("forbidden")
        ):
            result = load_json(f)
        assert result == {}
        assert "Warning" in capsys.readouterr().err

    def test_unreadable_file_returns_custom_default(self, tmp_path, capsys):
        f = tmp_path / "secret.json"
        f.write_text('{"ok": true}')
        default = {"fallback": True}
        with patch.object(
            type(f), "read_text", side_effect=PermissionError("forbidden")
        ):
            result = load_json(f, default=default)
        assert result == {"fallback": True}
        assert "Warning" in capsys.readouterr().err

    def test_default_is_deep_copied(self, tmp_path):
        default = {"version": 1, "plugins": {}}
        r1 = load_json(tmp_path / "a.json", default=default)
        r2 = load_json(tmp_path / "b.json", default=default)
        r1["plugins"]["mutated"] = True
        assert "mutated" not in r2.get("plugins", {})
        assert "mutated" not in default.get("plugins", {})


# ---------------------------------------------------------------------------
# save_json
# ---------------------------------------------------------------------------


class TestSaveJson:
    def test_writes_valid_json(self, tmp_path):
        target = tmp_path / "out.json"
        save_json(target, {"hello": "world"})
        data = json.loads(target.read_text())
        assert data == {"hello": "world"}

    def test_creates_parent_directories(self, tmp_path):
        target = tmp_path / "a" / "b" / "c" / "out.json"
        save_json(target, {"nested": True})
        assert target.exists()
        assert json.loads(target.read_text()) == {"nested": True}

    def test_file_ends_with_newline(self, tmp_path):
        target = tmp_path / "out.json"
        save_json(target, {})
        assert target.read_text().endswith("\n")

    def test_no_orphaned_tmp_on_write_failure(self, tmp_path):
        target = tmp_path / "out.json"
        with patch.object(
            type(target.with_suffix(".tmp")),
            "write_text",
            side_effect=OSError("disk full"),
        ):
            with pytest.raises(OSError, match="disk full"):
                save_json(target, {"should": "fail"})
        assert not target.with_suffix(".tmp").exists()
        assert not target.exists()
