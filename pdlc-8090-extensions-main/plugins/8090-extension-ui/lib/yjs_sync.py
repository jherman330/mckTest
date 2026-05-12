"""Push content to the 8090 Refinery collaborative editor via Yjs WebSocket.

Bypasses the REST API's limitation (writes to document store only) by
connecting directly to the Yjs collaboration server and injecting content
into the live CRDT document that the TipTap editor reads from.

Algorithm (sync-delete-insert):
  1. Connect via WebSocket with Cognito JWT in sub-protocol header
  2. Sync with server to get current document state
  3. Send a delete-all update (clears existing content)
  4. Send an insert update (adds new content)
  5. Wait for server echo on both updates

Key discovery: the 8090 server silently drops combined delete+insert
updates.  They MUST be sent as two separate sync update messages.

Optional dependencies: pycrdt, websockets
  pip install pycrdt websockets
If not installed, push_content_sync() returns a failure result with
an actionable error message instead of raising ImportError.
"""

from __future__ import annotations

import atexit
import asyncio
import threading
import base64
import json
import logging
import time
from typing import Any

log = logging.getLogger(__name__)

WS_BASE = "wss://api.factory.8090.dev/ws"
SUBPROTOCOL = "sofa-ws-protocol"

# Yjs message type bytes
MSG_SYNC = 0
MSG_AWARENESS = 1

# Yjs sync sub-type bytes
SYNC_STEP1 = 0
SYNC_STEP2 = 1
SYNC_UPDATE = 2

TOKEN_MIN_REMAINING_SECONDS = 30
RETRY_DELAY_SECONDS = 2

# Grace period after sending the final Yjs update, giving the collaboration
# server time to propagate the CRDT state to all connected editor clients
# before we close the WebSocket.
_POST_PUSH_SETTLE_S = 1.0


def _check_deps() -> str | None:
    """Return an error message if pycrdt/websockets are missing, else None."""
    try:
        import pycrdt  # noqa: F401
    except ImportError:
        return "pycrdt not installed (pip install pycrdt)"
    try:
        import websockets  # noqa: F401
    except ImportError:
        return "websockets not installed (pip install websockets)"
    return None


def _check_token_expiry(token: str) -> str | None:
    """Return error if token expires within TOKEN_MIN_REMAINING_SECONDS."""
    try:
        from jwt_utils import token_expiry_epoch

        exp = token_expiry_epoch(token)
        if exp is None:
            return None
        remaining = exp - time.time()
        if remaining < TOKEN_MIN_REMAINING_SECONDS:
            return f"Token expires in {remaining:.0f}s (<{TOKEN_MIN_REMAINING_SECONDS}s minimum)"
        return None
    except Exception:
        log.debug("jwt_utils import failed, token expiry check disabled")
        return None


# ── Varuint encoding (lib0 format) ────────────────────────────────────


def _encode_varuint(n: int) -> bytes:
    buf = bytearray()
    while n > 0x7F:
        buf.append(0x80 | (n & 0x7F))
        n >>= 7
    buf.append(n & 0x7F)
    return bytes(buf)


def _decode_varuint(data: bytes, offset: int = 0) -> tuple[int, int]:
    result = 0
    shift = 0
    while True:
        if offset >= len(data):
            raise ValueError("truncated varuint")
        if shift > 35:
            raise ValueError("varuint overflow")
        byte = data[offset]
        result |= (byte & 0x7F) << shift
        offset += 1
        if not (byte & 0x80):
            break
        shift += 7
    return result, offset


# ── Yjs sync message builders ─────────────────────────────────────────


def _build_sync_step1(state_vector: bytes) -> bytes:
    return (
        bytes([MSG_SYNC, SYNC_STEP1])
        + _encode_varuint(len(state_vector))
        + state_vector
    )


def _build_sync_update(update: bytes) -> bytes:
    return bytes([MSG_SYNC, SYNC_UPDATE]) + _encode_varuint(len(update)) + update


# ── Room name construction ────────────────────────────────────────────


def room_name(project_id: str, doc_id: str, doc_type: str) -> str:
    """Build the Yjs room/URL path segment for a given document type."""
    if doc_type == "blueprint":
        return f"project/{project_id}/foundry_document/{doc_id}"
    return f"project/{project_id}/requirements_document/{doc_id}"


# ── ProseMirror → Yjs XML conversion ─────────────────────────────────


def prosemirror_to_yjs(pm_doc: dict, doc: Any) -> None:
    """Convert a ProseMirror JSON document into Yjs XmlFragment nodes.

    Populates the ``"default"`` XmlFragment in *doc*.
    """
    import pycrdt

    frag = doc.get("default", type=pycrdt.XmlFragment)
    with doc.transaction():
        for i in range(len(frag.children) - 1, -1, -1):
            del frag.children[i]
        for node in pm_doc.get("content", []):
            _append_pm_node(frag, node)


def _append_pm_node(parent: Any, node: dict) -> None:
    import pycrdt

    node_type = node.get("type", "")

    if node_type == "text":
        _append_text_node(parent, node)
        return

    if node_type in ("image", "hardBreak", "horizontalRule"):
        elem = pycrdt.XmlElement(node_type)
        parent.children.append(elem)
        for key, val in node.get("attrs", {}).items():
            if val is not None:
                elem.attributes[key] = str(val)
        return

    elem = pycrdt.XmlElement(node_type)
    parent.children.append(elem)
    for key, val in node.get("attrs", {}).items():
        if val is not None:
            elem.attributes[key] = str(val)
    for child in node.get("content", []):
        _append_pm_node(elem, child)


def _append_text_node(parent: Any, node: dict) -> None:
    import pycrdt

    text_content = node.get("text", "")
    if not text_content:
        return
    text = pycrdt.XmlText(text_content)
    parent.children.append(text)
    marks = node.get("marks", [])
    if marks:
        attrs: dict[str, Any] = {}
        for mark in marks:
            mt = mark.get("type", "")
            ma = mark.get("attrs", {})
            if mt == "link":
                attrs["link"] = json.dumps(ma) if ma else ""
            elif mt in ("bold", "italic", "code", "underline", "strike"):
                attrs[mt] = True
            else:
                attrs[mt] = True
        if attrs:
            text.format(0, len(text_content), attrs)


# ── WebSocket push ────────────────────────────────────────────────────


async def push_to_yjs(
    project_id: str,
    document_id: str,
    org_id: str,
    token: str,
    pm_doc: dict,
    doc_type: str = "requirement",
    timeout: float = 20.0,
) -> dict:
    """Push ProseMirror content to the 8090 Yjs collaboration server.

    Returns a dict with ``success`` (bool), ``detail`` (str), and
    on success: ``nodes``, ``delete_bytes``, ``insert_bytes``.
    """
    import websockets

    token_err = _check_token_expiry(token)
    if token_err:
        return {"success": False, "detail": token_err}

    if not org_id:
        log.warning(
            "org_id is empty — WebSocket sync may fail. "
            "Ensure org_id is set on SoftwareFactoryClient."
        )

    encoded_token = base64.b64encode(token.encode()).decode()
    bearer_proto = f"base64.websocket.bearer.{encoded_token}"
    proto_header = f"{SUBPROTOCOL}, {bearer_proto}"

    room = room_name(project_id, document_id, doc_type)
    ws_url = f"{WS_BASE}/{room}?organization_id={org_id}"

    log.info("Connecting to Yjs WS: %s/%s", WS_BASE, room)

    try:
        async with websockets.connect(
            ws_url,
            subprotocols=[SUBPROTOCOL],
            additional_headers={"Sec-WebSocket-Protocol": proto_header},
            open_timeout=timeout,
            close_timeout=5,
        ) as ws:
            return await _sync_delete_insert(ws, pm_doc, timeout)
    except Exception as e:
        return {"success": False, "detail": f"WS error: {type(e).__name__}: {e}"}


async def _sync_delete_insert(ws: Any, pm_doc: dict, timeout: float) -> dict:
    """Sync with server, delete existing content, insert new content."""
    import pycrdt

    working = pycrdt.Doc()
    frag = working.get("default", type=pycrdt.XmlFragment)

    # Phase 1: Sync with server
    sv = working.get_state()
    await ws.send(_build_sync_step1(sv))
    log.debug("Sent sync step 1")

    synced = False
    loop = asyncio.get_running_loop()
    deadline = loop.time() + timeout
    while loop.time() < deadline:
        try:
            raw = await asyncio.wait_for(ws.recv(), timeout=3)
        except asyncio.TimeoutError:
            if synced:
                break
            continue
        data = bytes(raw)
        if len(data) < 2 or data[0] != MSG_SYNC:
            continue
        sync_sub = data[1]
        if sync_sub == SYNC_STEP1:
            update = working.get_update()
            reply = (
                bytes([MSG_SYNC, SYNC_STEP2]) + _encode_varuint(len(update)) + update
            )
            await ws.send(reply)
        elif sync_sub == SYNC_STEP2:
            ul, off = _decode_varuint(data, 2)
            working.apply_update(data[off : off + ul])
            log.info("Synced with server: %d existing nodes", len(frag.children))
            synced = True

    if not synced:
        return {"success": False, "detail": "Failed to sync with collaboration server"}

    # Phase 2: Delete all existing content
    sv_pre_delete = working.get_state()
    with working.transaction():
        for i in range(len(frag.children) - 1, -1, -1):
            del frag.children[i]

    delete_update = working.get_update(sv_pre_delete)
    await ws.send(_build_sync_update(delete_update))
    log.debug("Sent delete update (%d bytes)", len(delete_update))

    delete_echoed = await _wait_for_echo(ws, timeout=5)
    if delete_echoed:
        log.debug("Delete echoed by server")

    # Phase 3: Insert new content
    sv_pre_insert = working.get_state()
    with working.transaction():
        for node in pm_doc.get("content", []):
            _append_pm_node(frag, node)

    insert_update = working.get_update(sv_pre_insert)
    await ws.send(_build_sync_update(insert_update))
    log.info(
        "Sent insert update (%d bytes, %d nodes)",
        len(insert_update),
        len(frag.children),
    )

    insert_echoed = await _wait_for_echo(ws, timeout=5)
    if insert_echoed:
        log.info("Insert echoed by server -- content push confirmed")
    else:
        log.warning("Insert update sent but server did not echo")

    await asyncio.sleep(_POST_PUSH_SETTLE_S)

    return {
        "success": insert_echoed,
        "detail": (
            "Content pushed to Yjs collaboration server"
            if insert_echoed
            else "Update sent but not echoed by server"
        ),
        "nodes": len(frag.children),
        "delete_bytes": len(delete_update),
        "insert_bytes": len(insert_update),
    }


async def _wait_for_echo(ws: Any, timeout: float = 5) -> bool:
    """Wait for a sync update echo from the server."""
    for _ in range(5):
        try:
            raw = await asyncio.wait_for(ws.recv(), timeout=timeout)
            data = bytes(raw)
            if len(data) >= 2 and data[0] == MSG_SYNC and data[1] == SYNC_UPDATE:
                return True
        except asyncio.TimeoutError:
            return False
    return False


# ── Sync entry point (with retry) ─────────────────────────────────────


_ASYNC_EXECUTOR = None
_EXECUTOR_LOCK = threading.Lock()


def _get_executor():
    global _ASYNC_EXECUTOR
    if _ASYNC_EXECUTOR is None:
        with _EXECUTOR_LOCK:
            if _ASYNC_EXECUTOR is None:
                from concurrent.futures import ThreadPoolExecutor

                _ASYNC_EXECUTOR = ThreadPoolExecutor(max_workers=1)
                atexit.register(_ASYNC_EXECUTOR.shutdown, wait=False)
    return _ASYNC_EXECUTOR


def _run_async(coro: Any) -> Any:
    """Run an async coroutine from sync context, handling nested event loops."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    if loop is not None and loop.is_running():
        return _get_executor().submit(asyncio.run, coro).result()
    return asyncio.run(coro)


def push_content_sync(
    project_id: str,
    document_id: str,
    org_id: str,
    token: str,
    pm_doc: dict,
    doc_type: str = "requirement",
    timeout: float = 20.0,
) -> dict:
    """Synchronous wrapper for push_to_yjs with one retry on failure."""
    dep_err = _check_deps()
    if dep_err:
        return {"success": False, "detail": dep_err}

    result = _run_async(
        push_to_yjs(
            project_id,
            document_id,
            org_id,
            token,
            pm_doc,
            doc_type,
            timeout,
        )
    )
    if result["success"]:
        return result

    log.warning("First push attempt failed (%s), retrying...", result["detail"])
    time.sleep(RETRY_DELAY_SECONDS)
    return _run_async(
        push_to_yjs(
            project_id,
            document_id,
            org_id,
            token,
            pm_doc,
            doc_type,
            timeout,
        )
    )
