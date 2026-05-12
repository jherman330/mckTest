"""Subprocess tests for plugins-verify.sh."""

from __future__ import annotations

import json
import os
import stat
import subprocess
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
VERIFY_SCRIPT = REPO_ROOT / "plugins-verify.sh"


def run_verify(cursor_home: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["CURSOR_HOME"] = str(cursor_home)
    env["FACTORY_HOME"] = str(cursor_home / "unused-factory")
    return subprocess.run(
        ["bash", str(VERIFY_SCRIPT), "--cursor", *args],
        cwd=REPO_ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def write_manifest(cursor_home: Path, plugins: dict) -> None:
    cursor_home.mkdir(parents=True, exist_ok=True)
    (cursor_home / ".plugin-manifest.json").write_text(
        json.dumps({"version": 1, "plugins": plugins}, indent=2)
    )


def test_cursor_manifest_verify_skips_plugins_from_other_repos(tmp_path: Path) -> None:
    cursor_home = tmp_path / "cursor"
    (cursor_home / "skills" / "owned-skill").mkdir(parents=True)
    write_manifest(
        cursor_home,
        {
            "owned-plugin": {
                "source_dir": str(REPO_ROOT / "plugins" / "owned-plugin"),
                "components": [
                    {"type": "skill", "name": "owned-skill", "is_dir": True}
                ],
            },
            "external-plugin": {
                "source_dir": str(
                    tmp_path / "pdlc-agent-plugins" / "plugins" / "external-plugin"
                ),
                "components": [
                    {"type": "skill", "name": "missing-external", "is_dir": True}
                ],
            },
        },
    )

    result = run_verify(cursor_home)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "[OK] skill/owned-skill (copy, plugin: owned-plugin)" in result.stdout
    assert "[SKIP] external-plugin (source outside this repo)" in result.stdout
    assert "missing-external" not in result.stdout


def test_cursor_manifest_global_mode_validates_other_repos(tmp_path: Path) -> None:
    cursor_home = tmp_path / "cursor"
    (cursor_home / "skills" / "owned-skill").mkdir(parents=True)
    write_manifest(
        cursor_home,
        {
            "owned-plugin": {
                "source_dir": str(REPO_ROOT / "plugins" / "owned-plugin"),
                "components": [
                    {"type": "skill", "name": "owned-skill", "is_dir": True}
                ],
            },
            "external-plugin": {
                "source_dir": str(
                    tmp_path / "pdlc-agent-plugins" / "plugins" / "external-plugin"
                ),
                "components": [
                    {"type": "skill", "name": "missing-external", "is_dir": True}
                ],
            },
        },
    )

    result = run_verify(cursor_home, "--all-sources")

    assert result.returncode == 1
    assert "[MISSING] skill/missing-external" in result.stdout
    assert "[SKIP] external-plugin" not in result.stdout


def test_cursor_symlink_verify_skips_links_to_other_repo_plugins(
    tmp_path: Path,
) -> None:
    cursor_home = tmp_path / "cursor"
    skills_dir = cursor_home / "skills"
    skills_dir.mkdir(parents=True)

    repo_target = REPO_ROOT / "plugins" / "8090-extension-mcp" / "skills"
    external_target = (
        tmp_path
        / "pdlc-agent-plugins"
        / "plugins"
        / "external-plugin"
        / "skills"
    )
    external_target.mkdir(parents=True)

    (skills_dir / "repo-skill").symlink_to(repo_target)
    (skills_dir / "external-skill").symlink_to(external_target)

    result = run_verify(cursor_home)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "[OK] skills/repo-skill" in result.stdout
    assert "[SKIP] skills/external-skill (source outside this repo)" in result.stdout
    assert "[WARN] skills/external-skill" not in result.stdout


def test_staleness_json_is_parsed_when_checker_exits_nonzero(
    tmp_path: Path,
) -> None:
    cursor_home = tmp_path / "cursor"
    stale_skill = cursor_home / "skills" / "stale-skill"
    stale_skill.mkdir(parents=True)
    checker = stale_skill / "check-staleness"
    checker.write_text(
        "#!/usr/bin/env bash\n"
        "printf '%s\\n' "
        "'{\"stale\": true, "
        "\"missing_source\": [{\"type\": \"skill\", \"name\": \"source-gap\"}], "
        "\"missing_installed\": [\"skill/install-gap\"]}'\n"
        "exit 1\n"
    )
    checker.chmod(checker.stat().st_mode | stat.S_IXUSR)
    write_manifest(
        cursor_home,
        {
            "owned-plugin": {
                "source_dir": str(REPO_ROOT / "plugins" / "owned-plugin"),
                "components": [
                    {"type": "skill", "name": "stale-skill", "is_dir": True}
                ],
            }
        },
    )

    result = run_verify(cursor_home)

    assert result.returncode == 1
    assert "[STALE] skill/stale-skill" in result.stdout
    assert "[MISSING_SOURCE] skill/source-gap" in result.stdout
    assert "[MISSING_INSTALLED] skill/install-gap" in result.stdout
    assert "staleness check failed" not in result.stdout
