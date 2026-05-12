"""Tests for --uninstall stale cleanup: removing files from previous versions.

Covers:
- Renamed skills cleaned up on uninstall (symlink + copy modes)
- Manifest catchall removes orphaned entries the source-walk missed (copy)
- Dry-run does not mutate the target
"""

import json
import subprocess
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def isolated_harness_homes(tmp_path, monkeypatch):
    monkeypatch.setenv("FACTORY_HOME", str(tmp_path / "factory_home"))
    monkeypatch.setenv("CURSOR_HOME", str(tmp_path / "cursor_home"))


def run_install(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(REPO_ROOT / "plugins-install.sh"), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=check,
    )


# ---------------------------------------------------------------------------
# Symlink mode (Droid): stale skill cleaned up on uninstall
# ---------------------------------------------------------------------------


class TestSymlinkStaleSkillUninstall:
    def test_stale_symlink_removed_on_uninstall(self, tmp_path):
        """A symlink pointing into the plugin source that no longer has a matching
        source dir should be removed during --uninstall."""
        target = tmp_path / "target"
        target.mkdir()

        run_install("pdlc-skill-authoring", "--project", str(target))

        factory_dir = target / ".factory"
        skills_dir = factory_dir / "skills"
        assert (skills_dir / "pdlc-skill-authoring").is_symlink()

        stale = skills_dir / "old-skill-name"
        plugin_source = REPO_ROOT / "plugins" / "pdlc-skill-authoring" / "skills"
        stale.symlink_to(str(plugin_source))

        result = run_install(
            "pdlc-skill-authoring", "--project", str(target), "--uninstall"
        )

        assert not stale.exists() and not stale.is_symlink(), (
            f"Stale symlink 'old-skill-name' should be removed. Output:\n{result.stdout}"
        )
        assert not (skills_dir / "pdlc-skill-authoring").exists()

    def test_symlink_to_other_plugin_not_removed(self, tmp_path):
        """A symlink pointing into a DIFFERENT plugin's source should NOT be removed."""
        target = tmp_path / "target"
        target.mkdir()

        run_install("pdlc-skill-authoring", "--project", str(target))

        factory_dir = target / ".factory"
        skills_dir = factory_dir / "skills"

        other_plugin_dir = REPO_ROOT / "plugins" / "pdlc-focus-model" / "skills"
        other_link = skills_dir / "foreign-skill"
        other_link.symlink_to(str(other_plugin_dir))

        run_install("pdlc-skill-authoring", "--project", str(target), "--uninstall")

        assert other_link.is_symlink(), (
            "Symlink to a different plugin should be preserved"
        )


# ---------------------------------------------------------------------------
# Copy mode (Cursor): stale skill cleaned up on uninstall
# ---------------------------------------------------------------------------


class TestCopyStaleSkillUninstall:
    def test_stale_manifest_entry_removed_on_uninstall(self, tmp_path):
        """A skill that was previously installed (in manifest) but no longer
        in the plugin source should be cleaned up during --uninstall."""
        target = tmp_path / "target"
        target.mkdir()

        run_install("pdlc-skill-authoring", "--cursor", "--project", str(target))

        cursor_dir = target / ".cursor"
        skills_dir = cursor_dir / "skills"
        manifest = cursor_dir / ".plugin-manifest.json"

        assert (skills_dir / "pdlc-skill-authoring" / "SKILL.md").is_file()
        assert manifest.is_file()

        stale_dir = skills_dir / "old-skill-from-v1"
        stale_dir.mkdir()
        (stale_dir / "SKILL.md").write_text("# Old skill\n")

        data = json.loads(manifest.read_text())
        data["plugins"]["pdlc-skill-authoring"]["components"].append(
            {"type": "skill", "name": "old-skill-from-v1", "is_dir": True}
        )
        manifest.write_text(json.dumps(data, indent=2))

        result = run_install(
            "pdlc-skill-authoring",
            "--cursor",
            "--project",
            str(target),
            "--uninstall",
        )

        assert not stale_dir.exists(), (
            f"Stale skill 'old-skill-from-v1' should be removed. Output:\n{result.stdout}"
        )
        assert not (skills_dir / "pdlc-skill-authoring").exists()

    def test_unowned_file_not_removed(self, tmp_path):
        """A skill directory not in the manifest should NOT be removed."""
        target = tmp_path / "target"
        target.mkdir()

        run_install("pdlc-skill-authoring", "--cursor", "--project", str(target))

        cursor_dir = target / ".cursor"
        skills_dir = cursor_dir / "skills"

        unowned = skills_dir / "user-created-skill"
        unowned.mkdir()
        (unowned / "SKILL.md").write_text("# User skill\n")

        run_install(
            "pdlc-skill-authoring",
            "--cursor",
            "--project",
            str(target),
            "--uninstall",
        )

        assert unowned.exists(), "Unowned skill should not be removed"


# ---------------------------------------------------------------------------
# Copy mode: manifest catchall removes orphaned entries
# ---------------------------------------------------------------------------


class TestManifestCatchallUninstall:
    def test_manifest_catchall_removes_orphaned_skill(self, tmp_path):
        """An entry in the manifest with no corresponding source should be
        cleaned up by the manifest catchall pass."""
        target = tmp_path / "target"
        target.mkdir()

        run_install("pdlc-skill-authoring", "--cursor", "--project", str(target))

        cursor_dir = target / ".cursor"
        skills_dir = cursor_dir / "skills"
        manifest = cursor_dir / ".plugin-manifest.json"

        orphan = skills_dir / "removed-in-v2"
        orphan.mkdir()
        (orphan / "SKILL.md").write_text("# Removed\n")
        data = json.loads(manifest.read_text())
        data["plugins"]["pdlc-skill-authoring"]["components"].append(
            {"type": "skill", "name": "removed-in-v2", "is_dir": True}
        )
        manifest.write_text(json.dumps(data, indent=2))

        result = run_install(
            "pdlc-skill-authoring",
            "--cursor",
            "--project",
            str(target),
            "--uninstall",
        )

        assert not orphan.exists(), (
            f"Orphaned skill 'removed-in-v2' should be removed via catchall. "
            f"Output:\n{result.stdout}"
        )

    def test_dry_run_preserves_files(self, tmp_path):
        """Dry-run uninstall should not remove files or mutate the manifest."""
        target = tmp_path / "target"
        target.mkdir()

        run_install("pdlc-skill-authoring", "--cursor", "--project", str(target))

        cursor_dir = target / ".cursor"
        skills_dir = cursor_dir / "skills"
        manifest = cursor_dir / ".plugin-manifest.json"

        assert (skills_dir / "pdlc-skill-authoring" / "SKILL.md").is_file()
        manifest_before = manifest.read_text()

        result = run_install(
            "pdlc-skill-authoring",
            "--cursor",
            "--project",
            str(target),
            "--uninstall",
            "--dry-run",
        )

        assert (skills_dir / "pdlc-skill-authoring" / "SKILL.md").is_file(), (
            "Dry run should not delete files"
        )
        assert manifest.read_text() == manifest_before, (
            "Dry run should not mutate the manifest"
        )
        assert "dry-run" in result.stdout.lower()
