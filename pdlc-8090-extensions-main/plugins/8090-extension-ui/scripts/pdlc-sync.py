#!/usr/bin/env python3
"""Synchronize local docs/pdlc/ artifacts with 8090 Software Factory.

Usage:
    pdlc-sync.py analyze      [options]  -- code→docs coverage & staleness report
    pdlc-sync.py health       [options]  -- foundry health check (no API needed)
    pdlc-sync.py init-mapping [options]  -- bootstrap .sync-mapping.json from 8090 trees
    pdlc-sync.py plan         [options]  -- docs→8090 drift detection
    pdlc-sync.py execute      [options]  -- push approved changes to 8090
    pdlc-sync.py pull         [options]  -- pull 8090 artifacts to local files
    pdlc-sync.py sync         [options]  -- bidirectional sync with conflict detection

Options:
    --project-id UUID       Override project UUID (default: from AGENTS.md)
    --docs-root PATH        Path to docs/pdlc/ tree (default: docs/pdlc)
    --mapping-file PATH     Persistent mapping (default: docs/pdlc/.sync-mapping.json)
    --no-cache              Skip content hash cache, force full comparison
    --create-missing        Create features for unmapped local files
    --create-diagrams       Create system diagrams in 8090 for unmapped files
    --upload-artifacts      Upload references and ADRs as artifacts
    --yes                   Skip interactive confirmation
    --dry-run               Validate plan without API writes
    --force-push            Treat 405 read errors as drifted (push without comparison)
    --no-validate           Skip content validation before pushing
    --force-bootstrap       Force re-bootstrap even if session is cached
    --json                  Output plan/analysis as JSON instead of table
    --fix                   (health) Auto-fix stale mappings
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

# ---------------------------------------------------------------------------
# Plugin path resolution
# ---------------------------------------------------------------------------


def _find_plugin_dir() -> Path:
    env = os.environ.get("FACTORY_PLUGIN_PATH")
    if env and Path(env).is_dir():
        return Path(env)
    marker = Path(".factory/plugin-path")
    if marker.exists():
        candidate = Path(marker.read_text().strip())
        if not candidate.is_absolute():
            candidate = Path.cwd() / candidate
        if candidate.is_dir():
            return candidate
    rel = Path("plugins/8090-extension-ui")
    if rel.is_dir():
        return rel
    for sibling in Path.cwd().parent.iterdir():
        candidate = sibling / "plugins" / "8090-extension-ui"
        if candidate.is_dir():
            return candidate
    raise FileNotFoundError("Cannot locate 8090 plugin directory")


PLUGIN_DIR = _find_plugin_dir()
sys.path.insert(0, str(PLUGIN_DIR / "lib"))

from api_client_8090 import SoftwareFactoryClient  # noqa: E402
from artifact_writer import ArtifactWriter  # noqa: E402
from boot import boot  # noqa: E402
from pass_secrets import PassProvider  # noqa: E402

from sync_helpers import (  # noqa: E402
    SyncItem,  # noqa: F401
    SyncPlan,  # noqa: F401
    content_hash,  # noqa: F401
    load_hash_cache,
    load_mapping,
    normalize_content,  # noqa: F401
    save_hash_cache,  # noqa: F401
    save_mapping,
    prune_stale_mappings,  # noqa: F401
    fuzzy_match,  # noqa: F401
)
from sync_inventory import LocalInventory, scan_local  # noqa: E402, F401
from drift_detector import resolve_mappings, detect_drift, print_plan  # noqa: E402
from sync_executor import execute_plan, FAILURE_RATE_THRESHOLD  # noqa: E402, F401
from code_analyzer import run_analysis, print_analysis  # noqa: E402
from health_checker import run_health, print_health  # noqa: E402

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Relative to project root (CLI always runs from project root)
SESSION_CACHE = Path(".agents/work/.8090-session.json")
WORK_DIR = Path(".agents/work")

# Dispatch table for cmd_init_mapping's verify loop. Keyed by mapping
# entry "type" so adding a new entity type (e.g. "system_diagram",
# "work_order") is a single-line change rather than a hidden fall-through
# into get_blueprint(). Unknown types are surfaced as warnings rather than
# silently routed to the wrong endpoint.
_VERIFY_FETCHERS = {
    "requirement": lambda c, rid: c.get_requirement(rid),
    "blueprint": lambda c, rid: c.get_blueprint(rid),
}

# ---------------------------------------------------------------------------
# Bootstrap with memoization (WO-2B)
# ---------------------------------------------------------------------------


def _load_session_cache() -> dict | None:
    if not SESSION_CACHE.exists():
        return None
    try:
        data = json.loads(SESSION_CACHE.read_text())
        expires = data.get("token_expires_at", 0)
        if time.time() < expires - 300:
            return data
    except (json.JSONDecodeError, KeyError):
        pass
    return None


def _save_session_cache(project_id: str, org_id: str, token_expires_at: float) -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    SESSION_CACHE.write_text(
        json.dumps(
            {
                "project_id": project_id,
                "org_id": org_id,
                "token_expires_at": token_expires_at,
                "bootstrapped_at": datetime.now(timezone.utc).isoformat(),
            },
            indent=2,
        )
    )


def bootstrap(project_id: str, force: bool = False) -> tuple[str, str, str]:
    """Returns (project_id, org_id, token). Exits on failure."""
    # Check staleness
    staleness_script = PLUGIN_DIR / "scripts" / "api_staleness_check.py"
    if staleness_script.exists():
        result = subprocess.run(
            [sys.executable, str(staleness_script)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode != 0:
            print("ERROR: API contract may be stale.", file=sys.stderr)
            print(result.stdout, file=sys.stderr)
            sys.exit(1)

    if not force:
        cached = _load_session_cache()
        if cached and cached.get("project_id") == project_id:
            provider = PassProvider(prefix="pdlc/8090")
            token = provider.get("cognito_token")
            return cached["project_id"], cached["org_id"], token

    result = boot(project_id, auto_refresh=True)
    if not result.ready:
        if result.auth_status == "expired":
            print("Token expired — attempting refresh...", file=sys.stderr)
            auth_script = PLUGIN_DIR / "scripts" / "auth.py"
            subprocess.run(
                [sys.executable, str(auth_script), "refresh"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            result = boot(project_id)
        if not result.ready:
            print(f"ERROR: Bootstrap failed — {result.auth_error}", file=sys.stderr)
            sys.exit(1)

    provider = PassProvider(prefix="pdlc/8090")
    token = provider.get("cognito_token")

    client = SoftwareFactoryClient(token, result.project_id, org_id=result.org_id)
    if client.token_remaining_seconds:
        _save_session_cache(
            result.project_id,
            result.org_id,
            time.time() + client.token_remaining_seconds,
        )

    # Verify liveness
    resp = client.initialize_user()
    if not resp.ok:
        print("ERROR: API liveness check failed.", file=sys.stderr)
        sys.exit(1)

    return result.project_id, result.org_id, token


# ---------------------------------------------------------------------------
# Project ID discovery
# ---------------------------------------------------------------------------


def _discover_project_id() -> str:
    agents_md = Path("AGENTS.md")
    if agents_md.exists():
        text = agents_md.read_text()
        match = re.search(
            r"[`'\"]?([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-"
            r"[0-9a-f]{4}-[0-9a-f]{12})[`'\"]?",
            text,
            re.IGNORECASE,
        )
        if match:
            return match.group(1)
    raise ValueError(
        "Cannot discover project ID. Use --project-id or add a UUID to AGENTS.md"
    )


# ---------------------------------------------------------------------------
# Pull command
# ---------------------------------------------------------------------------


def cmd_pull(args, client, docs_root, mapping_path):
    """Pull 8090 artifacts to local files."""
    from disk_writer import pull_all

    mappings = load_mapping(mapping_path)
    if not mappings:
        print(
            "No mappings found. Run 'plan' first to discover mappings.", file=sys.stderr
        )
        return

    results = pull_all(
        client,
        mappings,
        Path.cwd(),
        overwrite=args.overwrite,
        filter_plugin=args.plugin,
    )

    written = [r for r in results if r.written]
    conflicts = [r for r in results if r.conflict]
    errors = [r for r in results if r.error]

    print(
        f"\nPull complete: {len(written)} written, {len(conflicts)} conflicts, {len(errors)} errors"
    )
    for r in written:
        print(f"  [WRITTEN] {r.entity_type}: {r.path}")
    for r in conflicts:
        print(f"  [CONFLICT] {r.entity_type}: {r.path} (use --overwrite)")
    for r in errors:
        print(f"  [ERROR] {r.entity_type}: {r.path} — {r.error}")

    # Update mappings with fresh hashes
    for r in written:
        rel_path = str(r.path.relative_to(Path.cwd()))
        if rel_path in mappings:
            mappings[rel_path]["remote_hash"] = r.remote_hash

    if written:
        pid = args.project_id
        if not pid:
            existing = load_mapping(mapping_path)
            pid = (
                existing.get("__project_id__", "") if isinstance(existing, dict) else ""
            )
        if not pid:
            print(
                "  Warning: no project_id available; mapping hashes not saved.",
                file=sys.stderr,
            )
        else:
            save_mapping(mapping_path, mappings, pid)


# ---------------------------------------------------------------------------
# Bidirectional sync command
# ---------------------------------------------------------------------------


def cmd_sync(args, client, writer, docs_root, mapping_path, project_id):
    """Bidirectional sync with conflict detection."""
    from disk_writer import classify_drift

    mappings = load_mapping(mapping_path)
    inv = scan_local(docs_root)
    use_cache = not getattr(args, "no_cache", False)
    force_push = getattr(args, "force_push", False)
    plan = detect_drift(
        inv,
        mappings,
        client,
        docs_root=docs_root,
        use_cache=use_cache,
        force_push=force_push,
    )

    hashes = load_hash_cache()
    classification = classify_drift(plan.drifted, hashes)
    local_only = classification.local_only
    remote_only = classification.remote_only
    conflicts = classification.conflicts

    print("\nSync analysis:")
    print(f"  Local-only drift: {len(local_only)} (safe to push)")
    print(f"  Remote-only drift: {len(remote_only)} (safe to pull)")
    print(f"  Conflicts: {len(conflicts)} (both changed)")
    print(f"  In sync: {len(plan.in_sync)}")

    if args.strategy == "local":
        to_push = local_only + conflicts
        print(f"\n  Strategy: local wins — {len(to_push)} items to push")
        for item in to_push:
            print(f"    [PUSH] {item.title} ({item.local_path})")
    elif args.strategy == "remote":
        to_pull = remote_only + conflicts
        print(f"\n  Strategy: remote wins — {len(to_pull)} items to pull")
        for item in to_pull:
            print(f"    [PULL] {item.title} ({item.local_path})")
    else:
        print("\n  Strategy: interactive — review each conflict")
        for item in conflicts:
            print(f"    CONFLICT: {item.title} ({item.local_path})")
            print(f"      Local hash:  {item.local_hash}")
            print(f"      Remote hash: {item.remote_hash}")

    print(
        "\n  [plan-only] Use 'execute' to push local changes or 'pull' to fetch remote changes."
    )


# ---------------------------------------------------------------------------
# Init-mapping command
# ---------------------------------------------------------------------------


def cmd_init_mapping(
    args, client, docs_root: Path, mapping_path: Path, project_id: str
) -> None:
    """Bootstrap a fully populated .sync-mapping.json from 8090 API trees.

    Delegates tree-fetching and fuzzy matching to
    :func:`drift_detector.resolve_mappings`, then optionally verifies
    each resolved ID with a GET round-trip.
    """
    if mapping_path.exists() and not getattr(args, "force", False):
        print(
            f"Mapping file already exists: {mapping_path}\n"
            "Use --force to overwrite, or edit the file manually.",
            file=sys.stderr,
        )
        sys.exit(1)

    # Wipe existing mapping so resolve_mappings starts from scratch
    if mapping_path.exists():
        mapping_path.unlink()

    inv = scan_local(docs_root)
    total_local = (
        len(inv.overview_docs)
        + len(inv.project_feature_reqs)
        + len(inv.project_feature_bps)
        + len(inv.project_sys_diagrams)
        + len(inv.plugin_reqs)
        + len(inv.plugin_bps)
    )
    print(f"Found {total_local} local files to map.", file=sys.stderr)

    print("Resolving mappings from 8090 API trees...", file=sys.stderr)
    mappings, overview_map, feature_req_map, blueprint_map, sysdiag_map = (
        resolve_mappings(inv, client, mapping_path, project_id)
    )

    # Identify unresolved local files
    all_keys = {
        str(f)
        for f in (
            list(inv.overview_docs)
            + list(inv.project_feature_reqs)
            + list(inv.project_feature_bps)
            + list(inv.project_sys_diagrams)
            + list(inv.plugin_reqs)
            + list(inv.plugin_bps)
        )
    }
    unresolved = sorted(all_keys - set(mappings))

    skip_verify = getattr(args, "skip_verify", False)
    if not skip_verify:
        total = len(mappings)
        print(f"Verifying {total} mapped IDs...", file=sys.stderr)
        bad_ids: list[str] = []
        # Print progress every 25 items (and at completion) so the user
        # isn't left wondering on a 500-file project whether the serial
        # GET loop has stalled.
        for i, (key, entry) in enumerate(list(mappings.items()), 1):
            remote_id = entry.get("doc_id") or entry.get("blueprint_id", "")
            if not remote_id:
                continue
            entry_type = entry.get("type", "")
            fetcher = _VERIFY_FETCHERS.get(entry_type)
            if fetcher is None:
                # Surface the gap rather than dropping the entry — a
                # stale or future-typed mapping should warn-and-skip,
                # not abort the whole bootstrap.
                print(
                    f"  WARN: {Path(key).name} → unsupported entry type "
                    f"{entry_type!r}; skipping verify",
                    file=sys.stderr,
                )
                continue
            check = fetcher(client, remote_id)
            if not check.ok:
                bad_ids.append(key)
                print(
                    f"  WARN: {Path(key).name} → {remote_id} returned HTTP {check.status}",
                    file=sys.stderr,
                )
            if i % 25 == 0 or i == total:
                print(f"  Verified {i}/{total}...", file=sys.stderr)

        for key in bad_ids:
            unresolved.append(key)
            del mappings[key]

        if bad_ids:
            save_mapping(mapping_path, mappings, project_id)

    print(f"\nResolved: {len(mappings)}/{total_local} files.", file=sys.stderr)
    if unresolved:
        print(f"Unresolved ({len(unresolved)}):", file=sys.stderr)
        for u in unresolved:
            slug = Path(u).stem
            suggestions = []
            for title_map in (
                overview_map,
                feature_req_map,
                blueprint_map,
                sysdiag_map,
            ):
                matched = fuzzy_match(slug, title_map, threshold=0.45, local_path=u)
                if matched:
                    suggestions.append(matched)
                elif title_map:
                    # Suggestions are non-mutating hints, so they can be looser
                    # than the mapper's false-positive-resistant resolver.
                    suggestions.extend(
                        difflib.get_close_matches(
                            slug.replace("-", " ").lower(),
                            list(title_map),
                            n=1,
                            cutoff=0.45,
                        )
                    )
            hint = f" (closest: {suggestions[0]})" if suggestions else ""
            print(f"  {Path(u).name}{hint}", file=sys.stderr)
    print(f"Mapping file written to {mapping_path}", file=sys.stderr)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(description="PDLC ↔ 8090 sync")
    sub = parser.add_subparsers(dest="command")

    # --- analyze ---
    analyze_p = sub.add_parser("analyze", help="Code→docs coverage & staleness report")
    analyze_p.add_argument("--docs-root", default="docs/pdlc")
    analyze_p.add_argument("--json", action="store_true")

    # --- health ---
    health_p = sub.add_parser("health", help="Foundry health check")
    health_p.add_argument("--docs-root", default="docs/pdlc")
    health_p.add_argument("--mapping-file", default=None)
    health_p.add_argument("--json", action="store_true")
    health_p.add_argument(
        "--fix", action="store_true", help="Auto-fix stale mappings and duplicates"
    )

    # --- plan ---
    plan_p = sub.add_parser("plan", help="Detect drift, output sync plan")
    plan_p.add_argument("--project-id", default=None)
    plan_p.add_argument("--docs-root", default="docs/pdlc")
    plan_p.add_argument("--mapping-file", default=None)
    plan_p.add_argument("--no-cache", action="store_true")
    plan_p.add_argument("--force-bootstrap", action="store_true")
    plan_p.add_argument(
        "--force-push",
        action="store_true",
        help="Treat 405 read errors as drifted (push without comparison)",
    )
    plan_p.add_argument("--json", action="store_true")
    plan_p.add_argument(
        "--no-init",
        action="store_true",
        help="Do not auto-run init-mapping if mapping file is missing",
    )

    # --- execute ---
    exec_p = sub.add_parser("execute", help="Push approved changes")
    exec_p.add_argument("--project-id", default=None)
    exec_p.add_argument("--docs-root", default="docs/pdlc")
    exec_p.add_argument("--mapping-file", default=None)
    exec_p.add_argument("--no-cache", action="store_true")
    exec_p.add_argument("--create-missing", action="store_true")
    exec_p.add_argument(
        "--create-diagrams",
        action="store_true",
        help="Create system diagrams in 8090 for unmapped local files",
    )
    exec_p.add_argument("--upload-artifacts", action="store_true")
    exec_p.add_argument("--yes", action="store_true")
    exec_p.add_argument("--dry-run", action="store_true")
    exec_p.add_argument("--force-bootstrap", action="store_true")
    exec_p.add_argument(
        "--force-push",
        action="store_true",
        help="Treat 405 read errors as drifted (push without comparison)",
    )
    exec_p.add_argument(
        "--no-validate",
        action="store_true",
        help="Skip content validation before pushing",
    )
    exec_p.add_argument(
        "--no-init",
        action="store_true",
        help="Do not auto-run init-mapping if mapping file is missing",
    )

    # --- pull ---
    pull_p = sub.add_parser("pull", help="Pull 8090 artifacts to local files")
    pull_p.add_argument("--project-id", default=None)
    pull_p.add_argument("--docs-root", default="docs/pdlc")
    pull_p.add_argument("--mapping-file", default=None)
    pull_p.add_argument("--plugin", help="Filter to a specific plugin")
    pull_p.add_argument("--feature", help="Pull a specific feature by title")
    pull_p.add_argument(
        "--overwrite", action="store_true", help="Overwrite existing files"
    )
    pull_p.add_argument(
        "--slice", action="store_true", help="Slice composed docs into feature files"
    )
    pull_p.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be pulled without writing",
    )
    pull_p.add_argument("--force-bootstrap", action="store_true")

    # --- sync ---
    sync_p = sub.add_parser("sync", help="Bidirectional sync with conflict detection")
    sync_p.add_argument("--project-id", default=None)
    sync_p.add_argument("--docs-root", default="docs/pdlc")
    sync_p.add_argument("--mapping-file", default=None)
    sync_p.add_argument("--no-cache", action="store_true")
    sync_p.add_argument(
        "--strategy", choices=["local", "remote", "interactive"], default="interactive"
    )
    sync_p.add_argument("--plugin", help="Filter to a specific plugin")
    sync_p.add_argument("--force-bootstrap", action="store_true")
    sync_p.add_argument(
        "--force-push",
        action="store_true",
        help="Treat 405 read errors as drifted (push without comparison)",
    )

    # --- init-mapping ---
    init_p = sub.add_parser(
        "init-mapping",
        help="Bootstrap .sync-mapping.json from 8090 API trees",
    )
    init_p.add_argument("--project-id", default=None)
    init_p.add_argument("--docs-root", default="docs/pdlc")
    init_p.add_argument("--mapping-file", default=None)
    init_p.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing mapping file",
    )
    init_p.add_argument(
        "--skip-verify",
        action="store_true",
        help="Skip per-ID GET verification (faster for large projects)",
    )

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    docs_root = Path(args.docs_root)

    # --- analyze (no API needed) ---
    if args.command == "analyze":
        if not docs_root.is_dir():
            print(f"ERROR: docs root not found: {docs_root}", file=sys.stderr)
            sys.exit(1)
        try:
            report = run_analysis(docs_root)
        except FileNotFoundError as e:
            print(f"ERROR: {e}", file=sys.stderr)
            sys.exit(1)
        print_analysis(report, as_json=getattr(args, "json", False))
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        report_file = WORK_DIR / "analysis-report.json"
        report_file.write_text(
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
        print(f"Report saved to {report_file}", file=sys.stderr)
        sys.exit(0)

    # --- health (no API needed) ---
    if args.command == "health":
        if not docs_root.is_dir():
            print(f"ERROR: docs root not found: {docs_root}", file=sys.stderr)
            sys.exit(1)
        mapping_file = (
            Path(args.mapping_file)
            if args.mapping_file
            else docs_root / ".sync-mapping.json"
        )
        health_report = run_health(
            docs_root,
            mapping_file,
            fix=getattr(args, "fix", False),
        )
        print_health(health_report, as_json=getattr(args, "json", False))
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        health_file = WORK_DIR / "health-report.json"
        health_file.write_text(
            json.dumps(
                {
                    "timestamp": health_report.timestamp,
                    "findings": [vars(f) for f in health_report.findings],
                    "fixed": health_report.fixed,
                },
                indent=2,
            )
        )
        print(f"Report saved to {health_file}", file=sys.stderr)
        total_warnings = sum(
            1 for f in health_report.findings if f.severity == "warning"
        )
        sys.exit(1 if total_warnings > 0 else 0)

    # --- plan / execute need API ---
    if not docs_root.is_dir():
        print(f"ERROR: docs root not found: {docs_root}", file=sys.stderr)
        sys.exit(1)

    project_id = args.project_id or _discover_project_id()
    mapping_file = (
        Path(args.mapping_file)
        if args.mapping_file
        else docs_root / ".sync-mapping.json"
    )
    force_boot = getattr(args, "force_bootstrap", False)

    # Bootstrap
    print("Bootstrapping 8090 session...", file=sys.stderr)
    pid, org_id, token = bootstrap(project_id, force=force_boot)
    client = SoftwareFactoryClient(token, pid, org_id=org_id)
    skip_validate = getattr(args, "no_validate", False)
    writer = ArtifactWriter(client, validate=not skip_validate)
    print(f"Session ready. Project: {pid}", file=sys.stderr)

    if args.command == "init-mapping":
        cmd_init_mapping(args, client, docs_root, mapping_file, pid)
        sys.exit(0)

    if args.command == "pull":
        cmd_pull(args, client, docs_root, mapping_file)
        sys.exit(0)

    elif args.command == "sync":
        cmd_sync(args, client, writer, docs_root, mapping_file, pid)
        sys.exit(0)

    # Auto-invoke init-mapping if no mapping file exists.
    #
    # Use a synthetic args namespace so the auto path explicitly opts
    # into skip_verify=True. Reusing the parsed args (which lacks
    # --skip-verify on plan/execute/sync subcommands) would default to
    # False and trigger a serial GET per resolved file — turning
    # `pdlc-sync plan` on a fresh project into a multi-minute stall.
    # Users who want verification can run `init-mapping` explicitly.
    no_init = getattr(args, "no_init", False)
    if not mapping_file.exists() and not no_init:
        print(
            "No mapping file found. Running init-mapping (fast mode)...",
            file=sys.stderr,
        )
        print(
            "  (skipping per-ID verification — run "
            "'pdlc-sync init-mapping' explicitly to verify)",
            file=sys.stderr,
        )
        print(
            "  (pass --no-init to disable this auto-bootstrap and "
            "fail fast when the mapping file is missing)",
            file=sys.stderr,
        )
        auto_args = SimpleNamespace(force=False, skip_verify=True)
        cmd_init_mapping(auto_args, client, docs_root, mapping_file, pid)

    # Scan local
    print("Scanning local docs/pdlc/...", file=sys.stderr)
    inv = scan_local(docs_root)
    total_local = (
        len(inv.overview_docs)
        + len(inv.project_feature_reqs)
        + len(inv.project_feature_bps)
        + len(inv.project_sys_diagrams)
        + len(inv.project_adrs)
        + len(inv.plugin_reqs)
        + len(inv.plugin_bps)
        + len(inv.plugin_refs)
        + len(inv.unmapped)
    )
    print(f"Found {total_local} local files.", file=sys.stderr)

    # Resolve mappings
    print("Resolving mappings...", file=sys.stderr)
    mappings, _, _, _, _ = resolve_mappings(inv, client, mapping_file, pid)
    mapped_count = sum(1 for k in mappings if Path(k).exists())
    print(f"Mapped {mapped_count} files to 8090 entities.", file=sys.stderr)

    # Detect drift
    print("Detecting drift...", file=sys.stderr)
    use_cache = not getattr(args, "no_cache", False)
    force_push = getattr(args, "force_push", False)
    plan = detect_drift(
        inv,
        mappings,
        client,
        docs_root=docs_root,
        use_cache=use_cache,
        force_push=force_push,
    )

    if args.command == "plan":
        print_plan(plan, as_json=getattr(args, "json", False))
        plan_file = WORK_DIR / "sync-plan.json"
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        plan_file.write_text(
            json.dumps(
                {
                    "project_id": plan.project_id,
                    "timestamp": plan.timestamp,
                    "drifted": [vars(d) for d in plan.drifted],
                    "in_sync_count": len(plan.in_sync),
                    "new_features": plan.new_features,
                    "artifacts": plan.artifacts,
                    "adrs": plan.adrs,
                },
                indent=2,
            )
        )
        print(f"Plan saved to {plan_file}", file=sys.stderr)
        sys.exit(0)

    elif args.command == "execute":
        print_plan(plan)
        dry_run = getattr(args, "dry_run", False)
        if not getattr(args, "yes", False) and not dry_run:
            try:
                answer = input("Proceed with sync? [y/N] ")
                if answer.lower() not in ("y", "yes"):
                    print("Aborted.")
                    sys.exit(0)
            except EOFError:
                print("Non-interactive stdin detected. Use --yes to skip confirmation.")
                sys.exit(1)

        execute_plan(
            plan,
            client,
            writer,
            mappings,
            mapping_file,
            inv=inv,
            create_missing=getattr(args, "create_missing", False),
            create_diagrams=getattr(args, "create_diagrams", False),
            upload_artifacts=getattr(args, "upload_artifacts", False),
            dry_run=dry_run,
        )


if __name__ == "__main__":
    main()
