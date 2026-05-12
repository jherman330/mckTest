"""Tests for prompt-surface token budget reporting."""

import json
from pathlib import Path

import pytest

import prompt_budget


def _write(path: Path, text: str = "abcd") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


@pytest.fixture()
def plugins_dir(tmp_path):
    return tmp_path / "plugins"


def test_discovers_installed_prompt_surfaces_only(plugins_dir):
    plugin = plugins_dir / "alpha"
    included = [
        _write(plugin / "AGENTS.md"),
        _write(plugin / "skills" / "author" / "SKILL.md"),
        _write(plugin / "rules" / "policy.md"),
        _write(plugin / "droids" / "reviewer.md"),
        _write(plugin / "agents" / "cursor" / "reviewer.md"),
        _write(plugin / "commands" / "run.md"),
        _write(plugin / "references" / "guides" / "syntax.md"),
        _write(plugin / "references" / "guides" / "README.md"),
    ]
    excluded = [
        _write(plugin / "README.md"),
        _write(plugin / "rules" / "README.md"),
        _write(plugin / "docs" / "tutorial.md"),
        _write(plugin / "hooks" / "block.py"),
        _write(plugin / "skills" / "author" / "notes.md"),
        _write(plugin / "references" / "image.png", "\x00\x01"),
    ]
    binary_markdown = plugin / "references" / "binary.md"
    binary_markdown.parent.mkdir(parents=True, exist_ok=True)
    binary_markdown.write_bytes(b"\x00\x01")
    excluded.append(binary_markdown)

    records = prompt_budget.collect_prompt_files(plugins_dir)

    discovered = {record.path for record in records}
    assert discovered == set(included)
    assert discovered.isdisjoint(excluded)


def test_classifies_prompt_file_kinds(plugins_dir):
    plugin = plugins_dir / "alpha"
    expected = {
        _write(plugin / "AGENTS.md"): "AGENTS.md",
        _write(plugin / "skills" / "author" / "SKILL.md"): "skill",
        _write(plugin / "rules" / "policy.md"): "rule",
        _write(plugin / "droids" / "reviewer.md"): "droid",
        _write(plugin / "agents" / "claude" / "reviewer.md"): "agent",
        _write(plugin / "commands" / "run.md"): "command",
        _write(plugin / "references" / "README.md"): "reference",
        _write(plugin / "references" / "syntax.md"): "reference",
    }

    records = prompt_budget.collect_prompt_files(plugins_dir)

    assert {record.path: record.kind for record in records} == expected


def test_file_warning_uses_kind_specific_budget(plugins_dir):
    plugin = plugins_dir / "alpha"
    skill = _write(plugin / "skills" / "author" / "SKILL.md", "a" * 13)
    config = prompt_budget.PromptBudgetConfig(
        file_budgets={"skill": 3},
        eager_plugin_budget=100,
    )

    report = prompt_budget.scan_prompt_budgets(plugins_dir, config=config)

    assert len(report.file_records) == 1
    record = report.file_records[0]
    assert record.path == skill
    assert record.estimated_tokens == 4
    assert record.budget_tokens == 3
    assert record.status == "WARN"
    assert report.warning_count == 1


def test_eager_plugin_surface_excludes_references(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(plugin / "skills" / "one" / "SKILL.md", "a" * 8)
    _write(plugin / "skills" / "two" / "SKILL.md", "b" * 8)
    _write(plugin / "agents" / "cursor" / "helper.md", "d" * 8)
    _write(plugin / "references" / "large.md", "c" * 400)
    config = prompt_budget.PromptBudgetConfig(
        file_budgets={"skill": 99, "reference": 999},
        eager_plugin_budget=5,
    )

    report = prompt_budget.scan_prompt_budgets(plugins_dir, config=config)

    assert report.plugin_records["alpha"].eager_tokens == 6
    assert report.plugin_records["alpha"].reference_tokens == 100
    assert report.plugin_records["alpha"].status == "WARN"
    assert report.warning_count == 1

    output = prompt_budget.format_prompt_budget_report(report)
    assert "All individual prompt files are within warning budgets" in output
    assert "kind=eager-plugin-surface" in output
    assert "estimated_tokens=6 budget_tokens=5" in output


def test_format_report_summarizes_warnings(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(plugin / "skills" / "author" / "SKILL.md", "a" * 13)
    config = prompt_budget.PromptBudgetConfig(
        file_budgets={"skill": 3},
        eager_plugin_budget=100,
    )
    report = prompt_budget.scan_prompt_budgets(plugins_dir, config=config)

    output = prompt_budget.format_prompt_budget_report(report)

    assert "Prompt Budget Report:" in output
    assert (
        "[WARN] plugin=alpha kind=skill path=alpha/skills/author/SKILL.md "
        "estimated_tokens=4 budget_tokens=3 bytes=13 lines=1 status=WARN"
    ) in output
    assert (
        "Prompt Budget Summary: 1 prompt files, 1 warnings, 0 blocking errors" in output
    )
    assert "tokens are estimated as ceil(characters / 4)" in output


def test_report_json_contains_files_plugins_and_hygiene_warnings(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(
        plugin / "skills" / "author" / "SKILL.md",
        "Load `../_references/alpha/examples/*`.\n",
    )
    _write(plugin / "references" / "syntax.md", "abcd")
    report = prompt_budget.scan_prompt_budgets(plugins_dir)

    data = json.loads(prompt_budget.format_prompt_budget_json(report))

    assert data["summary"] == {
        "prompt_files": 2,
        "warnings": 1,
        "blocking_errors": 0,
    }
    assert data["files"][0]["plugin"] == "alpha"
    assert data["plugins"][0]["plugin"] == "alpha"
    assert data["hygiene_warnings"] == [
        {
            "plugin": "alpha",
            "path": "alpha/skills/author/SKILL.md",
            "line": 1,
            "pattern": "wildcard-reference",
            "match": "../_references/alpha/examples/*",
            "message": "Reference exact files instead of wildcard paths.",
        }
    ]


def test_format_report_includes_hygiene_warnings(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(plugin / "skills" / "author" / "SKILL.md", "Read all files under docs.\n")

    output = prompt_budget.format_prompt_budget_report(
        prompt_budget.scan_prompt_budgets(plugins_dir)
    )

    assert "[WARN] plugin=alpha kind=context-load-hygiene" in output
    assert "pattern=read-all" in output
    assert "line=1" in output


def test_main_returns_failure_when_fail_on_warn_is_set(plugins_dir, capsys):
    plugin = plugins_dir / "alpha"
    _write(plugin / "skills" / "author" / "SKILL.md", "a" * 13)

    exit_code = prompt_budget.main(
        [
            "--plugins-dir",
            str(plugins_dir),
            "--max-skill-tokens",
            "3",
            "--fail-on-warn",
        ]
    )

    assert exit_code == 1
    assert "estimated_tokens=4 budget_tokens=3" in capsys.readouterr().out


def test_main_json_output_uses_custom_budgets(plugins_dir, capsys):
    plugin = plugins_dir / "alpha"
    _write(plugin / "skills" / "author" / "SKILL.md", "a" * 13)

    exit_code = prompt_budget.main(
        [
            "--plugins-dir",
            str(plugins_dir),
            "--max-skill-tokens",
            "3",
            "--json",
        ]
    )

    assert exit_code == 0
    data = json.loads(capsys.readouterr().out)
    assert data["files"][0]["budget_tokens"] == 3
    assert data["files"][0]["status"] == "WARN"


def test_manifest_bundles_are_reported_and_budgeted(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(plugin / "skills" / "author" / "SKILL.md", "a" * 8)
    _write(plugin / "references" / "core.md", "b" * 8)
    _write(plugin / "references" / "optional.md", "c" * 8)
    _write(
        plugin / "context-manifest.json",
        """
{
  "plugin": "alpha",
  "bundles": {
    "authoring": {
      "entrypoint": "skills/author/SKILL.md",
      "required": ["references/core.md"],
      "conditional": ["references/optional.md"],
      "budget_tokens": 5
    }
  }
}
""",
    )

    report = prompt_budget.scan_prompt_budgets(plugins_dir)

    assert len(report.bundle_records) == 1
    bundle = report.bundle_records[0]
    assert bundle.plugin == "alpha"
    assert bundle.bundle == "authoring"
    assert bundle.required_tokens == 4
    assert bundle.conditional_tokens == 2
    assert bundle.estimated_tokens == 6
    assert bundle.status == "WARN"
    assert report.warning_count == 1

    output = prompt_budget.format_prompt_budget_report(report)
    assert "kind=context-bundle" in output
    assert "bundle=authoring" in output


def test_manifest_bundles_are_in_json_output(plugins_dir):
    plugin = plugins_dir / "alpha"
    _write(plugin / "skills" / "author" / "SKILL.md", "a" * 8)
    _write(
        plugin / "context-manifest.json",
        """
{
  "plugin": "alpha",
  "bundles": {
    "authoring": {
      "entrypoint": "skills/author/SKILL.md",
      "budget_tokens": 10
    }
  }
}
""",
    )

    data = json.loads(
        prompt_budget.format_prompt_budget_json(
            prompt_budget.scan_prompt_budgets(plugins_dir)
        )
    )

    assert data["bundles"] == [
        {
            "plugin": "alpha",
            "bundle": "authoring",
            "entrypoint": "skills/author/SKILL.md",
            "required": [],
            "conditional": [],
            "required_tokens": 2,
            "conditional_tokens": 0,
            "estimated_tokens": 2,
            "budget_tokens": 10,
            "status": "OK",
        }
    ]
