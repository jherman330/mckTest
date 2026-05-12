#!/usr/bin/env python3
"""Integration tests for pdlc-sync.py analyze and plan output."""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]
PLUGIN_DIR = REPO_ROOT / "plugins" / "8090-extension-ui"
SCRIPT = PLUGIN_DIR / "scripts" / "pdlc-sync.py"
DOCS_ROOT = REPO_ROOT / "docs" / "pdlc"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _run_sync(
    *args: str,
    cwd: str | None = None,
    env_extra: dict | None = None,
) -> subprocess.CompletedProcess:
    """Run pdlc-sync.py as a subprocess with correct env."""
    import os

    env = os.environ.copy()
    env["FACTORY_PLUGIN_PATH"] = str(PLUGIN_DIR)
    if env_extra:
        env.update(env_extra)
    cmd = [sys.executable, str(SCRIPT), *args]
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=cwd or str(REPO_ROOT),
        env=env,
    )


# ---------------------------------------------------------------------------
# Analyze — subprocess tests against real docs/pdlc/
# ---------------------------------------------------------------------------


class TestAnalyzeOutput:
    @pytest.mark.skipif(not DOCS_ROOT.is_dir(), reason="docs/pdlc/ not present")
    def test_outputs_coverage_summary(self):
        result = _run_sync("analyze", "--docs-root", str(DOCS_ROOT))
        assert result.returncode == 0
        assert "modules documented" in result.stdout

    @pytest.mark.skipif(not DOCS_ROOT.is_dir(), reason="docs/pdlc/ not present")
    def test_outputs_high_value_gaps(self):
        result = _run_sync("analyze", "--docs-root", str(DOCS_ROOT))
        assert result.returncode == 0
        assert "High-Value Documentation Gaps" in result.stdout

    @pytest.mark.skipif(not DOCS_ROOT.is_dir(), reason="docs/pdlc/ not present")
    def test_json_output_is_valid(self):
        result = _run_sync("analyze", "--docs-root", str(DOCS_ROOT), "--json")
        assert result.returncode == 0
        data = json.loads(result.stdout)
        for key in ("plugins", "coverage", "orphan_docs", "summary", "high_value_gaps"):
            assert key in data, f"Missing key: {key}"
        assert isinstance(data["high_value_gaps"], list)

    @pytest.mark.skipif(not DOCS_ROOT.is_dir(), reason="docs/pdlc/ not present")
    def test_json_summary_has_expected_keys(self):
        result = _run_sync("analyze", "--docs-root", str(DOCS_ROOT), "--json")
        data = json.loads(result.stdout)
        for key in (
            "total_modules",
            "covered",
            "partial",
            "no_docs",
            "orphan_docs",
            "coverage_pct",
        ):
            assert key in data["summary"], f"Missing summary key: {key}"

    def test_nonexistent_docs_root_exits_with_error(self):
        result = _run_sync("analyze", "--docs-root", "/nonexistent/path")
        assert result.returncode == 1
        assert "ERROR" in result.stderr


# ---------------------------------------------------------------------------
# Plan validation warnings — uses a helper script to avoid import issues
# ---------------------------------------------------------------------------

_PLAN_TEST_SCRIPT = textwrap.dedent("""\
    import json
    import os
    import sys
    from pathlib import Path
    from unittest.mock import MagicMock

    plugin_dir = os.environ["FACTORY_PLUGIN_PATH"]
    sys.path.insert(0, os.path.join(plugin_dir, "lib"))
    sys.path.insert(0, os.path.join(plugin_dir, "scripts"))

    # Register module name before import so @dataclass works
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "pdlc_sync",
        os.path.join(plugin_dir, "scripts", "pdlc-sync.py"),
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules["pdlc_sync"] = mod
    spec.loader.exec_module(mod)

    # Read test config from stdin
    config = json.loads(sys.stdin.read())

    items = []
    for item in config["items"]:
        items.append(mod.SyncItem(
            local_path=item["local_path"],
            entity_type=item["entity_type"],
            title=item["title"],
            remote_id=item["remote_id"],
            local_lines=item.get("local_lines", 3),
            remote_lines=item.get("remote_lines", 3),
        ))

    plan = mod.SyncPlan(
        project_id="test-pid",
        timestamp="2026-01-01T00:00:00Z",
        drifted=items,
    )

    if config.get("mode") == "plan":
        mod.print_plan(plan)
    elif config.get("mode") == "execute":
        from artifact_writer import SaveResult
        mock_client = MagicMock()
        mock_writer = MagicMock()
        mock_writer.save.return_value = SaveResult(
            success=False,
            artifact_type="requirement",
            artifact_id="rid",
            detail=config.get("save_detail", "Validation blocked: 1 warning"),
        )
        mod.execute_plan(
            plan, mock_client, mock_writer, {}, Path(config["map_path"]),
        )
        print(f"SAVE_CALL_COUNT={mock_writer.save.call_count}")
""")


def _run_plan_test(config: dict) -> subprocess.CompletedProcess:
    """Run the plan test helper with the given config dict."""
    return subprocess.run(
        [sys.executable, "-c", _PLAN_TEST_SCRIPT],
        input=json.dumps(config),
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        env={
            **__import__("os").environ,
            "FACTORY_PLUGIN_PATH": str(PLUGIN_DIR),
        },
    )


class TestPlanValidationWarnings:
    def test_validation_warnings_shown_for_requirement(self, tmp_path):
        doc = tmp_path / "test-req.md"
        doc.write_text("# Some Requirement\n\nNarrative without REQ-IDs.\n")

        result = _run_plan_test(
            {
                "mode": "plan",
                "items": [
                    {
                        "local_path": str(doc),
                        "entity_type": "requirement",
                        "title": "Test Requirement",
                        "remote_id": "rid-1",
                    }
                ],
            }
        )
        assert result.returncode == 0, result.stderr
        assert "Validation Warnings" in result.stdout
        assert "Test Requirement" in result.stdout

    def test_no_warnings_for_clean_requirement(self, tmp_path):
        doc = tmp_path / "clean-req.md"
        doc.write_text(
            textwrap.dedent("""\
            # Clean Feature

            ## Overview

            This feature does something useful.

            ## Requirements

            REQ-TEST-001: As a user, I want to do things, so that I can achieve goals.

            AC-TEST-001.1: The system shall do the thing.

            ## Feature Behavior & Rules

            The feature behaves predictably.
        """)
        )

        result = _run_plan_test(
            {
                "mode": "plan",
                "items": [
                    {
                        "local_path": str(doc),
                        "entity_type": "requirement",
                        "title": "Clean Feature",
                        "remote_id": "rid-2",
                        "local_lines": 15,
                        "remote_lines": 15,
                    }
                ],
            }
        )
        assert result.returncode == 0, result.stderr
        assert "Validation Warnings" not in result.stdout

    def test_overview_doc_uses_relaxed_validation(self, tmp_path):
        overview_dir = tmp_path / "project" / "requirements" / "product-overview"
        overview_dir.mkdir(parents=True)
        doc = overview_dir / "business-problem.md"
        doc.write_text(
            "# Business Problem\n\n"
            "This is a narrative overview document that describes the business "
            "problem in detail without REQ-IDs or structured sections.\n"
        )

        result = _run_plan_test(
            {
                "mode": "plan",
                "items": [
                    {
                        "local_path": str(doc),
                        "entity_type": "requirement",
                        "title": "Business Problem",
                        "remote_id": "rid-3",
                    }
                ],
            }
        )
        assert result.returncode == 0, result.stderr
        assert "Validation Warnings" not in result.stdout, (
            "Product-overview doc should pass relaxed validation"
        )


class TestCircuitBreakerClassification:
    def test_validation_failures_do_not_trigger_circuit_breaker(self, tmp_path):
        items = []
        for i in range(5):
            doc = tmp_path / f"req-{i}.md"
            doc.write_text(f"# Requirement {i}\n\nShort content.\n")
            items.append(
                {
                    "local_path": str(doc),
                    "entity_type": "requirement",
                    "title": f"Requirement {i}",
                    "remote_id": f"rid-{i}",
                }
            )

        result = _run_plan_test(
            {
                "mode": "execute",
                "items": items,
                "map_path": str(tmp_path / "map.json"),
                "save_detail": "Validation blocked: 1 warning",
            }
        )
        assert result.returncode == 0, result.stderr
        assert "HALT" not in result.stdout
        assert "NOTE" in result.stdout
        assert "validation" in result.stdout.lower()
        assert "SAVE_CALL_COUNT=5" in result.stdout
