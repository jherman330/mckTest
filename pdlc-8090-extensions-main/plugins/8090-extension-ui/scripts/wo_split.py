#!/usr/bin/env python3
"""Split a partially-completed work order into completed + new backlog WO.

Usage:
    scripts/wo_split.py <project_uuid> <old_wo_id> \
        --completed-summary <text> --remaining-scope <text> \
        [--new-title <title>]

    scripts/wo_split.py <project_uuid> --batch <json_file>

JSON file format — array of objects:
    [
        {
            "wo_id": "uuid",
            "completed_summary": "markdown of what was done",
            "remaining_scope": "markdown of what remains",
            "new_title": "optional override title"
        }
    ]

Behavior:
    1. Fetches old WO to inherit title, phase_id, blueprint_id
    2. Creates new backlog WO via create_full_work_order()
    3. Adds a comment to old WO referencing the new WO number
    4. Marks old WO as completed
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))

from _shared import get_client, ClientSetupError


def _get_phase_id(client, old_wo: dict) -> str | None:
    """Resolve the phase UUID from a WO detail dict.

    The v0.35.3 ``create_full_work_order`` API takes ``phase_id``
    (UUID) directly — phase_number resolution lives on the caller
    side now. The planner GET response embeds ``phase_id`` at the
    top level; fall back to a nested ``phase.id`` for older shapes.
    """
    phase_id = old_wo.get("phase_id")
    if phase_id:
        return phase_id

    phase = old_wo.get("phase")
    if isinstance(phase, dict):
        nested = phase.get("id") or phase.get("phase_id")
        if nested:
            return nested

    return None


def _get_blueprint_id(client, wo_id: str, planner_wo: dict) -> str | None:
    """Resolve the linked blueprint ID from a work order.

    As of v0.31.0, the planner GET endpoint returns ``blueprint_id: null``.
    Blueprint links have migrated to the ``linked_contexts`` array on the
    detail endpoint.  Falls back to the legacy ``blueprint_id`` field for
    backward compatibility with older API versions.
    """
    legacy = planner_wo.get("blueprint_id")
    if legacy:
        return legacy

    try:
        detail_resp = client.get_work_order_detail(wo_id)
        if detail_resp.ok:
            for ctx in detail_resp.json().get("linked_contexts", []):
                if ctx.get("context_type") == "blueprint":
                    return ctx["context_entity_id"]
    except Exception:
        pass
    return None


def split_one(
    client,
    wo_id: str,
    completed_summary: str,
    remaining_scope: str,
    new_title: str | None = None,
) -> dict:
    """Split one work order. Returns result dict."""
    result = {"old_wo_id": wo_id, "ok": True}

    try:
        resp = client.get_work_order(wo_id)
        if not resp.ok:
            return {
                "old_wo_id": wo_id,
                "ok": False,
                "error": f"fetch failed: HTTP {resp.status}",
            }

        old_wo = resp.json()
        old_num = old_wo.get("work_order_number", "?")
        old_title = old_wo.get("title", "Unknown")
        blueprint_id = _get_blueprint_id(client, wo_id, old_wo)
        phase_id = _get_phase_id(client, old_wo)

        title = new_title or f"{old_title} — remaining scope (from WO-{old_num})"

        description = (
            f"## Summary\n\n"
            f"Continuation of WO-{old_num} ({old_title}). The original work order has been "
            f"partially completed. This work order captures the remaining acceptance criteria.\n\n"
            f"## Completed in WO-{old_num}\n\n{completed_summary}\n\n"
            f"## Remaining Scope\n\n{remaining_scope}\n\n"
            f"## Original Context\n\n"
            f"This work order inherits the blueprint and phase from WO-{old_num}."
        )

        create_resp = client.create_full_work_order(
            title,
            description,
            status="backlog",
            phase_id=phase_id,
            blueprint_id=blueprint_id,
        )
        if not create_resp.ok:
            return {
                "old_wo_id": wo_id,
                "ok": False,
                "error": f"create failed: HTTP {create_resp.status}",
            }

        new_wo = create_resp.json()
        new_num = new_wo.get("work_order_number", "?")
        new_id = new_wo.get("id", "")
        result["new_wo_number"] = new_num
        result["new_wo_id"] = new_id
        result["old_wo_number"] = old_num

        comment = (
            f"Partial implementation accepted as complete. "
            f"Remaining acceptance criteria have been moved to "
            f"**WO-{new_num}** (id: {new_id})."
        )
        client.create_work_order_comment(wo_id, comment)

        client.set_status(wo_id, "completed")

    except Exception as exc:
        result["ok"] = False
        result["error"] = str(exc)

    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Split a partially-complete WO")
    parser.add_argument("project_uuid", help="8090 project UUID")
    parser.add_argument("wo_id", nargs="?", help="Old WO UUID to split")
    parser.add_argument("--completed-summary", help="Markdown of what was done")
    parser.add_argument("--remaining-scope", help="Markdown of what remains")
    parser.add_argument("--new-title", help="Optional title for the new WO")
    parser.add_argument("--batch", help="Path to JSON file with batch entries")
    args = parser.parse_args()

    if args.batch:
        with open(args.batch, encoding="utf-8") as f:
            entries = json.load(f)
    elif args.wo_id:
        if not args.completed_summary or not args.remaining_scope:
            parser.error("--completed-summary and --remaining-scope are required")
        entries = [
            {
                "wo_id": args.wo_id,
                "completed_summary": args.completed_summary,
                "remaining_scope": args.remaining_scope,
                "new_title": args.new_title,
            }
        ]
    else:
        parser.error("Provide either a WO ID or --batch <file>")

    try:
        client = get_client(args.project_uuid)
    except ClientSetupError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    results = []
    for entry in entries:
        result = split_one(
            client,
            entry["wo_id"],
            entry["completed_summary"],
            entry["remaining_scope"],
            entry.get("new_title"),
        )
        results.append(result)

        if result["ok"]:
            print(
                f"  OK: WO-{result['old_wo_number']} -> WO-{result['new_wo_number']} ({result['new_wo_id'][:8]}...)"
            )
        else:
            print(f"  FAIL: {entry['wo_id'][:8]}... {result.get('error', 'unknown')}")

    ok_count = sum(1 for r in results if r["ok"])
    fail_count = len(results) - ok_count
    print(f"\nDone: {ok_count} split, {fail_count} failed out of {len(results)} total")

    if results:
        print(json.dumps(results, indent=2))

    sys.exit(1 if fail_count > 0 else 0)


if __name__ == "__main__":
    main()
