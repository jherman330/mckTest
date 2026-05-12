import subprocess
import json
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def isolated_cursor_home(tmp_path, monkeypatch):
    monkeypatch.setenv("CURSOR_HOME", str(tmp_path / "cursor_home"))


def run_install(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(REPO_ROOT / "plugins-install.sh"), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=check,
    )


def run_verify(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(REPO_ROOT / "plugins-verify.sh"), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=check,
    )


def test_cursor_project_install_copies_plugin_references(tmp_path):
    run_install("pdlc-artifacts", "--cursor", "--project", str(tmp_path))

    cursor_root = tmp_path / ".cursor"
    assert (
        cursor_root / "skills" / "pdlc-slice-scope-brownfield" / "SKILL.md"
    ).is_file()
    assert (
        cursor_root
        / "skills"
        / "_references"
        / "pdlc-artifacts"
        / "brownfield-conventions.md"
    ).is_file()
    assert not (cursor_root / "skills" / "product-greenfield").exists()

    run_install("pdlc-artifacts", "--cursor", "--project", str(tmp_path), "--uninstall")

    assert not (cursor_root / "skills" / "_references" / "pdlc-artifacts").exists()
    assert not (cursor_root / "skills" / "pdlc-slice-scope-brownfield").exists()


def test_cursor_project_verify_accepts_copied_plugin_references(tmp_path):
    run_install("pdlc-artifacts", "--cursor", "--project", str(tmp_path))

    result = run_verify("--cursor", "--project", str(tmp_path))

    assert result.returncode == 0
    assert "[MISSING] reference/pdlc-artifacts" not in result.stdout
    assert "reference/pdlc-artifacts (copy, plugin: pdlc-artifacts)" in result.stdout


def test_cursor_project_uninstall_preserves_unowned_plugin_references(tmp_path):
    cursor_root = tmp_path / ".cursor"
    unowned_references = cursor_root / "skills" / "_references" / "pdlc-artifacts"
    unowned_references.mkdir(parents=True)
    (unowned_references / "custom.md").write_text("user-owned reference\n")

    result = run_install(
        "pdlc-artifacts",
        "--cursor",
        "--project",
        str(tmp_path),
        "--uninstall",
        check=False,
    )

    assert result.returncode != 0
    assert unowned_references.exists()
    assert (unowned_references / "custom.md").is_file()
    assert "has no manifest ownership" in result.stdout


def test_cursor_project_install_copies_plugin_rules_and_verify_accepts_them(tmp_path):
    run_install("pdlc-agent-guardrails", "--cursor", "--project", str(tmp_path))

    cursor_root = tmp_path / ".cursor"
    assert (cursor_root / "rules" / "pdlc-socratic-mode.md").is_file()

    result = run_verify("--cursor", "--project", str(tmp_path))

    assert result.returncode == 0
    assert (
        "rule/pdlc-socratic-mode.md (copy, plugin: pdlc-agent-guardrails)"
        in result.stdout
    )

    run_install(
        "pdlc-agent-guardrails",
        "--cursor",
        "--project",
        str(tmp_path),
        "--uninstall",
    )

    assert not (cursor_root / "rules" / "pdlc-socratic-mode.md").exists()


def test_cursor_verify_skips_manifest_plugins_from_other_repos(tmp_path, monkeypatch):
    cursor_home = tmp_path / "cursor_home"
    cursor_home.mkdir()
    external_source = tmp_path / "other-repo" / "plugins" / "external-plugin"
    (external_source / "skills" / "missing-skill").mkdir(parents=True)
    (cursor_home / ".plugin-manifest.json").write_text(
        json.dumps(
            {
                "version": 1,
                "plugins": {
                    "external-plugin": {
                        "source_dir": str(external_source),
                        "components": [
                            {"type": "skill", "name": "missing-skill", "is_dir": True}
                        ],
                    }
                },
            }
        )
    )
    monkeypatch.setenv("CURSOR_HOME", str(cursor_home))

    result = run_verify("--cursor")

    assert result.returncode == 0
    assert "[SKIP] external-plugin (source outside this repo)" in result.stdout
    assert "[MISSING] skill/missing-skill" not in result.stdout


def test_cursor_verify_all_sources_keeps_global_manifest_behavior(
    tmp_path, monkeypatch
):
    cursor_home = tmp_path / "cursor_home"
    cursor_home.mkdir()
    external_source = tmp_path / "other-repo" / "plugins" / "external-plugin"
    (external_source / "skills" / "missing-skill").mkdir(parents=True)
    (cursor_home / ".plugin-manifest.json").write_text(
        json.dumps(
            {
                "version": 1,
                "plugins": {
                    "external-plugin": {
                        "source_dir": str(external_source),
                        "components": [
                            {"type": "skill", "name": "missing-skill", "is_dir": True}
                        ],
                    }
                },
            }
        )
    )
    monkeypatch.setenv("CURSOR_HOME", str(cursor_home))

    result = run_verify("--cursor", "--all-sources", check=False)

    assert result.returncode != 0
    assert "[SKIP] external-plugin" not in result.stdout
    assert (
        "[MISSING] skill/missing-skill (expected by plugin: external-plugin)"
        in result.stdout
    )


def test_cursor_verify_skips_external_symlinks_by_default(tmp_path, monkeypatch):
    cursor_home = tmp_path / "cursor_home"
    external_skill = (
        tmp_path
        / "other-repo"
        / "plugins"
        / "external-plugin"
        / "skills"
        / "external-skill"
    )
    external_skill.mkdir(parents=True)
    skills_dir = cursor_home / "skills"
    skills_dir.mkdir(parents=True)
    (skills_dir / "external-skill").symlink_to(external_skill)
    monkeypatch.setenv("CURSOR_HOME", str(cursor_home))

    result = run_verify("--cursor")

    assert result.returncode == 0
    assert "[SKIP] skills/external-skill (source outside this repo)" in result.stdout
    assert "not from this repo's plugins/" not in result.stdout


def test_cursor_verify_resolves_broken_relative_symlink_from_link_dir(
    tmp_path, monkeypatch
):
    cursor_home = tmp_path / "cursor_home"
    skills_dir = cursor_home / "skills"
    skills_dir.mkdir(parents=True)
    (skills_dir / "external-stale").symlink_to(
        "plugins/pdlc-artifacts/skills/missing-skill"
    )
    monkeypatch.setenv("CURSOR_HOME", str(cursor_home))

    result = run_verify("--cursor")

    assert result.returncode == 0
    assert "[SKIP] skills/external-stale (source outside this repo)" in result.stdout
    assert "[BROKEN] skills/external-stale" not in result.stdout


def test_cursor_verify_reports_stale_owned_manifest_components(tmp_path, monkeypatch):
    cursor_home = tmp_path / "cursor_home"
    installed_skill = cursor_home / "skills" / "pdlc-rag-quality"
    installed_skill.mkdir(parents=True)
    (installed_skill / "SKILL.md").write_text("stale copy\n")
    (cursor_home / ".plugin-manifest.json").write_text(
        json.dumps(
            {
                "version": 1,
                "plugins": {
                    "pdlc-agent-quality": {
                        "source_dir": str(REPO_ROOT / "plugins" / "pdlc-agent-quality"),
                        "components": [
                            {
                                "type": "skill",
                                "name": "pdlc-rag-quality",
                                "is_dir": True,
                            }
                        ],
                    }
                },
            }
        )
    )
    monkeypatch.setenv("CURSOR_HOME", str(cursor_home))

    result = run_verify("--cursor")

    assert result.returncode == 0
    assert (
        "[STALE] skill/pdlc-rag-quality (copy differs from source, plugin: pdlc-agent-quality)"
        in result.stdout
    )
    assert "staleness check failed" not in result.stdout
