"""Tests for plugin context budget estimation."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import plugin_context_budget as budget


def write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def test_classifies_plugin_files_by_context_category(tmp_path: Path) -> None:
    plugin = tmp_path / "plugins" / "sample-plugin"
    skill = write(plugin / "skills" / "sample" / "SKILL.md", "abcd")
    template = write(plugin / "skills" / "sample" / "templates" / "note.md", "abcdef")
    rule = write(plugin / "rules" / "sample.md", "abc")
    runtime = write(plugin / "lib" / "client.py", "ab")
    reference = write(plugin / "references" / "guide.md", "a")
    metadata = write(plugin / "README.md", "abcde")

    assert budget.classify_path(skill.relative_to(plugin)) == "skill-main"
    assert budget.classify_path(template.relative_to(plugin)) == "skill-support"
    assert budget.classify_path(rule.relative_to(plugin)) == "rule"
    assert budget.classify_path(runtime.relative_to(plugin)) == "runtime-source"
    assert budget.classify_path(reference.relative_to(plugin)) == "reference-doc"
    assert budget.classify_path(metadata.relative_to(plugin)) == "metadata-doc"


def test_estimates_totals_for_prompt_facing_files(tmp_path: Path) -> None:
    plugin = tmp_path / "sample-plugin"
    write(plugin / "skills" / "sample" / "SKILL.md", "a" * 9)
    write(plugin / "skills" / "sample" / "templates" / "note.md", "a" * 5)
    write(plugin / "rules" / "sample.md", "a" * 4)
    write(plugin / "references" / "guide.md", "a" * 100)
    write(plugin / "lib" / "client.py", "a" * 50)

    report = budget.analyze_plugin(plugin)

    assert report.total_bytes == 168
    assert report.estimated_tokens == 42
    assert report.installed_context_bytes == 18
    assert report.installed_context_tokens == 5
    assert report.automatic_bytes == 4
    assert report.automatic_tokens == 1
    assert report.invocation_bytes == 9
    assert report.invocation_tokens == 3
    assert report.category_totals["reference-doc"].estimated_tokens == 25


def test_skips_cache_and_binary_files(tmp_path: Path) -> None:
    plugin = tmp_path / "sample-plugin"
    write(plugin / "skills" / "sample" / "SKILL.md", "a" * 4)
    write(plugin / "__pycache__" / "ignored.py", "a" * 100)
    binary = plugin / "image.png"
    binary.write_bytes(b"\x89PNG\x00binary")

    report = budget.analyze_plugin(plugin)

    assert report.file_count == 1
    assert report.total_bytes == 4


def test_cli_outputs_json_for_multiple_plugins(tmp_path: Path) -> None:
    plugin_one = tmp_path / "plugin-one"
    plugin_two = tmp_path / "plugin-two"
    write(plugin_one / "skills" / "one" / "SKILL.md", "a" * 4)
    write(plugin_two / "rules" / "two.md", "a" * 8)

    result = subprocess.run(
        [
            sys.executable,
            str(Path(budget.__file__).resolve()),
            "--json",
            str(plugin_one),
            str(plugin_two),
        ],
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert [item["plugin"] for item in payload["plugins"]] == ["plugin-one", "plugin-two"]
    assert payload["plugins"][0]["installed_context_tokens"] == 1
    assert payload["plugins"][1]["automatic_tokens"] == 2
