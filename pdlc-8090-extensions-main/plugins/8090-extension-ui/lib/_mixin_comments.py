"""Comment-thread API mixin.

Comment endpoints moved from ``/foundry-old/{document_id}/comments/...``
to ``/v2/project/{project_id}/{module}/{document_id}/comments/...`` where
``module`` is one of ``requirements``, ``blueprints``, or ``work-orders``.

The legacy single-argument helpers (``get_blueprint_comment_threads``,
``create_comment_thread`` etc. with no ``module`` argument) are retained as
deprecation shims that default ``module="blueprints"`` — that was the
historical implicit assumption baked into the old URL prefix. Callers
working on requirements documents must pass ``module="requirements"``
either to the new primitives or to the new convenience methods
(``get_requirement_comment_threads``, etc.).

Server gaps confirmed by live probes against v0.35.3:

- ``PATCH/DELETE .../threads/{tid}/messages/{mid}`` both return 404.
  Per-message edit/delete is not implemented on the server, so
  ``edit_comment_message`` and ``delete_comment_message`` were removed.
- ``DELETE .../threads/{tid}`` works (204) — exposed as
  :meth:`delete_comment_thread`.
- ``PATCH .../threads/{tid}/unresolve`` works — exposed as
  :meth:`unresolve_comment_thread`.
- Flagged-comments list returns ``module`` values using the legacy names
  ``foundry``/``refinery`` even though the URL space uses
  ``blueprints``/``requirements``. Do not normalize either side; both are
  observable in the live API.
"""

from __future__ import annotations

import urllib.parse
import uuid as _uuid
from typing import TYPE_CHECKING

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


COMMENT_MODULES: tuple[str, ...] = ("requirements", "blueprints", "work-orders")


def _validate_module(module: str) -> None:
    if module not in COMMENT_MODULES:
        raise ValueError(
            f"module must be one of {COMMENT_MODULES!r}, got {module!r}"
        )


class CommentsMixin(_MixinBase):
    # -- New module-aware primitives ----------------------------------

    def get_comment_threads(
        self,
        module: str,
        document_id: str,
        *,
        is_resolved: bool | None = None,
    ) -> "ApiResponse":
        """List comment threads on a document.

        Args:
            module: ``requirements``, ``blueprints`` or ``work-orders``.
            document_id: Document UUID.
            is_resolved: Filter by resolution state. ``None`` (default)
                returns all threads; ``False`` matches the UI default
                (open threads only).
        """
        _validate_module(module)
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/{module}/{document_id}/comments/threads"
        )
        if is_resolved is not None:
            url = f"{url}?{urllib.parse.urlencode({'is_resolved': str(is_resolved).lower()})}"
        return self._request("GET", url)

    def create_comment_thread(
        self,
        document_id: str,
        content: str,
        *,
        module: str = "blueprints",
        is_flagged: bool = False,
        thread_id: str | None = None,
        mention_data: dict | None = None,
    ) -> "ApiResponse":
        """Create a comment thread on a blueprint, requirement, or work order.

        Args:
            document_id: Document UUID.
            content: First message text.
            module: ``requirements``, ``blueprints`` (default) or
                ``work-orders``. Required by the v2 URL space; defaults
                to ``blueprints`` for backward compatibility with the
                legacy single-argument call sites.
            is_flagged: Always sent on the request body (default
                ``False``); the UI POSTs this field unconditionally so
                we mirror its behavior to avoid 422 surprises.
            thread_id: Client-generated UUID. Auto-generated if omitted.
            mention_data: Optional mention payload. Shape TBD; passed
                through to the server.
        """
        _validate_module(module)
        if not content or not content.strip():
            raise ValueError("Comment content must not be empty")
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/{module}/{document_id}/comments/threads"
        )
        body = {
            "thread_id": thread_id or str(_uuid.uuid4()),
            "first_message_content": content,
            "is_flagged": is_flagged,
            "mention_data": mention_data,
        }
        return self._request("POST", url, body)

    def reply_to_comment_thread(
        self,
        document_id: str,
        thread_id: str,
        content: str,
        *,
        module: str = "blueprints",
        mention_data: dict | None = None,
    ) -> "ApiResponse":
        """Reply to an existing comment thread.

        Args:
            document_id: Document UUID.
            thread_id: Thread UUID to reply to.
            content: Reply message text.
            module: See :meth:`create_comment_thread`.
            mention_data: Optional mention payload.
        """
        _validate_module(module)
        if not content or not content.strip():
            raise ValueError("Comment content must not be empty")
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/{module}/{document_id}/comments/threads/{thread_id}/messages"
        )
        body = {"content": content, "mention_data": mention_data}
        return self._request("POST", url, body)

    def resolve_comment_thread(
        self,
        document_id: str,
        thread_id: str,
        *,
        module: str = "blueprints",
    ) -> "ApiResponse":
        """Mark a comment thread as resolved (PATCH .../resolve)."""
        return self._patch_thread_action(module, document_id, thread_id, "resolve")

    def unresolve_comment_thread(
        self,
        document_id: str,
        thread_id: str,
        *,
        module: str = "blueprints",
    ) -> "ApiResponse":
        """Re-open a resolved thread (PATCH .../unresolve)."""
        return self._patch_thread_action(module, document_id, thread_id, "unresolve")

    def flag_comment_thread(
        self,
        document_id: str,
        thread_id: str,
        *,
        module: str = "blueprints",
    ) -> "ApiResponse":
        """Flag a comment thread for review (PATCH .../flag).

        Note:
            The server currently ignores any ``flagged_category`` body
            attempt — only the boolean flag is settable through this
            endpoint. Categorized flagging appears to be agent-only.
        """
        return self._patch_thread_action(module, document_id, thread_id, "flag")

    def unflag_comment_thread(
        self,
        document_id: str,
        thread_id: str,
        *,
        module: str = "blueprints",
    ) -> "ApiResponse":
        """Remove the flag from a comment thread (PATCH .../unflag)."""
        return self._patch_thread_action(module, document_id, thread_id, "unflag")

    def delete_comment_thread(
        self,
        document_id: str,
        thread_id: str,
        *,
        module: str = "blueprints",
    ) -> "ApiResponse":
        """Delete an entire comment thread (DELETE returns 204).

        Per-message edit/delete is not supported by the server (404).
        Removing an individual message requires deleting the whole
        thread.
        """
        _validate_module(module)
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/{module}/{document_id}/comments/threads/{thread_id}"
        )
        return self._request("DELETE", url)

    def _patch_thread_action(
        self,
        module: str,
        document_id: str,
        thread_id: str,
        action: str,
    ) -> "ApiResponse":
        _validate_module(module)
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/{module}/{document_id}/comments/threads/{thread_id}/{action}"
        )
        return self._request("PATCH", url, {})

    # -- Module-typed convenience helpers ----------------------------

    def get_blueprint_comment_threads(
        self,
        blueprint_id: str,
        *,
        is_resolved: bool | None = None,
    ) -> "ApiResponse":
        """List comment threads on a blueprint document.

        Module-typed convenience wrapper around
        :meth:`get_comment_threads` with ``module="blueprints"``.
        """
        return self.get_comment_threads(
            "blueprints", blueprint_id, is_resolved=is_resolved
        )

    def get_requirement_comment_threads(
        self,
        requirements_document_id: str,
        *,
        is_resolved: bool | None = None,
    ) -> "ApiResponse":
        """List comment threads on a requirements document."""
        return self.get_comment_threads(
            "requirements", requirements_document_id, is_resolved=is_resolved
        )

    def get_work_order_comment_threads(
        self,
        work_order_id: str,
        *,
        is_resolved: bool | None = None,
    ) -> "ApiResponse":
        """List comment threads on a work order."""
        return self.get_comment_threads(
            "work-orders", work_order_id, is_resolved=is_resolved
        )

    # -- Project-wide flagged threads --------------------------------

    def list_flagged_comments(self) -> "ApiResponse":
        """List all flagged comment threads across all modules.

        Note:
            The response uses legacy module names ``foundry`` /
            ``refinery`` in the ``module`` field even though URL
            paths use ``blueprints`` / ``requirements``. Do not
            normalize either side; both are observable.
        """
        url = f"{API_BASE}/v2/project/{self._project_id}/flagged-comments"
        return self._request("GET", url)

    # -- Removed in v0.35.3 (server returns 404) ---------------------

    def edit_comment_message(self, *args, **kwargs):
        """Removed: server has no message-edit route (404).

        The v2 comments API does not implement
        ``PATCH .../threads/{tid}/messages/{mid}``. Editing an existing
        message is not supported. Delete the thread (or post a
        correction reply) instead.
        """
        raise NotImplementedError(
            "edit_comment_message has been removed: the server returns "
            "404 for message-edit requests against the v2 comments API. "
            "Post a correction reply or delete the thread instead."
        )

    def delete_comment_message(self, *args, **kwargs):
        """Removed: server has no message-delete route (404).

        Use :meth:`delete_comment_thread` to remove the entire thread.
        """
        raise NotImplementedError(
            "delete_comment_message has been removed: the server returns "
            "404 for per-message DELETE against the v2 comments API. "
            "Use delete_comment_thread to remove the whole thread."
        )
