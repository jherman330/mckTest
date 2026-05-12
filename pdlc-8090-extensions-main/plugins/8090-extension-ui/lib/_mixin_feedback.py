from __future__ import annotations

from typing import TYPE_CHECKING

import urllib.parse

from _mixin_protocol import _MixinBase
from api_client_8090 import (
    API_BASE,
    VALIDATOR_ENDPOINT,
    VALID_FEEDBACK_TYPES,
    VALID_PRIORITIES,
)

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


# ── Auth-mode map for validator endpoints ────────────────────────────
#
# This mixin spans **two** distinct backends with different auth modes.
# Mistaking one for the other is the most common cause of 401/403 noise
# on the validator surface — the symptoms (HTTP 401 with a vague
# "unauthorized" body) look identical regardless of which token is
# wrong, so the routing intent is documented here.
#
# - ``submit_feedback`` → **Validator integration** (X-App-Key).
#   Uses ``self._request_validator(...)`` because the validator app is
#   a separate FastAPI deployment that authenticates with an
#   application API key, not the user's Cognito JWT. The validator
#   endpoint base lives in ``VALIDATOR_ENDPOINT``.
#
# - All other methods on this mixin
#   (``list_validator_actions``, ``get_validator_configuration``,
#   ``generate_feedback_tasks``, ``generate_theme_analysis``,
#   ``get_theme_analysis_status``, ``submit_internal_feedback``)
#   → **Software Factory audit/control plane** (Cognito JWT).
#   Use ``self._request(...)`` against ``API_BASE``. These endpoints
#   read or generate validator state on behalf of the authenticated
#   user; the X-App-Key would be rejected by the SF auth middleware.
#
# When adding a new validator-adjacent endpoint, decide first which
# backend serves it (UI surface vs. integration callback), then pick
# the matching ``_request*`` helper. Do not "try both" — the wrong
# choice tends to silently 401 in CI long before anyone notices.
class FeedbackMixin(_MixinBase):
    def list_validator_actions(
        self,
        project_id: str | None = None,
        *,
        identifier: str | None = None,
        sort_by: str = "timestamp",
        sort_direction: str = "desc",
        limit: int = 20,
        offset: int = 0,
    ) -> ApiResponse:
        """List validator agent actions for a project (audit log).

        Args:
            project_id: Project UUID. Defaults to the client's
                ``_project_id``.
            identifier: Filter on the agent action identifier
                (e.g. ``feedback_submission``). The live UI always
                passes this. ``None`` requests the unfiltered list,
                which the server accepts but returns a noisier
                multi-identifier audit log.
            sort_by: ``timestamp`` (default) or ``identifier``.
            sort_direction: ``desc`` (default) or ``asc``.
            limit: Page size (default 20).
            offset: Page offset (default 0).

        Returns:
            ``{data: [...], metadata: {total_count, limit, offset,
            next, previous}}``.
        """
        resolved_project_id = project_id or self._project_id
        if not resolved_project_id:
            raise ValueError("project_id is required")
        if sort_by not in {"timestamp", "identifier"}:
            raise ValueError("sort_by must be 'timestamp' or 'identifier'")
        if sort_direction not in {"asc", "desc"}:
            raise ValueError("sort_direction must be 'asc' or 'desc'")
        if limit < 1:
            raise ValueError("limit must be >= 1")
        if offset < 0:
            raise ValueError("offset must be >= 0")

        params: dict[str, str | int] = {
            "project_id": resolved_project_id,
            "sort_by": sort_by,
            "sort_direction": sort_direction,
            "limit": limit,
            "offset": offset,
        }
        if identifier is not None:
            if not identifier.strip():
                raise ValueError("identifier must be non-empty when provided")
            params["identifier"] = identifier
        qs = urllib.parse.urlencode(params)
        url = f"{API_BASE}/validator/actions?{qs}"
        return self._request("GET", url)

    def get_validator_configuration(
        self,
        project_id: str | None = None,
    ) -> ApiResponse:
        """Get validator configuration for a project."""
        resolved_project_id = project_id or self._project_id
        if not resolved_project_id:
            raise ValueError("project_id is required")
        url = f"{API_BASE}/validator/configuration/{resolved_project_id}"
        return self._request("GET", url)

    def generate_feedback_tasks(
        self,
        project_id: str | None = None,
    ) -> ApiResponse:
        """Trigger validator feedback generation job for a project."""
        resolved_project_id = project_id or self._project_id
        if not resolved_project_id:
            raise ValueError("project_id is required")
        url = f"{API_BASE}/validator/{resolved_project_id}/feedback/generate"
        return self._request("POST", url, {})

    def generate_theme_analysis(
        self,
        *,
        time_period_days: int = 30,
        include_questions: bool = True,
        include_test_filter: bool = True,
        include_spam_filter: bool = True,
        include_link_filter: bool = True,
        similarity_threshold: float = 0.8,
        min_cluster_size: int = 3,
        representative_feedback_count: int = 3,
    ) -> ApiResponse:
        """Kick off the async validator theme-analysis report.

        ``POST /validator/{pid}/feedback/generate-theme-analysis``
        starts a Celery task and returns immediately with a
        ``task_id``. Caller should then poll
        :meth:`get_theme_analysis_status` until ``status == 'ready'``.

        Args:
            time_period_days: Lookback window for feedback to cluster
                (default 30).
            include_questions: Include open-ended questions in the
                clustering (default True).
            include_test_filter: Apply the "is this a test/synthetic
                submission" filter before clustering (default True).
            include_spam_filter: Apply the spam filter (default True).
            include_link_filter: Apply the link-only-submission filter
                (default True).
            similarity_threshold: Cosine similarity cutoff for
                cluster membership in [0, 1] (default 0.8).
            min_cluster_size: Minimum members for a theme to be
                surfaced (default 3).
            representative_feedback_count: How many representative
                items to attach to each theme (default 3).

        Returns:
            ``{status, message, project_id, task_id}`` — ``status``
            is ``"started"`` on success.

        Note:
            Polling shape (``status``/``remaining_seconds``/
            ``last_analysis``) is **different** from the generic
            ``/common/tasks/status`` shape. Do NOT use
            :meth:`list_recent_task_statuses` to wait on theme
            analysis — use :meth:`get_theme_analysis_status` instead.
        """
        if not 0.0 <= similarity_threshold <= 1.0:
            raise ValueError(
                "similarity_threshold must be in [0, 1]"
            )
        if min_cluster_size < 1:
            raise ValueError("min_cluster_size must be >= 1")
        if representative_feedback_count < 1:
            raise ValueError("representative_feedback_count must be >= 1")
        if time_period_days < 1:
            raise ValueError("time_period_days must be >= 1")
        body = {
            "time_period_days": time_period_days,
            "include_questions": include_questions,
            "include_test_filter": include_test_filter,
            "include_spam_filter": include_spam_filter,
            "include_link_filter": include_link_filter,
            "similarity_threshold": similarity_threshold,
            "min_cluster_size": min_cluster_size,
            "representative_feedback_count": representative_feedback_count,
        }
        url = (
            f"{API_BASE}/validator/{self._project_id}"
            f"/feedback/generate-theme-analysis"
        )
        return self._request("POST", url, body)

    def get_theme_analysis_status(self) -> ApiResponse:
        """Poll the validator theme-analysis report status.

        ``GET /validator/{pid}/feedback/theme-analysis-status``
        returns ``{status, remaining_seconds, last_analysis}``.

        Observed values for ``status``: ``"ready"`` (idle, ok to
        kick off another generation). Other expected values that the
        live UI handles: ``"running"`` / ``"in_progress"`` /
        ``"failed"`` (these have not been confirmed end-to-end at
        capture time; treat any value other than ``"ready"`` as
        in-flight).

        Note:
            This is the dedicated theme-analysis polling surface —
            the response shape differs from
            :meth:`list_recent_task_statuses` (which uses
            ``status: PENDING|RUNNING|SUCCESS|FAILED``). Do not
            cross-wire them.
        """
        url = (
            f"{API_BASE}/validator/{self._project_id}"
            f"/feedback/theme-analysis-status"
        )
        return self._request("GET", url)

    def submit_feedback(
        self,
        description: str,
        feedback_type: str = "bug",
        priority: str = "medium",
        user_email: str | None = None,
    ) -> ApiResponse:
        """Submit feedback to the Validator module.

        Uses X-App-Key auth (no Cognito token required). The Bearer
        token from this client is NOT sent — Validator uses its own
        integration key.

        Args:
            description: Detailed description of the feedback (required,
                non-empty).
            feedback_type: One of 'bug', 'feature_request',
                'performance', 'other'. Defaults to 'bug'.
            priority: One of 'low', 'medium', 'high'. Defaults to
                'medium'.
            user_email: Optional contact email for follow-up.

        Returns:
            ApiResponse with ``feedback_id`` on success.

        Raises:
            ValueError: If description is empty or feedback_type/priority
                are invalid.
        """
        if not description or not description.strip():
            raise ValueError("Feedback description is required")
        if feedback_type not in VALID_FEEDBACK_TYPES:
            raise ValueError(
                f"Invalid feedback_type '{feedback_type}'. "
                f"Must be one of: {', '.join(sorted(VALID_FEEDBACK_TYPES))}"
            )
        if priority not in VALID_PRIORITIES:
            raise ValueError(
                f"Invalid priority '{priority}'. "
                f"Must be one of: {', '.join(sorted(VALID_PRIORITIES))}"
            )

        body: dict = {
            "description": description,
            "feedback_type": feedback_type,
            "priority": priority,
            "user_email": user_email,
        }
        return self._request_validator("POST", VALIDATOR_ENDPOINT, body)

    def submit_internal_feedback(
        self,
        content_markdown: str,
        *,
        end_user_email: str,
        module: str | None = None,
        session_id: str | None = None,
        posthog_replay_url: str | None = None,
    ) -> ApiResponse:
        """Submit internal feedback through the floating widget endpoint.

        ``POST /common/internal-feedback`` with JWT auth (the
        plugin's standard Bearer token). This is **distinct** from
        :meth:`submit_feedback` — different endpoint, different
        auth mechanism, different audience:

        - :meth:`submit_feedback` → Validator service via
          ``X-App-Key`` header. Public-facing user feedback path.
        - :meth:`submit_internal_feedback` → ``/common/internal-feedback``
          via Cognito JWT. Internal team feedback (the floating
          widget in the live UI).

        Args:
            content_markdown: Body of the feedback (the user's
                actual report). The bracket tags
                ``[Module: X]`` / ``[Session ID: ...]`` /
                ``[PostHog Replay: ...]`` are appended to this text
                **only if** the corresponding kwargs are passed.
                The server auto-derives the title from the first
                ~80 chars when ``title_source='auto'``.
            end_user_email: REQUIRED — submitter's email.
            module: Optional UI module slug; appended as
                ``[Module: <module>]``.
            session_id: Optional session id; appended as
                ``[Session ID: <session_id>]``.
            posthog_replay_url: Optional PostHog replay URL;
                appended as ``[PostHog Replay: <url>]``.

        Returns:
            ``{id, feedback_number, content_markdown,
            end_user_email, title, title_source: "auto", status:
            "to_process", created_at, updated_at,
            content_prosemirror, attachments}``.
        """
        if not content_markdown or not content_markdown.strip():
            raise ValueError("content_markdown is required")
        if not end_user_email or not end_user_email.strip():
            raise ValueError("end_user_email is required")
        body_text = content_markdown
        tag_lines: list[str] = []
        if module is not None:
            tag_lines.append(f"[Module: {module}]")
        if session_id is not None:
            tag_lines.append(f"[Session ID: {session_id}]")
        if posthog_replay_url is not None:
            tag_lines.append(f"[PostHog Replay: {posthog_replay_url}]")
        if tag_lines:
            body_text = f"{body_text}\n\n" + "\n".join(tag_lines)
        body = {
            "content_markdown": body_text,
            "end_user_email": end_user_email,
        }
        url = f"{API_BASE}/common/internal-feedback"
        return self._request("POST", url, body)
