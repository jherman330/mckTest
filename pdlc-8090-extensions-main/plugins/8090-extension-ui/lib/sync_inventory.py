"""Local PDLC documentation inventory scanning.

Walks a docs/pdlc/ tree and classifies markdown files into categories
(overview, requirements, blueprints, system diagrams, ADRs, references)
for downstream sync and analysis operations.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from sync_artifacts import is_markdown_artifact_file, is_supported_artifact_file


@dataclass
class LocalInventory:
    overview_docs: list[Path] = field(default_factory=list)
    project_feature_reqs: list[Path] = field(default_factory=list)
    project_feature_bps: list[Path] = field(default_factory=list)
    project_sys_diagrams: list[Path] = field(default_factory=list)
    project_adrs: list[Path] = field(default_factory=list)
    plugin_reqs: list[Path] = field(default_factory=list)
    plugin_bps: list[Path] = field(default_factory=list)
    plugin_refs: list[Path] = field(default_factory=list)
    unmapped: list[Path] = field(default_factory=list)


def scan_local(docs_root: Path) -> LocalInventory:
    inv = LocalInventory()
    for f in sorted(p for p in docs_root.rglob("*") if p.is_file()):
        if not is_supported_artifact_file(f):
            continue

        parts = f.relative_to(docs_root).parts
        segment_pairs = set(zip(parts, parts[1:]))
        is_markdown = is_markdown_artifact_file(f)

        if not is_markdown:
            if "artifacts" in parts:
                inv.plugin_refs.append(f)
            continue

        if ("requirements", "product-overview") in segment_pairs or (
            "requirements",
            "overview",
        ) in segment_pairs:
            inv.overview_docs.append(f)
        elif "plugins" in parts and "requirements" in parts:
            inv.plugin_reqs.append(f)
        elif "plugins" in parts and "blueprints" in parts:
            inv.plugin_bps.append(f)
        elif "plugins" in parts and "artifacts" in parts:
            inv.plugin_refs.append(f)
        elif ("artifacts", "system-diagrams") in segment_pairs:
            inv.project_sys_diagrams.append(f)
        elif ("artifacts", "foundation") in segment_pairs:
            inv.project_adrs.append(f)
        elif "artifacts" in parts:
            inv.plugin_refs.append(f)
        elif "requirements" in parts:
            inv.project_feature_reqs.append(f)
        elif "blueprints" in parts:
            inv.project_feature_bps.append(f)
        else:
            inv.unmapped.append(f)
    return inv
