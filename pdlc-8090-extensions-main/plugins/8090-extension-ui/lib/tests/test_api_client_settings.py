"""Tests for SettingsMixin: Refinery, Foundry, Planner settings + custom skills + agent hooks."""

from unittest.mock import patch

import pytest

from api_client_8090 import SoftwareFactoryClient, ApiResponse, API_BASE


# ======================================================================
# Refinery Settings
# ======================================================================


class TestGetRefinerySettings:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-123")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.get_refinery_settings()
            assert mock.call_args[0][0] == "GET"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj-123/requirements/configuration"
            )

    def test_project_scoped(self):
        client = SoftwareFactoryClient("tok", "abc-def")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.get_refinery_settings()
            assert "abc-def" in mock.call_args[0][1]


class TestSaveRefinerySettings:
    def test_overview_fields_only(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.save_refinery_settings(
                overview_writing_instructions="Write well",
                overview_initial_content="# Title",
            )
            assert mock.call_args[0][0] == "PUT"
            body = mock.call_args[0][2]
            assert body["overview_document_writing_instructions"] == "Write well"
            assert body["overview_document_initial_content"] == "# Title"
            assert "feature_document_writing_instructions" not in body
            assert "feature_document_initial_content" not in body

    def test_feature_fields_only(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.save_refinery_settings(
                feature_writing_instructions="Be specific",
                feature_initial_content="## Overview",
            )
            body = mock.call_args[0][2]
            assert body["feature_document_writing_instructions"] == "Be specific"
            assert body["feature_document_initial_content"] == "## Overview"
            assert "overview_document_writing_instructions" not in body

    def test_all_fields(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.save_refinery_settings(
                overview_writing_instructions="a",
                overview_initial_content="b",
                feature_writing_instructions="c",
                feature_initial_content="d",
            )
            body = mock.call_args[0][2]
            assert len(body) == 4

    def test_no_fields_raises(self):
        client = SoftwareFactoryClient("tok", "proj")
        with pytest.raises(ValueError, match="At least one"):
            client.save_refinery_settings()

    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-456")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.save_refinery_settings(overview_writing_instructions="x")
            url = mock.call_args[0][1]
            assert url == f"{API_BASE}/v2/project/proj-456/requirements/configuration"


class TestResetRefinerySettings:
    def test_method_and_url(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.reset_refinery_settings()
            assert mock.call_args[0][0] == "POST"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj/requirements/configuration/reset"
            )
            assert mock.call_args[0][2] == {}


# ======================================================================
# Foundry / Blueprints Configuration (P0-09)
# ======================================================================
#
# The legacy /foundry-old/projects/{pid}/template surface is dead on
# v0.35.3. The plugin migrated to /v2/project/{pid}/blueprints/configuration
# with category-CRUD sub-resources. The legacy methods are now
# DeprecationWarning shims.


class TestGetFoundrySettingsDeprecated:
    """get_foundry_settings now routes to get_blueprint_configuration."""

    def test_routes_to_blueprint_configuration(self):
        client = SoftwareFactoryClient("tok", "proj-789")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            with pytest.warns(DeprecationWarning, match="get_blueprint_configuration"):
                client.get_foundry_settings()
            assert mock.call_args[0][0] == "GET"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj-789/blueprints/configuration"
            )


class TestSaveFoundrySettingsRemoved:
    """save_foundry_settings cannot translate cleanly; raises NotImplementedError."""

    def test_raises_not_implemented_with_warning(self):
        client = SoftwareFactoryClient("tok", "proj")
        template = {"foundations": [], "feature_blueprint_outline": "# Outline"}
        with pytest.warns(DeprecationWarning, match="save_foundry_settings"):
            with pytest.raises(NotImplementedError, match="blueprints/configuration"):
                client.save_foundry_settings(template)


class TestGetBlueprintConfiguration:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.get_blueprint_configuration()
            assert mock.call_args[0][0] == "GET"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj-1/blueprints/configuration"
            )


class TestUpdateBlueprintConfiguration:
    def test_general_instructions_only(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.update_blueprint_configuration(
                general_agent_instructions="Be concise."
            )
            assert mock.call_args[0][0] == "PATCH"
            body = mock.call_args[0][2]
            assert body == {"general_agent_instructions": "Be concise."}

    def test_category_updates_and_order(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.update_blueprint_configuration(
                category_updates=[
                    {"id": "cat-1", "name": "Foundation"},
                    {"id": "cat-2", "agent_instructions": "Use mermaid"},
                ],
                category_order=["cat-1", "cat-2"],
            )
            body = mock.call_args[0][2]
            assert body["category_updates"][0]["id"] == "cat-1"
            assert body["category_order"] == ["cat-1", "cat-2"]

    def test_empty_body_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="at least one"):
            client.update_blueprint_configuration()

    def test_category_update_missing_id_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="must include 'id'"):
            client.update_blueprint_configuration(
                category_updates=[{"name": "no id"}]
            )

    def test_invalid_blueprint_class_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="blueprint_class"):
            client.update_blueprint_configuration(
                category_updates=[
                    {"id": "cat-1", "blueprint_class": "BOGUS"}
                ]
            )

    def test_category_order_must_be_strings(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="UUID strings"):
            client.update_blueprint_configuration(
                category_order=[{"id": "cat-1"}]  # type: ignore[list-item]
            )


class TestUpdateBlueprintCategory:
    def test_routes_through_envelope(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.update_blueprint_category(
                "cat-9",
                name="Renamed",
                agent_instructions="Updated",
            )
            assert mock.call_args[0][0] == "PATCH"
            body = mock.call_args[0][2]
            assert body == {
                "category_updates": [
                    {
                        "id": "cat-9",
                        "name": "Renamed",
                        "agent_instructions": "Updated",
                    }
                ]
            }

    def test_no_fields_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="at least one field"):
            client.update_blueprint_category("cat-1")


class TestReorderBlueprintCategories:
    def test_routes_through_envelope(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.reorder_blueprint_categories(["a", "b", "c"])
            body = mock.call_args[0][2]
            assert body == {"category_order": ["a", "b", "c"]}

    def test_empty_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="empty"):
            client.reorder_blueprint_categories([])


class TestCreateBlueprintCategory:
    def test_simple_create_no_followup(self):
        """name-only create issues a single POST with no follow-up."""
        client = SoftwareFactoryClient("tok", "proj-1")
        from json import dumps

        post_resp = ApiResponse(
            201,
            dumps({"categories": [{"id": "new-cat", "name": "Spec"}]}),
        )
        with patch.object(
            client, "_request", return_value=post_resp
        ) as mock:
            resp = client.create_blueprint_category("Spec")
            assert resp.ok
            assert mock.call_count == 1
            assert mock.call_args[0][0] == "POST"
            body = mock.call_args[0][2]
            assert body == {"name": "Spec", "blueprint_class": "CUSTOM"}

    def test_followup_patch_when_extra_fields_passed(self):
        """When agent_instructions/default_content are passed, the
        wrapper does POST + PATCH because the server silently drops
        those fields on create."""
        client = SoftwareFactoryClient("tok", "proj-1")
        from json import dumps

        post_resp = ApiResponse(
            201,
            dumps({"categories": [{"id": "new-cat", "name": "Spec"}]}),
        )
        patch_resp = ApiResponse(200, dumps({"id": "new-cat", "name": "Spec"}))
        with patch.object(
            client, "_request", side_effect=[post_resp, patch_resp]
        ) as mock:
            resp = client.create_blueprint_category(
                "Spec",
                agent_instructions="Be terse.",
                default_content="# scaffold",
            )
            assert resp.ok
            assert mock.call_count == 2
            second_body = mock.call_args_list[1][0][2]
            assert second_body == {
                "category_updates": [
                    {
                        "id": "new-cat",
                        "agent_instructions": "Be terse.",
                        "default_content": "# scaffold",
                    }
                ]
            }

    def test_invalid_blueprint_class_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="blueprint_class"):
            client.create_blueprint_category("Spec", blueprint_class="BAD")  # type: ignore[arg-type]

    def test_empty_name_raises(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="name is required"):
            client.create_blueprint_category("")


class TestDeleteBlueprintCategory:
    def test_requires_confirm(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with pytest.raises(ValueError, match="confirm=True"):
            client.delete_blueprint_category("cat-1")

    def test_with_confirm(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.delete_blueprint_category("cat-1", confirm=True)
            assert mock.call_args[0][0] == "DELETE"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj-1"
                f"/blueprints/configuration/categories/cat-1"
            )


# ======================================================================
# Planner Settings
# ======================================================================


class TestGetPlannerSettings:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-abc")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.get_planner_settings()
            assert mock.call_args[0][0] == "GET"
            assert (
                mock.call_args[0][1] == f"{API_BASE}/planner/proj-abc/extraction-config"
            )

    def test_project_scoped(self):
        client = SoftwareFactoryClient("tok", "my-proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.get_planner_settings()
            assert "my-proj" in mock.call_args[0][1]


class TestSavePlannerSettings:
    def test_all_fields(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.save_planner_settings(
                scoping_instructions="Split by layer",
                title_instructions="Action oriented",
                description_instructions="Include scope",
            )
            assert mock.call_args[0][0] == "PUT"
            body = mock.call_args[0][2]
            assert body["scoping_instructions"] == "Split by layer"
            assert body["title_instructions"] == "Action oriented"
            assert body["description_instructions"] == "Include scope"

    def test_partial_fields(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.save_planner_settings(scoping_instructions="Feature-slice only")
            body = mock.call_args[0][2]
            assert body == {"scoping_instructions": "Feature-slice only"}

    def test_no_fields_raises(self):
        client = SoftwareFactoryClient("tok", "proj")
        with pytest.raises(ValueError, match="At least one"):
            client.save_planner_settings()

    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-xyz")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.save_planner_settings(title_instructions="x")
            assert (
                mock.call_args[0][1] == f"{API_BASE}/planner/proj-xyz/extraction-config"
            )


class TestResetPlannerSettings:
    def test_method_and_url(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.reset_planner_settings()
            assert mock.call_args[0][0] == "POST"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/planner/proj/extraction-config/reset"
            )
            assert mock.call_args[0][2] == {}


class TestListExtractionTemplates:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.list_extraction_templates()
            assert mock.call_args[0][0] == "GET"
            assert mock.call_args[0][1] == f"{API_BASE}/planner/extraction-templates"

    def test_not_project_scoped(self):
        client = SoftwareFactoryClient("tok", "proj-secret")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.list_extraction_templates()
            assert "proj-secret" not in mock.call_args[0][1]


# ======================================================================
# Custom Skills (list is tested in test_api_client_agent.py via AgentMixin)
# ======================================================================


class TestCreateCustomSkill:
    def test_url_and_typed_kwargs(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ) as mock:
            client.create_custom_skill(
                name="My Skill",
                description="Helps with X",
                prompt="Do X",
                module="foundry",
            )
            assert mock.call_args[0][0] == "POST"
            assert mock.call_args[0][1] == f"{API_BASE}/v2/project/proj/custom-skills"
            body = mock.call_args[0][2]
            assert body == {
                "name": "My Skill",
                "description": "Helps with X",
                "prompt": "Do X",
                "module": "foundry",
            }

    def test_missing_field_raises(self):
        client = SoftwareFactoryClient("tok", "proj")
        with pytest.raises(ValueError, match="missing"):
            client.create_custom_skill(
                name="Skill", description="d", prompt="p"
            )

    def test_invalid_module_raises(self):
        client = SoftwareFactoryClient("tok", "proj")
        with pytest.raises(ValueError, match="refinery"):
            client.create_custom_skill(
                name="Skill", description="d", prompt="p", module="bogus"
            )

    def test_legacy_skill_data_warns(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(201, "{}")
        ):
            with pytest.warns(DeprecationWarning, match="skill_data"):
                client.create_custom_skill(
                    skill_data={
                        "name": "S",
                        "description": "d",
                        "prompt": "p",
                        "module": "foundry",
                    }
                )


class TestUpdateCustomSkill:
    def test_url_method_and_full_replace(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.update_custom_skill(
                "skill-id-1",
                name="New",
                description="Updated",
                prompt="New prompt",
                module="planner",
            )
            assert mock.call_args[0][0] == "PUT"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj/custom-skills/skill-id-1"
            )
            body = mock.call_args[0][2]
            assert body == {
                "name": "New",
                "description": "Updated",
                "prompt": "New prompt",
                "module": "planner",
            }

    def test_partial_update_raises(self):
        """PUT is full-replace; partial body fails the required-field check."""
        client = SoftwareFactoryClient("tok", "proj")
        with pytest.raises(ValueError, match="missing"):
            client.update_custom_skill("skill-id-1", name="Updated")


class TestDeleteCustomSkill:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(204, "")
        ) as mock:
            client.delete_custom_skill("skill-id-2")
            assert mock.call_args[0][0] == "DELETE"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj/custom-skills/skill-id-2"
            )


# ======================================================================
# Agent Hooks
# ======================================================================


class TestListAgentHooks:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.list_agent_hooks()
            assert mock.call_args[0][0] == "GET"
            assert mock.call_args[0][1] == f"{API_BASE}/v2/project/proj/agent-hooks"


class TestToggleAgentHook:
    def test_enable(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.toggle_agent_hook("blueprint_code_analysis", enabled=True)
            assert mock.call_args[0][0] == "PATCH"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj/agent-hooks/blueprint_code_analysis/enabled"
            )
            assert mock.call_args[0][2] == {"enabled": True}

    def test_disable(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.toggle_agent_hook("my-hook", enabled=False)
            assert mock.call_args[0][2] == {"enabled": False}


class TestRunAgentHook:
    def test_url_and_method(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock:
            client.run_agent_hook("blueprint_code_analysis")
            assert mock.call_args[0][0] == "POST"
            assert (
                mock.call_args[0][1]
                == f"{API_BASE}/v2/project/proj/agent-hooks/blueprint_code_analysis/run"
            )
            assert mock.call_args[0][2] == {}


# ======================================================================
# Capabilities Registration
# ======================================================================


class TestSettingsCapabilities:
    def test_read_refinery_settings(self):
        result = SoftwareFactoryClient.check_capability("read", "refinery_settings")
        assert result["exists"] is True
        assert result["method"] == "get_refinery_settings"

    def test_write_refinery_settings(self):
        result = SoftwareFactoryClient.check_capability("write", "refinery_settings")
        assert result["exists"] is True
        assert result["method"] == "save_refinery_settings"

    def test_reset_refinery_settings(self):
        result = SoftwareFactoryClient.check_capability(
            "write", "refinery_settings_reset"
        )
        assert result["exists"] is True
        assert result["method"] == "reset_refinery_settings"

    def test_read_foundry_settings(self):
        result = SoftwareFactoryClient.check_capability("read", "foundry_settings")
        assert result["exists"] is True
        assert result["method"] == "get_foundry_settings"

    def test_write_foundry_settings(self):
        result = SoftwareFactoryClient.check_capability("write", "foundry_settings")
        assert result["exists"] is True
        assert result["method"] == "save_foundry_settings"

    def test_read_planner_settings(self):
        result = SoftwareFactoryClient.check_capability("read", "planner_settings")
        assert result["exists"] is True
        assert result["method"] == "get_planner_settings"

    def test_write_planner_settings(self):
        result = SoftwareFactoryClient.check_capability("write", "planner_settings")
        assert result["exists"] is True
        assert result["method"] == "save_planner_settings"

    def test_reset_planner_settings(self):
        result = SoftwareFactoryClient.check_capability(
            "write", "planner_settings_reset"
        )
        assert result["exists"] is True
        assert result["method"] == "reset_planner_settings"

    def test_list_extraction_templates(self):
        result = SoftwareFactoryClient.check_capability("list", "extraction_templates")
        assert result["exists"] is True
        assert result["method"] == "list_extraction_templates"

    def test_create_custom_skill(self):
        result = SoftwareFactoryClient.check_capability("write", "custom_skill_create")
        assert result["exists"] is True

    def test_update_custom_skill(self):
        result = SoftwareFactoryClient.check_capability("write", "custom_skill_update")
        assert result["exists"] is True

    def test_delete_custom_skill(self):
        result = SoftwareFactoryClient.check_capability("delete", "custom_skills")
        assert result["exists"] is True

    def test_list_agent_hooks(self):
        result = SoftwareFactoryClient.check_capability("list", "agent_hooks")
        assert result["exists"] is True

    def test_toggle_agent_hook(self):
        result = SoftwareFactoryClient.check_capability("write", "agent_hook_toggle")
        assert result["exists"] is True

    def test_run_agent_hook(self):
        result = SoftwareFactoryClient.check_capability("write", "agent_hook_run")
        assert result["exists"] is True

    def test_list_blueprint_templates_capability_removed(self):
        """``("list", "blueprint_templates")`` was removed from the
        registry in v0.35.3 alignment because the underlying
        ``/foundry-old/templates`` endpoint returns HTTP 410 Gone
        (probe capture: ``.agents/work/20260508_1612-foundry-old-probe.json``).
        ``list_blueprint_templates`` now raises ``NotImplementedError``."""
        result = SoftwareFactoryClient.check_capability(
            "list", "blueprint_templates"
        )
        assert result["exists"] is False


# ======================================================================
# Blueprint Templates
# ======================================================================


class TestListBlueprintTemplatesRemoved:
    """``list_blueprint_templates`` was retired in v0.35.3
    alignment after the /foundry-old/templates endpoint started
    returning HTTP 410 Gone with no documented successor (probe
    capture: ``.agents/work/20260508_1612-foundry-old-probe.json``).

    The method is kept on the class with a clear
    :class:`NotImplementedError` so callers see an actionable error
    instead of a 410 routed through the standard response wrapper.
    """

    def test_raises_notimplementederror(self):
        client = SoftwareFactoryClient("tok", "proj")
        with patch.object(client, "_request") as mock_req:
            with pytest.raises(NotImplementedError, match="HTTP 410"):
                client.list_blueprint_templates()
            mock_req.assert_not_called()

    def test_error_message_points_at_alternatives(self):
        """The error must name the available alternatives so callers
        can route around the gap."""
        client = SoftwareFactoryClient("tok", "proj")
        with pytest.raises(NotImplementedError) as exc_info:
            client.list_blueprint_templates()
        msg = str(exc_info.value)
        assert "get_blueprint_configuration" in msg
        assert "list_blueprint_categories" in msg
