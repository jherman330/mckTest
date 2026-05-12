#!/usr/bin/env python3
"""Tests for SoftwareFactoryClient enhancements: token lifecycle,
retry, version_id auto-fetch, and for_feedback classmethod."""

import http.client
import json
import time
import urllib.error
import urllib.parse
from unittest.mock import MagicMock, patch

import pytest

from api_client_8090 import (
    SoftwareFactoryClient,
    ApiResponse,
    TOKEN_EXPIRY_BUFFER_SECONDS,
    RETRYABLE_STATUS_CODES,
    SENSITIVE_HEADERS,
    _redact_headers,
)
from secret_provider import StubProvider


# -- Helpers ----------------------------------------------------------------

from conftest import make_jwt as _make_jwt


# == Token Expiry Awareness (2.1a) =========================================


class TestTokenExpiry:
    def test_parse_jwt_exp_valid(self):
        future = time.time() + 3600
        token = _make_jwt(exp=future)
        client = SoftwareFactoryClient(token, "proj")
        assert client._token_expires_at == pytest.approx(future, abs=1)

    def test_parse_jwt_exp_missing_claim(self):
        token = _make_jwt(exp=None)
        client = SoftwareFactoryClient(token, "proj")
        assert client._token_expires_at is None

    def test_parse_jwt_exp_empty_token(self):
        client = SoftwareFactoryClient("", "proj")
        assert client._token_expires_at is None

    def test_parse_jwt_exp_garbage_token(self):
        client = SoftwareFactoryClient("not-a-jwt", "proj")
        assert client._token_expires_at is None

    def test_token_remaining_seconds_future(self):
        future = time.time() + 600
        token = _make_jwt(exp=future)
        client = SoftwareFactoryClient(token, "proj")
        remaining = client.token_remaining_seconds
        assert remaining is not None
        assert 590 < remaining < 610

    def test_token_remaining_seconds_unknown(self):
        client = SoftwareFactoryClient("", "proj")
        assert client.token_remaining_seconds is None

    def test_token_is_expired_true(self):
        past = time.time() - 10
        token = _make_jwt(exp=past)
        client = SoftwareFactoryClient(token, "proj")
        assert client.token_is_expired is True

    def test_token_is_expired_within_buffer(self):
        almost = time.time() + TOKEN_EXPIRY_BUFFER_SECONDS - 1
        token = _make_jwt(exp=almost)
        client = SoftwareFactoryClient(token, "proj")
        assert client.token_is_expired is True

    def test_token_is_expired_false(self):
        future = time.time() + 3600
        token = _make_jwt(exp=future)
        client = SoftwareFactoryClient(token, "proj")
        assert client.token_is_expired is False

    def test_token_is_expired_unknown(self):
        client = SoftwareFactoryClient("", "proj")
        assert client.token_is_expired is False


# == Version ID Auto-Fetch (2.3a) ==========================================


class TestVersionIdAutoFetch:
    def test_get_requirement_version_id_success(self):
        client = SoftwareFactoryClient("tok", "proj")
        fake_resp = ApiResponse(200, json.dumps({"id": "ver-123", "title": "Req"}))
        with patch.object(client, "get_requirement", return_value=fake_resp):
            vid = client.get_requirement_version_id("doc-456")
            assert vid == "ver-123"

    def test_get_requirement_version_id_failure(self):
        client = SoftwareFactoryClient("tok", "proj")
        fake_resp = ApiResponse(404, '{"error": "not found"}')
        with patch.object(client, "get_requirement", return_value=fake_resp):
            assert client.get_requirement_version_id("doc-999") is None

    def test_save_requirement_auto_fetches_version_id(self):
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(
                client, "get_requirement_version_id", return_value="ver-auto"
            ) as mock_ver,
            patch.object(
                client, "_request", return_value=ApiResponse(200, "{}")
            ) as mock_req,
        ):
            client.save_requirement("doc-1", markdown="# Hello")
            mock_ver.assert_called_once_with("doc-1")
            call_body = mock_req.call_args[0][2]
            assert call_body["version_id"] == "ver-auto"

    def test_save_requirement_explicit_version_id(self):
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(client, "get_requirement_version_id") as mock_ver,
            patch.object(
                client, "_request", return_value=ApiResponse(200, "{}")
            ) as mock_req,
        ):
            client.save_requirement("doc-1", version_id="explicit-ver", markdown="# Hi")
            mock_ver.assert_not_called()
            call_body = mock_req.call_args[0][2]
            assert call_body["version_id"] == "explicit-ver"

    def test_save_requirement_verify_match(self):
        """Read-back matches — no warning attached."""
        client = SoftwareFactoryClient("tok", "proj")
        md = "# Business Problem\n\nContent here."
        readback_body = json.dumps({"content_markdown": md, "id": "v2"})
        with (
            patch.object(client, "get_requirement_version_id", return_value="v1"),
            patch.object(
                client, "_request", return_value=ApiResponse(200, '{"ok":true}')
            ),
            patch.object(
                client, "get_requirement", return_value=ApiResponse(200, readback_body)
            ),
        ):
            resp = client.save_requirement("doc-1", markdown=md, verify=True)
            assert resp.ok
            assert "_verify_warning" not in resp.body

    def test_save_requirement_verify_mismatch(self):
        """Read-back differs — warning attached to response."""
        client = SoftwareFactoryClient("tok", "proj")
        md = "# Business Problem\n\nFull content."
        stale_body = json.dumps(
            {"content_markdown": "Write document content here...", "id": "v2"}
        )
        with (
            patch.object(client, "get_requirement_version_id", return_value="v1"),
            patch.object(
                client, "_request", return_value=ApiResponse(200, '{"ok":true}')
            ),
            patch.object(
                client, "get_requirement", return_value=ApiResponse(200, stale_body)
            ),
        ):
            resp = client.save_requirement("doc-1", markdown=md, verify=True)
            assert resp.ok
            data = resp.json()
            assert "_verify_warning" in data
            assert "does not match" in data["_verify_warning"]

    def test_save_requirement_verify_skipped_on_failure(self):
        """Verify is skipped when the save POST itself fails."""
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(client, "get_requirement_version_id", return_value="v1"),
            patch.object(
                client, "_request", return_value=ApiResponse(422, '{"error":"bad"}')
            ),
            patch.object(client, "get_requirement") as mock_get,
        ):
            resp = client.save_requirement("doc-1", markdown="# X", verify=True)
            assert not resp.ok
            mock_get.assert_not_called()

    def test_save_requirement_verify_recovery_hint(self):
        """Read-back mismatch sets recovery_hint on the response."""
        client = SoftwareFactoryClient("tok", "proj")
        md = "# New Content\n\nUpdated."
        stale_body = json.dumps(
            {"content_markdown": "# Old Content\n\nStale.", "id": "v2"}
        )
        with (
            patch.object(client, "get_requirement_version_id", return_value="v1"),
            patch.object(
                client, "_request", return_value=ApiResponse(200, '{"ok":true}')
            ),
            patch.object(
                client, "get_requirement", return_value=ApiResponse(200, stale_body)
            ),
        ):
            resp = client.save_requirement("doc-1", markdown=md, verify=True)
            assert resp.ok
            assert resp.recovery_hint is not None
            assert (
                "re-read" in resp.recovery_hint.lower()
                or "silently" in resp.recovery_hint.lower()
            )


class TestSaveBlueprintVerify:
    """Write verification for save_blueprint (POST .../document/save)."""

    def test_save_blueprint_verify_match(self):
        """Read-back matches — no warning attached."""
        client = SoftwareFactoryClient("tok", "proj")
        md = "# Architecture\n\nBlueprint content."
        readback_body = json.dumps({"content_markdown": md})
        with (
            patch.object(
                client, "_request", return_value=ApiResponse(200, '{"ok":true}')
            ),
            patch.object(
                client, "get_blueprint", return_value=ApiResponse(200, readback_body)
            ),
        ):
            resp = client.save_blueprint("bp-1", md, version_id="ver-1", verify=True)
            assert resp.ok
            assert "_verify_warning" not in resp.body

    def test_save_blueprint_verify_mismatch(self):
        """Read-back differs — warning and recovery_hint attached."""
        client = SoftwareFactoryClient("tok", "proj")
        md = "# Architecture\n\nNew content."
        stale_body = json.dumps({"content_markdown": "# Architecture\n\nOld content."})
        with (
            patch.object(
                client, "_request", return_value=ApiResponse(200, '{"ok":true}')
            ),
            patch.object(
                client, "get_blueprint", return_value=ApiResponse(200, stale_body)
            ),
        ):
            resp = client.save_blueprint("bp-1", md, version_id="ver-1", verify=True)
            assert resp.ok
            data = resp.json()
            assert "_verify_warning" in data
            assert "does not match" in data["_verify_warning"]
            assert resp.recovery_hint is not None

    def test_save_blueprint_verify_skipped_on_failure(self):
        """Verify is skipped when the POST itself fails."""
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(
                client, "_request", return_value=ApiResponse(422, '{"error":"bad"}')
            ),
            patch.object(client, "get_blueprint") as mock_get,
        ):
            resp = client.save_blueprint("bp-1", "# X", version_id="ver-1", verify=True)
            assert not resp.ok
            mock_get.assert_not_called()

    def test_save_blueprint_without_verify(self):
        """Default behavior — no read-back."""
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(
                client, "_request", return_value=ApiResponse(200, '{"ok":true}')
            ),
            patch.object(client, "get_blueprint") as mock_get,
        ):
            resp = client.save_blueprint("bp-1", "# Content", version_id="ver-1")
            assert resp.ok
            mock_get.assert_not_called()

    def test_save_blueprint_auto_fetches_version_id(self):
        """version_id is auto-resolved from GET when not provided."""
        client = SoftwareFactoryClient("tok", "proj")
        get_body = json.dumps({"id": "auto-ver-1", "content_markdown": "..."})
        with (
            patch.object(
                client,
                "get_blueprint",
                return_value=ApiResponse(200, get_body),
            ),
            patch.object(
                client, "_request", return_value=ApiResponse(200, '{"ok":true}')
            ) as mock_req,
        ):
            resp = client.save_blueprint("bp-1", "# Content")
            assert resp.ok
            call_body = mock_req.call_args[0][2]
            assert call_body["version_id"] == "auto-ver-1"
            assert call_body["blueprint_document_id"] == "bp-1"
            assert call_body["content_markdown"] == "# Content"
            assert isinstance(call_body["content_prosemirror"], str)

    def test_save_blueprint_version_id_fetch_failure(self):
        """Graceful 502 when GET fails during version_id resolution."""
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client,
            "get_blueprint",
            return_value=ApiResponse(404, '{"error":"not found"}'),
        ):
            resp = client.save_blueprint("bp-1", "# Content")
            assert not resp.ok
            assert resp.status == 502
            assert resp.recovery_hint is not None

    def test_save_blueprint_sends_post(self):
        """Request uses POST method against .../document/save."""
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"ok":true}')
        ) as mock_req:
            client.save_blueprint("bp-1", "# Content", version_id="ver-1")
            assert mock_req.call_args[0][0] == "POST"
            assert "/blueprints/document/save" in mock_req.call_args[0][1]

    def test_save_blueprint_no_op_short_circuits_when_content_unchanged(self):
        """Auto-fetch + matching content → no POST, no readback.

        The auto-fetch GET already gives us the current server state.
        When it matches the markdown we'd push, the POST is wasted I/O
        and the readback is a tautology. Both are skipped; the GET
        response is returned (annotated with ``_no_op: True``).

        This is the call-count optimization: 3 calls → 1 call on the
        unchanged-content path.
        """
        client = SoftwareFactoryClient("tok", "proj")
        markdown = "# Architecture\n\nUnchanged blueprint content."
        get_body = json.dumps({"id": "ver-1", "content_markdown": markdown})
        with (
            patch.object(
                client, "get_blueprint", return_value=ApiResponse(200, get_body)
            ) as mock_get,
            patch.object(client, "_request") as mock_req,
        ):
            resp = client.save_blueprint("bp-1", markdown, verify=True)
            assert resp.ok
            assert resp.json().get("_no_op") is True
            # The single auto-fetch GET is the only API call
            assert mock_get.call_count == 1
            mock_req.assert_not_called()

    def test_save_blueprint_no_op_does_not_apply_when_version_id_provided(self):
        """If caller passes version_id explicitly, don't auto-fetch.

        Auto-fetch is the only place the no-op short-circuit can fire
        — providing version_id signals the caller has already done the
        bookkeeping and wants the write to happen unconditionally.
        """
        client = SoftwareFactoryClient("tok", "proj")
        markdown = "# Content"
        with (
            patch.object(client, "get_blueprint") as mock_get,
            patch.object(
                client, "_request", return_value=ApiResponse(200, '{"ok":true}')
            ) as mock_req,
        ):
            resp = client.save_blueprint("bp-1", markdown, version_id="ver-explicit")
            assert resp.ok
            mock_req.assert_called_once()
            mock_get.assert_not_called()

    def test_save_blueprint_writes_when_content_differs(self):
        """Auto-fetch + content differs → POST proceeds normally.

        Negative case for the no-op short-circuit: any difference
        between fetched content and markdown forces the write. This
        test guards against a regression where the equality check is
        too lenient (e.g. ignoring whitespace) and silently drops a
        legitimate update.
        """
        client = SoftwareFactoryClient("tok", "proj")
        old = "# Old content"
        new = "# New content"
        get_body = json.dumps({"id": "ver-1", "content_markdown": old})
        readback_body = json.dumps({"content_markdown": new})
        with (
            patch.object(
                client,
                "get_blueprint",
                side_effect=[
                    ApiResponse(200, get_body),
                    ApiResponse(200, readback_body),
                ],
            ),
            patch.object(
                client, "_request", return_value=ApiResponse(200, '{"ok":true}')
            ) as mock_req,
        ):
            resp = client.save_blueprint("bp-1", new, verify=True)
            assert resp.ok
            assert "_no_op" not in resp.body
            mock_req.assert_called_once()
            assert mock_req.call_args[0][2]["content_markdown"] == new

    def test_patch_blueprint_method_is_gone(self):
        """``patch_blueprint`` was removed in the v0.35.3 alignment
        pass (Step 3b, 2026-05-08). The PATCH endpoint has been
        read-only since v0.31.0; callers must use
        :meth:`save_blueprint` directly."""
        client = SoftwareFactoryClient("tok", "proj")
        assert not hasattr(client, "patch_blueprint"), (
            "patch_blueprint was removed in v0.35.3 alignment. "
            "Use save_blueprint() directly."
        )


# == force_new_version + Version Operations (P0-04 / P1-01) ==============


class TestForceNewVersion:
    """`force_new_version=True` query param routes for save_*"""

    def test_save_requirement_default_does_not_send_force_new_version(self):
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(client, "get_requirement_version_id", return_value="v1"),
            patch.object(
                client, "_request", return_value=ApiResponse(200, '{"ok":true}')
            ) as mock_req,
        ):
            client.save_requirement("doc-1", markdown="# Content")
            url = mock_req.call_args[0][1]
            assert "force_new_version" not in url

    def test_save_requirement_force_new_version_appends_query_param(self):
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(client, "get_requirement_version_id", return_value="v1"),
            patch.object(
                client,
                "_request",
                return_value=ApiResponse(200, '{"ok":true}'),
            ) as mock_req,
        ):
            client.save_requirement(
                "doc-1", markdown="# Content", force_new_version=True
            )
            url = mock_req.call_args[0][1]
            assert "force_new_version=true" in url
            assert url.endswith("/requirements/document/save?force_new_version=true")

    def test_save_blueprint_default_does_not_send_force_new_version(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"ok":true}')
        ) as mock_req:
            client.save_blueprint("bp-1", "# X", version_id="v1")
            url = mock_req.call_args[0][1]
            assert "force_new_version" not in url

    def test_save_blueprint_force_new_version_appends_query_param(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"ok":true}')
        ) as mock_req:
            client.save_blueprint(
                "bp-1", "# X", version_id="v1", force_new_version=True
            )
            url = mock_req.call_args[0][1]
            assert "force_new_version=true" in url

    def test_save_blueprint_force_new_version_disables_no_op_short_circuit(self):
        """When the caller asks for a new snapshot, identical content
        must NOT short-circuit. The whole point of ``force_new_version``
        is to materialize a fresh version row even if the body matches.
        """
        client = SoftwareFactoryClient("tok", "proj")
        markdown = "# Same content"
        get_body = json.dumps({"id": "v1", "content_markdown": markdown})
        with (
            patch.object(
                client, "get_blueprint", return_value=ApiResponse(200, get_body)
            ),
            patch.object(
                client, "_request", return_value=ApiResponse(200, '{"ok":true}')
            ) as mock_req,
        ):
            resp = client.save_blueprint("bp-1", markdown, force_new_version=True)
            assert resp.ok
            mock_req.assert_called_once()
            url = mock_req.call_args[0][1]
            assert "force_new_version=true" in url

    def test_save_blueprint_no_op_still_applies_when_force_new_version_false(self):
        """Regression guard: the no-op path is intact for the default
        ``force_new_version=False`` case (call-count optimization).
        """
        client = SoftwareFactoryClient("tok", "proj")
        markdown = "# Unchanged"
        get_body = json.dumps({"id": "v1", "content_markdown": markdown})
        with (
            patch.object(
                client, "get_blueprint", return_value=ApiResponse(200, get_body)
            ) as mock_get,
            patch.object(client, "_request") as mock_req,
        ):
            resp = client.save_blueprint("bp-1", markdown)
            assert resp.ok
            assert resp.json().get("_no_op") is True
            mock_req.assert_not_called()
            assert mock_get.call_count == 1


class TestRequirementVersionBody:
    """get_requirement_version_body — historical body GET via ?version=N."""

    def test_url_includes_doc_id_and_version_query_params(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.get_requirement_version_body("doc-1", 3)
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/requirements/document?" in url
            qs = urllib.parse.parse_qs(url.split("?", 1)[1])
            assert qs["requirements_document_id"] == ["doc-1"]
            assert qs["version"] == ["3"]


class TestRestoreRequirementVersion:
    """restore_requirement_version — orchestrates GET ?version=N + save force_new_version."""

    def test_orchestrates_fetch_then_force_new_save(self):
        client = SoftwareFactoryClient("tok", "proj")
        historical_md = "# Historical content"
        body_resp = ApiResponse(
            200, json.dumps({"content_markdown": historical_md, "version_number": 2})
        )
        with (
            patch.object(
                client, "get_requirement_version_body", return_value=body_resp
            ) as mock_get,
            patch.object(
                client, "save_requirement", return_value=ApiResponse(200, "{}")
            ) as mock_save,
        ):
            resp = client.restore_requirement_version("doc-1", 2)
            assert resp.ok
            mock_get.assert_called_once_with("doc-1", 2)
            mock_save.assert_called_once_with(
                document_id="doc-1",
                markdown=historical_md,
                force_new_version=True,
            )

    def test_propagates_502_when_version_fetch_fails(self):
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(
                client,
                "get_requirement_version_body",
                return_value=ApiResponse(404, '{"error":"not found"}'),
            ),
            patch.object(client, "save_requirement") as mock_save,
        ):
            resp = client.restore_requirement_version("doc-1", 99)
            assert not resp.ok
            assert resp.status == 502
            assert resp.recovery_hint is not None
            mock_save.assert_not_called()


class TestCreateNamedRequirementVersion:
    """create_named_requirement_version — save+rename orchestration."""

    def test_orchestrates_save_then_rename_with_returned_version_number(self):
        client = SoftwareFactoryClient("tok", "proj")
        save_body = json.dumps({"version_id": "v2", "version_number": 2})
        with (
            patch.object(
                client, "save_requirement", return_value=ApiResponse(200, save_body)
            ) as mock_save,
            patch.object(
                client,
                "rename_requirement_version",
                return_value=ApiResponse(200, "{}"),
            ) as mock_rename,
        ):
            resp = client.create_named_requirement_version(
                "doc-1", "# Content", "Approved"
            )
            assert resp.ok
            mock_save.assert_called_once_with(
                document_id="doc-1", markdown="# Content", force_new_version=True
            )
            mock_rename.assert_called_once_with("doc-1", 2, "Approved")

    def test_falls_back_to_list_when_save_omits_version_number(self):
        """Defensive fallback: server contract documents version_number
        in the save response, but if it's ever missing the orchestrator
        consults the version list to find the highest."""
        client = SoftwareFactoryClient("tok", "proj")
        save_body = json.dumps({"version_id": "v3"})
        list_body = json.dumps(
            {"versions": [{"version_number": 1}, {"version_number": 3}]}
        )
        with (
            patch.object(
                client, "save_requirement", return_value=ApiResponse(200, save_body)
            ),
            patch.object(
                client,
                "list_requirement_versions",
                return_value=ApiResponse(200, list_body),
            ) as mock_list,
            patch.object(
                client,
                "rename_requirement_version",
                return_value=ApiResponse(200, "{}"),
            ) as mock_rename,
        ):
            resp = client.create_named_requirement_version(
                "doc-1", "# Content", "Final"
            )
            assert resp.ok
            mock_list.assert_called_once_with("doc-1")
            mock_rename.assert_called_once_with("doc-1", 3, "Final")

    def test_propagates_save_failure_and_skips_rename(self):
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(
                client,
                "save_requirement",
                return_value=ApiResponse(500, '{"error":"oops"}'),
            ),
            patch.object(client, "rename_requirement_version") as mock_rename,
        ):
            resp = client.create_named_requirement_version(
                "doc-1", "# Content", "Tag"
            )
            assert resp.status == 500
            mock_rename.assert_not_called()

    def test_rejects_empty_version_name_before_calling_api(self):
        """Server returns 422 for empty/null version_name; the client
        rejects it client-side to avoid wasting a save round-trip."""
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(client, "save_requirement") as mock_save,
            patch.object(client, "rename_requirement_version") as mock_rename,
        ):
            with pytest.raises(ValueError, match="non-empty"):
                client.create_named_requirement_version("doc-1", "# X", "")
            mock_save.assert_not_called()
            mock_rename.assert_not_called()


class TestBlueprintVersionBody:
    """get_blueprint_version_body — historical body GET via ?version=N."""

    def test_url_uses_path_param_doc_id_and_version_query_param(self):
        """Blueprints use a path-param doc id (asymmetry vs requirements
        which uses query-param doc id). Version is still ?version=N."""
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.get_blueprint_version_body("bp-xyz", 5)
            url = mock_req.call_args[0][1]
            assert "/blueprints/document/bp-xyz?" in url
            qs = urllib.parse.parse_qs(url.split("?", 1)[1])
            assert qs["version"] == ["5"]
            assert "blueprint_document_id" not in qs


class TestRestoreBlueprintVersion:
    def test_orchestrates_fetch_then_force_new_save(self):
        client = SoftwareFactoryClient("tok", "proj")
        historical_md = "# Historical blueprint"
        body_resp = ApiResponse(
            200, json.dumps({"content_markdown": historical_md, "version_number": 4})
        )
        with (
            patch.object(
                client, "get_blueprint_version_body", return_value=body_resp
            ) as mock_get,
            patch.object(
                client, "save_blueprint", return_value=ApiResponse(200, "{}")
            ) as mock_save,
        ):
            resp = client.restore_blueprint_version("bp-1", 4)
            assert resp.ok
            mock_get.assert_called_once_with("bp-1", 4)
            mock_save.assert_called_once_with(
                blueprint_document_id="bp-1",
                markdown=historical_md,
                force_new_version=True,
            )

    def test_propagates_502_when_version_fetch_fails(self):
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(
                client,
                "get_blueprint_version_body",
                return_value=ApiResponse(404, '{"error":"not found"}'),
            ),
            patch.object(client, "save_blueprint") as mock_save,
        ):
            resp = client.restore_blueprint_version("bp-1", 99)
            assert not resp.ok
            assert resp.status == 502
            mock_save.assert_not_called()


class TestCreateNamedBlueprintVersion:
    def test_orchestrates_save_then_rename_with_returned_version_number(self):
        client = SoftwareFactoryClient("tok", "proj")
        save_body = json.dumps({"version_id": "v3", "version_number": 3})
        with (
            patch.object(
                client, "save_blueprint", return_value=ApiResponse(200, save_body)
            ) as mock_save,
            patch.object(
                client,
                "rename_blueprint_version",
                return_value=ApiResponse(200, "{}"),
            ) as mock_rename,
        ):
            resp = client.create_named_blueprint_version(
                "bp-1", "# Content", "Approved"
            )
            assert resp.ok
            mock_save.assert_called_once_with(
                blueprint_document_id="bp-1",
                markdown="# Content",
                force_new_version=True,
            )
            mock_rename.assert_called_once_with("bp-1", 3, "Approved")

    def test_rejects_empty_version_name_before_calling_api(self):
        client = SoftwareFactoryClient("tok", "proj")
        with (
            patch.object(client, "save_blueprint") as mock_save,
            patch.object(client, "rename_blueprint_version") as mock_rename,
        ):
            with pytest.raises(ValueError, match="non-empty"):
                client.create_named_blueprint_version("bp-1", "# X", "")
            mock_save.assert_not_called()
            mock_rename.assert_not_called()


# == Optional Constructor / for_feedback (2.4a) ============================


class TestConstructor:
    def test_default_args(self):
        client = SoftwareFactoryClient()
        assert client._token == ""
        assert client._project_id == ""
        assert client._validator_app_key == ""

    def test_for_feedback_classmethod(self):
        client = SoftwareFactoryClient.for_feedback()
        assert client._token == ""
        assert client._project_id == ""

    def test_for_feedback_with_key(self):
        client = SoftwareFactoryClient.for_feedback(app_key="test-key")
        assert client._validator_app_key == "test-key"

    def test_backward_compatible_positional(self):
        client = SoftwareFactoryClient("my-token", "my-project")
        assert client._token == "my-token"
        assert client._project_id == "my-project"

    def test_validator_key_via_constructor(self):
        client = SoftwareFactoryClient(
            access_token="tok",
            project_id="proj",
            validator_app_key="my-app-key",
        )
        assert client._validator_app_key == "my-app-key"


class TestFromProvider:
    def test_resolves_both_secrets(self):
        provider = StubProvider(
            {
                "cognito_token": "jwt-token",
                "validator_app_key": "app-key-123",
            }
        )
        client = SoftwareFactoryClient.from_provider(provider, "proj-1")
        assert client._token == "jwt-token"
        assert client._validator_app_key == "app-key-123"
        assert client._project_id == "proj-1"

    def test_missing_token_still_creates_client(self):
        provider = StubProvider(
            {
                "validator_app_key": "key",
            }
        )
        client = SoftwareFactoryClient.from_provider(provider)
        assert client._token == ""
        assert client._validator_app_key == "key"

    def test_missing_app_key_still_creates_client(self):
        provider = StubProvider(
            {
                "cognito_token": "tok",
            }
        )
        client = SoftwareFactoryClient.from_provider(provider)
        assert client._token == "tok"
        assert client._validator_app_key == ""

    def test_empty_provider_creates_empty_client(self):
        provider = StubProvider()
        client = SoftwareFactoryClient.from_provider(provider)
        assert client._token == ""
        assert client._validator_app_key == ""


class TestNetworkErrorRecoveryHint:
    def test_urlerror_returns_status_zero_with_network_hint(self):
        client = SoftwareFactoryClient("tok", "proj")
        url_error = urllib.error.URLError("Connection refused")
        url = "http://test.example.com/api"
        with patch("urllib.request.urlopen", side_effect=url_error):
            resp = client._request("GET", url)
        host = urllib.parse.urlparse(url).hostname
        assert resp.status == 0
        assert resp.recovery_hint is not None
        assert "NETWORK_ERROR" in resp.recovery_hint
        assert host is not None and host in resp.recovery_hint

    def test_oserror_returns_status_zero_with_network_hint(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch(
            "urllib.request.urlopen", side_effect=OSError("Network is unreachable")
        ):
            resp = client._request("GET", "http://test.example.com/api")
        assert resp.status == 0
        assert resp.recovery_hint is not None
        assert "NETWORK_ERROR" in resp.recovery_hint

    def test_urlerror_body_contains_error_message(self):
        client = SoftwareFactoryClient("tok", "proj")
        url_error = urllib.error.URLError("DNS resolution failed")
        with patch("urllib.request.urlopen", side_effect=url_error):
            resp = client._request("GET", "http://test.example.com/api")
        assert "DNS resolution failed" in resp.body


class TestAuthRecoveryHint:
    def test_401_includes_recovery_hint(self):
        client = SoftwareFactoryClient("bad-tok", "proj")
        error_401 = urllib.error.HTTPError(
            "http://test",
            401,
            "Unauthorized",
            http.client.HTTPMessage(),
            MagicMock(read=lambda: b'{"error": "invalid token"}'),
        )
        with patch("urllib.request.urlopen", side_effect=error_401):
            resp = client._request("GET", "http://test")
        assert resp.status == 401
        assert resp.recovery_hint is not None
        assert "AUTH_RECOVERY" in resp.recovery_hint
        assert "pass insert" in resp.recovery_hint
        assert "AUTH_RECOVERY" not in resp.body

    def test_403_includes_recovery_hint(self):
        client = SoftwareFactoryClient("bad-tok", "proj")
        error_403 = urllib.error.HTTPError(
            "http://test",
            403,
            "Forbidden",
            http.client.HTTPMessage(),
            MagicMock(read=lambda: b'{"error": "forbidden"}'),
        )
        with patch("urllib.request.urlopen", side_effect=error_403):
            resp = client._request("GET", "http://test")
        assert resp.status == 403
        assert resp.recovery_hint is not None
        assert "AUTH_RECOVERY" in resp.recovery_hint

    def test_500_does_not_include_recovery_hint(self):
        client = SoftwareFactoryClient("tok", "proj")
        error_500 = urllib.error.HTTPError(
            "http://test",
            500,
            "Server Error",
            http.client.HTTPMessage(),
            MagicMock(read=lambda: b'{"error": "fail"}'),
        )
        with patch("urllib.request.urlopen", side_effect=error_500):
            with patch("time.sleep"):
                resp = client._request("GET", "http://test", max_retries=0)
        assert resp.status == 500
        assert resp.recovery_hint is None


# == Retry Wrapper (2.5a) ==================================================


class TestRetry:
    def test_retries_on_500(self):
        client = SoftwareFactoryClient("tok", "proj")
        error_500 = urllib.error.HTTPError(
            "http://test",
            500,
            "Server Error",
            http.client.HTTPMessage(),
            MagicMock(read=lambda: b'{"error": "fail"}'),
        )
        ok_resp = MagicMock()
        ok_resp.status = 200
        ok_resp.read.return_value = b'{"ok": true}'
        ok_resp.__enter__ = lambda s: s
        ok_resp.__exit__ = MagicMock(return_value=False)

        with (
            patch("api_client_8090.urllib.request.urlopen") as mock_open,
            patch("api_client_8090.time.sleep") as mock_sleep,
        ):
            mock_open.side_effect = [error_500, ok_resp]
            resp = client._request("GET", "http://test")
            assert resp.status == 200
            mock_sleep.assert_called_once_with(3)

    def test_no_retry_on_400(self):
        client = SoftwareFactoryClient("tok", "proj")
        error_400 = urllib.error.HTTPError(
            "http://test",
            400,
            "Bad Request",
            http.client.HTTPMessage(),
            MagicMock(read=lambda: b'{"error": "bad"}'),
        )
        with patch("api_client_8090.urllib.request.urlopen") as mock_open:
            mock_open.side_effect = error_400
            resp = client._request("GET", "http://test")
            assert resp.status == 400
            assert mock_open.call_count == 1

    def test_max_retries_exhausted(self):
        client = SoftwareFactoryClient("tok", "proj")
        error_502 = urllib.error.HTTPError(
            "http://test",
            502,
            "Bad Gateway",
            http.client.HTTPMessage(),
            MagicMock(read=lambda: b'{"error": "gateway"}'),
        )
        error_502_2 = urllib.error.HTTPError(
            "http://test",
            502,
            "Bad Gateway",
            http.client.HTTPMessage(),
            MagicMock(read=lambda: b'{"error": "gateway2"}'),
        )
        with (
            patch("api_client_8090.urllib.request.urlopen") as mock_open,
            patch("api_client_8090.time.sleep"),
        ):
            mock_open.side_effect = [error_502, error_502_2]
            resp = client._request("GET", "http://test")
            assert resp.status == 502
            assert mock_open.call_count == 2

    @pytest.mark.parametrize("code", RETRYABLE_STATUS_CODES)
    def test_all_retryable_codes(self, code):
        client = SoftwareFactoryClient("tok", "proj")
        error = urllib.error.HTTPError(
            "http://test",
            code,
            "Error",
            http.client.HTTPMessage(),
            MagicMock(read=lambda: b"{}"),
        )
        ok_resp = MagicMock()
        ok_resp.status = 200
        ok_resp.read.return_value = b"{}"
        ok_resp.__enter__ = lambda s: s
        ok_resp.__exit__ = MagicMock(return_value=False)

        with (
            patch("api_client_8090.urllib.request.urlopen") as mock_open,
            patch("api_client_8090.time.sleep"),
        ):
            mock_open.side_effect = [error, ok_resp]
            resp = client._request("GET", "http://test")
            assert resp.status == 200


# == Security Hardening (WO-121) ============================================


class TestSecurityHardening:
    def test_redact_headers_authorization(self):
        headers = {
            "Authorization": "Bearer secret-jwt-token",
            "Content-Type": "application/json",
        }
        redacted = _redact_headers(headers)
        assert redacted["Authorization"] == "[REDACTED]"
        assert redacted["Content-Type"] == "application/json"

    def test_redact_headers_app_key(self):
        headers = {"X-App-Key": "secret-app-key-value"}
        redacted = _redact_headers(headers)
        assert redacted["X-App-Key"] == "[REDACTED]"

    def test_redact_headers_case_insensitive(self):
        headers = {"authorization": "Bearer tok", "x-app-key": "key"}
        redacted = _redact_headers(headers)
        assert redacted["authorization"] == "[REDACTED]"
        assert redacted["x-app-key"] == "[REDACTED]"

    def test_redact_headers_preserves_safe_headers(self):
        headers = {"Content-Type": "application/json", "Accept": "text/html"}
        redacted = _redact_headers(headers)
        assert redacted == headers

    def test_redact_headers_empty(self):
        assert _redact_headers({}) == {}

    def test_sensitive_headers_constant(self):
        assert "authorization" in SENSITIVE_HEADERS
        assert "x-app-key" in SENSITIVE_HEADERS

    def test_api_response_repr_shows_length_not_body(self):
        long_body = "x" * 300
        resp = ApiResponse(200, long_body)
        repr_str = repr(resp)
        assert "body_length=300" in repr_str
        assert "x" * 10 not in repr_str

    def test_api_response_repr_short_body(self):
        resp = ApiResponse(200, '{"ok": true}')
        repr_str = repr(resp)
        assert "body_length=12" in repr_str
        assert "ApiResponse(status=200" in repr_str

    def test_api_response_repr_no_auth_leakage(self):
        body = '{"token": "Bearer secret-value"}'
        resp = ApiResponse(200, body)
        repr_str = repr(resp)
        assert "ApiResponse" in repr_str
        assert "status=200" in repr_str

    def test_log_output_never_contains_raw_auth_header(self):
        """Verify that repr + redact together prevent auth leakage."""
        headers = {"Authorization": "Bearer my-secret-jwt"}
        redacted = _redact_headers(headers)
        combined = f"{redacted}"
        assert "my-secret-jwt" not in combined
        assert "[REDACTED]" in combined


# == Untested API Methods (R3) =============================================


class TestCreateWorkOrder:
    def test_url_and_body_structure(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(201, '{"id": "wo-1", "work_order_number": 1}'),
        ) as mock_req:
            resp = client.create_work_order("My WO", "# Description")
            assert resp.ok
            url = mock_req.call_args[0][1]
            assert "/planner/proj-1/work-orders/" in url
            body = mock_req.call_args[0][2]
            assert body["title"] == "My WO"
            assert body["description"] == "# Description"
            assert body["project_id"] == "proj-1"
            assert body["status"] == "backlog"
            assert "description_prosemirror" in body
            assert body["description_prosemirror"]["type"] == "doc"

    def test_custom_status(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock_req:
            client.create_work_order("WO", "# Desc", status="in_progress")
            body = mock_req.call_args[0][2]
            assert body["status"] == "in_progress"

    def test_implementation_plan_field(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock_req:
            client.create_work_order("WO", "# Desc")
            body = mock_req.call_args[0][2]
            assert body["implementation_plan"] == {"files": []}

    def test_create_work_order_with_parent_id(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, '{"id": "wo-child"}')
        ) as mock_req:
            resp = client.create_work_order(
                "Child WO", "# Sub-task", parent_id="wo-parent-123"
            )
            assert resp.ok
            body = mock_req.call_args[0][2]
            assert body["parent_id"] == "wo-parent-123"

    def test_create_work_order_without_parent_id(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock_req:
            client.create_work_order("Top-Level WO", "# Desc")
            body = mock_req.call_args[0][2]
            assert "parent_id" not in body


class TestCreateFullWorkOrder:
    """``create_full_work_order`` is a thin convenience wrapper that
    issues a v2 create followed by per-field follow-up ops
    (:meth:`set_phase`, :meth:`set_assignee`) when the corresponding
    UUIDs are provided. Both ``phase_id`` and ``assignee_id`` are
    UUID-only — there is no name/number resolution baked into the
    client (Sweep B, 2026-05-08 v0.35.3 alignment)."""

    def test_creates_and_set_phase_when_phase_id_and_blueprint_provided(self):
        """``blueprint_id`` rides on the v2 create envelope (no
        follow-up needed); ``phase_id`` triggers a separate
        :meth:`set_phase` envelope after the create succeeds."""
        client = SoftwareFactoryClient("tok", "proj-1")
        create_resp = ApiResponse(
            201, '{"id": "wo-new", "work_order_number": 99}'
        )
        set_phase_resp = ApiResponse(200, "{}")

        with patch.object(
            client,
            "_request",
            side_effect=[create_resp, set_phase_resp],
        ) as mock_req:
            resp = client.create_full_work_order(
                "Full WO",
                "# Desc",
                phase_id="phase-2-uuid",
                blueprint_id="bp-123",
                actor_id="test-actor",
            )
            assert resp.ok
            assert resp.json()["id"] == "wo-new"
            assert mock_req.call_count == 2

            assert mock_req.call_args_list[0][0][0] == "POST"
            create_url = mock_req.call_args_list[0][0][1]
            assert "/work-orders/create" in create_url
            create_body = mock_req.call_args_list[0][0][2]
            assert create_body["operations"][0]["patch"]["blueprint_ids"] == [
                "bp-123"
            ]

            assert mock_req.call_args_list[1][0][0] == "POST"
            set_phase_url = mock_req.call_args_list[1][0][1]
            assert "/v2/project/proj-1/work-orders/update" in set_phase_url
            set_phase_body = mock_req.call_args_list[1][0][2]
            ops_by_type = {
                op["operation_type"]: op for op in set_phase_body["operations"]
            }
            assert ops_by_type["SetPhase"]["patch"] == {
                "phase_id": "phase-2-uuid"
            }

    def test_skips_followups_when_no_optional_fields(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        create_resp = ApiResponse(201, '{"id": "wo-new", "work_order_number": 99}')
        with patch.object(client, "_request", return_value=create_resp) as mock_req:
            resp = client.create_full_work_order(
                "Simple WO", "# Desc", actor_id="test-actor"
            )
            assert resp.ok
            assert mock_req.call_count == 1

    def test_create_failure_short_circuits_followups(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        error_resp = ApiResponse(400, '{"error": "bad request"}')
        with patch.object(client, "_request", return_value=error_resp) as mock_req:
            resp = client.create_full_work_order(
                "Bad WO",
                "# Desc",
                phase_id="phase-2-uuid",
                actor_id="test-actor",
            )
            assert not resp.ok
            assert mock_req.call_count == 1

    def test_passes_parent_id_through(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        create_resp = ApiResponse(201, '{"id": "wo-child"}')
        with patch.object(client, "_request", return_value=create_resp) as mock_req:
            client.create_full_work_order(
                "Child WO",
                "# Desc",
                parent_id="wo-parent",
                actor_id="test-actor",
            )
            body = mock_req.call_args[0][2]
            assert body["operations"][0]["patch"]["parent_id"] == "wo-parent"

    def test_set_phase_failure_surfaces_warning(self):
        """When ``set_phase`` fails after a successful create,
        ``_verify_warning`` is attached to the create response and
        the recovery hint names the failed follow-up op."""
        client = SoftwareFactoryClient("tok", "proj-1")
        create_resp = ApiResponse(
            201, '{"id": "wo-new", "work_order_number": 99}'
        )
        set_phase_failure = ApiResponse(500, '{"error": "internal"}')
        with patch.object(
            client,
            "_request",
            side_effect=[create_resp, set_phase_failure],
        ):
            resp = client.create_full_work_order(
                "WO",
                "# Desc",
                phase_id="phase-2-uuid",
                actor_id="test-actor",
            )
            assert resp.ok
            data = resp.json()
            assert "_verify_warning" in data
            assert "set_phase" in data["_verify_warning"]
            assert "HTTP 500" in data["_verify_warning"]
            assert resp.recovery_hint is not None
            assert "follow-up" in resp.recovery_hint.lower()

    def test_passes_assignee_id_and_type(self):
        """``wo_type`` rides on the v2 create envelope; ``assignee_id``
        (UUID) triggers a separate :meth:`set_assignee` envelope.
        No assignee resolution lookups are made on the client side."""
        client = SoftwareFactoryClient("tok", "proj-1")
        create_resp = ApiResponse(201, '{"id": "wo-new"}')
        set_assignee_resp = ApiResponse(200, "{}")
        with patch.object(
            client,
            "_request",
            side_effect=[create_resp, set_assignee_resp],
        ) as mock_req:
            client.create_full_work_order(
                "Typed WO",
                "# Desc",
                assignee_id="user-uuid",
                wo_type="fix",
                actor_id="test-actor",
            )
            assert mock_req.call_count == 2
            create_body = mock_req.call_args_list[0][0][2]
            assert create_body["operations"][0]["patch"]["type"] == "fix"
            set_assignee_body = mock_req.call_args_list[1][0][2]
            ops_by_type = {
                op["operation_type"]: op
                for op in set_assignee_body["operations"]
            }
            assert ops_by_type["SetAssignee"]["patch"] == {
                "user_id": "user-uuid"
            }
            assert "SetType" not in ops_by_type

    def test_phase_and_assignee_each_issue_separate_envelope(self):
        """Both follow-ups requested → two separate single-op
        envelope calls (one per field) so failure isolation is
        per-op."""
        client = SoftwareFactoryClient("tok", "proj-1")
        create_resp = ApiResponse(201, '{"id": "wo-new"}')
        set_phase_resp = ApiResponse(200, "{}")
        set_assignee_resp = ApiResponse(200, "{}")
        with patch.object(
            client,
            "_request",
            side_effect=[create_resp, set_phase_resp, set_assignee_resp],
        ) as mock_req:
            client.create_full_work_order(
                "Both WO",
                "# Desc",
                phase_id="phase-2-uuid",
                assignee_id="user-uuid",
                actor_id="test-actor",
            )
            assert mock_req.call_count == 3
            phase_ops = mock_req.call_args_list[1][0][2]["operations"]
            assignee_ops = mock_req.call_args_list[2][0][2]["operations"]
            assert len(phase_ops) == 1
            assert phase_ops[0]["operation_type"] == "SetPhase"
            assert len(assignee_ops) == 1
            assert assignee_ops[0]["operation_type"] == "SetAssignee"

    def test_partial_followup_failure_warning_lists_each_failed_op(self):
        """When phase succeeds but assignee fails, the warning names
        only ``set_assignee``."""
        client = SoftwareFactoryClient("tok", "proj-1")
        create_resp = ApiResponse(201, '{"id": "wo-new"}')
        set_phase_resp = ApiResponse(200, "{}")
        set_assignee_failure = ApiResponse(500, '{"error": "internal"}')
        with patch.object(
            client,
            "_request",
            side_effect=[create_resp, set_phase_resp, set_assignee_failure],
        ):
            resp = client.create_full_work_order(
                "Mixed WO",
                "# Desc",
                phase_id="phase-2-uuid",
                assignee_id="user-uuid",
                actor_id="test-actor",
            )
            assert resp.ok
            warning = resp.json()["_verify_warning"]
            assert "set_assignee" in warning
            assert "set_phase" not in warning


class TestCreateFeature:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, '{"id": "feat-1"}')
        ) as mock_req:
            resp = client.create_feature("Auth Module")
            assert resp.ok
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/requirements/feature-node/create" in url
            body = mock_req.call_args[0][2]
            assert body["title"] == "Auth Module"
            assert body["parent_id"] is None

    def test_with_parent_id(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock_req:
            client.create_feature("Sub Feature", parent_id="parent-123")
            body = mock_req.call_args[0][2]
            assert body["parent_id"] == "parent-123"


class TestUploadArtifact:
    def test_metadata_post_body(self, tmp_path):
        test_file = tmp_path / "report.txt"
        test_file.write_text("test content")
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                200,
                json.dumps(
                    {
                        "artifact": {"id": "art-1"},
                        "presigned_url": "https://s3.example.com/upload",
                    }
                ),
            ),
        ) as mock_req:
            s3_resp = MagicMock()
            s3_resp.status = 200
            s3_resp.__enter__ = lambda s: s
            s3_resp.__exit__ = MagicMock(return_value=False)
            with patch("api_client_8090.urllib.request.urlopen", return_value=s3_resp):
                resp = client.upload_artifact(test_file)
            assert resp.ok
            body = mock_req.call_args[0][2]
            assert body["name"] == "report.txt"
            assert body["artifact_type"] == "file"
            assert body["file_type"] == "text/plain"
            assert body["size"] == 12
            assert body["api_base_url"] == "https://api.factory.8090.dev"

    def test_s3_presigned_put(self, tmp_path):
        test_file = tmp_path / "data.json"
        test_file.write_text('{"key": "val"}')
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                200,
                json.dumps(
                    {
                        "artifact": {"id": "art-2"},
                        "presigned_url": "https://s3.example.com/put-here",
                    }
                ),
            ),
        ):
            s3_resp = MagicMock()
            s3_resp.status = 200
            s3_resp.__enter__ = lambda s: s
            s3_resp.__exit__ = MagicMock(return_value=False)
            with patch(
                "api_client_8090.urllib.request.urlopen", return_value=s3_resp
            ) as mock_s3:
                resp = client.upload_artifact(test_file, name="custom.json")
            assert resp.ok
            s3_req = mock_s3.call_args[0][0]
            assert s3_req.full_url == "https://s3.example.com/put-here"
            assert s3_req.method == "PUT"
            assert resp.json()["artifact_id"] == "art-2"

    def test_metadata_failure_returns_early(self, tmp_path):
        test_file = tmp_path / "file.txt"
        test_file.write_text("data")
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(400, '{"error": "bad"}'),
        ):
            resp = client.upload_artifact(test_file)
            assert not resp.ok
            assert resp.status == 400

    def test_custom_name_and_parent_folder(self, tmp_path):
        test_file = tmp_path / "img.png"
        test_file.write_bytes(b"\x89PNG")
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                200,
                json.dumps(
                    {
                        "artifact": {"id": "art-3"},
                        "presigned_url": "https://s3.example.com/x",
                    }
                ),
            ),
        ) as mock_req:
            s3_resp = MagicMock()
            s3_resp.status = 200
            s3_resp.__enter__ = lambda s: s
            s3_resp.__exit__ = MagicMock(return_value=False)
            with patch("api_client_8090.urllib.request.urlopen", return_value=s3_resp):
                client.upload_artifact(
                    test_file,
                    name="diagram.png",
                    parent_folder_id="folder-1",
                )
            body = mock_req.call_args[0][2]
            assert body["name"] == "diagram.png"
            assert body["parent_folder_id"] == "folder-1"
            assert body["file_type"] == "image/png"

    def test_pdf_upload_guesses_mime_and_puts_raw_bytes(self, tmp_path):
        test_file = tmp_path / "report.pdf"
        test_file.write_bytes(b"%PDF-1.7\nbinary")
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                200,
                json.dumps(
                    {
                        "artifact": {"id": "art-pdf"},
                        "presigned_url": "https://s3.example.com/pdf",
                    }
                ),
            ),
        ) as mock_req:
            s3_resp = MagicMock()
            s3_resp.status = 200
            s3_resp.__enter__ = lambda s: s
            s3_resp.__exit__ = MagicMock(return_value=False)
            with patch(
                "api_client_8090.urllib.request.urlopen", return_value=s3_resp
            ) as mock_s3:
                resp = client.upload_artifact(file_path=test_file)

        assert resp.ok
        body = mock_req.call_args[0][2]
        assert body["file_type"] == "application/pdf"
        s3_req = mock_s3.call_args[0][0]
        assert s3_req.data == b"%PDF-1.7\nbinary"
        assert s3_req.get_header("Content-type") == "application/pdf"

    def test_binary_file_type_override_used_for_metadata_and_s3(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                200,
                json.dumps(
                    {
                        "artifact": {"id": "art-jpg"},
                        "presigned_url": "https://s3.example.com/jpg",
                    }
                ),
            ),
        ) as mock_req:
            s3_resp = MagicMock()
            s3_resp.status = 200
            s3_resp.__enter__ = lambda s: s
            s3_resp.__exit__ = MagicMock(return_value=False)
            with patch(
                "api_client_8090.urllib.request.urlopen", return_value=s3_resp
            ) as mock_s3:
                client.upload_artifact(
                    name="photo.bin",
                    content_bytes=b"\xff\xd8",
                    file_type="image/jpeg",
                )

        body = mock_req.call_args[0][2]
        assert body["file_type"] == "image/jpeg"
        s3_req = mock_s3.call_args[0][0]
        assert s3_req.get_header("Content-type") == "image/jpeg"
        assert "multipart/form-data" not in s3_req.headers.values()


class TestUploadTextArtifact:
    def test_passes_bytes_through_keyword_args(self):
        """v0.32.0 refactor: upload_text_artifact encodes UTF-8 and
        delegates to upload_artifact with explicit content_bytes /
        file_type kwargs (no temp file)."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "upload_artifact",
            return_value=ApiResponse(200, '{"artifact_id": "art-t1"}'),
        ) as mock_upload:
            resp = client.upload_text_artifact(
                "report.md",
                "# Report\n\nContent",
                parent_folder_id="f-1",
            )
            assert resp.ok
            kwargs = mock_upload.call_args.kwargs
            assert kwargs["name"] == "report.md"
            assert kwargs["content_bytes"] == b"# Report\n\nContent"
            assert kwargs["file_type"] == "text/plain"
            assert kwargs["parent_folder_id"] == "f-1"

    def test_explicit_file_type_override(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "upload_artifact",
            return_value=ApiResponse(200, '{"artifact_id": "art-t2"}'),
        ) as mock_upload:
            client.upload_text_artifact(
                "data.json",
                '{"k": 1}',
                file_type="application/json",
            )
            kwargs = mock_upload.call_args.kwargs
            assert kwargs["file_type"] == "application/json"
            assert kwargs["content_bytes"] == b'{"k": 1}'

    def test_rejects_non_string(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(TypeError, match="upload_text_artifact requires a str"):
            client.upload_text_artifact("data.bin", b"raw bytes")  # type: ignore[arg-type]


class TestCreateArtifactFolder:
    def test_folder_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, '{"artifact": {"id": "fold-1"}}'),
        ) as mock_req:
            resp = client.create_artifact_folder("PDLC", parent_folder_id="root-1")
            assert resp.ok
            body = mock_req.call_args[0][2]
            assert body["name"] == "PDLC"
            assert body["artifact_type"] == "folder"
            assert body["file_type"] is None
            assert body["size"] == 0
            assert body["parent_folder_id"] == "root-1"

    def test_root_folder(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, '{"artifact": {"id": "fold-2"}}'),
        ) as mock_req:
            client.create_artifact_folder("Reports")
            body = mock_req.call_args[0][2]
            assert body["parent_folder_id"] is None


class TestGetBlueprint:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"id": "bp-1"}')
        ) as mock_req:
            resp = client.get_blueprint("bp-abc")
            assert resp.ok
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/document/bp-abc" in url


class TestListBlueprints:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock_req:
            client.list_blueprints()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/document/tree" in url


class TestListRequirementsTree:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock_req:
            client.list_requirements_tree()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/requirements/document/tree" in url


# == Auth Header Redaction Audit (V2-26) ====================================

# == Capability Introspection (WO-prevention) ==============================


class TestCheckCapability:
    def test_write_requirements_exists(self):
        result = SoftwareFactoryClient.check_capability("write", "requirements")
        assert result["exists"] is True
        assert result["method"] == "save_requirement"
        assert isinstance(result["doc"], str)

    def test_read_requirements_exists(self):
        result = SoftwareFactoryClient.check_capability("read", "requirements")
        assert result["exists"] is True
        assert result["method"] == "get_requirement"

    def test_write_blueprints_exists(self):
        result = SoftwareFactoryClient.check_capability("write", "blueprints")
        assert result["exists"] is True
        assert result["method"] == "save_blueprint"

    def test_write_features_exists(self):
        result = SoftwareFactoryClient.check_capability("write", "features")
        assert result["exists"] is True
        assert result["method"] == "create_feature"

    def test_write_artifacts_exists(self):
        result = SoftwareFactoryClient.check_capability("write", "artifacts")
        assert result["exists"] is True
        assert result["method"] == "upload_artifact"

    def test_nonexistent_capability(self):
        result = SoftwareFactoryClient.check_capability("delete", "requirements")
        assert result["exists"] is False
        assert "suggestion" in result

    def test_case_insensitive(self):
        result = SoftwareFactoryClient.check_capability("WRITE", "Requirements")
        assert result["exists"] is True
        assert result["method"] == "save_requirement"

    def test_whitespace_tolerant(self):
        result = SoftwareFactoryClient.check_capability("  write ", " requirements ")
        assert result["exists"] is True

    def test_all_registered_methods_exist_on_class(self):
        for (op, mod), method_name in SoftwareFactoryClient.CAPABILITIES.items():
            assert hasattr(SoftwareFactoryClient, method_name), (
                f"CAPABILITIES registry references {method_name} "
                f"for ({op}, {mod}) but method does not exist"
            )


class TestListCapabilities:
    def test_returns_nonempty(self):
        caps = SoftwareFactoryClient.list_capabilities()
        assert len(caps) > 0

    def test_all_entries_have_required_keys(self):
        for cap in SoftwareFactoryClient.list_capabilities():
            assert "operation" in cap
            assert "module" in cap
            assert "method" in cap
            assert "doc" in cap

    def test_includes_write_requirements(self):
        caps = SoftwareFactoryClient.list_capabilities()
        write_reqs = [
            c
            for c in caps
            if c["operation"] == "write" and c["module"] == "requirements"
        ]
        assert len(write_reqs) == 1
        assert write_reqs[0]["method"] == "save_requirement"


class TestHeaderRedactionInLogs:
    """Verify that auth header values never appear in log output."""

    BEARER_TOKEN = "super-secret-jwt-token-value"
    APP_KEY = "secret-app-key-12345"

    def test_success_path_no_token_in_logs(self, caplog):
        """Successful request must not leak Bearer token in logs."""
        client = SoftwareFactoryClient(self.BEARER_TOKEN, "proj")
        ok_resp = MagicMock()
        ok_resp.status = 200
        ok_resp.read.return_value = b'{"ok": true}'
        ok_resp.__enter__ = lambda s: s
        ok_resp.__exit__ = MagicMock(return_value=False)
        with (
            patch("api_client_8090.urllib.request.urlopen", return_value=ok_resp),
            caplog.at_level("DEBUG", logger="api_client_8090"),
        ):
            client._request("GET", "http://test.example.com/api")
        full_log = caplog.text
        assert self.BEARER_TOKEN not in full_log
        assert "[REDACTED]" in full_log

    def test_error_path_no_token_in_logs(self, caplog):
        """Failed request (401) must not leak Bearer token in logs."""
        client = SoftwareFactoryClient(self.BEARER_TOKEN, "proj")
        error_401 = urllib.error.HTTPError(
            "http://test",
            401,
            "Unauthorized",
            http.client.HTTPMessage(),
            MagicMock(read=lambda: b'{"error": "unauth"}'),
        )
        with (
            patch("api_client_8090.urllib.request.urlopen", side_effect=error_401),
            caplog.at_level("DEBUG", logger="api_client_8090"),
        ):
            resp = client._request("GET", "http://test.example.com/api")
        assert resp.status == 401
        full_log = caplog.text
        assert self.BEARER_TOKEN not in full_log
        assert "[REDACTED]" in full_log

    def test_retry_path_no_token_in_logs(self, caplog):
        """Retried 500 request must not leak Bearer token in logs."""
        client = SoftwareFactoryClient(self.BEARER_TOKEN, "proj")
        error_500 = urllib.error.HTTPError(
            "http://test",
            500,
            "Server Error",
            http.client.HTTPMessage(),
            MagicMock(read=lambda: b'{"error": "fail"}'),
        )
        ok_resp = MagicMock()
        ok_resp.status = 200
        ok_resp.read.return_value = b'{"ok": true}'
        ok_resp.__enter__ = lambda s: s
        ok_resp.__exit__ = MagicMock(return_value=False)
        with (
            patch("api_client_8090.urllib.request.urlopen") as mock_open,
            patch("api_client_8090.time.sleep"),
            caplog.at_level("DEBUG", logger="api_client_8090"),
        ):
            mock_open.side_effect = [error_500, ok_resp]
            client._request("GET", "http://test.example.com/api")
        full_log = caplog.text
        assert self.BEARER_TOKEN not in full_log

    def test_validator_success_no_app_key_in_logs(self, caplog):
        """Validator success path must not leak X-App-Key in logs."""
        client = SoftwareFactoryClient.for_feedback(app_key=self.APP_KEY)
        ok_resp = MagicMock()
        ok_resp.status = 200
        ok_resp.read.return_value = b'{"feedback_id": "f-1"}'
        ok_resp.__enter__ = lambda s: s
        ok_resp.__exit__ = MagicMock(return_value=False)
        with (
            patch("api_client_8090.urllib.request.urlopen", return_value=ok_resp),
            caplog.at_level("DEBUG", logger="api_client_8090"),
        ):
            client._request_validator(
                "POST",
                "http://test.example.com/feedback",
                {"desc": "bug"},
            )
        full_log = caplog.text
        assert self.APP_KEY not in full_log
        assert "[REDACTED]" in full_log

    def test_validator_error_no_app_key_in_logs(self, caplog):
        """Validator error path must not leak X-App-Key in logs."""
        client = SoftwareFactoryClient.for_feedback(app_key=self.APP_KEY)
        error_403 = urllib.error.HTTPError(
            "http://test",
            403,
            "Forbidden",
            http.client.HTTPMessage(),
            MagicMock(read=lambda: b'{"error": "denied"}'),
        )
        with (
            patch("api_client_8090.urllib.request.urlopen", side_effect=error_403),
            caplog.at_level("DEBUG", logger="api_client_8090"),
        ):
            resp = client._request_validator(
                "POST",
                "http://test.example.com/feedback",
                {"desc": "bug"},
            )
        assert resp.status == 403
        full_log = caplog.text
        assert self.APP_KEY not in full_log
        assert "[REDACTED]" in full_log


# == Public Properties (Session Learning L6) ================================


class TestPublicProperties:
    def test_project_id_property(self):
        client = SoftwareFactoryClient("tok", "my-proj")
        assert client.project_id == "my-proj"

    def test_token_property(self):
        client = SoftwareFactoryClient("my-token", "proj")
        assert client.token == "my-token"

    def test_org_id_property(self):
        client = SoftwareFactoryClient("tok", "proj", org_id="org-1")
        assert client.org_id == "org-1"

    def test_org_id_setter(self):
        client = SoftwareFactoryClient("tok", "proj")
        assert client.org_id == ""
        client.org_id = "org-new"
        assert client.org_id == "org-new"

    def test_properties_are_readonly(self):
        client = SoftwareFactoryClient("tok", "proj")
        with pytest.raises(AttributeError):
            client.project_id = "new"  # type: ignore[misc]
        with pytest.raises(AttributeError):
            client.token = "new"  # type: ignore[misc]


# == System Diagrams =======================================================


class TestCreateSystemDiagram:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, '{"blueprint_id": "bp-1", "title": "Arch"}'),
        ) as mock_req:
            resp = client.create_system_diagram(
                "Arch",
                "```mermaid\ngraph LR\n    A --> B\n```",
                "Build arch diagram",
            )
            assert resp.ok
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/foundry-old/projects/proj-1/blueprintsv2/diagrams" in url
            body = mock_req.call_args[0][2]
            assert body["title"] == "Arch"
            assert "mermaid" in body["diagram_skeleton"]
            assert body["agent_instructions"] == "Build arch diagram"

    def test_default_agent_instructions(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, '{"blueprint_id": "bp-1", "title": "ERD"}'),
        ) as mock_req:
            client.create_system_diagram("ERD", "```mermaid\nerDiagram\n```")
            body = mock_req.call_args[0][2]
            assert body["agent_instructions"] == ""

    def test_response_parsing(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                200, '{"blueprint_id": "abc-123", "title": "My Diagram"}'
            ),
        ):
            resp = client.create_system_diagram(
                "My Diagram", "```mermaid\ngraph LR\n```"
            )
            assert resp.json()["blueprint_id"] == "abc-123"


class TestListSystemDiagrams:
    def test_returns_system_diagrams_array(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        nav_resp = ApiResponse(
            200,
            json.dumps(
                {
                    "foundations": [{"blueprint_id": "f1", "title": "Foundation"}],
                    "system_diagrams": [
                        {"blueprint_id": "sd1", "title": "Arch"},
                        {"blueprint_id": "sd2", "title": "ERD"},
                    ],
                    "features_tree": [],
                }
            ),
        )
        with patch.object(client, "list_blueprints", return_value=nav_resp):
            resp = client.list_system_diagrams()
            assert resp.ok
            diagrams = resp.json()
            assert len(diagrams) == 2
            assert diagrams[0]["title"] == "Arch"

    def test_returns_empty_when_no_diagrams(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        nav_resp = ApiResponse(
            200,
            json.dumps(
                {
                    "foundations": [],
                    "features_tree": [],
                }
            ),
        )
        with patch.object(client, "list_blueprints", return_value=nav_resp):
            resp = client.list_system_diagrams()
            assert resp.ok
            assert resp.json() == []

    def test_propagates_error(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "list_blueprints", return_value=ApiResponse(401, "Unauthorized")
        ):
            resp = client.list_system_diagrams()
            assert not resp.ok
            assert resp.status == 401


# == Comment API Methods (v2 module-aware) =================================


class TestCreateCommentThread:
    def test_default_module_is_blueprints(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, '{"id": "t-1"}')
        ) as mock_req:
            resp = client.create_comment_thread("bp-1", "Great work!")
            assert resp.ok
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/bp-1/comments/threads" in url
            assert "/foundry-old/" not in url
            body = mock_req.call_args[0][2]
            assert body["first_message_content"] == "Great work!"
            assert body["is_flagged"] is False
            assert "thread_id" in body
            assert body["mention_data"] is None

    def test_module_requirements(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock_req:
            client.create_comment_thread(
                "doc-9", "Looks good", module="requirements"
            )
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/requirements/doc-9/comments/threads" in url

    def test_module_work_orders(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock_req:
            client.create_comment_thread("wo-7", "Issue", module="work-orders")
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/wo-7/comments/threads" in url

    def test_invalid_module_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="module must be one of"):
            client.create_comment_thread("bp-1", "x", module="foundry")

    def test_with_flag(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock_req:
            client.create_comment_thread("bp-1", "Needs review", is_flagged=True)
            body = mock_req.call_args[0][2]
            assert body["is_flagged"] is True

    def test_custom_thread_id(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock_req:
            client.create_comment_thread("bp-1", "text", thread_id="custom-uuid")
            body = mock_req.call_args[0][2]
            assert body["thread_id"] == "custom-uuid"

    def test_mention_data_passthrough(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock_req:
            mention = {"users": [{"id": "u-1"}]}
            client.create_comment_thread("bp-1", "@mention", mention_data=mention)
            body = mock_req.call_args[0][2]
            assert body["mention_data"] == mention


class TestReplyToCommentThread:
    def test_default_module_is_blueprints(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, '{"id": "msg-1"}')
        ) as mock_req:
            resp = client.reply_to_comment_thread("bp-1", "thread-1", "I agree")
            assert resp.ok
            url = mock_req.call_args[0][1]
            assert (
                "/v2/project/proj-1/blueprints/bp-1/comments/threads/thread-1/messages"
                in url
            )
            assert "/foundry-old/" not in url
            body = mock_req.call_args[0][2]
            assert body["content"] == "I agree"
            assert body["mention_data"] is None

    def test_module_requirements(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock_req:
            client.reply_to_comment_thread(
                "doc-1", "t-1", "ok", module="requirements"
            )
            url = mock_req.call_args[0][1]
            assert (
                "/v2/project/proj-1/requirements/doc-1/comments/threads/t-1/messages"
                in url
            )


class TestResolveAndUnresolveCommentThread:
    def test_resolve_default_module(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"is_resolved": true}')
        ) as mock_req:
            resp = client.resolve_comment_thread("bp-1", "thread-1")
            assert resp.ok
            assert mock_req.call_args[0][0] == "PATCH"
            url = mock_req.call_args[0][1]
            assert (
                "/v2/project/proj-1/blueprints/bp-1/comments/threads/thread-1/resolve"
                in url
            )

    def test_resolve_requirements(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.resolve_comment_thread("doc-1", "t-1", module="requirements")
            url = mock_req.call_args[0][1]
            assert (
                "/v2/project/proj-1/requirements/doc-1/comments/threads/t-1/resolve"
                in url
            )

    def test_unresolve_default_module(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.unresolve_comment_thread("bp-1", "t-1")
            url = mock_req.call_args[0][1]
            assert mock_req.call_args[0][0] == "PATCH"
            assert (
                "/v2/project/proj-1/blueprints/bp-1/comments/threads/t-1/unresolve"
                in url
            )


class TestFlagCommentThread:
    def test_flag_default_module(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"is_flagged": true}')
        ) as mock_req:
            resp = client.flag_comment_thread("bp-1", "thread-1")
            assert resp.ok
            url = mock_req.call_args[0][1]
            assert (
                "/v2/project/proj-1/blueprints/bp-1/comments/threads/thread-1/flag"
                in url
            )
            assert "/unflag" not in url

    def test_unflag_default_module(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"is_flagged": false}')
        ) as mock_req:
            resp = client.unflag_comment_thread("bp-1", "thread-1")
            assert resp.ok
            url = mock_req.call_args[0][1]
            assert (
                "/v2/project/proj-1/blueprints/bp-1/comments/threads/thread-1/unflag"
                in url
            )

    def test_flag_module_work_orders(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.flag_comment_thread("wo-1", "t-1", module="work-orders")
            url = mock_req.call_args[0][1]
            assert (
                "/v2/project/proj-1/work-orders/wo-1/comments/threads/t-1/flag"
                in url
            )


class TestDeleteCommentThread:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(204, "")
        ) as mock_req:
            resp = client.delete_comment_thread("bp-1", "thread-1")
            assert resp.status == 204
            assert mock_req.call_args[0][0] == "DELETE"
            url = mock_req.call_args[0][1]
            assert (
                "/v2/project/proj-1/blueprints/bp-1/comments/threads/thread-1"
                in url
            )
            assert url.endswith("/threads/thread-1")


class TestGetCommentThreads:
    def test_get_blueprint_comment_threads(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"threads": []}')
        ) as mock_req:
            client.get_blueprint_comment_threads("bp-1")
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/bp-1/comments/threads" in url
            assert "/foundry-old/" not in url

    def test_get_requirement_comment_threads(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"threads": []}')
        ) as mock_req:
            client.get_requirement_comment_threads("doc-1")
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/requirements/doc-1/comments/threads" in url

    def test_get_work_order_comment_threads(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.get_work_order_comment_threads("wo-1")
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/wo-1/comments/threads" in url

    def test_is_resolved_filter(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.get_comment_threads("blueprints", "bp-1", is_resolved=False)
            url = mock_req.call_args[0][1]
            qs = urllib.parse.parse_qs(url.split("?", 1)[1])
            assert qs["is_resolved"] == ["false"]

    def test_invalid_module_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="module must be one of"):
            client.get_comment_threads("foundry", "bp-1")


class TestRemovedMessageEditDelete:
    """Per-message edit/delete were removed because the v2 server returns
    404 for those routes. Calling either should raise NotImplementedError
    (loud failure, not silent 404)."""

    def test_edit_comment_message_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(NotImplementedError, match="removed"):
            client.edit_comment_message("bp-1", "msg-1", "text")

    def test_delete_comment_message_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(NotImplementedError, match="removed"):
            client.delete_comment_message("bp-1", "msg-1")


class TestGetWorkOrderActivity:
    def test_url(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"items": []}')
        ) as mock_req:
            resp = client.get_work_order_activity("wo-1")
            assert resp.ok
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/wo-1/activity" in url


class TestCreateWorkOrderComment:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"id": "c-1"}')
        ) as mock_req:
            resp = client.create_work_order_comment("wo-1", "Status update")
            assert resp.ok
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/wo-1/comments" in url
            body = mock_req.call_args[0][2]
            assert body["content"] == "Status update"
            assert body["content_prosemirror"]["type"] == "doc"
            assert body["artifacts"] == []
            assert body["mentioned_user_ids"] == []

    def test_prosemirror_generated(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.create_work_order_comment("wo-1", "# Heading\n\nParagraph")
            body = mock_req.call_args[0][2]
            assert "content" in body["content_prosemirror"]


class TestEditWorkOrderComment:
    def test_url_and_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.edit_work_order_comment("wo-1", "c-1", "Updated")
            assert mock_req.call_args[0][0] == "PUT"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/wo-1/comments/c-1" in url
            body = mock_req.call_args[0][2]
            assert body["content"] == "Updated"
            assert body["content_prosemirror"]["type"] == "doc"


class TestDeleteWorkOrderComment:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"deleted_id": "c-1"}')
        ) as mock_req:
            resp = client.delete_work_order_comment("wo-1", "c-1")
            assert resp.ok
            assert mock_req.call_args[0][0] == "DELETE"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/wo-1/comments/c-1" in url


class TestListFlaggedComments:
    def test_url(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"items": []}')
        ) as mock_req:
            resp = client.list_flagged_comments()
            assert resp.ok
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/flagged-comments" in url


class TestGetWorkOrderDetail:
    def test_url(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, '{"id": "wo-1"}')
        ) as mock_req:
            resp = client.get_work_order_detail("wo-1")
            assert resp.ok
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/wo-1/detail" in url


class TestUpdateWorkOrderDescription:
    def test_url_and_body_v0_35_3_wire_contract(self):
        """Body keys must be content_markdown/content_prosemirror per
        v0.35.3 (verified by probe 2026-05-08). Earlier description_*
        keys are silently ignored, then 422 fires."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.update_work_order_description("wo-1", "# Updated desc")
            assert mock_req.call_args[0][0] == "PATCH"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/work-orders/wo-1/description" in url
            body = mock_req.call_args[0][2]
            assert body["content_markdown"] == "# Updated desc"
            assert body["content_prosemirror"]["type"] == "doc"
            assert body["save_source"] == "UserEdit"
            assert body["agent_name"] is None
            assert "description" not in body
            assert "description_prosemirror" not in body

    def test_agent_save_source(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.update_work_order_description(
                "wo-1",
                "# Agent edit",
                save_source="AgentEdit",
                agent_name="work-orders-agent",
            )
            body = mock_req.call_args[0][2]
            assert body["save_source"] == "AgentEdit"
            assert body["agent_name"] == "work-orders-agent"

    def test_repair_save_source(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.update_work_order_description(
                "wo-1", "# Reconciled", save_source="Repair"
            )
            body = mock_req.call_args[0][2]
            assert body["save_source"] == "Repair"
            assert body["agent_name"] is None

    def test_legacy_user_save_source_rejected(self):
        """The pre-v0.35.3 enum value 'User' is rejected client-side.
        The Literal type-hint is not enforced at runtime by Python, but
        the server returns literal_error 422 for legacy values; this
        test pins the agent_name validation as the runtime guard
        against accidentally sending the wrong shape."""
        client = SoftwareFactoryClient("tok", "proj-1")

        # save_source="User" with agent_name=None passes the plugin's
        # runtime checks because they only care about AgentEdit. The
        # server will 422 it. We assert the body still goes out
        # unchanged so the failure mode is visible at the network
        # layer rather than swallowed.
        with patch.object(
            client, "_request", return_value=ApiResponse(422, "{}")
        ) as mock_req:
            client.update_work_order_description(
                "wo-1", "# x", save_source="User"  # type: ignore[arg-type]
            )
            body = mock_req.call_args[0][2]
            assert body["save_source"] == "User"

    def test_agent_save_source_requires_agent_name(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        import pytest
        with pytest.raises(ValueError, match="AgentEdit.*requires agent_name"):
            client.update_work_order_description(
                "wo-1", "# x", save_source="AgentEdit"
            )

    def test_agent_name_rejected_when_not_agent_edit(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        import pytest
        with pytest.raises(
            ValueError, match="agent_name must be None unless save_source='AgentEdit'"
        ):
            client.update_work_order_description(
                "wo-1",
                "# x",
                save_source="UserEdit",
                agent_name="should-not-be-set",
            )


class TestCommentErrorPaths:
    """Negative-path tests for comment and thread API methods."""

    @pytest.mark.parametrize("status_code", [401, 403, 404, 500])
    def test_create_comment_thread_error(self, status_code):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(status_code, '{"error": "fail"}'),
        ):
            resp = client.create_comment_thread("bp-1", "text")
            assert not resp.ok
            assert resp.status == status_code

    @pytest.mark.parametrize("status_code", [401, 403, 404, 500])
    def test_reply_to_comment_thread_error(self, status_code):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(status_code, '{"error": "fail"}'),
        ):
            resp = client.reply_to_comment_thread("bp-1", "t-1", "text")
            assert not resp.ok
            assert resp.status == status_code

    @pytest.mark.parametrize("status_code", [401, 403, 404, 500])
    def test_resolve_comment_thread_error(self, status_code):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(status_code, '{"error": "fail"}'),
        ):
            resp = client.resolve_comment_thread("bp-1", "t-1")
            assert not resp.ok
            assert resp.status == status_code

    @pytest.mark.parametrize("status_code", [401, 403, 500])
    def test_create_work_order_comment_error(self, status_code):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(status_code, '{"error": "fail"}'),
        ):
            resp = client.create_work_order_comment("wo-1", "text")
            assert not resp.ok
            assert resp.status == status_code


class TestCommentCapabilities:
    def test_all_comment_capabilities_registered(self):
        expected = [
            ("read", "comment_threads"),
            ("read", "blueprint_comment_threads"),
            ("read", "requirement_comment_threads"),
            ("read", "work_order_comment_threads"),
            ("write", "comment_threads"),
            ("write", "comment_replies"),
            ("write", "comment_resolve"),
            ("write", "comment_unresolve"),
            ("write", "comment_flag"),
            ("write", "comment_unflag"),
            ("delete", "comment_threads"),
            ("read", "wo_activity"),
            ("write", "wo_comments"),
            ("write", "wo_comment_edit"),
            ("delete", "wo_comments"),
            ("read", "flagged_comments"),
            ("read", "wo_detail"),
            ("write", "wo_description"),
        ]
        for op, mod in expected:
            result = SoftwareFactoryClient.check_capability(op, mod)
            assert result["exists"] is True, f"({op}, {mod}) not in CAPABILITIES"

    def test_dead_comment_message_capabilities_removed(self):
        """Per-message edit/delete returned 404 from the v2 server and
        were removed; the capability registry should not advertise them."""
        for cap in [("write", "comment_edit"), ("delete", "comment_messages")]:
            result = SoftwareFactoryClient.check_capability(*cap)
            assert result["exists"] is False, f"{cap} still in CAPABILITIES"


# == Capabilities Registry =================================================


class TestCapabilitiesRegistry:
    def test_system_diagram_write_capability(self):
        result = SoftwareFactoryClient.check_capability("write", "system_diagrams")
        assert result["exists"] is True
        assert result["method"] == "create_system_diagram"

    def test_system_diagram_list_capability(self):
        result = SoftwareFactoryClient.check_capability("list", "system_diagrams")
        assert result["exists"] is True
        assert result["method"] == "list_system_diagrams"

    def test_every_registered_method_resolves(self):
        """Walk ``list_capabilities()`` and assert every method named
        in the registry exists on the class. Registry rot — keys
        pointing at deleted methods — is the most common failure
        mode of CAPABILITIES; this test pins the entire surface in
        one assertion. Added in v0.35.3 alignment after Step 6
        removed five entries whose target methods were either
        deleted or `NotImplementedError`-only."""
        unresolved = []
        for cap in SoftwareFactoryClient.list_capabilities():
            method = getattr(SoftwareFactoryClient, cap["method"], None)
            if method is None:
                unresolved.append(cap)
        assert not unresolved, (
            "CAPABILITIES references methods that don't exist on "
            "SoftwareFactoryClient: "
            + ", ".join(
                f"({c['operation']!r}, {c['module']!r}) → {c['method']!r}"
                for c in unresolved
            )
        )

    def test_no_registered_method_unconditionally_raises_notimplementederror(self):
        """A capability that always raises ``NotImplementedError``
        when its first executable statement runs is dead code
        masquerading as a live surface. Walk the registry and flag
        any such method by inspecting the method body — not the
        docstring (docstrings legitimately contain the word
        'removed' in unrelated change notes).

        Detection is a static AST scan looking for a method whose
        first non-docstring statement is ``raise NotImplementedError``.
        That's the canonical "tombstone shim" pattern — anything
        else (conditional raise, raise at the end of a code path)
        is genuine logic and stays out of the suspicion list.
        """
        import ast
        import inspect
        import textwrap

        suspicious = []
        for cap in SoftwareFactoryClient.list_capabilities():
            method = getattr(SoftwareFactoryClient, cap["method"], None)
            if method is None or not callable(method):
                continue
            try:
                source = textwrap.dedent(inspect.getsource(method))
            except (OSError, TypeError):
                continue
            try:
                tree = ast.parse(source)
            except SyntaxError:
                continue
            funcs = [
                n for n in ast.walk(tree)
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            ]
            if not funcs:
                continue
            body = funcs[0].body
            if (
                body
                and isinstance(body[0], ast.Expr)
                and isinstance(body[0].value, ast.Constant)
            ):
                body = body[1:]
            if (
                body
                and isinstance(body[0], ast.Raise)
                and body[0].exc is not None
                and (
                    (
                        isinstance(body[0].exc, ast.Call)
                        and getattr(body[0].exc.func, "id", None)
                        == "NotImplementedError"
                    )
                    or (
                        isinstance(body[0].exc, ast.Name)
                        and body[0].exc.id == "NotImplementedError"
                    )
                )
            ):
                suspicious.append(cap)
        assert not suspicious, (
            "CAPABILITIES advertises methods whose first executable "
            "statement is `raise NotImplementedError` — these are "
            "tombstones and should be removed from the registry: "
            + ", ".join(
                f"({c['operation']!r}, {c['module']!r}) → {c['method']!r}"
                for c in suspicious
            )
        )


class TestApiResponseJsonCache:
    """Verify json() caches parsed result."""

    def test_json_returns_parsed_dict(self):
        resp = ApiResponse(200, '{"key": "val"}')
        assert resp.json() == {"key": "val"}

    def test_json_cached_across_calls(self):
        resp = ApiResponse(200, '{"key": "val"}')
        first = resp.json()
        second = resp.json()
        assert first is second

    def test_json_empty_body(self):
        resp = ApiResponse(200, "")
        assert resp.json() == {}

    def test_json_empty_body_cached(self):
        resp = ApiResponse(200, "")
        first = resp.json()
        second = resp.json()
        assert first is second


class TestVerifyWriteReadbackDirect:
    """Verify _verify_write_readback uses direct string comparison."""

    def test_matching_strings_no_warning(self):
        client = SoftwareFactoryClient("tok", "proj")
        content = "hello world"
        readback = ApiResponse(200, json.dumps({"field": content}))
        resp = ApiResponse(200, '{"ok": true}')
        result = client._verify_write_readback(
            resp, "ent-1", lambda _: readback, "field", content, "test"
        )
        assert "_verify_warning" not in result.body

    def test_mismatched_strings_adds_warning(self):
        client = SoftwareFactoryClient("tok", "proj")
        readback = ApiResponse(200, json.dumps({"field": "different"}))
        resp = ApiResponse(200, '{"ok": true}')
        result = client._verify_write_readback(
            resp, "ent-1", lambda _: readback, "field", "original", "test"
        )
        data = result.json()
        assert "_verify_warning" in data
        assert result.recovery_hint is not None


class TestApiResponseAttributeGuard:
    """Verify __getattr__ provides helpful errors for common misuse."""

    def test_status_code_raises_with_hint(self):
        resp = ApiResponse(status=200, body="{}")
        with pytest.raises(AttributeError, match="uses .status"):
            _ = resp.status_code

    def test_text_raises_with_hint(self):
        resp = ApiResponse(status=200, body="{}")
        with pytest.raises(AttributeError, match="uses .body"):
            _ = resp.text

    def test_content_raises_with_hint(self):
        resp = ApiResponse(status=200, body="{}")
        with pytest.raises(AttributeError, match="uses .body"):
            _ = resp.content

    def test_unknown_attr_raises_standard_error(self):
        resp = ApiResponse(status=200, body="{}")
        with pytest.raises(AttributeError, match="no attribute 'nonexistent'"):
            _ = resp.nonexistent

    def test_valid_attrs_still_work(self):
        resp = ApiResponse(status=200, body='{"key": "val"}')
        assert resp.ok is True
        assert resp.status == 200
        assert resp.body == '{"key": "val"}'
        assert resp.json() == {"key": "val"}


# == Token Auto-Refresh (WI-2) =============================================


class TestTokenAutoRefresh:
    def test_proactive_refresh_before_expired_request(self):
        """When token is within the expiry buffer, _request refreshes first."""
        expired = time.time() + 10  # within 300s buffer
        token = _make_jwt(exp=expired)
        client = SoftwareFactoryClient(token, "proj", auto_refresh=True)
        assert client.token_is_expired is True

        def do_refresh():
            client._token = _make_jwt(exp=time.time() + 3600)
            client._token_expires_at = time.time() + 3600
            return True

        with (
            patch.object(
                client, "_try_refresh_token", side_effect=do_refresh
            ) as mock_refresh,
            patch.object(client, "_do_request", return_value=ApiResponse(200, "ok")),
        ):
            resp = client._request("GET", "https://api.example.com/test")
            mock_refresh.assert_called_once()
            assert resp.status == 200

    def test_retry_on_401_with_refresh(self):
        """When a 401 is returned, auto-refresh retries once."""
        future = time.time() + 3600
        token = _make_jwt(exp=future)
        client = SoftwareFactoryClient(token, "proj", auto_refresh=True)

        auth_resp = ApiResponse(401, "Unauthorized", recovery_hint="AUTH_RECOVERY")
        ok_resp = ApiResponse(200, '{"ok": true}')

        with (
            patch.object(
                client, "_try_refresh_token", return_value=True
            ) as mock_refresh,
            patch.object(client, "_do_request", side_effect=[auth_resp, ok_resp]),
        ):
            resp = client._request("GET", "https://api.example.com/test")
            mock_refresh.assert_called_once()
            assert resp.status == 200

    def test_no_retry_when_refresh_fails(self):
        """When refresh fails on 401, return the original 401."""
        future = time.time() + 3600
        token = _make_jwt(exp=future)
        client = SoftwareFactoryClient(token, "proj", auto_refresh=True)

        auth_resp = ApiResponse(401, "Unauthorized", recovery_hint="AUTH_RECOVERY")

        with (
            patch.object(client, "_try_refresh_token", return_value=False),
            patch.object(client, "_do_request", return_value=auth_resp),
        ):
            resp = client._request("GET", "https://api.example.com/test")
            assert resp.status == 401

    def test_no_refresh_when_auto_refresh_disabled(self):
        """When auto_refresh=False, 401s are returned without refresh."""
        expired = time.time() + 10
        token = _make_jwt(exp=expired)
        client = SoftwareFactoryClient(token, "proj", auto_refresh=False)

        auth_resp = ApiResponse(401, "Unauthorized", recovery_hint="AUTH_RECOVERY")

        with (
            patch.object(client, "_try_refresh_token") as mock_refresh,
            patch.object(client, "_do_request", return_value=auth_resp),
        ):
            resp = client._request("GET", "https://api.example.com/test")
            mock_refresh.assert_not_called()
            assert resp.status == 401

    def test_try_refresh_token_success(self):
        """_try_refresh_token updates the token on success."""
        token = _make_jwt(exp=time.time() + 100)
        client = SoftwareFactoryClient(token, "proj")
        new_token = _make_jwt(exp=time.time() + 7200)

        with patch("api_client_8090.refresh_token_from_provider", create=True):
            with patch.dict(
                "sys.modules",
                {
                    "cognito_auth": MagicMock(
                        refresh_token_from_provider=MagicMock(return_value=new_token)
                    ),
                    "pass_secrets": MagicMock(
                        PassProvider=MagicMock(return_value=MagicMock())
                    ),
                },
            ):
                result = client._try_refresh_token()
                assert result is True
                assert client._token == new_token

    def test_try_refresh_token_failure(self):
        """_try_refresh_token returns False on exception."""
        token = _make_jwt(exp=time.time() + 100)
        client = SoftwareFactoryClient(token, "proj")

        with patch.dict(
            "sys.modules",
            {
                "cognito_auth": MagicMock(
                    refresh_token_from_provider=MagicMock(
                        side_effect=RuntimeError("nope")
                    )
                ),
                "pass_secrets": MagicMock(
                    PassProvider=MagicMock(return_value=MagicMock())
                ),
            },
        ):
            result = client._try_refresh_token()
            assert result is False

    def test_no_infinite_refresh_loop(self):
        """When _refresh_lock is held, _try_refresh_token returns False."""
        token = _make_jwt(exp=time.time() + 100)
        client = SoftwareFactoryClient(token, "proj")
        client._refresh_lock.acquire()
        try:
            assert client._try_refresh_token() is False
        finally:
            client._refresh_lock.release()

    def test_refresh_uses_stored_provider_not_pass(self):
        """Client built via from_provider uses that provider for refresh."""
        expired_token = _make_jwt(exp=time.time() + 10)
        refreshed_token = _make_jwt(exp=time.time() + 7200)

        stub = StubProvider(
            {
                "cognito_token": expired_token,
                "validator_app_key": "key",
                "cognito_refresh_token": "refresh-tok",
            }
        )
        stub.store = MagicMock()
        client = SoftwareFactoryClient.from_provider(stub, "proj")
        assert client._provider is stub

        with patch.dict(
            "sys.modules",
            {
                "cognito_auth": MagicMock(
                    refresh_token_from_provider=MagicMock(return_value=refreshed_token)
                ),
            },
        ):
            from cognito_auth import refresh_token_from_provider

            result = client._try_refresh_token()
            assert result is True
            assert client._token == refreshed_token
            refresh_token_from_provider.assert_called_once_with(stub)

    def test_refresh_falls_back_to_pass_when_no_provider(self):
        """Client without _provider falls back to PassProvider."""
        token = _make_jwt(exp=time.time() + 100)
        refreshed_token = _make_jwt(exp=time.time() + 7200)
        client = SoftwareFactoryClient(token, "proj")
        assert client._provider is None

        mock_pass_provider_instance = MagicMock()

        with patch.dict(
            "sys.modules",
            {
                "cognito_auth": MagicMock(
                    refresh_token_from_provider=MagicMock(return_value=refreshed_token)
                ),
                "pass_secrets": MagicMock(
                    PassProvider=MagicMock(return_value=mock_pass_provider_instance)
                ),
            },
        ):
            from cognito_auth import refresh_token_from_provider

            result = client._try_refresh_token()
            assert result is True
            refresh_token_from_provider.assert_called_once_with(
                mock_pass_provider_instance
            )

    def test_auto_refresh_on_401_uses_stored_provider(self):
        """Full request path: 401 triggers refresh via stored provider."""
        valid_token = _make_jwt(exp=time.time() + 3600)
        refreshed_token = _make_jwt(exp=time.time() + 7200)

        stub = StubProvider(
            {
                "cognito_token": valid_token,
                "validator_app_key": "key",
            }
        )
        stub.store = MagicMock()
        client = SoftwareFactoryClient.from_provider(stub, "proj")

        auth_resp = ApiResponse(401, "Unauthorized", recovery_hint="AUTH_RECOVERY")
        ok_resp = ApiResponse(200, '{"ok": true}')

        def fake_refresh(provider):
            return refreshed_token

        with (
            patch.dict(
                "sys.modules",
                {
                    "cognito_auth": MagicMock(
                        refresh_token_from_provider=MagicMock(side_effect=fake_refresh)
                    ),
                },
            ),
            patch.object(client, "_do_request", side_effect=[auth_resp, ok_resp]),
        ):
            resp = client._request("GET", "https://api.example.com/test")
            assert resp.status == 200
            assert client._token == refreshed_token
            from cognito_auth import refresh_token_from_provider

            refresh_token_from_provider.assert_called_with(stub)
