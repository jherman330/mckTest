"""Tests for plugin context manifest validation."""

from pathlib import Path

import pytest

import context_manifest


def _write(path: Path, text: str = "x") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


@pytest.fixture()
def plugins_dir(tmp_path):
    return tmp_path / "plugins"


def test_validates_manifest_paths(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(plugin / "skills" / "author" / "SKILL.md")
    _write(plugin / "references" / "authoring" / "core.md")
    _write(plugin / "references" / "templates" / "feature.md")
    _write(plugin / "docs" / "tutorial.md")
    _write(
        plugin / "context-manifest.json",
        """
{
  "plugin": "alpha",
  "bundles": {
    "authoring": {
      "entrypoint": "skills/author/SKILL.md",
      "required": ["references/authoring/core.md"],
      "conditional": ["references/templates/feature.md"],
      "budget_tokens": 12000
    }
  },
  "human_only": ["docs/tutorial.md"]
}
""",
    )

    result = context_manifest.validate_context_manifests(plugins_dir)

    assert result.issue_count == 0
    assert result.manifest_count == 1


def test_reports_missing_manifest_paths(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(plugin / "skills" / "author" / "SKILL.md")
    _write(
        plugin / "context-manifest.json",
        """
{
  "plugin": "alpha",
  "bundles": {
    "authoring": {
      "entrypoint": "skills/author/SKILL.md",
      "required": ["references/missing.md"],
      "budget_tokens": 100
    }
  }
}
""",
    )

    result = context_manifest.validate_context_manifests(plugins_dir)

    assert [issue.message for issue in result.issues] == ["Path does not exist."]
    assert result.issues[0].field == "bundles.authoring.required"
    assert result.issues[0].path == "references/missing.md"


def test_reports_runtime_directory_loads(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(plugin / "skills" / "author" / "SKILL.md")
    (plugin / "references" / "authoring").mkdir(parents=True)
    _write(
        plugin / "context-manifest.json",
        """
{
  "plugin": "alpha",
  "bundles": {
    "authoring": {
      "entrypoint": "skills/author/SKILL.md",
      "required": ["references/authoring"],
      "budget_tokens": 100
    }
  }
}
""",
    )

    result = context_manifest.validate_context_manifests(plugins_dir)

    assert [issue.message for issue in result.issues] == [
        "Runtime bundle paths must point to files, not directories."
    ]
    assert result.issues[0].field == "bundles.authoring.required"


def test_reports_plugin_name_mismatch(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(plugin / "context-manifest.json", '{"plugin": "beta", "bundles": {}}')

    result = context_manifest.validate_context_manifests(plugins_dir)

    assert result.issues[0].field == "plugin"
    assert result.issues[0].message == "Manifest plugin name must match directory name."


def test_format_manifest_report_summarizes_valid_manifests(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(plugin / "context-manifest.json", '{"plugin": "alpha", "bundles": {}}')

    output = context_manifest.format_context_manifest_report(
        context_manifest.validate_context_manifests(plugins_dir)
    )

    assert "Context Manifest Report:" in output
    assert "  [OK] 1 context manifest(s) valid" in output


def test_format_manifest_report_lists_issues(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(plugin / "context-manifest.json", '{"plugin": "beta", "bundles": {}}')

    output = context_manifest.format_context_manifest_report(
        context_manifest.validate_context_manifests(plugins_dir)
    )

    assert "[WARN] plugin=alpha field=plugin" in output
    assert "Manifest plugin name must match directory name." in output
