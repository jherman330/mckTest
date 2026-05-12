from __future__ import annotations

import json
import warnings
from typing import TYPE_CHECKING, Literal

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


BlueprintClass = Literal["CUSTOM", "FEATURE"]
BLUEPRINT_CLASSES: tuple[str, ...] = ("CUSTOM", "FEATURE")


class SettingsMixin(_MixinBase):
    # ------------------------------------------------------------------
    # Refinery Configuration
    # ------------------------------------------------------------------

    def get_refinery_settings(self) -> ApiResponse:
        """Read Refinery configuration (writing instructions + initial content).

        Returns overview and feature document templates including
        writing instructions, initial content, and template IDs.
        """
        url = f"{API_BASE}/v2/project/{self._project_id}/requirements/configuration"
        return self._request("GET", url)

    def save_refinery_settings(
        self,
        *,
        overview_writing_instructions: str | None = None,
        overview_initial_content: str | None = None,
        feature_writing_instructions: str | None = None,
        feature_initial_content: str | None = None,
    ) -> ApiResponse:
        """Update Refinery configuration.

        Sends only the fields that are provided (partial update).
        The API accepts any subset of the four configurable fields.

        Args:
            overview_writing_instructions: Agent instructions for overview docs.
            overview_initial_content: Initial markdown scaffold for overview docs.
            feature_writing_instructions: Agent instructions for feature docs.
            feature_initial_content: Initial markdown scaffold for feature docs.
        """
        url = f"{API_BASE}/v2/project/{self._project_id}/requirements/configuration"
        body: dict = {}
        if overview_writing_instructions is not None:
            body["overview_document_writing_instructions"] = (
                overview_writing_instructions
            )
        if overview_initial_content is not None:
            body["overview_document_initial_content"] = overview_initial_content
        if feature_writing_instructions is not None:
            body["feature_document_writing_instructions"] = feature_writing_instructions
        if feature_initial_content is not None:
            body["feature_document_initial_content"] = feature_initial_content
        if not body:
            raise ValueError("At least one settings field must be provided")
        return self._request("PUT", url, body)

    def reset_refinery_settings(self) -> ApiResponse:
        """Reset Refinery configuration to platform defaults."""
        url = (
            f"{API_BASE}/v2/project/{self._project_id}/requirements/configuration/reset"
        )
        return self._request("POST", url, {})

    # ------------------------------------------------------------------
    # Foundry / Blueprints Configuration
    # ------------------------------------------------------------------
    #
    # Replaces the dead /foundry-old/projects/{pid}/template surface
    # that the legacy get_foundry_settings / save_foundry_settings
    # methods pointed at. Live UI v0.35.3 uses
    # /v2/project/{pid}/blueprints/configuration with category-CRUD
    # sub-resources. Verified contract:
    # plugins/8090-extension-ui/lib/tests/fixtures/live-2026-05-08/
    #   foundry-blueprints-configuration.json
    #
    # NOTE on auth: write paths (PATCH/POST/DELETE) REJECT id_token
    # with 401. They require a Cognito access_token. The plugin's
    # default token is the access_token, so this is consistent — but
    # do not "fix" the auth layer to send id_tokens here.

    def get_blueprint_configuration(self) -> ApiResponse:
        """Read the project's blueprint configuration.

        ``GET /v2/project/{pid}/blueprints/configuration`` returns the
        full configuration: ``{id, name, description, categories: [
        {id, name, agent_instructions, default_content, order,
        module_configuration_id, blueprint_class, created_at,
        updated_at}], general_agent_instructions, organization_id,
        project_id, scope, ...}``.

        ``blueprint_class`` is ``"CUSTOM"`` (user-defined) or
        ``"FEATURE"`` (the locked Feature Blueprints category).
        """
        url = f"{API_BASE}/v2/project/{self._project_id}/blueprints/configuration"
        return self._request("GET", url)

    def update_blueprint_configuration(
        self,
        *,
        general_agent_instructions: str | None = None,
        category_updates: list[dict] | None = None,
        category_order: list[str] | None = None,
    ) -> ApiResponse:
        """Patch the blueprint configuration.

        ``PATCH /v2/project/{pid}/blueprints/configuration``. At least
        one of *general_agent_instructions*, *category_updates*, or
        *category_order* must be provided — the server returns 422 on
        an empty body.

        Args:
            general_agent_instructions: New project-wide instructions
                (or ``None`` to leave untouched).
            category_updates: Per-category patches. Each entry must
                include ``id``; other fields
                (``name``, ``agent_instructions``, ``default_content``,
                ``order``, ``blueprint_class``) are optional patches.
            category_order: Bare list of category UUIDs in the desired
                order. Wrong shape (e.g. list of objects) → 422.

        Note:
            Per-category PATCH/PUT
            (``/configuration/categories/{cid}``) returns 405. ALL
            per-category mutations route through this endpoint via
            ``category_updates``.
        """
        body: dict = {}
        if general_agent_instructions is not None:
            body["general_agent_instructions"] = general_agent_instructions
        if category_updates is not None:
            for entry in category_updates:
                if "id" not in entry:
                    raise ValueError(
                        "Every category_updates entry must include 'id'"
                    )
                cls = entry.get("blueprint_class")
                if cls is not None and cls not in BLUEPRINT_CLASSES:
                    raise ValueError(
                        f"blueprint_class must be one of {BLUEPRINT_CLASSES!r}, "
                        f"got {cls!r}"
                    )
            body["category_updates"] = list(category_updates)
        if category_order is not None:
            if not all(isinstance(cid, str) for cid in category_order):
                raise ValueError(
                    "category_order must be a list of category UUID strings, "
                    "not objects"
                )
            body["category_order"] = list(category_order)
        if not body:
            raise ValueError(
                "update_blueprint_configuration requires at least one of "
                "general_agent_instructions, category_updates, or "
                "category_order"
            )
        url = f"{API_BASE}/v2/project/{self._project_id}/blueprints/configuration"
        return self._request("PATCH", url, body)

    def update_blueprint_category(
        self,
        category_id: str,
        *,
        name: str | None = None,
        agent_instructions: str | None = None,
        default_content: str | None = None,
        order: int | None = None,
        blueprint_class: BlueprintClass | None = None,
    ) -> ApiResponse:
        """Patch a single category by id.

        Convenience wrapper around :meth:`update_blueprint_configuration`
        that builds a single-entry ``category_updates`` list. Same
        semantics — at least one optional field must be set.
        """
        patch: dict = {"id": category_id}
        if name is not None:
            patch["name"] = name
        if agent_instructions is not None:
            patch["agent_instructions"] = agent_instructions
        if default_content is not None:
            patch["default_content"] = default_content
        if order is not None:
            patch["order"] = order
        if blueprint_class is not None:
            patch["blueprint_class"] = blueprint_class
        if len(patch) == 1:
            raise ValueError(
                "update_blueprint_category requires at least one field "
                "to update beyond category_id"
            )
        return self.update_blueprint_configuration(category_updates=[patch])

    def reorder_blueprint_categories(
        self, ordered_category_ids: list[str]
    ) -> ApiResponse:
        """Reorder all categories.

        Convenience wrapper that PATCHes ``category_order`` only.
        Pass the full list of category UUIDs in the desired order;
        partial lists are not supported by the server.
        """
        if not ordered_category_ids:
            raise ValueError("ordered_category_ids cannot be empty")
        return self.update_blueprint_configuration(
            category_order=list(ordered_category_ids)
        )

    def create_blueprint_category(
        self,
        name: str,
        *,
        agent_instructions: str | None = None,
        default_content: str | None = None,
        blueprint_class: BlueprintClass = "CUSTOM",
    ) -> ApiResponse:
        """Create a new blueprint category.

        ``POST /v2/project/{pid}/blueprints/configuration/categories``
        with body ``{name, blueprint_class}``. The server only
        persists ``name`` (and ``blueprint_class`` if provided) on
        create — ``agent_instructions``, ``default_content``, and
        ``order`` are accepted but **silently ignored**.

        This wrapper papers over that gotcha: when any of the
        "silently-dropped" fields is provided, it issues a follow-up
        PATCH to set them. The single-call API surface is that the
        category exists with the requested fields after the call
        returns successfully.

        Returns the response from the final write (PATCH if a
        follow-up was needed; POST otherwise). When the follow-up
        PATCH fails after a successful POST, the response carries a
        ``_warning`` and ``_create_status: 201`` so the caller can
        recover.
        """
        if not name or not name.strip():
            raise ValueError("name is required")
        if blueprint_class not in BLUEPRINT_CLASSES:
            raise ValueError(
                f"blueprint_class must be one of {BLUEPRINT_CLASSES!r}"
            )
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/blueprints/configuration/categories"
        )
        create_resp = self._request(
            "POST",
            url,
            {"name": name, "blueprint_class": blueprint_class},
        )
        if not create_resp.ok:
            return create_resp
        needs_followup = (
            agent_instructions is not None or default_content is not None
        )
        if not needs_followup:
            return create_resp
        config = create_resp.json()
        new_cat = self._find_category_by_name(config, name)
        if new_cat is None:
            return self._make_response(
                create_resp.status,
                json.dumps(
                    {
                        **config,
                        "_warning": (
                            f"create_blueprint_category(name={name!r}) succeeded "
                            f"but the new category was not visible in the response — "
                            f"follow-up PATCH for agent_instructions/default_content "
                            f"was skipped. Re-fetch get_blueprint_configuration() "
                            f"and PATCH manually."
                        ),
                        "_create_status": create_resp.status,
                    }
                ),
                recovery_hint=(
                    "Call get_blueprint_configuration() to find the new "
                    "category id, then update_blueprint_category(id, ...) "
                    "to set the silently-dropped fields."
                ),
            )
        followup = self.update_blueprint_category(
            new_cat["id"],
            agent_instructions=agent_instructions,
            default_content=default_content,
        )
        if not followup.ok:
            return self._make_response(
                followup.status,
                json.dumps(
                    {
                        **(followup.json() if followup.body else {}),
                        "_warning": (
                            f"create_blueprint_category(name={name!r}) succeeded "
                            f"(category id {new_cat['id']!r}) but the follow-up "
                            f"PATCH to set agent_instructions/default_content "
                            f"failed (HTTP {followup.status}). The category "
                            f"exists but those fields are NOT set."
                        ),
                        "_create_status": create_resp.status,
                        "_category_id": new_cat["id"],
                    }
                ),
                recovery_hint=(
                    "The category was created. Retry update_blueprint_category("
                    "category_id=...) with the desired fields to land them."
                ),
            )
        return followup

    @staticmethod
    def _find_category_by_name(
        config: dict, name: str
    ) -> dict | None:
        """Locate a category in a configuration response by name."""
        for cat in config.get("categories", []):
            if cat.get("name") == name:
                return cat
        return None

    def delete_blueprint_category(
        self,
        category_id: str,
        *,
        confirm: bool = False,
    ) -> ApiResponse:
        """Hard-delete a blueprint category.

        ``DELETE /v2/project/{pid}/blueprints/configuration/categories/{cid}``.

        This is destructive — the category and all its associated
        configuration are gone. There is no soft-delete or trash;
        surviving categories shift up to fill the order slot.

        Args:
            category_id: UUID of the category to delete.
            confirm: Must be ``True`` to actually issue the DELETE.
                Defaults to ``False`` so accidental calls fail loudly.

        Raises:
            ValueError: When *confirm* is False (the deletion is
                refused before any network call).
        """
        if not confirm:
            raise ValueError(
                "delete_blueprint_category requires confirm=True. "
                "The DELETE is destructive — there is no undo. Re-call "
                "with confirm=True if you really want to delete the category."
            )
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/blueprints/configuration/categories/{category_id}"
        )
        return self._request("DELETE", url)

    def get_foundry_settings(self) -> ApiResponse:
        """Deprecated — use :meth:`get_blueprint_configuration`.

        The legacy ``GET /foundry-old/projects/{pid}/template`` path
        is dead on v0.35.3 (returns 404). This shim now routes to the
        new ``/v2/project/{pid}/blueprints/configuration`` endpoint.
        Slated for removal in a future plugin release once the
        canonical ``get_blueprint_configuration`` callsite migration
        is complete (the legacy ``0.34.0`` removal target was reset
        when the plugin adopted the API server's 0.35.3 version
        scheme — Step 13).
        """
        warnings.warn(
            "get_foundry_settings() is deprecated — use "
            "get_blueprint_configuration(). The /foundry-old/.../template "
            "path is 404 on v0.35.3. Slated for removal in a future "
            "plugin release.",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.get_blueprint_configuration()

    def save_foundry_settings(
        self,
        template: dict,  # noqa: ARG002 — kept for backward-compat signature
    ) -> ApiResponse:
        """Deprecated — use :meth:`update_blueprint_configuration`.

        The legacy ``PUT /foundry-old/projects/{pid}/template`` body
        shape (``{template: {foundations, foundation_agent_instructions,
        system_diagrams, feature_blueprint_outline,
        feature_agent_instructions}}``) does **not** translate
        cleanly to the v0.35.3 ``PATCH .../blueprints/configuration``
        shape (per-category updates + general_agent_instructions +
        category_order). This shim raises ``NotImplementedError``
        rather than silently writing the wrong fields.

        Migrate callers to:

        - ``update_blueprint_configuration(general_agent_instructions=...)``
          for the cross-cutting instructions field.
        - ``update_blueprint_category(category_id, name=...,
          agent_instructions=..., default_content=...)`` for each
          per-category edit (the old ``foundations`` list maps
          1:1 to categories of ``blueprint_class="FEATURE"``).
        - ``reorder_blueprint_categories(...)`` for ordering.

        Slated for removal in a future plugin release (the legacy
        ``0.34.0`` target was reset when the plugin adopted the API
        server's 0.35.3 version scheme — Step 13).
        """
        warnings.warn(
            "save_foundry_settings() is deprecated and cannot be safely "
            "auto-translated to the v0.35.3 blueprints/configuration "
            "shape. Use update_blueprint_configuration() and "
            "update_blueprint_category() directly. Slated for removal "
            "in a future plugin release.",
            DeprecationWarning,
            stacklevel=2,
        )
        raise NotImplementedError(
            "save_foundry_settings: the legacy 'template' body shape "
            "(foundations / foundation_agent_instructions / system_diagrams / "
            "feature_blueprint_outline / feature_agent_instructions) does not "
            "map cleanly to the v0.35.3 blueprints/configuration PATCH "
            "shape. Use update_blueprint_configuration("
            "general_agent_instructions=..., category_updates=..., "
            "category_order=...) and update_blueprint_category(...) directly."
        )

    # ------------------------------------------------------------------
    # Planner Extraction Config
    # ------------------------------------------------------------------

    def get_planner_settings(self) -> ApiResponse:
        """Read Planner extraction configuration.

        Returns the project's work order extraction settings including
        scoping, title, and description instructions and template IDs.
        """
        url = f"{API_BASE}/planner/{self._project_id}/extraction-config"
        return self._request("GET", url)

    def save_planner_settings(
        self,
        *,
        scoping_instructions: str | None = None,
        title_instructions: str | None = None,
        description_instructions: str | None = None,
    ) -> ApiResponse:
        """Update Planner extraction configuration.

        Args:
            scoping_instructions: How to scope and break down work orders.
            title_instructions: How to format work order titles.
            description_instructions: What to include in work order descriptions.
        """
        url = f"{API_BASE}/planner/{self._project_id}/extraction-config"
        body: dict = {}
        if scoping_instructions is not None:
            body["scoping_instructions"] = scoping_instructions
        if title_instructions is not None:
            body["title_instructions"] = title_instructions
        if description_instructions is not None:
            body["description_instructions"] = description_instructions
        if not body:
            raise ValueError("At least one settings field must be provided")
        return self._request("PUT", url, body)

    def reset_planner_settings(self) -> ApiResponse:
        """Reset Planner extraction config to platform defaults."""
        url = f"{API_BASE}/planner/{self._project_id}/extraction-config/reset"
        return self._request("POST", url, {})

    def list_extraction_templates(self) -> ApiResponse:
        """List available global extraction templates for Planner.

        Returns templates of types TITLE, SCOPING, and DESCRIPTION
        that can be used to initialize a project's extraction config.
        Not project-scoped — returns platform-wide templates.
        """
        url = f"{API_BASE}/planner/extraction-templates"
        return self._request("GET", url)

    # ------------------------------------------------------------------
    # Custom Skills (per-module)
    # ------------------------------------------------------------------
    # list_custom_skills wraps get_custom_skills (AgentMixin).
    #
    # Custom skills are project-scoped, per-module agent prompts
    # ("write a test for this", "summarize this", etc.). Modules
    # observed: refinery, foundry, planner.

    def list_custom_skills(self, module: str) -> ApiResponse:
        """List custom skills for a module.

        Alias for :meth:`get_custom_skills` (AgentMixin) for naming
        symmetry with the other CRUD wrappers in this mixin.

        Args:
            module: REQUIRED. One of ``refinery``, ``foundry``,
                ``planner``.
        """
        return self.get_custom_skills(module)  # type: ignore[attr-defined]

    def create_custom_skill(
        self,
        name: str | None = None,
        description: str | None = None,
        prompt: str | None = None,
        module: str | None = None,
        *,
        skill_data: dict | None = None,
    ) -> ApiResponse:
        """Create a custom skill.

        ``POST /v2/project/{pid}/custom-skills``. All four fields
        (``name``, ``description``, ``prompt``, ``module``) are
        REQUIRED. ``module`` must be one of ``refinery``,
        ``foundry``, ``planner``.

        Args:
            name: Display name.
            description: Long-form description (the truncated
                ``display_description`` is server-derived).
            prompt: The skill's prompt body.
            module: ``refinery`` | ``foundry`` | ``planner``.
            skill_data: Deprecated. Pass an explicit dict to
                preserve the legacy single-arg call style. The dict
                must contain the four required fields above.

        Returns:
            The created skill object (201).
        """
        body = self._build_custom_skill_body(
            name=name,
            description=description,
            prompt=prompt,
            module=module,
            skill_data=skill_data,
            require_all=True,
        )
        url = f"{API_BASE}/v2/project/{self._project_id}/custom-skills"
        return self._request("POST", url, body)

    def update_custom_skill(
        self,
        skill_id: str,
        name: str | None = None,
        description: str | None = None,
        prompt: str | None = None,
        module: str | None = None,
        *,
        skill_data: dict | None = None,
    ) -> ApiResponse:
        """Replace an existing custom skill (full PUT).

        ``PUT /v2/project/{pid}/custom-skills/{skill_id}``.

        IMPORTANT: This endpoint uses **PUT**, not PATCH (server
        returns 405 on PATCH). The body is a full replacement —
        callers must supply all four fields. Partial updates are
        not supported by the server.

        Args:
            skill_id: UUID of the custom skill.
            name, description, prompt, module: All REQUIRED for the
                replace.
            skill_data: Deprecated. Pass an explicit dict to
                preserve the legacy single-arg call style.

        Returns:
            The updated skill object.
        """
        body = self._build_custom_skill_body(
            name=name,
            description=description,
            prompt=prompt,
            module=module,
            skill_data=skill_data,
            require_all=True,
        )
        url = f"{API_BASE}/v2/project/{self._project_id}/custom-skills/{skill_id}"
        return self._request("PUT", url, body)

    def delete_custom_skill(self, skill_id: str) -> ApiResponse:
        """Delete a custom skill.

        ``DELETE /v2/project/{pid}/custom-skills/{skill_id}`` returns
        204 (no body) on success.
        """
        url = f"{API_BASE}/v2/project/{self._project_id}/custom-skills/{skill_id}"
        return self._request("DELETE", url)

    @staticmethod
    def _build_custom_skill_body(
        *,
        name: str | None,
        description: str | None,
        prompt: str | None,
        module: str | None,
        skill_data: dict | None,
        require_all: bool,
    ) -> dict:
        """Resolve the legacy ``skill_data`` arg vs explicit kwargs.

        Centralizes the validation so create and update share the
        same enum check and required-field check.
        """
        if skill_data is not None:
            warnings.warn(
                "Passing skill_data=<dict> to create/update_custom_skill "
                "is deprecated. Use the explicit name/description/prompt/"
                "module kwargs. Slated for removal in a future plugin release.",
                DeprecationWarning,
                stacklevel=3,
            )
            body = dict(skill_data)
        else:
            body = {}
            if name is not None:
                body["name"] = name
            if description is not None:
                body["description"] = description
            if prompt is not None:
                body["prompt"] = prompt
            if module is not None:
                body["module"] = module
        if require_all:
            missing = [
                field
                for field in ("name", "description", "prompt", "module")
                if not body.get(field)
            ]
            if missing:
                raise ValueError(
                    f"create/update_custom_skill requires all of "
                    f"name/description/prompt/module; missing: "
                    f"{', '.join(missing)}"
                )
        if "module" in body and body["module"] not in {
            "refinery",
            "foundry",
            "planner",
        }:
            raise ValueError(
                f"module must be one of refinery|foundry|planner, "
                f"got {body['module']!r}"
            )
        return body

    # ------------------------------------------------------------------
    # Agent Hooks
    # ------------------------------------------------------------------
    #
    # Agent hooks are server-defined automation triggers (e.g.
    # ``blueprint_code_analysis`` running after codebase indexing
    # completes). Users can only enable/disable/run them — not
    # define new ones via this surface.

    def list_agent_hooks(self) -> ApiResponse:
        """List agent hooks and their status for this project.

        ``GET /v2/project/{pid}/agent-hooks`` returns
        ``{hooks: [{id, name, description, display_description,
        trigger_event, task_name, enabled, available,
        unavailable_reason, last_run_at, last_run_status}, ...]}``.
        Hook ids are stable, server-defined slugs (e.g.
        ``blueprint_code_analysis``).
        """
        url = f"{API_BASE}/v2/project/{self._project_id}/agent-hooks"
        return self._request("GET", url)

    def set_agent_hook_enabled(
        self, hook_id: str, *, enabled: bool
    ) -> ApiResponse:
        """Enable or disable a server-defined agent hook.

        ``PATCH /v2/project/{pid}/agent-hooks/{hook_id}/enabled``
        with body ``{enabled: bool}``. Returns the updated hook
        object.

        Args:
            hook_id: Stable hook slug (e.g.
                ``blueprint_code_analysis``).
            enabled: ``True`` to enable, ``False`` to disable.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/agent-hooks/{hook_id}/enabled"
        )
        return self._request("PATCH", url, {"enabled": enabled})

    def toggle_agent_hook(self, hook_id: str, *, enabled: bool) -> ApiResponse:
        """Alias for :meth:`set_agent_hook_enabled` (legacy name)."""
        return self.set_agent_hook_enabled(hook_id, enabled=enabled)

    def run_agent_hook(self, hook_id: str) -> ApiResponse:
        """Manually trigger a hook run.

        ``POST /v2/project/{pid}/agent-hooks/{hook_id}/run`` with an
        empty body. Returns a status response when the task has
        been accepted.

        Note:
            This dispatches a real backend Celery task — the hook
            runs end-to-end on the server. Mock this in tests; do
            not invoke as part of API discovery.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/agent-hooks/{hook_id}/run"
        )
        return self._request("POST", url, {})

    # ------------------------------------------------------------------
    # Blueprint Templates
    # ------------------------------------------------------------------

    def list_blueprint_templates(self) -> ApiResponse:
        """Removed — server returns HTTP 410 Gone on v0.35.3.

        The ``/foundry-old/templates`` endpoint has been retired with
        an explicit 410 ("This feature has been updated. Please
        refresh the page to continue."). No successor surface is
        documented in the v0.35.3 OpenAPI capture or the capability
        map. Probe capture:
        ``.agents/work/20260508_1612-foundry-old-probe.json``.

        If a caller needs blueprint templates, they must consult the
        Common Blueprints surface directly
        (``get_blueprint_configuration`` /
        ``list_blueprint_categories``) or wait for a successor
        endpoint to be added.

        Raises:
            NotImplementedError: Always. The previous implementation
                would silently 410.
        """
        raise NotImplementedError(
            "list_blueprint_templates() has been removed: the "
            "/foundry-old/templates endpoint returns HTTP 410 Gone "
            "on v0.35.3 with no documented successor. Use "
            "get_blueprint_configuration() or "
            "list_blueprint_categories() for the categories surface, "
            "or escalate to the platform team for a template-specific "
            "successor endpoint."
        )
