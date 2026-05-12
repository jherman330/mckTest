"""Tests for lib/merge_hooks.py — hook entry merge/unmerge utilities."""

import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import merge_hooks  # noqa: E402

tag_entries = merge_hooks.tag_entries
strip_plugin_entries = merge_hooks.strip_plugin_entries
is_cursor_format = merge_hooks.is_cursor_format
rewrite_command = merge_hooks.rewrite_command
rewrite_entries = merge_hooks.rewrite_entries
parse_prefix_rewrite = merge_hooks.parse_prefix_rewrite
merge = merge_hooks.merge
unmerge = merge_hooks.unmerge
is_target_empty = merge_hooks.is_target_empty
prune_missing_scripts = merge_hooks.prune_missing_scripts
main = merge_hooks.main


# ---------------------------------------------------------------------------
# tag_entries
# ---------------------------------------------------------------------------


class TestTagEntries:
    def test_tags_flat_entries(self):
        entries = [{"command": "echo hi"}, {"command": "echo bye"}]
        result = tag_entries(entries, "my-plugin")
        for e in result:
            assert e["__plugin"] == "my-plugin"

    def test_tags_nested_hooks(self):
        entries = [
            {
                "matcher": "*.py",
                "hooks": [{"type": "shell", "command": "lint"}],
            }
        ]
        result = tag_entries(entries, "linter")
        assert result[0]["__plugin"] == "linter"
        assert result[0]["hooks"][0]["__plugin"] == "linter"

    def test_does_not_mutate_original(self):
        original = [{"command": "echo hi"}]
        tag_entries(original, "p")
        assert "__plugin" not in original[0]


# ---------------------------------------------------------------------------
# strip_plugin_entries
# ---------------------------------------------------------------------------


class TestStripPluginEntries:
    def test_removes_matching(self):
        entries = [
            {"command": "a", "__plugin": "x"},
            {"command": "b", "__plugin": "y"},
        ]
        result = strip_plugin_entries(entries, "x")
        assert len(result) == 1
        assert result[0]["__plugin"] == "y"

    def test_keeps_all_when_no_match(self):
        entries = [{"command": "a", "__plugin": "y"}]
        result = strip_plugin_entries(entries, "x")
        assert len(result) == 1

    def test_empty_list(self):
        assert strip_plugin_entries([], "x") == []


# ---------------------------------------------------------------------------
# is_cursor_format
# ---------------------------------------------------------------------------


class TestIsCursorFormat:
    def test_with_version_key(self):
        assert is_cursor_format({"version": 1, "hooks": {}}) is True

    def test_without_version_key(self):
        assert is_cursor_format({"hooks": {}}) is False


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------


class TestMerge:
    def test_merge_into_empty_target(self):
        source = {"hooks": {"onSave": [{"command": "fmt"}]}}
        result = merge("p1", source, {})
        assert "onSave" in result["hooks"]
        assert result["hooks"]["onSave"][0]["__plugin"] == "p1"

    def test_merge_into_existing_entries(self):
        source = {"hooks": {"onSave": [{"command": "lint"}]}}
        target = {"hooks": {"onSave": [{"command": "fmt", "__plugin": "other"}]}}
        result = merge("p1", source, target)
        assert len(result["hooks"]["onSave"]) == 2
        assert result["hooks"]["onSave"][0]["__plugin"] == "other"
        assert result["hooks"]["onSave"][1]["__plugin"] == "p1"

    def test_re_merge_is_idempotent(self):
        source = {"hooks": {"onSave": [{"command": "lint"}]}}
        target = merge("p1", source, {})
        target = merge("p1", source, target)
        p1_entries = [e for e in target["hooks"]["onSave"] if e.get("__plugin") == "p1"]
        assert len(p1_entries) == 1

    def test_merge_preserves_version_field(self):
        source = {"version": 1, "hooks": {"onSave": [{"command": "a"}]}}
        target = {}
        result = merge("p1", source, target)
        assert result["version"] == 1

    def test_merge_raises_on_non_dict_entry(self):
        source = {"hooks": {"onSave": ["not-a-dict"]}}
        with pytest.raises(ValueError, match="not an object"):
            merge("p1", source, {})

    def test_merge_raises_on_missing_command_and_hooks(self):
        source = {"hooks": {"onSave": [{"bad": "entry"}]}}
        with pytest.raises(ValueError, match="missing 'command' or 'hooks'"):
            merge("p1", source, {})

    def test_merge_no_source_hooks_returns_target_unchanged(self):
        source = {"hooks": {}}
        target = {"existing": True}
        result = merge("p1", source, target)
        assert result == {"existing": True}

    def test_merge_preserves_existing_version(self):
        source = {"version": 2, "hooks": {"onSave": [{"command": "a"}]}}
        target = {"version": 1}
        result = merge("p1", source, target)
        assert result["version"] == 1


# ---------------------------------------------------------------------------
# unmerge
# ---------------------------------------------------------------------------


class TestUnmerge:
    def test_remove_one_plugin_leaves_others(self):
        target = {
            "hooks": {
                "onSave": [
                    {"command": "a", "__plugin": "p1"},
                    {"command": "b", "__plugin": "p2"},
                ]
            }
        }
        result = unmerge("p1", target)
        assert len(result["hooks"]["onSave"]) == 1
        assert result["hooks"]["onSave"][0]["__plugin"] == "p2"

    def test_remove_last_plugin_empties_hooks(self):
        target = {"hooks": {"onSave": [{"command": "a", "__plugin": "p1"}]}}
        result = unmerge("p1", target)
        assert "hooks" not in result

    def test_unmerge_from_empty_target(self):
        result = unmerge("p1", {})
        assert result == {}

    def test_unmerge_removes_empty_events(self):
        target = {
            "hooks": {
                "onSave": [{"command": "a", "__plugin": "p1"}],
                "onClose": [{"command": "b", "__plugin": "p2"}],
            }
        }
        result = unmerge("p1", target)
        assert "onSave" not in result["hooks"]
        assert "onClose" in result["hooks"]


# ---------------------------------------------------------------------------
# is_target_empty
# ---------------------------------------------------------------------------


class TestIsTargetEmpty:
    def test_empty_dict(self):
        assert is_target_empty({}) is True

    def test_only_version_key(self):
        assert is_target_empty({"version": 1}) is True

    def test_has_hooks(self):
        assert (
            is_target_empty({"version": 1, "hooks": {"onSave": [{"command": "a"}]}})
            is False
        )

    def test_version_and_empty_hooks(self):
        assert is_target_empty({"version": 1, "hooks": {}}) is False

    def test_non_hook_keys_not_empty(self):
        assert is_target_empty({"version": 1, "settings": {"theme": "dark"}}) is False


# ---------------------------------------------------------------------------
# main (end-to-end through CLI args)
# ---------------------------------------------------------------------------


class TestMain:
    def test_merge_mode_end_to_end(self, tmp_path, monkeypatch):
        source = tmp_path / "source.json"
        target = tmp_path / "target.json"
        source.write_text(json.dumps({"hooks": {"onSave": [{"command": "echo ok"}]}}))

        monkeypatch.setattr(
            sys,
            "argv",
            [
                "merge_hooks.py",
                "test-plugin",
                str(tmp_path),
                str(source),
                str(target),
                "false",
            ],
        )
        main()

        data = json.loads(target.read_text())
        assert data["hooks"]["onSave"][0]["__plugin"] == "test-plugin"

    def test_unmerge_mode_end_to_end(self, tmp_path, monkeypatch):
        target = tmp_path / "target.json"
        target.write_text(
            json.dumps(
                {
                    "hooks": {
                        "onSave": [
                            {"command": "a", "__plugin": "p1"},
                            {"command": "b", "__plugin": "p2"},
                        ]
                    }
                }
            )
        )

        monkeypatch.setattr(
            sys,
            "argv",
            ["merge_hooks.py", "p1", str(tmp_path), "unused", str(target), "true"],
        )
        main()

        data = json.loads(target.read_text())
        assert len(data["hooks"]["onSave"]) == 1
        assert data["hooks"]["onSave"][0]["__plugin"] == "p2"

    def test_unmerge_last_plugin_removes_file(self, tmp_path, monkeypatch):
        target = tmp_path / "target.json"
        target.write_text(
            json.dumps({"hooks": {"onSave": [{"command": "a", "__plugin": "p1"}]}})
        )

        monkeypatch.setattr(
            sys,
            "argv",
            ["merge_hooks.py", "p1", str(tmp_path), "unused", str(target), "true"],
        )
        main()

        assert not target.exists()

    def test_merge_validates_entries(self, tmp_path, monkeypatch, capsys):
        source = tmp_path / "source.json"
        target = tmp_path / "target.json"
        source.write_text(json.dumps({"hooks": {"onSave": [{"bad": "entry"}]}}))

        monkeypatch.setattr(
            sys,
            "argv",
            ["merge_hooks.py", "p1", str(tmp_path), str(source), str(target), "false"],
        )
        with pytest.raises(SystemExit) as exc:
            main()

        assert exc.value.code == 1
        assert not target.exists()
        assert "missing" in capsys.readouterr().err.lower()

    def test_merge_with_prefix_rewrite_end_to_end(self, tmp_path, monkeypatch):
        source = tmp_path / "source.json"
        target = tmp_path / "target.json"
        source.write_text(
            json.dumps(
                {
                    "version": 1,
                    "hooks": {
                        "preToolUse": [
                            {
                                "command": "if [ -f .cursor/hooks/block.py ]; then python3 .cursor/hooks/block.py; fi",
                                "matcher": "Shell",
                            }
                        ]
                    },
                }
            )
        )

        monkeypatch.setattr(
            sys,
            "argv",
            [
                "merge_hooks.py",
                "test-plugin",
                str(tmp_path),
                str(source),
                str(target),
                "false",
                ".cursor/hooks:$HOME/.cursor/hooks",
            ],
        )
        main()

        data = json.loads(target.read_text())
        cmd = data["hooks"]["preToolUse"][0]["command"]
        assert "$HOME/.cursor/hooks/block.py" in cmd
        assert "if [ -f" not in cmd

    def test_merge_without_prefix_rewrite_backwards_compat(self, tmp_path, monkeypatch):
        source = tmp_path / "source.json"
        target = tmp_path / "target.json"
        original_cmd = (
            "if [ -f .cursor/hooks/block.py ]; then python3 .cursor/hooks/block.py; fi"
        )
        source.write_text(
            json.dumps({"hooks": {"preToolUse": [{"command": original_cmd}]}})
        )

        monkeypatch.setattr(
            sys,
            "argv",
            [
                "merge_hooks.py",
                "test-plugin",
                str(tmp_path),
                str(source),
                str(target),
                "false",
            ],
        )
        main()

        data = json.loads(target.read_text())
        assert data["hooks"]["preToolUse"][0]["command"] == original_cmd


# ---------------------------------------------------------------------------
# rewrite_command
# ---------------------------------------------------------------------------

OLD = ".cursor/hooks"
NEW = "$HOME/.cursor/hooks"


class TestRewriteCommand:
    def test_unwraps_guard_and_rewrites_python_path(self):
        cmd = (
            "if [ -f .cursor/hooks/block.py ]; then python3 .cursor/hooks/block.py; fi"
        )
        result = rewrite_command(cmd, OLD, NEW)
        assert result == 'python3 "$HOME/.cursor/hooks/block.py"'

    def test_unwraps_guard_and_rewrites_bare_script(self):
        cmd = "if [ -f .cursor/hooks/rtk.sh ]; then .cursor/hooks/rtk.sh; fi"
        result = rewrite_command(cmd, OLD, NEW)
        assert result == '"$HOME/.cursor/hooks/rtk.sh"'

    def test_no_guard_just_rewrites_path(self):
        cmd = "python3 .cursor/hooks/foo.py"
        result = rewrite_command(cmd, OLD, NEW)
        assert result == 'python3 "$HOME/.cursor/hooks/foo.py"'

    def test_no_matching_prefix_unchanged(self):
        cmd = "echo hello"
        result = rewrite_command(cmd, OLD, NEW)
        assert result == "echo hello"

    def test_multiple_occurrences_all_rewritten(self):
        cmd = "python3 .cursor/hooks/a.py && .cursor/hooks/b.sh"
        result = rewrite_command(cmd, OLD, NEW)
        assert (
            result == 'python3 "$HOME/.cursor/hooks/a.py" && "$HOME/.cursor/hooks/b.sh"'
        )

    def test_already_quoted_home_path_unchanged(self):
        cmd = 'python3 "$HOME/.cursor/hooks/foo.py"'
        result = rewrite_command(cmd, OLD, NEW)
        assert result == 'python3 "$HOME/.cursor/hooks/foo.py"'

    def test_real_quality_gates_block_unsafe(self):
        cmd = "if [ -f .cursor/hooks/pdlc-block-unsafe-git.py ]; then python3 .cursor/hooks/pdlc-block-unsafe-git.py; fi"
        result = rewrite_command(cmd, OLD, NEW)
        assert result == 'python3 "$HOME/.cursor/hooks/pdlc-block-unsafe-git.py"'

    def test_real_quality_gates_pre_commit(self):
        cmd = "if [ -f .cursor/hooks/pdlc-pre-commit-verify.py ]; then python3 .cursor/hooks/pdlc-pre-commit-verify.py; fi"
        result = rewrite_command(cmd, OLD, NEW)
        assert result == 'python3 "$HOME/.cursor/hooks/pdlc-pre-commit-verify.py"'


# ---------------------------------------------------------------------------
# rewrite_entries
# ---------------------------------------------------------------------------


class TestRewriteEntries:
    def test_rewrites_flat_command_entries(self):
        entries = [
            {"command": "python3 .cursor/hooks/a.py", "matcher": "Shell"},
            {"command": "echo hello", "matcher": "Shell"},
        ]
        result = rewrite_entries(entries, OLD, NEW)
        assert result[0]["command"] == 'python3 "$HOME/.cursor/hooks/a.py"'
        assert result[1]["command"] == "echo hello"

    def test_rewrites_nested_hook_entries(self):
        entries = [
            {
                "matcher": "Execute",
                "hooks": [{"type": "command", "command": "python3 .cursor/hooks/a.py"}],
            }
        ]
        result = rewrite_entries(entries, OLD, NEW)
        assert result[0]["hooks"][0]["command"] == 'python3 "$HOME/.cursor/hooks/a.py"'

    def test_no_rewrite_when_no_match(self):
        entries = [{"command": "echo hello"}]
        result = rewrite_entries(entries, OLD, NEW)
        assert result[0]["command"] == "echo hello"

    def test_does_not_mutate_original(self):
        original_cmd = "python3 .cursor/hooks/a.py"
        entries = [{"command": original_cmd}]
        rewrite_entries(entries, OLD, NEW)
        assert entries[0]["command"] == original_cmd


# ---------------------------------------------------------------------------
# parse_prefix_rewrite
# ---------------------------------------------------------------------------


class TestParsePrefixRewrite:
    def test_valid_pair(self):
        assert parse_prefix_rewrite(".cursor/hooks:$HOME/.cursor/hooks") == (
            ".cursor/hooks",
            "$HOME/.cursor/hooks",
        )

    def test_empty_string_returns_none(self):
        assert parse_prefix_rewrite("") is None

    def test_no_colon_returns_none(self):
        assert parse_prefix_rewrite("no-colon") is None

    def test_empty_old_returns_none(self):
        assert parse_prefix_rewrite(":new") is None

    def test_empty_new_returns_none(self):
        assert parse_prefix_rewrite("old:") is None

    def test_colon_in_new_prefix_preserved(self):
        result = parse_prefix_rewrite("old:C:/Users/hooks")
        assert result == ("old", "C:/Users/hooks")


# ---------------------------------------------------------------------------
# merge with prefix_rewrite
# ---------------------------------------------------------------------------


class TestMergeWithRewrite:
    def test_merge_applies_rewrite(self):
        source = {
            "version": 1,
            "hooks": {
                "preToolUse": [
                    {
                        "command": "if [ -f .cursor/hooks/x.py ]; then python3 .cursor/hooks/x.py; fi",
                        "matcher": "Shell",
                    }
                ]
            },
        }
        result = merge("p1", source, {}, prefix_rewrite=(OLD, NEW))
        cmd = result["hooks"]["preToolUse"][0]["command"]
        assert cmd == 'python3 "$HOME/.cursor/hooks/x.py"'
        assert result["hooks"]["preToolUse"][0]["__plugin"] == "p1"

    def test_merge_without_rewrite_preserves_commands(self):
        original_cmd = (
            "if [ -f .cursor/hooks/x.py ]; then python3 .cursor/hooks/x.py; fi"
        )
        source = {"hooks": {"preToolUse": [{"command": original_cmd}]}}
        result = merge("p1", source, {}, prefix_rewrite=None)
        assert result["hooks"]["preToolUse"][0]["command"] == original_cmd


# ---------------------------------------------------------------------------
# prune_missing_scripts
# ---------------------------------------------------------------------------


class TestPruneMissingScripts:
    def test_removes_entries_with_missing_scripts(self, tmp_path):
        target = {
            "version": 1,
            "hooks": {
                "preToolUse": [
                    {
                        "command": f'python3 "{tmp_path}/missing.py"',
                        "__plugin": "test-plugin",
                    }
                ]
            },
        }
        result, count = prune_missing_scripts(target, str(tmp_path))
        assert count == 1
        assert "hooks" not in result

    def test_keeps_entries_with_existing_scripts(self, tmp_path):
        script = tmp_path / "exists.py"
        script.write_text("# ok")
        target = {
            "version": 1,
            "hooks": {
                "preToolUse": [
                    {
                        "command": f'python3 "{script}"',
                        "__plugin": "test-plugin",
                    }
                ]
            },
        }
        result, count = prune_missing_scripts(target, str(tmp_path))
        assert count == 0
        assert len(result["hooks"]["preToolUse"]) == 1

    def test_mixed_entries_keeps_valid_removes_broken(self, tmp_path):
        script = tmp_path / "good.py"
        script.write_text("# ok")
        target = {
            "hooks": {
                "preToolUse": [
                    {
                        "command": f'python3 "{script}"',
                        "__plugin": "good-plugin",
                    },
                    {
                        "command": f'python3 "{tmp_path}/gone.py"',
                        "__plugin": "bad-plugin",
                    },
                ]
            },
        }
        result, count = prune_missing_scripts(target, str(tmp_path))
        assert count == 1
        assert len(result["hooks"]["preToolUse"]) == 1
        assert result["hooks"]["preToolUse"][0]["__plugin"] == "good-plugin"

    def test_removes_empty_events_after_prune(self, tmp_path):
        script = tmp_path / "good.py"
        script.write_text("# ok")
        target = {
            "hooks": {
                "preToolUse": [
                    {
                        "command": f'python3 "{tmp_path}/missing.py"',
                        "__plugin": "p1",
                    }
                ],
                "postToolUse": [
                    {
                        "command": f'python3 "{script}"',
                        "__plugin": "p2",
                    }
                ],
            },
        }
        result, count = prune_missing_scripts(target, str(tmp_path))
        assert count == 1
        assert "preToolUse" not in result["hooks"]
        assert "postToolUse" in result["hooks"]

    def test_dry_run_does_not_modify(self, tmp_path):
        target = {
            "hooks": {
                "preToolUse": [
                    {
                        "command": f'python3 "{tmp_path}/missing.py"',
                        "__plugin": "p1",
                    }
                ]
            },
        }
        result, count = prune_missing_scripts(target, str(tmp_path), dry_run=True)
        assert count == 1
        assert "hooks" not in result

    def test_no_prune_when_all_scripts_exist(self, tmp_path):
        script = tmp_path / "hook.py"
        script.write_text("# ok")
        target = {
            "hooks": {
                "preToolUse": [{"command": f'python3 "{script}"', "__plugin": "p1"}]
            },
        }
        result, count = prune_missing_scripts(target, str(tmp_path))
        assert count == 0
        assert len(result["hooks"]["preToolUse"]) == 1

    def test_handles_relative_paths(self, tmp_path):
        hooks_dir = tmp_path / "hooks"
        hooks_dir.mkdir()
        script = hooks_dir / "check.py"
        script.write_text("# ok")
        target = {
            "hooks": {
                "preToolUse": [{"command": "python3 hooks/check.py", "__plugin": "p1"}]
            },
        }
        result, count = prune_missing_scripts(target, str(tmp_path))
        assert count == 0

    def test_handles_empty_hooks(self, tmp_path):
        target = {"hooks": {}}
        result, count = prune_missing_scripts(target, str(tmp_path))
        assert count == 0

    def test_prune_missing_cli_end_to_end(self, tmp_path, monkeypatch):
        hooks_config = tmp_path / "hooks.json"
        hooks_config.write_text(
            json.dumps(
                {
                    "version": 1,
                    "hooks": {
                        "preToolUse": [
                            {
                                "command": f'python3 "{tmp_path}/missing.py"',
                                "__plugin": "dead-plugin",
                            }
                        ]
                    },
                }
            )
        )
        monkeypatch.setattr(
            sys,
            "argv",
            ["merge_hooks.py", "--prune-missing", str(hooks_config), str(tmp_path)],
        )
        main()
        assert not hooks_config.exists()

    def test_prune_missing_cli_keeps_valid(self, tmp_path, monkeypatch):
        script = tmp_path / "live.py"
        script.write_text("# ok")
        hooks_config = tmp_path / "hooks.json"
        hooks_config.write_text(
            json.dumps(
                {
                    "version": 1,
                    "hooks": {
                        "preToolUse": [
                            {
                                "command": f'python3 "{script}"',
                                "__plugin": "live-plugin",
                            },
                            {
                                "command": f'python3 "{tmp_path}/gone.py"',
                                "__plugin": "dead-plugin",
                            },
                        ]
                    },
                }
            )
        )
        monkeypatch.setattr(
            sys,
            "argv",
            ["merge_hooks.py", "--prune-missing", str(hooks_config), str(tmp_path)],
        )
        main()
        data = json.loads(hooks_config.read_text())
        assert len(data["hooks"]["preToolUse"]) == 1
        assert data["hooks"]["preToolUse"][0]["__plugin"] == "live-plugin"
