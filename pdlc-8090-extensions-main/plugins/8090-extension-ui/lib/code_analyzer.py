"""Code-to-docs coverage analysis for PDLC plugin modules.

Scans plugin source directories, matches code modules against PDLC
documentation artifacts (requirements and blueprints), and produces a
coverage report with prioritized documentation gaps.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class CodeModule:
    plugin: str
    name: str
    path: str
    lines: int
    last_modified: str


@dataclass
class CoverageEntry:
    plugin: str
    module: str
    code_path: str
    code_lines: int
    has_requirement: bool
    requirement_path: str
    has_blueprint: bool
    blueprint_path: str
    status: str  # covered | no_docs | stale_docs | orphan_doc
    detail: str = ""


@dataclass
class AnalysisReport:
    timestamp: str
    plugins: list[str]
    coverage: list[CoverageEntry]
    orphan_docs: list[dict]
    summary: dict
    high_value_gaps: list[dict] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Filter sets
# ---------------------------------------------------------------------------

VENDORED_DIRS = {
    ".venv",
    "venv",
    "node_modules",
    "site-packages",
    "__pycache__",
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
    "egg-info",
    ".tox",
    ".eggs",
}
BINARY_SUFFIXES = {
    ".pyc",
    ".pyo",
    ".so",
    ".dylib",
    ".dll",
    ".whl",
    ".egg",
    ".tar",
    ".gz",
    ".zip",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".ico",
    ".svg",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
    ".pptx",
    ".potx",
    ".xlsx",
    ".docx",
    ".pdf",
}
INFRASTRUCTURE_STEMS = {
    "__init__",
    "__main__",
    "conftest",
    "cachedir",
    "lastfailed",
    "nodeids",
    "readme",
    "license",
    "changelog",
    "contributing",
    "setup_yjs",
    "top_level",
    "zip_safe",
    "uv_cache",
    "pyproject",
    "config",
}
INFRASTRUCTURE_NAMES = {
    "package.json",
    "package-lock.json",
    "pyproject.toml",
    "setup.cfg",
    "setup.py",
    "requirements.txt",
    "Makefile",
    ".eslintrc",
    ".prettierrc",
    "tsconfig.json",
    "jest.config.js",
}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _scan_plugin_code(plugin_dir: Path) -> list[CodeModule]:
    """Inventory authored code files in a plugin (skips vendored deps)."""
    modules: list[CodeModule] = []
    plugin_name = plugin_dir.name
    code_dirs = ["lib", "scripts", "skills", "hooks", "commands", "droids"]

    for subdir in code_dirs:
        code_path = plugin_dir / subdir
        if not code_path.is_dir():
            continue
        for root, dirs, files in os.walk(code_path):
            dirs[:] = [d for d in dirs if d not in VENDORED_DIRS]
            for fname in sorted(files):
                f = Path(root) / fname
                if f.name.startswith("."):
                    continue
                if f.suffix.lower() in BINARY_SUFFIXES:
                    continue
                if ".cpython-" in f.stem:
                    continue
                if f.stem.lower().replace("-", "_") in INFRASTRUCTURE_STEMS:
                    continue
                if f.name in INFRASTRUCTURE_NAMES:
                    continue
                rel = str(f.relative_to(plugin_dir))
                if "/tests/" in rel or rel.startswith("tests/"):
                    continue

                try:
                    lines = len(f.read_text(errors="replace").splitlines())
                except Exception:
                    lines = 0

                try:
                    mtime = datetime.fromtimestamp(
                        f.stat().st_mtime, tz=timezone.utc
                    ).isoformat()
                except Exception:
                    mtime = ""

                modules.append(
                    CodeModule(
                        plugin=plugin_name,
                        name=f.stem,
                        path=str(f),
                        lines=lines,
                        last_modified=mtime,
                    )
                )
    return modules


def _find_doc_for_module(
    module_name: str, docs_dir: Path, doc_type: str
) -> Path | None:
    """Find a PDLC doc matching a code module name."""
    candidates = [
        docs_dir / doc_type / f"{module_name}.md",
        docs_dir / doc_type / f"{module_name.replace('_', '-')}.md",
    ]
    for c in candidates:
        if c.exists():
            return c
    type_dir = docs_dir / doc_type
    if type_dir.is_dir():
        slug_norm = module_name.replace("_", "-").replace(" ", "-").lower()
        for f in type_dir.iterdir():
            if f.suffix == ".md" and f.stem.lower() == slug_norm:
                return f
    return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def run_analysis(docs_root: Path, plugins_dir: Path | None = None) -> AnalysisReport:
    """Analyze code-to-docs coverage for all plugins."""
    if plugins_dir is None:
        plugins_dir = Path(__file__).resolve().parent.parent.parent.parent / "plugins"
    if not plugins_dir.is_dir():
        raise FileNotFoundError(
            f"plugins/ directory not found at {plugins_dir.resolve()}"
        )

    coverage: list[CoverageEntry] = []
    orphan_docs: list[dict] = []
    plugin_names: list[str] = []

    for plugin_dir in sorted(plugins_dir.iterdir()):
        if not plugin_dir.is_dir() or plugin_dir.name.startswith("."):
            continue
        plugin_name = plugin_dir.name
        plugin_names.append(plugin_name)

        modules = _scan_plugin_code(plugin_dir)

        docs_plugin = docs_root / "plugins" / plugin_name

        key_modules: dict[str, CodeModule] = {}
        for m in modules:
            stem = m.name.replace("_", "-").lower()
            if stem not in key_modules or m.lines > key_modules[stem].lines:
                key_modules[stem] = m

        for slug, mod in sorted(key_modules.items()):
            req_path = _find_doc_for_module(slug, docs_plugin, "requirements")
            bp_path = _find_doc_for_module(slug, docs_plugin, "blueprints")
            has_req = req_path is not None
            has_bp = bp_path is not None

            if has_req and has_bp:
                status = "covered"
            elif has_req or has_bp:
                status = "partial"
            else:
                status = "no_docs"

            coverage.append(
                CoverageEntry(
                    plugin=plugin_name,
                    module=slug,
                    code_path=mod.path,
                    code_lines=mod.lines,
                    has_requirement=has_req,
                    requirement_path=str(req_path) if req_path else "",
                    has_blueprint=has_bp,
                    blueprint_path=str(bp_path) if bp_path else "",
                    status=status,
                )
            )

        module_words = set()
        for slug in key_modules:
            module_words.update(slug.split("-"))
        module_words -= {"", "mixin", "lib", "utils", "shared", "config"}

        for doc_type in ("requirements", "blueprints"):
            type_dir = docs_plugin / doc_type
            if not type_dir.is_dir():
                continue
            for doc_file in sorted(type_dir.iterdir()):
                if doc_file.suffix != ".md":
                    continue
                doc_slug = doc_file.stem.lower()
                if doc_slug in key_modules:
                    continue
                doc_words = set(doc_slug.split("-")) - {"", "and", "the", "for"}
                overlap = doc_words & module_words
                if len(overlap) >= 1 and len(overlap) / len(doc_words) >= 0.3:
                    continue
                orphan_docs.append(
                    {
                        "plugin": plugin_name,
                        "doc_type": doc_type,
                        "path": str(doc_file),
                        "slug": doc_slug,
                    }
                )

    project_scripts = []
    for f in [
        Path("setup.sh"),
        Path("plugins-install.sh"),
        Path("plugins-status.sh"),
        Path("template-install.sh"),
    ]:
        if f.exists():
            try:
                lines = len(f.read_text().splitlines())
            except Exception:
                lines = 0
            project_scripts.append(
                CodeModule(
                    plugin="<project>",
                    name=f.stem,
                    path=str(f),
                    lines=lines,
                    last_modified="",
                )
            )

    for mod in project_scripts:
        slug = mod.name.replace("_", "-").lower()
        docs_proj = docs_root / "plugin-framework"
        req_path = _find_doc_for_module(slug, docs_proj, "requirements")
        bp_path = _find_doc_for_module(slug, docs_proj, "blueprints")
        coverage.append(
            CoverageEntry(
                plugin="<project>",
                module=slug,
                code_path=mod.path,
                code_lines=mod.lines,
                has_requirement=req_path is not None,
                requirement_path=str(req_path) if req_path else "",
                has_blueprint=bp_path is not None,
                blueprint_path=str(bp_path) if bp_path else "",
                status="covered"
                if (req_path and bp_path)
                else "partial"
                if (req_path or bp_path)
                else "no_docs",
            )
        )

    total = len(coverage)
    covered = sum(1 for c in coverage if c.status == "covered")
    partial = sum(1 for c in coverage if c.status == "partial")
    no_docs = sum(1 for c in coverage if c.status == "no_docs")

    orphan_slugs = [od["slug"] for od in orphan_docs]
    undocumented = [c for c in coverage if c.status == "no_docs"]
    scored_gaps: list[dict] = []
    now_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")

    for entry in undocumented:
        score = entry.code_lines / 100.0

        if "/lib/" in entry.code_path or entry.code_path.startswith("lib/"):
            score += 3
        elif "/scripts/" in entry.code_path or entry.code_path.startswith("scripts/"):
            score += 1

        if entry.code_path.endswith(".json") or entry.code_path.endswith(".lock"):
            score -= 2
        if entry.module.startswith("_"):
            score -= 1

        if any(entry.module in slug or slug in entry.module for slug in orphan_slugs):
            score -= 3

        pdlc_plugin_dir = docs_root / "pdlc-8090-extensions" / "plugins" / entry.plugin
        if pdlc_plugin_dir.is_dir():
            suggested = f"docs/pdlc/plugins/{entry.plugin}/requirements/{entry.module}.md"
        else:
            suggested = f".agents/work/{now_str}-{entry.module}.md"

        scored_gaps.append(
            {
                "plugin": entry.plugin,
                "module": entry.module,
                "code_path": entry.code_path,
                "code_lines": entry.code_lines,
                "priority_score": round(score, 1),
                "suggested_doc_path": suggested,
            }
        )

    scored_gaps.sort(key=lambda g: g["priority_score"], reverse=True)
    high_value_gaps = scored_gaps[:10]

    return AnalysisReport(
        timestamp=datetime.now(timezone.utc).isoformat(),
        plugins=plugin_names,
        coverage=coverage,
        orphan_docs=orphan_docs,
        summary={
            "total_modules": total,
            "covered": covered,
            "partial": partial,
            "no_docs": no_docs,
            "orphan_docs": len(orphan_docs),
            "coverage_pct": round(covered / total * 100, 1) if total else 0,
        },
        high_value_gaps=high_value_gaps,
    )


def print_analysis(report: AnalysisReport, as_json: bool = False) -> None:
    if as_json:
        print(
            json.dumps(
                {
                    "timestamp": report.timestamp,
                    "plugins": report.plugins,
                    "coverage": [vars(c) for c in report.coverage],
                    "orphan_docs": report.orphan_docs,
                    "summary": report.summary,
                    "high_value_gaps": report.high_value_gaps,
                },
                indent=2,
            )
        )
        return

    s = report.summary
    print(f"\n{'=' * 60}")
    print("  CODE → DOCS COVERAGE ANALYSIS")
    print(f"  Time: {report.timestamp}")
    print(f"{'=' * 60}")
    print(f"  Total code modules:   {s['total_modules']:>4}")
    print(f"  Fully documented:     {s['covered']:>4}  ({s['coverage_pct']}%)")
    print(f"  Partially documented: {s['partial']:>4}")
    print(f"  No documentation:     {s['no_docs']:>4}")
    print(f"  Orphan docs (no code):{s['orphan_docs']:>4}")

    if report.high_value_gaps:
        print(
            f"\n  --- High-Value Documentation Gaps (Top {len(report.high_value_gaps)}) ---"
        )
        print(
            f"  {'#':<3} {'Plugin':<26} {'Module':<24} {'Lines':>5} {'Score':>6}  Suggested Path"
        )
        for i, gap in enumerate(report.high_value_gaps, 1):
            print(
                f"  {i:<3} {gap['plugin']:<26} {gap['module']:<24} "
                f"{gap['code_lines']:>5} {gap['priority_score']:>6.1f}  "
                f"{gap['suggested_doc_path']}"
            )

    by_plugin: dict[str, list[CoverageEntry]] = {}
    for c in report.coverage:
        by_plugin.setdefault(c.plugin, []).append(c)

    for plugin, entries in sorted(by_plugin.items()):
        undocumented = [e for e in entries if e.status in ("no_docs", "partial")]
        if not undocumented:
            covered_count = len(entries)
            print(f"\n  {plugin}: {covered_count}/{covered_count} modules documented ✓")
            continue

        total_p = len(entries)
        doc_p = sum(1 for e in entries if e.status == "covered")
        print(f"\n  {plugin}: {doc_p}/{total_p} modules documented")
        for e in undocumented:
            parts = []
            if not e.has_requirement:
                parts.append("req")
            if not e.has_blueprint:
                parts.append("bp")
            missing = ", ".join(parts)
            print(
                f"    [{e.status.upper():>7}] {e.module} ({e.code_lines}L) — missing: {missing}"
            )

    if report.orphan_docs:
        print("\n  --- Orphan Docs (no matching code) ---")
        for od in report.orphan_docs:
            print(f"    [{od['doc_type'][:3].upper()}] {od['plugin']}/{od['slug']}")

    print()
