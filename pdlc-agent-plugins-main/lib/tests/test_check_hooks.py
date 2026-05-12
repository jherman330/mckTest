"""Tests for lib/check_hooks.py — hook script consistency checker."""

import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import check_hooks  # noqa: E402

hash_file = check_hooks.hash_file
find_hook_scripts = check_hooks.find_hook_scripts
check_consistency = check_hooks.check_consistency


# ---------------------------------------------------------------------------
# hash_file
# ---------------------------------------------------------------------------


class TestHashFile:
    def test_known_content(self, tmp_path):
        f = tmp_path / "hello.txt"
        content = b"hello world"
        f.write_bytes(content)
        expected = hashlib.sha256(content).hexdigest()
        assert hash_file(f) == expected

    def test_empty_file(self, tmp_path):
        f = tmp_path / "empty.txt"
        f.write_bytes(b"")
        expected = hashlib.sha256(b"").hexdigest()
        assert hash_file(f) == expected

    def test_binary_content(self, tmp_path):
        f = tmp_path / "binary.bin"
        content = bytes(range(256))
        f.write_bytes(content)
        expected = hashlib.sha256(content).hexdigest()
        assert hash_file(f) == expected

    def test_same_content_same_hash(self, tmp_path):
        content = b"duplicate"
        f1 = tmp_path / "a.txt"
        f2 = tmp_path / "b.txt"
        f1.write_bytes(content)
        f2.write_bytes(content)
        assert hash_file(f1) == hash_file(f2)

    def test_different_content_different_hash(self, tmp_path):
        f1 = tmp_path / "a.txt"
        f2 = tmp_path / "b.txt"
        f1.write_bytes(b"alpha")
        f2.write_bytes(b"beta")
        assert hash_file(f1) != hash_file(f2)


# ---------------------------------------------------------------------------
# find_hook_scripts
# ---------------------------------------------------------------------------


class TestFindHookScripts:
    def _make_plugin_hook(self, plugins_dir, plugin, harness, script_name, content=""):
        path = plugins_dir / plugin / "hooks" / harness / "hooks" / script_name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def test_empty_plugins_dir(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        plugins_dir.mkdir()
        assert find_hook_scripts(plugins_dir) == {}

    def test_plugin_without_hooks(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        (plugins_dir / "my-plugin" / "skills").mkdir(parents=True)
        assert find_hook_scripts(plugins_dir) == {}

    def test_single_harness_single_script(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        self._make_plugin_hook(plugins_dir, "my-plugin", "cursor", "block.py", "pass")
        result = find_hook_scripts(plugins_dir)
        assert "my-plugin" in result
        assert "block.py" in result["my-plugin"]
        assert len(result["my-plugin"]["block.py"]) == 1

    def test_multiple_harnesses(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        for h in ["cursor", "factory", "copilot"]:
            self._make_plugin_hook(plugins_dir, "my-plugin", h, "gate.py", "pass")
        result = find_hook_scripts(plugins_dir)
        assert len(result["my-plugin"]["gate.py"]) == 3

    def test_mixed_file_types(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        self._make_plugin_hook(plugins_dir, "my-plugin", "cursor", "hook.py", "py")
        self._make_plugin_hook(plugins_dir, "my-plugin", "cursor", "hook.sh", "sh")
        # Also add a non-hook file type that should be ignored
        ignored = (
            plugins_dir / "my-plugin" / "hooks" / "cursor" / "hooks" / "readme.txt"
        )
        ignored.write_text("ignore me")
        result = find_hook_scripts(plugins_dir)
        scripts = result["my-plugin"]
        assert "hook.py" in scripts
        assert "hook.sh" in scripts
        assert "readme.txt" not in scripts

    def test_hidden_dirs_ignored(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        self._make_plugin_hook(plugins_dir, ".hidden-plugin", "cursor", "h.py", "x")
        result = find_hook_scripts(plugins_dir)
        assert ".hidden-plugin" not in result

    def test_nested_script_paths(self, tmp_path):
        """Scripts in subdirectories under a harness are discovered."""
        plugins_dir = tmp_path / "plugins"
        nested = plugins_dir / "my-plugin" / "hooks" / "cursor" / "deep" / "nested"
        nested.mkdir(parents=True)
        (nested / "check.py").write_text("pass")
        result = find_hook_scripts(plugins_dir)
        assert "my-plugin" in result
        assert "check.py" in result["my-plugin"]

    def test_multiple_plugins(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        self._make_plugin_hook(plugins_dir, "alpha", "cursor", "a.py", "1")
        self._make_plugin_hook(plugins_dir, "beta", "factory", "b.sh", "2")
        result = find_hook_scripts(plugins_dir)
        assert "alpha" in result
        assert "beta" in result


# ---------------------------------------------------------------------------
# check_consistency
# ---------------------------------------------------------------------------


class TestCheckConsistency:
    def _make_hook(self, plugins_dir, plugin, harness, script, content):
        path = plugins_dir / plugin / "hooks" / harness / "hooks" / script
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def test_matching_files_across_harnesses(self, tmp_path, capsys):
        plugins_dir = tmp_path / "plugins"
        for h in ["cursor", "factory", "copilot"]:
            self._make_hook(plugins_dir, "my-plugin", h, "gate.py", "identical")
        rc = check_consistency(plugins_dir)
        assert rc == 0
        out = capsys.readouterr().out
        assert "consistent" in out.lower() or "All hook scripts" in out

    def test_divergent_files(self, tmp_path, capsys):
        plugins_dir = tmp_path / "plugins"
        self._make_hook(plugins_dir, "my-plugin", "cursor", "gate.py", "version_a")
        self._make_hook(plugins_dir, "my-plugin", "factory", "gate.py", "version_b")
        rc = check_consistency(plugins_dir)
        assert rc == 0  # non-strict → no failure
        out = capsys.readouterr().out
        assert "DIVERGENT" in out

    def test_divergent_strict_mode(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        self._make_hook(plugins_dir, "my-plugin", "cursor", "gate.py", "a")
        self._make_hook(plugins_dir, "my-plugin", "factory", "gate.py", "b")
        rc = check_consistency(plugins_dir, strict=True)
        assert rc == 1

    def test_missing_harness_directories(self, tmp_path, capsys):
        """Only one harness present → no comparison, no divergence."""
        plugins_dir = tmp_path / "plugins"
        self._make_hook(plugins_dir, "my-plugin", "cursor", "gate.py", "only one")
        rc = check_consistency(plugins_dir)
        assert rc == 0
        out = capsys.readouterr().out
        assert "DIVERGENT" not in out

    def test_empty_plugin_dir(self, tmp_path, capsys):
        plugins_dir = tmp_path / "plugins"
        (plugins_dir / "empty-plugin").mkdir(parents=True)
        rc = check_consistency(plugins_dir)
        assert rc == 0
        out = capsys.readouterr().out
        assert "consistent" in out.lower() or "All hook scripts" in out

    def test_known_divergent_not_counted(self, tmp_path, capsys, monkeypatch):
        """Scripts in KNOWN_DIVERGENT are flagged but do not fail even in strict."""
        plugins_dir = tmp_path / "plugins"
        self._make_hook(plugins_dir, "test-plugin", "cursor", "special.sh", "v1")
        self._make_hook(plugins_dir, "test-plugin", "factory", "special.sh", "v2")
        monkeypatch.setattr(
            check_hooks, "KNOWN_DIVERGENT", {("test-plugin", "special.sh")}
        )
        rc = check_consistency(plugins_dir, strict=True)
        assert rc == 0
        out = capsys.readouterr().out
        assert "KNOWN" in out

    def test_verbose_output(self, tmp_path, capsys):
        plugins_dir = tmp_path / "plugins"
        for h in ["cursor", "factory"]:
            self._make_hook(plugins_dir, "my-plugin", h, "gate.py", "same")
        check_consistency(plugins_dir, verbose=True)
        out = capsys.readouterr().out
        assert "OK" in out

    def test_mixed_consistent_and_divergent(self, tmp_path, capsys):
        plugins_dir = tmp_path / "plugins"
        for h in ["cursor", "factory"]:
            self._make_hook(plugins_dir, "plug", h, "ok.py", "same")
        self._make_hook(plugins_dir, "plug", "cursor", "bad.py", "alpha")
        self._make_hook(plugins_dir, "plug", "factory", "bad.py", "beta")
        rc = check_consistency(plugins_dir)
        assert rc == 0
        out = capsys.readouterr().out
        assert "DIVERGENT" in out
        assert "1 unexpected" in out
