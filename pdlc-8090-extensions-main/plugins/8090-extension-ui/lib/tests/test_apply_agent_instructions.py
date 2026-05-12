#!/usr/bin/env python3
"""Tests for the apply-agent-instructions script."""

from __future__ import annotations

import textwrap
from pathlib import Path
from unittest.mock import MagicMock


# The script lives in scripts/, import its functions by adding to path
import sys

_scripts_dir = str(Path(__file__).resolve().parent.parent.parent / "scripts")
sys.path.insert(0, _scripts_dir)

from importlib import import_module

_mod = import_module("apply-agent-instructions")
_parse_frontmatter = _mod._parse_frontmatter
_extract_sections = _mod._extract_sections
_parse_template_file = _mod._parse_template_file
_normalize = _mod._normalize
compare_settings = _mod.compare_settings
apply_changes = _mod.apply_changes
FieldComparison = _mod.FieldComparison
ComparisonReport = _mod.ComparisonReport
format_report = _mod.format_report


SAMPLE_TEMPLATE = textwrap.dedent("""\
    ---
    module: refinery
    field_map:
      "Overview Document Template": overview_writing_instructions
      "Feature Document Template": feature_writing_instructions
    ---

    # Refinery Agent

    ## Overview Document Template

    ```
    Write overview documents in executive summary style.
    ```

    ## Feature Document Template

    ```
    Use active voice and concrete language.
    ```
""")


class TestParseFrontmatter:
    def test_parses_module(self):
        fm = _parse_frontmatter(SAMPLE_TEMPLATE)
        assert fm["module"] == "refinery"

    def test_parses_field_map(self):
        fm = _parse_frontmatter(SAMPLE_TEMPLATE)
        assert fm["field_map"] == {
            "Overview Document Template": "overview_writing_instructions",
            "Feature Document Template": "feature_writing_instructions",
        }

    def test_no_frontmatter(self):
        assert _parse_frontmatter("# Just a heading\n\nSome text.") == {}

    def test_empty_frontmatter(self):
        assert _parse_frontmatter("---\n---\n# Heading") == {}


class TestExtractSections:
    def test_extracts_fenced_content(self):
        sections = _extract_sections(SAMPLE_TEMPLATE)
        assert "Overview Document Template" in sections
        assert "executive summary" in sections["Overview Document Template"]

    def test_extracts_multiple_sections(self):
        sections = _extract_sections(SAMPLE_TEMPLATE)
        assert len(sections) == 2
        assert "active voice" in sections["Feature Document Template"]

    def test_no_sections(self):
        assert _extract_sections("# Heading\n\nNo fenced content.") == {}


class TestParseTemplateFile:
    def test_roundtrip(self, tmp_path):
        f = tmp_path / "test.md"
        f.write_text(SAMPLE_TEMPLATE)
        fm, sections = _parse_template_file(f)
        assert fm["module"] == "refinery"
        assert len(sections) == 2


class TestCompareSettings:
    def _write_templates(self, tmp_path):
        refinery = tmp_path / "refinery-agent.md"
        refinery.write_text(SAMPLE_TEMPLATE)

        foundry = tmp_path / "foundry-agent.md"
        foundry.write_text(
            textwrap.dedent("""\
            ---
            module: foundry
            field_map:
              "Feature Blueprints": feature_blueprint_outline
            ---

            # Foundry Agent

            ## Feature Blueprints

            ```
            Blueprint outline content here.
            ```
        """)
        )

        planner = tmp_path / "planner-agent.md"
        planner.write_text(
            textwrap.dedent("""\
            ---
            module: planner
            field_map:
              "Instructions": scoping_instructions
            ---

            # Planner Agent

            ## Instructions

            ```
            Scoping rules for work orders.
            ```
        """)
        )

        return tmp_path

    def test_refinery_and_planner_match_with_unsupported_foundry(self, tmp_path):
        """The on-disk foundry template only has legacy field names (no
        v0.35.3 equivalent), so the report always carries UNSUPPORTED
        rows + matching errors. Refinery/planner can still be MATCH;
        has_changes is True purely because of the foundry rows."""
        templates_dir = self._write_templates(tmp_path)
        report = compare_settings(
            templates_dir,
            current_refinery={
                "overview_document_writing_instructions": "Write overview documents in executive summary style.\n",
                "feature_document_writing_instructions": "Use active voice and concrete language.\n",
            },
            current_foundry={
                "id": "cfg-uuid",
                "categories": [],
                "general_agent_instructions": None,
            },
            current_planner={
                "current_scoping_instructions": "Scoping rules for work orders.\n"
            },
        )
        assert report.has_changes  # foundry UNSUPPORTED rows force this
        non_foundry = [c for c in report.comparisons if c.module != "foundry"]
        assert non_foundry and all(c.status == "MATCH" for c in non_foundry)
        foundry_rows = [c for c in report.comparisons if c.module == "foundry"]
        assert foundry_rows and all(c.status == "UNSUPPORTED" for c in foundry_rows)
        assert any(
            "no v0.35.3 equivalent" in e and "feature_blueprint_outline" in e
            for e in report.errors
        )

    def test_detects_differs(self, tmp_path):
        templates_dir = self._write_templates(tmp_path)
        report = compare_settings(
            templates_dir,
            current_refinery={
                "overview_document_writing_instructions": "Old instructions",
                "feature_document_writing_instructions": "Use active voice and concrete language.\n",
            },
            current_foundry={"categories": [], "general_agent_instructions": None},
            current_planner={
                "current_scoping_instructions": "Scoping rules for work orders.\n"
            },
        )
        assert report.has_changes
        changed = [c for c in report.comparisons if c.status == "DIFFERS"]
        assert len(changed) == 1
        assert changed[0].api_field == "overview_writing_instructions"

    def test_detects_empty(self, tmp_path):
        templates_dir = self._write_templates(tmp_path)
        report = compare_settings(
            templates_dir,
            current_refinery={
                "overview_document_writing_instructions": "",
                "feature_document_writing_instructions": "Use active voice and concrete language.\n",
            },
            current_foundry={"categories": [], "general_agent_instructions": None},
            current_planner={
                "current_scoping_instructions": "Scoping rules for work orders.\n"
            },
        )
        empty = [c for c in report.comparisons if c.status == "EMPTY"]
        assert len(empty) == 1

    def test_missing_template_file(self, tmp_path):
        report = compare_settings(
            tmp_path,
            current_refinery={},
            current_foundry={"categories": [], "general_agent_instructions": None},
            current_planner={},
        )
        assert len(report.errors) > 0

    def test_foundry_legacy_field_marked_unsupported(self, tmp_path):
        """Even when the section exists in the template and the foundry
        configuration carries content, legacy api_field names
        (feature_blueprint_outline et al.) must be marked UNSUPPORTED
        with an explanatory error — never silently accepted as MATCH or
        DIFFERS. This is the core of the fail-loudly migration policy."""
        templates_dir = self._write_templates(tmp_path)
        report = compare_settings(
            templates_dir,
            current_refinery={
                "overview_document_writing_instructions": "Write overview documents in executive summary style.\n",
                "feature_document_writing_instructions": "Use active voice and concrete language.\n",
            },
            current_foundry={
                "id": "cfg-uuid",
                "categories": [
                    {
                        "id": "cat-uuid",
                        "name": "Feature Blueprints",
                        "agent_instructions": "irrelevant — wrong shape",
                        "default_content": "Blueprint outline content here.\n",
                    }
                ],
                "general_agent_instructions": "irrelevant — wrong shape",
            },
            current_planner={
                "current_scoping_instructions": "Scoping rules for work orders.\n"
            },
        )
        foundry = [c for c in report.comparisons if c.module == "foundry"]
        assert foundry and all(c.status == "UNSUPPORTED" for c in foundry)
        assert any("feature_blueprint_outline" in e for e in report.errors)


class TestApplyChanges:
    def test_applies_refinery_changes(self, tmp_path):
        templates_dir = tmp_path
        refinery = templates_dir / "refinery-agent.md"
        refinery.write_text(SAMPLE_TEMPLATE)

        client = MagicMock()
        client.save_refinery_settings.return_value = MagicMock(ok=True)

        changes = [
            FieldComparison(
                module="refinery",
                field_name="Overview Document Template",
                api_field="overview_writing_instructions",
                status="DIFFERS",
            )
        ]

        results = apply_changes(client, templates_dir, changes)
        assert len(results) == 1
        assert results[0][1] is True
        client.save_refinery_settings.assert_called_once()

    def test_applies_planner_changes(self, tmp_path):
        templates_dir = tmp_path
        planner = templates_dir / "planner-agent.md"
        planner.write_text(
            textwrap.dedent("""\
            ---
            module: planner
            field_map:
              "Instructions": scoping_instructions
            ---

            # Planner Agent

            ## Instructions

            ```
            New scoping rules.
            ```
        """)
        )

        client = MagicMock()
        client.save_planner_settings.return_value = MagicMock(ok=True)

        changes = [
            FieldComparison(
                module="planner",
                field_name="Instructions",
                api_field="scoping_instructions",
                status="DIFFERS",
            )
        ]

        results = apply_changes(client, templates_dir, changes)
        assert len(results) == 1
        assert results[0][1] is True

    def test_handles_api_failure(self, tmp_path):
        templates_dir = tmp_path
        refinery = templates_dir / "refinery-agent.md"
        refinery.write_text(SAMPLE_TEMPLATE)

        client = MagicMock()
        client.save_refinery_settings.return_value = MagicMock(
            ok=False, json=lambda: {"error": "fail"}
        )

        changes = [
            FieldComparison(
                module="refinery",
                field_name="Overview Document Template",
                api_field="overview_writing_instructions",
                status="DIFFERS",
            )
        ]

        results = apply_changes(client, templates_dir, changes)
        assert results[0][1] is False

    def test_foundry_legacy_field_refused_without_api_call(self, tmp_path):
        """Legacy foundry api_fields must short-circuit to a per-row
        failure with the migration message — no client method is
        invoked, no NotImplementedError stack trace surfaces. The
        operator gets actionable guidance and a non-zero apply exit."""
        client = MagicMock()
        changes = [
            FieldComparison(
                module="foundry",
                field_name="Feature Blueprints",
                api_field="feature_blueprint_outline",
                status="UNSUPPORTED",
            )
        ]
        results = apply_changes(client, tmp_path, changes)
        assert len(results) == 1
        comp, ok, msg = results[0]
        assert ok is False
        assert "feature_blueprint_outline" in msg
        assert "blueprints/configuration" in msg
        # Crucially, none of the broken legacy methods got called.
        client.get_foundry_settings.assert_not_called()
        client.save_foundry_settings.assert_not_called()
        client.get_blueprint_configuration.assert_not_called()
        client.update_blueprint_configuration.assert_not_called()


class TestFormatReport:
    def test_formats_table(self):
        report = ComparisonReport(
            comparisons=[
                FieldComparison(
                    "refinery", "Overview", "overview_writing_instructions", "MATCH"
                ),
                FieldComparison(
                    "planner", "Instructions", "scoping_instructions", "DIFFERS"
                ),
            ]
        )
        output = format_report(report)
        assert "MATCH" in output
        assert "DIFFERS" in output
        assert "Match: 1" in output
        assert "Differs: 1" in output
        assert "Unsupported: 0" in output


class TestNormalize:
    def test_strips_whitespace(self):
        assert _normalize("  hello  \n") == "hello"

    def test_equal_after_normalize(self):
        assert _normalize("content\n") == _normalize("content")
