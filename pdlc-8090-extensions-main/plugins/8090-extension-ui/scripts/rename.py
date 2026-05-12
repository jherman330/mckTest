#!/usr/bin/env python3
"""Rename features in 8090 Software Factory.

Usage:
    python3 scripts/rename.py feature <project-uuid> <node-id> "New Title"

Note: renaming a feature cascades server-side — it also renames
the linked requirement document title and blueprint title.

The ``artifact`` subcommand is retained for discoverability but is
unsupported as of 8090 API v0.32.0: the artifacts API has no rename
endpoint (PATCH/PUT return 405) and the live UI exposes no rename UX.
The subcommand exits 2 with migration guidance — re-upload the
content under the new name and update any references to the new
artifact id by hand.

Requires a valid Cognito token in ``pass``.  If expired, run
``python3 scripts/auth.py login`` first.
"""

from __future__ import annotations

import json
import sys
from _shared import ClientSetupError, ensure_lib_on_path, get_client

ensure_lib_on_path()

from api_client_8090 import SoftwareFactoryClient


def _get_client(project_id: str = "") -> SoftwareFactoryClient:
    """Build an authenticated client using the Cognito token from pass."""
    try:
        return get_client(project_id)
    except ClientSetupError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)


_ARTIFACT_RENAME_UNSUPPORTED = (
    "Artifact rename is not supported by the 8090 API as of v0.32.0.\n"
    "  PATCH/PUT on /common/artifacts/{id} return 405, and the live UI\n"
    "  exposes no rename UX.\n"
    "\n"
    "  Migration:\n"
    "    1. Re-upload the artifact content under the new name via\n"
    "       client.upload_artifact(name=\"<new-name>\", content_bytes=...)\n"
    "       or client.upload_text_artifact(\"<new-name>\", \"...\").\n"
    "    2. Capture the new artifact id from the response.\n"
    "    3. Update any references (work orders, blueprints, etc.) to\n"
    "       point at the new id.\n"
    "    4. Delete the old artifact only after every reference is\n"
    "       repointed.\n"
)


def cmd_artifact(artifact_id: str, name: str) -> int:
    """Refuse the rename with migration guidance.

    The 8090 API removed artifact rename in v0.32.0; the client raises
    ``NotImplementedError`` on call. We catch it, print the documented
    migration path, and exit 2 so the operator can't mistake the
    refusal for a generic API failure (which would be exit 1).
    """
    client = _get_client()
    try:
        resp = client.rename_artifact(artifact_id, name)
    except NotImplementedError as exc:
        print(f"rename artifact {artifact_id!r} -> {name!r}: refused", file=sys.stderr)
        print(f"  {exc}", file=sys.stderr)
        print("", file=sys.stderr)
        print(_ARTIFACT_RENAME_UNSUPPORTED, file=sys.stderr)
        return 2
    if not resp.ok:
        print(f"Rename failed: HTTP {resp.status}", file=sys.stderr)
        print(resp.body, file=sys.stderr)
        return 1

    data = resp.json()
    print(json.dumps(data, indent=2))
    return 0


def cmd_feature(project_id: str, node_id: str, title: str, *, yes: bool = False) -> int:
    """Rename a feature node (cascades to requirement doc + blueprint)."""
    if not yes:
        print(
            f"WARNING: Renaming feature '{node_id}' to '{title}' will also "
            "rename the linked requirement document and blueprint titles.",
            file=sys.stderr,
        )
        try:
            answer = input("Proceed? [y/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nAborted.", file=sys.stderr)
            return 1
        if answer not in ("y", "yes"):
            print("Aborted.", file=sys.stderr)
            return 1

    client = _get_client(project_id)
    resp = client.rename_feature(node_id, title)
    if not resp.ok:
        print(f"Rename failed: HTTP {resp.status}", file=sys.stderr)
        print(resp.body, file=sys.stderr)
        return 1

    data = resp.json()
    print(json.dumps(data, indent=2))
    print(
        "\nNote: This rename cascaded to the linked requirement "
        "document and blueprint titles.",
        file=sys.stderr,
    )
    return 0


def main() -> int:
    if len(sys.argv) < 2:
        print(
            "Usage:\n"
            '  python3 scripts/rename.py artifact <artifact-id> "new-name.md"\n'
            '  python3 scripts/rename.py feature <project-uuid> <node-id> "New Title"',
            file=sys.stderr,
        )
        return 2

    command = sys.argv[1].lower()

    if command == "artifact":
        if len(sys.argv) < 4:
            print(
                'Usage: python3 scripts/rename.py artifact <artifact-id> "new-name"',
                file=sys.stderr,
            )
            return 2
        return cmd_artifact(sys.argv[2], sys.argv[3])

    elif command == "feature":
        args = sys.argv[2:]
        yes_flag = "--yes" in args
        if yes_flag:
            args.remove("--yes")
        if len(args) < 3:
            print(
                "Usage: python3 scripts/rename.py feature "
                '<project-uuid> <node-id> "New Title" [--yes]',
                file=sys.stderr,
            )
            return 2
        return cmd_feature(args[0], args[1], args[2], yes=yes_flag)

    else:
        print(f"Unknown command: {command}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
