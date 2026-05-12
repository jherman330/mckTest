"""Sync ProseMirror content to the 8090 collaborative editor layer.

The REST API write (``api_client_8090.save_requirement``) persists content
to the document store, but the TipTap editor reads from a separate Yjs
CRDT layer.  This module bridges that gap using a pure-Python Yjs
WebSocket client (``yjs_sync.py``).

Previous versions used a Node.js sidecar script.  The Python
implementation eliminates the Node.js/npm dependency.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SyncResult:
    """Outcome of a collaborative editor sync operation."""

    success: bool
    detail: str = ""
    duration_seconds: float = 0.0


def sync_to_editor(
    project_id: str,
    doc_id: str,
    doc_type: str,
    pm_json: dict,
    token: str,
    org_id: str = "",
    timeout_ms: int = 15_000,
) -> SyncResult:
    """Push ProseMirror JSON to the 8090 collaborative editor.

    Args:
        project_id: 8090 project UUID.
        doc_id: Target document/blueprint UUID.
        doc_type: ``"requirement"`` or ``"blueprint"``.
        pm_json: ProseMirror document as a dict.
        token: Valid Cognito access token (JWT).
        org_id: Organization UUID (optional, sent as query param).
        timeout_ms: Max time to wait for sync in milliseconds.

    Returns:
        A :class:`SyncResult` indicating success or failure.
        Failure is *non-fatal* -- the REST write already persisted
        the content to the document store.
    """
    from yjs_sync import push_content_sync

    start = time.monotonic()
    timeout_s = timeout_ms / 1000

    try:
        result = push_content_sync(
            project_id=project_id,
            document_id=doc_id,
            org_id=org_id,
            token=token,
            pm_doc=pm_json,
            doc_type=doc_type,
            timeout=timeout_s,
        )
        elapsed = time.monotonic() - start

        if result["success"]:
            logger.info(
                "Collab sync OK for %s %s (%.1fs, %d nodes)",
                doc_type,
                doc_id,
                elapsed,
                result.get("nodes", 0),
            )
            return SyncResult(success=True, duration_seconds=elapsed)

        logger.warning(
            "Collab sync failed for %s %s: %s",
            doc_type,
            doc_id,
            result.get("detail", "unknown"),
        )
        return SyncResult(
            success=False,
            detail=result.get("detail", "unknown error"),
            duration_seconds=elapsed,
        )
    except Exception as exc:
        elapsed = time.monotonic() - start
        logger.warning(
            "Collab sync error for %s %s: %s",
            doc_type,
            doc_id,
            exc,
        )
        return SyncResult(
            success=False,
            detail=str(exc),
            duration_seconds=elapsed,
        )
