"""Tests for lib/plugins_status.py — plugin status scanner."""

import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import plugins_status  # noqa: E402

_extract_hook_plugins = plugins_status._extract_hook_plugins
_detect_components = plugins_status._detect_components
_build_layers = plugins_status._build_layers
_plugin_name_from_rel = plugins_status._plugin_name_from_rel
_collect_plugin_data = plugins_status._collect_plugin_data
scan = plugins_status.scan


# ---------------------------------------------------------------------------
# _extract_hook_plugins
# ---------------------------------------------------------------------------


class TestExtractHookPlugins:
    def test_valid_hooks_with_plugin_tags(self, tmp_path):
        f = tmp_path / "hooks.json"
        f.write_text(
            json.dumps(
                {
                    "hooks": {
                        "onSave": [
                            {"command": "lint", "__plugin": "linter"},
                            {"command": "fmt", "__plugin": "formatter"},
                        ]
                    }
                }
            )
        )
        result = _extract_hook_plugins(f)
        assert result == {"linter", "formatter"}

    def test_nested_entries_in_list(self, tmp_path):
        f = tmp_path / "hooks.json"
        f.write_text(
            json.dumps(
                {
                    "hooks": {
                        "onSave": [{"command": "a", "__plugin": "p1"}],
                        "onClose": [{"command": "b", "__plugin": "p2"}],
                    }
                }
            )
        )
        result = _extract_hook_plugins(f)
        assert result == {"p1", "p2"}

    def test_invalid_json_returns_empty_set(self, tmp_path):
        f = tmp_path / "bad.json"
        f.write_text("{invalid json")
        assert _extract_hook_plugins(f) == set()

    def test_missing_file_returns_empty_set(self, tmp_path):
        assert _extract_hook_plugins(tmp_path / "nope.json") == set()

    def test_hooks_as_list(self, tmp_path):
        f = tmp_path / "hooks.json"
        f.write_text(
            json.dumps(
                {
                    "hooks": [
                        {"command": "a", "__plugin": "flat-plugin"},
                    ]
                }
            )
        )
        result = _extract_hook_plugins(f)
        assert result == {"flat-plugin"}

    def test_dict_entries_in_hooks(self, tmp_path):
        f = tmp_path / "hooks.json"
        f.write_text(
            json.dumps(
                {
                    "hooks": {
                        "onSave": {"command": "a", "__plugin": "dict-plugin"},
                    }
                }
            )
        )
        result = _extract_hook_plugins(f)
        assert result == {"dict-plugin"}


# ---------------------------------------------------------------------------
# _detect_components
# ---------------------------------------------------------------------------


class TestDetectComponents:
    def test_plugin_with_all_component_types(self, tmp_path):
        plugin = tmp_path / "my-plugin"
        (plugin / "skills" / "my-skill").mkdir(parents=True)
        (plugin / "skills" / "my-skill" / "SKILL.md").touch()
        (plugin / "commands").mkdir()
        (plugin / "commands" / "run.md").touch()
        (plugin / "droids").mkdir()
        (plugin / "droids" / "agent.md").touch()
        (plugin / "rules").mkdir()
        (plugin / "rules" / "policy.md").touch()
        (plugin / "agents" / "cursor").mkdir(parents=True)
        (plugin / "agents" / "cursor" / "agent.md").touch()
        (plugin / "hooks").mkdir()

        result = _detect_components(plugin)
        assert "skills" in result
        assert "commands" in result
        assert "droids" in result
        assert "rules" in result
        assert "agents" in result
        assert "hooks" in result

    def test_plugin_with_no_components(self, tmp_path):
        plugin = tmp_path / "empty-plugin"
        plugin.mkdir()
        (plugin / "skills").mkdir()
        (plugin / "commands").mkdir()
        (plugin / "droids").mkdir()
        (plugin / "agents").mkdir()

        result = _detect_components(plugin)
        assert result == []


# ---------------------------------------------------------------------------
# _build_layers
# ---------------------------------------------------------------------------


class TestBuildLayers:
    def test_returns_expected_layer_count(self, tmp_path):
        factory = tmp_path / ".factory"
        cursor = tmp_path / ".cursor"
        layers = _build_layers(factory, cursor, tmp_path)
        assert len(layers) == 6  # 2 user-level + 3 project-level + 1 copilot

    def test_component_maps_are_correct(self, tmp_path):
        factory = tmp_path / ".factory"
        cursor = tmp_path / ".cursor"
        layers = _build_layers(factory, cursor, tmp_path)

        factory_layer = layers[0]
        assert "skills" in factory_layer[2]
        assert "droids" in factory_layer[2]

        cursor_layer = layers[1]
        assert "skills" in cursor_layer[2]
        assert "agents" in cursor_layer[2]

    def test_claude_home_adds_user_level_layer(self, tmp_path):
        factory = tmp_path / ".factory"
        cursor = tmp_path / ".cursor"
        claude = tmp_path / ".claude"
        layers = _build_layers(factory, cursor, tmp_path, claude_home=claude)
        assert len(layers) == 7  # +1 user-level Claude
        claude_layer = layers[2]
        assert "Claude" in claude_layer[0]
        assert "skills" in claude_layer[2]
        assert "agents" in claude_layer[2]
        assert "commands" in claude_layer[2]
        assert "hooks" in claude_layer[2]


# ---------------------------------------------------------------------------
# scan
# ---------------------------------------------------------------------------


class TestScan:
    @pytest.fixture()
    def scan_env(self, tmp_path):
        """Set up a mock directory structure for scan tests."""
        repo_root = tmp_path / "repo"
        plugins_dir = repo_root / "plugins"
        (plugins_dir / "alpha" / "skills" / "s1").mkdir(parents=True)
        (plugins_dir / "alpha" / "README.md").write_text("Alpha plugin desc")
        (plugins_dir / "beta").mkdir(parents=True)
        (plugins_dir / "beta" / "README.md").write_text("Beta plugin desc")

        factory_home = tmp_path / "factory_home"
        cursor_home = tmp_path / "cursor_home"
        claude_home = tmp_path / "claude_home"
        factory_home.mkdir()
        cursor_home.mkdir()
        claude_home.mkdir()

        skills_dir = cursor_home / "skills"
        skills_dir.mkdir()
        target = plugins_dir / "alpha" / "skills" / "s1"
        (skills_dir / "s1").symlink_to(target)

        return {
            "plugins_dir": plugins_dir,
            "factory_home": factory_home,
            "cursor_home": cursor_home,
            "claude_home": claude_home,
            "repo_root": repo_root,
        }

    def test_installed_plugin_detected(self, scan_env, capsys):
        scan(
            plugins_dir=scan_env["plugins_dir"],
            factory_home=scan_env["factory_home"],
            cursor_home=scan_env["cursor_home"],
            claude_home=scan_env["claude_home"],
            repo_root=scan_env["repo_root"],
            show_installed=True,
            show_available=False,
        )
        out = capsys.readouterr().out
        assert "alpha" in out

    def test_not_installed_plugin_listed(self, scan_env, capsys):
        scan(
            plugins_dir=scan_env["plugins_dir"],
            factory_home=scan_env["factory_home"],
            cursor_home=scan_env["cursor_home"],
            claude_home=scan_env["claude_home"],
            repo_root=scan_env["repo_root"],
            show_installed=False,
            show_available=True,
        )
        out = capsys.readouterr().out
        assert "beta" in out

    def test_json_output_format(self, scan_env, capsys):
        scan(
            plugins_dir=scan_env["plugins_dir"],
            factory_home=scan_env["factory_home"],
            cursor_home=scan_env["cursor_home"],
            claude_home=scan_env["claude_home"],
            repo_root=scan_env["repo_root"],
            show_installed=True,
            show_available=True,
            json_output=True,
        )
        data = json.loads(capsys.readouterr().out)
        assert "installed" in data
        assert "not_installed" in data
        assert "all_available" in data

    def test_broken_symlink_handled(self, scan_env, capsys):
        skills_dir = scan_env["cursor_home"] / "skills"
        broken = skills_dir / "broken-link"
        broken.symlink_to("/nonexistent/path/to/plugin")

        scan(
            plugins_dir=scan_env["plugins_dir"],
            factory_home=scan_env["factory_home"],
            cursor_home=scan_env["cursor_home"],
            claude_home=scan_env["claude_home"],
            repo_root=scan_env["repo_root"],
            show_installed=True,
            show_available=True,
        )
        # Should not crash
        out = capsys.readouterr().out
        assert "alpha" in out


# ---------------------------------------------------------------------------
# Manifest-based detection (copy installs for Cursor)
# ---------------------------------------------------------------------------


class TestManifestDetection:
    """Verify that plugins installed via file copies (with manifest) are detected."""

    @pytest.fixture()
    def manifest_env(self, tmp_path):
        repo_root = tmp_path / "repo"
        plugins_dir = repo_root / "plugins"
        (plugins_dir / "gamma" / "skills" / "gs1").mkdir(parents=True)
        (plugins_dir / "gamma" / "README.md").write_text("Gamma plugin desc")
        (plugins_dir / "delta").mkdir(parents=True)
        (plugins_dir / "delta" / "README.md").write_text("Delta plugin desc")

        factory_home = tmp_path / "factory_home"
        cursor_home = tmp_path / "cursor_home"
        claude_home = tmp_path / "claude_home"
        factory_home.mkdir()
        cursor_home.mkdir()
        claude_home.mkdir()
        (cursor_home / "skills").mkdir()

        manifest = {
            "version": 1,
            "plugins": {
                "gamma": {
                    "source_dir": str(plugins_dir / "gamma"),
                    "components": [
                        {"type": "skill", "name": "gs1", "is_dir": True},
                    ],
                }
            },
        }
        manifest_path = cursor_home / ".plugin-manifest.json"
        manifest_path.write_text(json.dumps(manifest))

        return {
            "plugins_dir": plugins_dir,
            "factory_home": factory_home,
            "cursor_home": cursor_home,
            "claude_home": claude_home,
            "repo_root": repo_root,
        }

    def test_manifest_plugin_detected_as_installed(self, manifest_env, capsys):
        scan(
            plugins_dir=manifest_env["plugins_dir"],
            factory_home=manifest_env["factory_home"],
            cursor_home=manifest_env["cursor_home"],
            claude_home=manifest_env["claude_home"],
            repo_root=manifest_env["repo_root"],
            show_installed=True,
            show_available=False,
        )
        out = capsys.readouterr().out
        assert "gamma" in out

    def test_rule_symlink_detected_as_installed(self, tmp_path):
        repo_root = tmp_path / "repo"
        plugins_dir = repo_root / "plugins"
        rule_source = plugins_dir / "policy-plugin" / "rules" / "policy.md"
        rule_source.parent.mkdir(parents=True)
        rule_source.write_text("policy\n")
        (plugins_dir / "policy-plugin" / "README.md").write_text("Policy plugin")

        factory_home = tmp_path / "factory_home"
        cursor_home = tmp_path / "cursor_home"
        rules_dir = factory_home / "rules"
        rules_dir.mkdir(parents=True)
        cursor_home.mkdir()
        (rules_dir / "policy.md").symlink_to(rule_source)

        result = _collect_plugin_data(
            plugins_dir=plugins_dir,
            factory_home=factory_home,
            cursor_home=cursor_home,
            repo_root=repo_root,
        )

        installed = {
            name: components
            for _layer, found in result.layer_results
            for name, components in found.items()
        }
        assert installed["policy-plugin"] == ["rules: policy.md"]

    def test_non_manifest_plugin_listed_as_available(self, manifest_env, capsys):
        scan(
            plugins_dir=manifest_env["plugins_dir"],
            factory_home=manifest_env["factory_home"],
            cursor_home=manifest_env["cursor_home"],
            claude_home=manifest_env["claude_home"],
            repo_root=manifest_env["repo_root"],
            show_installed=False,
            show_available=True,
        )
        out = capsys.readouterr().out
        assert "delta" in out

    def test_manifest_json_output(self, manifest_env, capsys):
        scan(
            plugins_dir=manifest_env["plugins_dir"],
            factory_home=manifest_env["factory_home"],
            cursor_home=manifest_env["cursor_home"],
            claude_home=manifest_env["claude_home"],
            repo_root=manifest_env["repo_root"],
            show_installed=True,
            show_available=True,
            json_output=True,
        )
        data = json.loads(capsys.readouterr().out)
        installed = data.get("installed", {})
        found_gamma = any("gamma" in plugins for _layer, plugins in installed.items())
        assert found_gamma

    def test_invalid_manifest_handled_gracefully(self, manifest_env, capsys):
        manifest_path = manifest_env["cursor_home"] / ".plugin-manifest.json"
        manifest_path.write_text("{invalid json")
        scan(
            plugins_dir=manifest_env["plugins_dir"],
            factory_home=manifest_env["factory_home"],
            cursor_home=manifest_env["cursor_home"],
            claude_home=manifest_env["claude_home"],
            repo_root=manifest_env["repo_root"],
            show_installed=True,
            show_available=True,
        )
        # Should not crash, gamma should appear as not installed
        out = capsys.readouterr().out
        assert "gamma" in out

    @pytest.mark.parametrize("manifest_value", [[], None, "not-a-manifest"])
    def test_wrong_schema_manifest_handled_gracefully(
        self, manifest_env, manifest_value, capsys
    ):
        manifest_path = manifest_env["cursor_home"] / ".plugin-manifest.json"
        manifest_path.write_text(json.dumps(manifest_value))
        scan(
            plugins_dir=manifest_env["plugins_dir"],
            factory_home=manifest_env["factory_home"],
            cursor_home=manifest_env["cursor_home"],
            claude_home=manifest_env["claude_home"],
            repo_root=manifest_env["repo_root"],
            show_installed=True,
            show_available=True,
        )
        out = capsys.readouterr().out
        assert "gamma" in out


# ---------------------------------------------------------------------------
# _plugin_name_from_rel — regular and 3rd-party paths
# ---------------------------------------------------------------------------


class TestPluginNameFromRel:
    def test_regular_plugin(self):
        from pathlib import PurePosixPath

        rel = PurePosixPath("alpha/skills/s1")
        assert _plugin_name_from_rel(rel) == "alpha"

    def test_third_party_plugin(self):
        from pathlib import PurePosixPath

        rel = PurePosixPath("3rd-party/external-plugin/skills/s1")
        assert _plugin_name_from_rel(rel) == "external-plugin"

    def test_third_party_single_component(self):
        from pathlib import PurePosixPath

        rel = PurePosixPath("3rd-party/my-plugin")
        assert _plugin_name_from_rel(rel) == "my-plugin"

    def test_regular_single_component(self):
        from pathlib import PurePosixPath

        rel = PurePosixPath("simple-plugin")
        assert _plugin_name_from_rel(rel) == "simple-plugin"


# ---------------------------------------------------------------------------
# Copilot hooks detection path (.github/hooks/)
# ---------------------------------------------------------------------------


class TestCopilotHooksDetection:
    @pytest.fixture()
    def copilot_env(self, tmp_path):
        """Set up directory structure with Copilot hooks."""
        repo_root = tmp_path / "repo"
        plugins_dir = repo_root / "plugins"
        (plugins_dir / "quality-gates" / "hooks").mkdir(parents=True)
        (plugins_dir / "quality-gates" / "README.md").write_text("QG plugin")

        factory_home = tmp_path / "factory_home"
        cursor_home = tmp_path / "cursor_home"
        claude_home = tmp_path / "claude_home"
        factory_home.mkdir()
        cursor_home.mkdir()
        claude_home.mkdir()

        copilot_dir = repo_root / ".github" / "copilot"
        copilot_dir.mkdir(parents=True)
        hooks_dir = repo_root / ".github" / "hooks"
        hooks_dir.mkdir(parents=True)

        return {
            "plugins_dir": plugins_dir,
            "factory_home": factory_home,
            "cursor_home": cursor_home,
            "claude_home": claude_home,
            "repo_root": repo_root,
            "hooks_dir": hooks_dir,
            "copilot_dir": copilot_dir,
        }

    def test_symlink_in_github_hooks_detected(self, copilot_env):
        """Symlinks in .github/hooks/ pointing to plugins dir are detected."""
        hooks_dir = copilot_env["hooks_dir"]
        plugins_dir = copilot_env["plugins_dir"]

        target = plugins_dir / "quality-gates" / "hooks"
        (hooks_dir / "pre-commit.py").symlink_to(target)

        result = _collect_plugin_data(
            plugins_dir=plugins_dir,
            factory_home=copilot_env["factory_home"],
            cursor_home=copilot_env["cursor_home"],
            claude_home=copilot_env["claude_home"],
            repo_root=copilot_env["repo_root"],
        )
        all_plugins = {name for _layer, found in result.layer_results for name in found}
        assert "quality-gates" in all_plugins

    def test_merged_hook_config_detected(self, copilot_env):
        """hooks.json in .github/hooks/ with __plugin tags is detected."""
        hooks_dir = copilot_env["hooks_dir"]
        config = {
            "hooks": [
                {"command": "lint", "__plugin": "quality-gates"},
            ]
        }
        (hooks_dir / "hooks.json").write_text(json.dumps(config))

        result = _collect_plugin_data(
            plugins_dir=copilot_env["plugins_dir"],
            factory_home=copilot_env["factory_home"],
            cursor_home=copilot_env["cursor_home"],
            claude_home=copilot_env["claude_home"],
            repo_root=copilot_env["repo_root"],
        )
        all_plugins = {name for _layer, found in result.layer_results for name in found}
        assert "quality-gates" in all_plugins

    def test_third_party_symlink_in_github_hooks(self, copilot_env):
        """3rd-party plugin symlinks in .github/hooks/ resolve correctly."""
        plugins_dir = copilot_env["plugins_dir"]
        hooks_dir = copilot_env["hooks_dir"]

        third_party_dir = plugins_dir / "3rd-party" / "ext-hooks" / "hooks"
        third_party_dir.mkdir(parents=True)
        (plugins_dir / "3rd-party" / "ext-hooks" / "README.md").write_text("External")
        (hooks_dir / "ext-hook.py").symlink_to(third_party_dir)

        result = _collect_plugin_data(
            plugins_dir=plugins_dir,
            factory_home=copilot_env["factory_home"],
            cursor_home=copilot_env["cursor_home"],
            claude_home=copilot_env["claude_home"],
            repo_root=copilot_env["repo_root"],
        )
        all_plugins = {name for _layer, found in result.layer_results for name in found}
        assert "ext-hooks" in all_plugins
