#!/usr/bin/env python3
"""Compare and push recommended agent instruction templates to an 8090 project.

Reads the agent-role template files from the 8090-pdlc-artifacts plugin,
fetches the current settings from the 8090 API, computes a diff, and
optionally pushes changes.

Usage::

    apply-agent-instructions.py <project_uuid>              # dry-run (default)
    apply-agent-instructions.py <project_uuid> --apply      # push changes
    apply-agent-instructions.py <project_uuid> --json       # machine-readable output

Exit codes:
    0 — no changes needed (or all applied successfully)
    1 — changes pending (dry-run mode)
    2 — errors during apply or invalid arguments
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class FieldComparison:
    module: str
    field_name: str
    api_field: str
    status: str  # MATCH, DIFFERS, EMPTY, UNSUPPORTED
    current_preview: str = ""
    recommended_preview: str = ""


@dataclass
class ComparisonReport:
    comparisons: list[FieldComparison] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def has_changes(self) -> bool:
        # UNSUPPORTED rows count as "changes that need attention" so the
        # dry-run still exits non-zero and operators are forced to fix
        # the templates rather than letting drift persist silently.
        return any(
            c.status in ("DIFFERS", "EMPTY", "UNSUPPORTED")
            for c in self.comparisons
        )

    @property
    def changed_fields(self) -> list[FieldComparison]:
        return [
            c
            for c in self.comparisons
            if c.status in ("DIFFERS", "EMPTY", "UNSUPPORTED")
        ]


# 8090 v0.32.0 migrated foundry settings off the legacy
# ``GET/PUT /foundry-old/projects/{pid}/template`` shape. The new
# ``/v2/project/{pid}/blueprints/configuration`` surface organizes
# content by **category** (each with its own ``agent_instructions`` and
# ``default_content``), with a single project-wide
# ``general_agent_instructions`` field at the top level.
#
# The existing on-disk foundry template
# (plugins/8090-pdlc-artifacts/references/agent-roles/foundry-agent.md)
# uses two legacy field names that have no clean 1:1 mapping:
#
#   - ``feature_blueprint_outline``    (used to seed the Feature
#                                      Blueprints area)
#   - ``feature_agent_instructions``   (the bottom-of-page agent
#                                      instructions)
#
# Per the v0.35.3 capture
# (lib/tests/fixtures/live-2026-05-08/foundry-blueprints-configuration.json),
# the migration is a product call, not a mechanical one — see the
# detailed reasoning on
# ``SoftwareFactoryClient.save_foundry_settings`` (raises
# NotImplementedError). This script must therefore fail loudly on the
# foundry path until the templates are rewritten against the new
# shape (per-category content + general_agent_instructions).
FOUNDRY_LEGACY_API_FIELDS: frozenset[str] = frozenset({
    "feature_blueprint_outline",
    "feature_agent_instructions",
    "foundations",
    "foundation_agent_instructions",
    "system_diagrams",
})


def _foundry_legacy_field_message(api_field: str) -> str:
    return (
        f"Foundry template field {api_field!r} has no v0.35.3 "
        f"equivalent. The /foundry-old/projects/{{pid}}/template "
        f"surface was retired in 8090 v0.32.0 and replaced by "
        f"/v2/project/{{pid}}/blueprints/configuration, which is "
        f"organized by category (each with agent_instructions and "
        f"default_content) plus a single project-wide "
        f"general_agent_instructions. Rewrite "
        f"plugins/8090-pdlc-artifacts/references/agent-roles/"
        f"foundry-agent.md against the new shape — map each legacy "
        f"section to a blueprint category by name and use "
        f"client.update_blueprint_category(category_id, "
        f"agent_instructions=..., default_content=...) or "
        f"client.update_blueprint_configuration("
        f"general_agent_instructions=...) directly."
    )


def _find_plugin_dir() -> Path:
    """Resolve the 8090-extension-ui plugin directory."""
    env = os.environ.get("FACTORY_PLUGIN_PATH")
    if env and Path(env).is_dir():
        return Path(env)

    script_dir = Path(__file__).resolve().parent
    plugin_dir = script_dir.parent
    if (plugin_dir / "lib").is_dir():
        return plugin_dir

    raise FileNotFoundError("Cannot locate 8090 plugin directory")


def _find_artifacts_dir() -> Path:
    """Resolve the 8090-pdlc-artifacts plugin directory."""
    plugin_dir = _find_plugin_dir()
    repo_root = plugin_dir.parent.parent

    artifacts = repo_root / "plugins" / "8090-pdlc-artifacts"
    if artifacts.is_dir():
        return artifacts

    for sibling in repo_root.parent.iterdir():
        candidate = sibling / "plugins" / "8090-pdlc-artifacts"
        if candidate.is_dir():
            return candidate

    raise FileNotFoundError(
        "Cannot locate 8090-pdlc-artifacts plugin. "
        "Ensure it exists at plugins/8090-pdlc-artifacts/"
    )


def _parse_frontmatter(text: str) -> dict:
    """Parse simple YAML frontmatter from a markdown file.

    Handles the subset used by agent-role files (module + field_map).
    Avoids requiring PyYAML as a dependency.
    """
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not match:
        return {}

    fm: dict = {}
    current_key = ""
    field_map: dict[str, str] = {}

    for line in match.group(1).splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if line.startswith("  ") and current_key == "field_map":
            kv = stripped.split(":", 1)
            if len(kv) == 2:
                k = kv[0].strip().strip('"').strip("'")
                v = kv[1].strip().strip('"').strip("'")
                field_map[k] = v
        else:
            kv = stripped.split(":", 1)
            if len(kv) == 2:
                current_key = kv[0].strip()
                val = kv[1].strip()
                if current_key == "field_map":
                    fm["field_map"] = field_map
                else:
                    fm[current_key] = val

    if field_map:
        fm["field_map"] = field_map

    return fm


def _extract_sections(text: str) -> dict[str, str]:
    """Extract named sections and their fenced-code content.

    Returns a dict mapping section heading (e.g. "Overview Document Template")
    to the content inside the first ``` fence in that section.
    """
    body = re.sub(r"^---\s*\n.*?\n---\s*\n", "", text, count=1, flags=re.DOTALL)

    sections: dict[str, str] = {}
    current_heading = ""
    in_fence = False
    fence_lines: list[str] = []

    for line in body.splitlines():
        heading_match = re.match(r"^##\s+(.+)", line)
        if heading_match and not in_fence:
            current_heading = heading_match.group(1).strip()
            continue

        if re.match(r"^```\s*$", line.strip()):
            if in_fence:
                if current_heading and current_heading not in sections:
                    sections[current_heading] = "\n".join(fence_lines).strip() + "\n"
                in_fence = False
                fence_lines = []
            else:
                in_fence = True
                fence_lines = []
        elif in_fence:
            fence_lines.append(line)

    return sections


def _parse_template_file(filepath: Path) -> tuple[dict, dict[str, str]]:
    """Parse a template file into frontmatter and field content."""
    text = filepath.read_text()
    frontmatter = _parse_frontmatter(text)
    sections = _extract_sections(text)
    return frontmatter, sections


def _preview(text: str, max_len: int = 80) -> str:
    """Truncate text for display."""
    flat = text.replace("\n", " ").strip()
    if len(flat) > max_len:
        return flat[: max_len - 3] + "..."
    return flat


def _normalize(text: str) -> str:
    """Normalize whitespace for comparison."""
    return text.strip()


def compare_settings(
    templates_dir: Path,
    current_refinery: dict,
    current_foundry: dict,
    current_planner: dict,
) -> ComparisonReport:
    """Compare current 8090 settings against recommended templates.

    *current_foundry* must be the v0.35.3
    ``/v2/project/{pid}/blueprints/configuration`` shape (categories +
    ``general_agent_instructions``). The legacy ``{template: {...}}``
    shape is no longer supported: foundry rows whose api_field is one
    of the retired legacy fields are marked ``UNSUPPORTED`` with a
    matching error so dry-runs surface the drift and ``--apply`` exits
    non-zero. Rewrite the on-disk foundry template against the new
    shape to clear the unsupported rows.
    """
    report = ComparisonReport()

    role_files = {
        "refinery": templates_dir / "refinery-agent.md",
        "foundry": templates_dir / "foundry-agent.md",
        "planner": templates_dir / "planner-agent.md",
    }

    # Refinery and planner shapes are unchanged across the migration.
    # Foundry's current value is intentionally an empty string for every
    # legacy field — the field doesn't exist on the new shape, so there
    # is nothing meaningful to compare against. The UNSUPPORTED status
    # is set below regardless of the value.
    current_values = {
        "refinery": {
            "overview_writing_instructions": current_refinery.get(
                "overview_document_writing_instructions", ""
            ),
            "feature_writing_instructions": current_refinery.get(
                "feature_document_writing_instructions", ""
            ),
            "feature_initial_content": current_refinery.get(
                "feature_document_initial_content", ""
            ),
        },
        "foundry": {},
        "planner": {
            "scoping_instructions": current_planner.get(
                "current_scoping_instructions", ""
            ),
            "description_instructions": current_planner.get(
                "current_description_instructions", ""
            ),
        },
    }

    for module, filepath in role_files.items():
        if not filepath.exists():
            report.errors.append(f"Template file not found: {filepath}")
            continue

        frontmatter, sections = _parse_template_file(filepath)
        field_map = frontmatter.get("field_map", {})

        for section_name, api_field in field_map.items():
            recommended = sections.get(section_name, "")

            if not recommended:
                report.errors.append(
                    f"Section '{section_name}' not found in {filepath.name}"
                )
                continue

            if module == "foundry" and api_field in FOUNDRY_LEGACY_API_FIELDS:
                report.errors.append(_foundry_legacy_field_message(api_field))
                report.comparisons.append(
                    FieldComparison(
                        module=module,
                        field_name=section_name,
                        api_field=api_field,
                        status="UNSUPPORTED",
                        current_preview="(no v0.35.3 equivalent)",
                        recommended_preview=_preview(recommended),
                    )
                )
                continue

            current = current_values.get(module, {}).get(api_field, "")

            if not current:
                status = "EMPTY"
            elif _normalize(current) == _normalize(recommended):
                status = "MATCH"
            else:
                status = "DIFFERS"

            report.comparisons.append(
                FieldComparison(
                    module=module,
                    field_name=section_name,
                    api_field=api_field,
                    status=status,
                    current_preview=_preview(current) if current else "(empty)",
                    recommended_preview=_preview(recommended),
                )
            )

    return report


def apply_changes(
    client,
    templates_dir: Path,
    changes: list[FieldComparison],
) -> list[tuple[FieldComparison, bool, str]]:
    """Push changed fields to 8090. Returns list of (field, success, message)."""
    role_files = {
        "refinery": templates_dir / "refinery-agent.md",
        "foundry": templates_dir / "foundry-agent.md",
        "planner": templates_dir / "planner-agent.md",
    }

    template_content: dict[str, dict[str, str]] = {}
    for module, filepath in role_files.items():
        if filepath.exists():
            _, sections = _parse_template_file(filepath)
            fm = _parse_frontmatter(filepath.read_text())
            field_map = fm.get("field_map", {})
            template_content[module] = {
                api_field: sections.get(section_name, "")
                for section_name, api_field in field_map.items()
            }

    results: list[tuple[FieldComparison, bool, str]] = []

    refinery_changes = {
        c.api_field: template_content.get("refinery", {}).get(c.api_field, "")
        for c in changes
        if c.module == "refinery"
    }
    if refinery_changes:
        try:
            resp = client.save_refinery_settings(**refinery_changes)
            ok = resp.ok
            for c in changes:
                if c.module == "refinery":
                    results.append((c, ok, "OK" if ok else f"API error: {resp.json()}"))
        except Exception as exc:
            for c in changes:
                if c.module == "refinery":
                    results.append((c, False, str(exc)))

    # Foundry path is intentionally not wired to the v0.35.3
    # blueprints/configuration surface from this script. The on-disk
    # template still references retired legacy fields (see
    # FOUNDRY_LEGACY_API_FIELDS) and the migration is a product call
    # — see _foundry_legacy_field_message for the full rationale.
    # Surface every foundry-module change as an explicit per-row
    # failure so the operator gets a clear non-zero exit and a
    # message naming the field, rather than a stack trace from the
    # client's NotImplementedError shim.
    foundry_changes = [c for c in changes if c.module == "foundry"]
    for c in foundry_changes:
        if c.api_field in FOUNDRY_LEGACY_API_FIELDS:
            msg = _foundry_legacy_field_message(c.api_field)
        else:
            msg = (
                f"Foundry api_field {c.api_field!r} is not wired through "
                f"this script. Use the SoftwareFactoryClient blueprint "
                f"configuration methods directly: "
                f"update_blueprint_configuration, update_blueprint_category."
            )
        results.append((c, False, msg))

    planner_changes = {
        c.api_field: template_content.get("planner", {}).get(c.api_field, "")
        for c in changes
        if c.module == "planner"
    }
    if planner_changes:
        try:
            resp = client.save_planner_settings(**planner_changes)
            ok = resp.ok
            for c in changes:
                if c.module == "planner":
                    results.append((c, ok, "OK" if ok else f"API error: {resp.json()}"))
        except Exception as exc:
            for c in changes:
                if c.module == "planner":
                    results.append((c, False, str(exc)))

    return results


def format_report(report: ComparisonReport) -> str:
    """Format a comparison report as a human-readable table."""
    lines = [
        "Agent Instruction Settings Comparison",
        "=" * 55,
        f"{'Module':<10} {'Field':<30} {'Status':<10}",
        "-" * 55,
    ]
    for c in report.comparisons:
        lines.append(f"{c.module:<10} {c.field_name:<30} {c.status:<10}")

    lines.append("-" * 55)

    match_count = sum(1 for c in report.comparisons if c.status == "MATCH")
    diff_count = sum(1 for c in report.comparisons if c.status == "DIFFERS")
    empty_count = sum(1 for c in report.comparisons if c.status == "EMPTY")
    unsupported_count = sum(
        1 for c in report.comparisons if c.status == "UNSUPPORTED"
    )
    lines.append(
        f"Match: {match_count}  Differs: {diff_count}  "
        f"Empty: {empty_count}  Unsupported: {unsupported_count}"
    )

    if report.errors:
        lines.append("")
        lines.append("Errors:")
        for err in report.errors:
            lines.append(f"  - {err}")

    return "\n".join(lines)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}

    if not args:
        print(
            "Usage: apply-agent-instructions.py <project_uuid> [--apply] [--json]",
            file=sys.stderr,
        )
        sys.exit(2)

    project_uuid = args[0]
    do_apply = "--apply" in flags
    as_json = "--json" in flags

    plugin_dir = _find_plugin_dir()
    sys.path.insert(0, str(plugin_dir / "lib"))

    from boot import boot

    result = boot(project_uuid, auto_refresh=True)
    if not result.ready:
        print(f"Bootstrap failed: {result.auth_error}", file=sys.stderr)
        sys.exit(2)

    from api_client_8090 import SoftwareFactoryClient
    from pass_secrets import PassProvider

    provider = PassProvider(prefix="pdlc/8090")
    token = provider.get("cognito_token")
    client = SoftwareFactoryClient(token, project_uuid, org_id=result.org_id)

    artifacts_dir = _find_artifacts_dir()
    templates_dir = artifacts_dir / "references" / "agent-roles"

    refinery = client.get_refinery_settings().json()
    # 8090 v0.32.0: foundry settings moved to /v2/.../blueprints/configuration.
    # The legacy get_foundry_settings shim still works (it routes here under
    # a DeprecationWarning) but using the new method directly avoids the
    # noise and matches the shape compare_settings now expects.
    foundry = client.get_blueprint_configuration().json()
    planner = client.get_planner_settings().json()

    report = compare_settings(templates_dir, refinery, foundry, planner)

    if as_json:
        data = {
            "comparisons": [
                {
                    "module": c.module,
                    "field": c.field_name,
                    "api_field": c.api_field,
                    "status": c.status,
                }
                for c in report.comparisons
            ],
            "has_changes": report.has_changes,
            "errors": report.errors,
        }
        if not do_apply:
            print(json.dumps(data, indent=2))
            sys.exit(1 if report.has_changes else 0)
    else:
        print(format_report(report))
        print()

    if not report.has_changes:
        if not as_json:
            print("All settings match. Nothing to push.")
        sys.exit(0)

    if not do_apply:
        if not as_json:
            print(
                f"{len(report.changed_fields)} field(s) differ. Run with --apply to push."
            )
        sys.exit(1)

    results = apply_changes(client, templates_dir, report.changed_fields)

    success_count = sum(1 for _, ok, _ in results if ok)
    fail_count = sum(1 for _, ok, _ in results if not ok)

    if as_json:
        data["apply_results"] = [
            {"module": c.module, "field": c.field_name, "success": ok, "message": msg}
            for c, ok, msg in results
        ]
        data["applied"] = success_count
        data["failed"] = fail_count
        print(json.dumps(data, indent=2))
    else:
        print("Apply Results:")
        for comp, ok, msg in results:
            status = "OK" if ok else f"FAILED: {msg}"
            print(f"  {comp.module}.{comp.api_field}: {status}")
        print(f"\nApplied: {success_count}  Failed: {fail_count}")

    sys.exit(2 if fail_count > 0 else 0)


if __name__ == "__main__":
    main()
