#!/usr/bin/env python3
"""Batch status updates with optional comments for work orders.

Usage:
    scripts/wo_batch_status.py <project_uuid> --batch <json_file>
    scripts/wo_batch_status.py <project_uuid> <wo_id> --status <status> [--comment <text>]

JSON file format — array of objects:
    [
        {"wo_id": "uuid", "status": "completed", "comment": "optional text"},
        {"wo_id": "uuid", "status": "in_progress"}
    ]

Comments are added via create_work_order_comment(), NOT by appending
to the description field.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Bootstrap lib path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))

from _shared import get_client, ClientSetupError


def process_one(client, wo_id: str, status: str | None, comment: str | None) -> dict:
    """Update one work order. Returns a result dict."""
    result = {"wo_id": wo_id, "ok": True, "actions": []}

    try:
        if status:
            resp = client.set_status(wo_id, status)
            if resp.ok:
                result["actions"].append(f"status -> {status}")
            else:
                result["ok"] = False
                result["error"] = f"status update failed: HTTP {resp.status}"
                return result

        if comment:
            resp = client.create_work_order_comment(wo_id, comment)
            if resp.ok:
                result["actions"].append("comment added")
            else:
                result["ok"] = False
                result["error"] = f"comment failed: HTTP {resp.status}"
                return result

    except Exception as exc:
        result["ok"] = False
        result["error"] = str(exc)

    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch WO status updates")
    parser.add_argument("project_uuid", help="8090 project UUID")
    parser.add_argument("wo_id", nargs="?", help="Single WO UUID (omit for batch)")
    parser.add_argument("--status", help="New status value")
    parser.add_argument("--comment", help="Comment text to add")
    parser.add_argument("--batch", help="Path to JSON file with batch entries")
    parser.add_argument(
        "--dry-run", action="store_true", help="Preview changes without writing to 8090"
    )
    args = parser.parse_args()

    if args.batch:
        with open(args.batch, encoding="utf-8") as f:
            entries = json.load(f)
    elif args.wo_id:
        entries = [
            {"wo_id": args.wo_id, "status": args.status, "comment": args.comment}
        ]
    else:
        parser.error("Provide either a WO ID or --batch <file>")

    if args.dry_run:
        for entry in entries:
            preview = []
            if entry.get("status"):
                preview.append(f"status -> {entry['status']}")
            if entry.get("comment"):
                comment_preview = entry["comment"][:60]
                ellipsis = "..." if len(entry["comment"]) > 60 else ""
                preview.append(f"comment: {comment_preview}{ellipsis}")
            actions = ", ".join(preview) if preview else "no-op"
            print(f"  DRY: {entry['wo_id'][:8]}... {actions}")
        print(f"\nDRY RUN — {len(entries)} changes previewed, 0 API calls made")
        sys.exit(0)

    try:
        client = get_client(args.project_uuid)
    except ClientSetupError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    successes = 0
    failures = 0

    for entry in entries:
        result = process_one(
            client,
            entry["wo_id"],
            entry.get("status"),
            entry.get("comment"),
        )
        status_str = "OK" if result["ok"] else "FAIL"
        actions = ", ".join(result["actions"]) if result["actions"] else "no-op"
        detail = result.get("error", actions)
        print(f"  {status_str}: {entry['wo_id'][:8]}... {detail}")

        if result["ok"]:
            successes += 1
        else:
            failures += 1

    print(
        f"\nDone: {successes} succeeded, {failures} failed out of {len(entries)} total"
    )
    sys.exit(1 if failures > 0 else 0)


if __name__ == "__main__":
    main()
